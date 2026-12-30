# Omarchy Tesela

[![Version](https://badgen.net/github/tag/jonaprieto/omarchy-tesela?label=version)](https://github.com/jonaprieto/omarchy-tesela/tags)
[![Omarchy plugin](https://badgen.net/badge/Omarchy/plugin/orange)](https://omarchy.org)
[![Built with QML](https://badgen.net/badge/built%20with/QML/green)](https://doc.qt.io/qt-6/qtqml-index.html)
[![License: MIT](https://badgen.net/badge/license/MIT/blue)](LICENSE)

Manage window layouts, move focus, and start a 25-minute Zen session from the [Omarchy](https://omarchy.org) bar.

<img src="preview.png" alt="The Tesela card open over a browser window, with tiling selected and inactive windows dimmed by 15%" width="800">

## Install

```bash
omarchy plugin add https://github.com/jonaprieto/omarchy-tesela.git --enable
```

Tesela uses Python 3, which comes with Omarchy. Zen sessions require [Omarchy Timer](https://github.com/jonaprieto/omarchy-timer) with the 0.3 runtime format. Window controls work independently.

## Install from a checkout

Run these commands from the repository root.

```sh
dest="$HOME/.config/omarchy/plugins/jonaprieto.tesela"
mkdir -p "$dest"
cp -r BarWidget.qml blank.py focus.py manifest.json i18n "$dest/"
omarchy plugin validate "$dest"
omarchy-shell shell reloadPlugins
omarchy bar put jonaprieto.tesela --section right
```

## Display and keyboard lights

Choose **Turn off display and keyboard lights** at the top of Tesela to turn off all displays while applications keep running. This action does not lock the session or change idle policies. Wake with a key or mouse movement when Hyprland's `misc:key_press_enables_dpms` and `misc:mouse_move_enables_dpms` are enabled.

Tesela also turns off MSI MysticLight keyboard lighting on USB device `1462:1563` if your account can access its hidraw device. On wake it reloads the saved hardware profile, so unsaved lighting changes can be lost. Without access or on other hardware, only the displays turn off.

## Focus

Open Tesela and toggle **Focus follows mouse**. Until you choose a setting, Tesela reads the Hyprland preference. Off sets both `input.follow_mouse` and `input.float_switch_override_focus` to 0. On sets both to 1. The widget reapplies the preference from `~/.config/omarchy/tesela-hover` at startup and after Hyprland reloads.

## Keyboard

| Action | Omarchy shortcut |
| --- | --- |
| Focus | Super + arrows |
| Swap | Super + Shift + arrows |
| Cycle windows | Alt + Tab / Alt + Shift + Tab |
| Resize width / height | Super + − or = / add Shift for height |
| Toggle floating | Super + T |
| Cycle layouts | Super + L / Super + Alt + L |
| Toggle split | Super + J |
| Shortcut list | Super + K |
| Toggle Do Not Disturb | Super + Ctrl + Alt + comma |

For optional directional focus with Super + Shift + H/J/K/L (left/down/up/right), check `hyprctl binds` for conflicts, then copy the four lines from `bindings.lua` into `~/.config/hypr/bindings.lua` once. Run `hyprctl reload` and check `hyprctl configerrors`. These bindings remain available without the widget.

## Remove

```bash
omarchy plugin remove jonaprieto.tesela
hyprctl reload
```

The reload restores your own mouse focus settings. If you copied the lines from `bindings.lua`, delete them from `~/.config/hypr/bindings.lua`. Your preferences and Zen total stay in `~/.config/omarchy/tesela-hover` and `~/.config/omarchy/tesela-zen.json` until you delete them.

## Tests

Run `python3 -B -m unittest` in a desktop session or set XDG_RUNTIME_DIR to a temporary directory for the test process.

## Zen

The Zen total counts full sessions since tracking was installed. Pausing, stopping early or replacing the timer ends the session without credit. The total and last completed deadline are saved locally in `~/.config/omarchy/tesela-zen.json`.

## License

[MIT](LICENSE), the same as Omarchy.
