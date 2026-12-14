# Warm Catppuccin Mocha

> **Archival note:** This theme repository is archived and no longer actively updated. The `omarchy theme install` URL below remains intact so existing users can continue installing it as-is.

An archived warm, restrained Catppuccin Mocha color tweak for the [Omarchy](https://omarchy.org/) Arch/Hyprland Linux desktop.

This repository packages a standalone Omarchy theme based on the stock Omarchy Catppuccin Mocha assets, tuned with four warmer accent and darker background tokens in `colors.toml`. The included wallpapers (`backgrounds/`), icon theme (`icons.theme`), Neovim config (`neovim.lua`), and VS Code theme mapping (`vscode.json`) stay aligned with the upstream Omarchy Catppuccin setup.

## Install

```bash
omarchy theme install https://github.com/lennertvhoy/omarchy-warm-catppuccin-theme
```

Omarchy derives the installed theme name (`warm-catppuccin`) from the repository name and applies the theme immediately without altering theme files outside the theme directory.

## Palette Changes vs Stock Omarchy Catppuccin Mocha

Compared to the stock Omarchy Catppuccin Mocha theme, `colors.toml` changes four tokens toward warmer accents and deeper dark surfaces:

| Token | Hex Value | Role |
| --- | --- | --- |
| `accent` | `#eba0ac` | Warm Catppuccin Maroon accent |
| `dark_background` | `#181825` | Deeper Mantle surface |
| `darker_background` | `#11111b` | Deepest Crust backdrop |
| `orange` | `#fab387` | Warm Peach highlight |

All remaining palette tokens in `colors.toml` (including `background = "#1e1e2e"` and `foreground = "#cdd6f4"`) stay unchanged from the upstream Omarchy Catppuccin Mocha base.

## Attribution & License

Based on the [Catppuccin](https://catppuccin.com/) Mocha palette and the upstream Omarchy Catppuccin theme. See [LICENSE](LICENSE) for the upstream MIT license.
