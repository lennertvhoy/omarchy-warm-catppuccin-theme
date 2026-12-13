# Warm Catppuccin Mocha

A warm, restrained Catppuccin Mocha variant for Omarchy.

![Warm Catppuccin Mocha desktop preview](preview.png)

This repository packages a standalone Omarchy theme based on the stock Omarchy
Catppuccin Mocha assets, tuned with a warmer accent and deeper dark surfaces in
`colors.toml`. The included wallpapers (`backgrounds/`), icon theme
(`icons.theme`), Neovim config (`neovim.lua`), and VS Code theme mapping
(`vscode.json`) stay aligned with the upstream Omarchy Catppuccin setup.

## Install

```bash
omarchy theme install https://github.com/lennertvhoy/omarchy-warm-catppuccin-theme
```

Omarchy derives the installed theme name (`warm-catppuccin`) from the
repository name and applies the theme immediately without altering existing
theme files outside the theme directory.

## Palette shift vs standard Catppuccin Mocha

Compared to the stock Omarchy Catppuccin Mocha configuration, `colors.toml`
shifts the accent and background hierarchy toward warmer, deeper tones:

| Token | Value | Role |
|---|---|---|
| `accent` | `#eba0ac` | Warm Catppuccin Maroon accent |
| `dark_background` | `#181825` | Deeper Mantle surface |
| `darker_background` | `#11111b` | Deepest Crust backdrop |
| `orange` | `#fab387` | Warm Peach highlight |

All remaining palette tokens in `colors.toml` (such as `background = "#1e1e2e"`
and `foreground = "#cdd6f4"`) remain unchanged from the upstream Omarchy
Catppuccin Mocha base.

## Attribution & License

Based on the [Catppuccin](https://catppuccin.com/) Mocha palette and the
upstream Omarchy Catppuccin theme. See [LICENSE](LICENSE) for the upstream MIT
license.

## Workshop & Field Notes

- **[Open Engineering Workshop](https://lennertvhoy.github.io/)** — open knowledge base, interactive labs, and companion Linux tools
- **[Arch & Omarchy Daily Driver Guide](https://lennertvhoy.github.io/Lenny_Guides/linux/arch-omarchy-daily-driver/)** — full desktop workflow, theme layout, and Wayland setup notes in *Lenny Guides*
