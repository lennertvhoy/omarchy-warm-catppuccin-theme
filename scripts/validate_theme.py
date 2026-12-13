#!/usr/bin/env python3
"""Validate theme configuration, PNG image integrity, and case-sensitive asset paths."""

from __future__ import annotations

import json
import pathlib
import re
import struct
import sys
import tomllib
import zlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

REQUIRED_MODE = "dark"
REQUIRED_COLOR_KEYS = (
    "accent",
    "selection",
    "muted",
    "background",
    "dark_background",
    "darker_background",
    "lighter_background",
    "foreground",
    "dark_foreground",
    "light_foreground",
    "bright_foreground",
    "red",
    "yellow",
    "orange",
    "green",
    "cyan",
    "blue",
    "magenta",
    "brown",
    "bright_red",
    "bright_yellow",
    "bright_green",
    "bright_cyan",
    "bright_blue",
    "bright_magenta",
)
HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
PNG_SIG = b"\x89PNG\r\n\x1a\n"
PNG_BYTES_PER_SAMPLE = {
    0: 1,  # grayscale
    2: 3,  # RGB
    3: 1,  # indexed palette
    4: 2,  # grayscale + alpha
    6: 4,  # RGBA
}


def resolve_case_sensitive(root: pathlib.Path, rel_path: str) -> pathlib.Path | None:
    """Resolve rel_path under root, verifying every path component matches exact case."""
    clean = rel_path.strip()
    if not clean or clean.startswith("/") or ".." in pathlib.PurePosixPath(clean).parts:
        return None
    parts = [p for p in pathlib.PurePosixPath(clean.rstrip("/")).parts if p and p != "."]
    if not parts:
        return None
    cur = root
    for part in parts:
        try:
            entries = {entry.name: entry for entry in cur.iterdir()}
        except OSError:
            return None
        if part not in entries:
            return None
        cur = entries[part]
    return cur


def validate_colors_toml(path: pathlib.Path, errors: list[str]) -> None:
    if not path.is_file():
        errors.append(f"Missing required theme file: {path.relative_to(REPO_ROOT)}")
        return
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        errors.append(f"Failed to parse {path.relative_to(REPO_ROOT)}: {exc}")
        return

    mode = data.get("mode")
    if mode != REQUIRED_MODE:
        errors.append(f"{path.relative_to(REPO_ROOT)}: expected mode={REQUIRED_MODE!r}, got {mode!r}")

    for key in REQUIRED_COLOR_KEYS:
        val = data.get(key)
        if not isinstance(val, str) or not HEX_COLOR_RE.match(val):
            errors.append(
                f"{path.relative_to(REPO_ROOT)}: key {key!r} must be a 6-digit hex color (#rrggbb), got {val!r}"
            )


def validate_aux_configs(errors: list[str]) -> None:
    vscode = REPO_ROOT / "vscode.json"
    if not vscode.is_file():
        errors.append("Missing vscode.json")
    else:
        try:
            parsed = json.loads(vscode.read_text(encoding="utf-8"))
            if not isinstance(parsed, dict) or not parsed.get("name") or not parsed.get("extension"):
                errors.append("vscode.json must define non-empty 'name' and 'extension' fields")
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"Invalid vscode.json: {exc}")

    icons = REPO_ROOT / "icons.theme"
    if not icons.is_file() or not icons.read_text(encoding="utf-8").strip():
        errors.append("icons.theme must exist and be non-empty")

    neovim = REPO_ROOT / "neovim.lua"
    if not neovim.is_file() or "catppuccin" not in neovim.read_text(encoding="utf-8"):
        errors.append("neovim.lua must exist and reference catppuccin")


def validate_png(path: pathlib.Path, errors: list[str]) -> tuple[int, int] | None:
    rel = path.relative_to(REPO_ROOT)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        errors.append(f"{rel}: unable to read file ({exc})")
        return None

    if len(raw) < 33 or not raw.startswith(PNG_SIG):
        errors.append(f"{rel}: invalid PNG signature")
        return None

    pos = 8
    width = height = bit_depth = color_type = interlace = 0
    saw_ihdr = False
    saw_iend = False
    idat_chunks: list[bytes] = []

    while pos + 12 <= len(raw):
        length = struct.unpack(">I", raw[pos : pos + 4])[0]
        ctype = raw[pos + 4 : pos + 8]
        data_start = pos + 8
        data_end = data_start + length
        crc_end = data_end + 4
        if crc_end > len(raw):
            errors.append(f"{rel}: truncated PNG chunk {ctype!r}")
            return None

        cdata = raw[data_start:data_end]
        expected_crc = struct.unpack(">I", raw[data_end:crc_end])[0]
        actual_crc = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            errors.append(f"{rel}: CRC mismatch in chunk {ctype!r}")
            return None

        if ctype == b"IHDR":
            if len(cdata) != 13:
                errors.append(f"{rel}: invalid IHDR length {len(cdata)}")
                return None
            width, height, bit_depth, color_type, _comp, _filt, interlace = struct.unpack(">IIBBBBB", cdata)
            if width <= 0 or height <= 0:
                errors.append(f"{rel}: invalid PNG dimensions {width}x{height}")
                return None
            if color_type not in PNG_BYTES_PER_SAMPLE:
                errors.append(f"{rel}: unsupported PNG color type {color_type}")
                return None
            saw_ihdr = True
        elif ctype == b"IDAT":
            idat_chunks.append(cdata)
        elif ctype == b"IEND":
            saw_iend = True
            pos = crc_end
            break

        pos = crc_end

    if not saw_ihdr or not saw_iend or pos != len(raw) or not idat_chunks:
        errors.append(f"{rel}: incomplete PNG structure (IHDR={saw_ihdr}, IEND={saw_iend}, IDAT={bool(idat_chunks)})")
        return None

    try:
        decompressed = zlib.decompress(b"".join(idat_chunks))
    except zlib.error as exc:
        errors.append(f"{rel}: corrupted IDAT zlib stream ({exc})")
        return None

    if interlace == 0:
        channels = PNG_BYTES_PER_SAMPLE[color_type]
        bits_per_pixel = channels * bit_depth
        row_bytes = (width * bits_per_pixel + 7) // 8
        expected_len = height * (1 + row_bytes)
        if len(decompressed) != expected_len:
            errors.append(
                f"{rel}: decompressed image size {len(decompressed)} != expected {expected_len} ({width}x{height})"
            )
            return None

    return (width, height)


def validate_readme_asset_paths(readme_path: pathlib.Path, errors: list[str]) -> int:
    if not readme_path.is_file():
        errors.append("Missing README.md")
        return 0

    text = readme_path.read_text(encoding="utf-8")
    refs: list[str] = []

    # Markdown links and images: [alt](target)
    for match in re.finditer(r"!?\[[^\]]*\]\(([^)\s]+)\)", text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        refs.append(target)

    # Inline backtick asset paths mentioning existing extensions or backgrounds/
    for match in re.finditer(r"`([^`\n]+)`", text):
        candidate = match.group(1).strip()
        if "/" in candidate or candidate.endswith((".toml", ".theme", ".lua", ".json", ".png", ".jpg", ".conf", ".css")):
            if " " in candidate or candidate.startswith(("http://", "https://", "#")):
                continue
            refs.append(candidate)

    checked = 0
    seen: set[str] = set()
    for ref in refs:
        if ref in seen:
            continue
        seen.add(ref)
        checked += 1
        resolved = resolve_case_sensitive(REPO_ROOT, ref)
        if resolved is None:
            errors.append(f"README.md references missing or case-mismatched asset path: {ref!r}")
    return checked


def main() -> int:
    errors: list[str] = []

    validate_colors_toml(REPO_ROOT / "colors.toml", errors)
    validate_aux_configs(errors)

    png_files = sorted(REPO_ROOT.rglob("*.png"))
    if not png_files:
        errors.append("No .png wallpaper or preview assets found")

    verified_pngs = 0
    for png in png_files:
        dims = validate_png(png, errors)
        if dims is not None:
            verified_pngs += 1

    checked_refs = validate_readme_asset_paths(REPO_ROOT / "README.md", errors)

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"PASS: colors.toml ({len(REQUIRED_COLOR_KEYS)} hex tokens), "
        f"aux configs (vscode.json, icons.theme, neovim.lua), "
        f"{verified_pngs} PNG files decoded cleanly, "
        f"{checked_refs} case-sensitive README asset refs verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
