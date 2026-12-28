# Tesela

An Omarchy bar widget for workspace layouts, directional focus, swapping and resizing windows, dimming inactive windows and running 25-minute Zen sessions. Zen requires an enabled `jonaprieto.timer` with the 0.3 runtime format.

## Install from a checkout

Run these commands from the repository root.

```sh
dest="$HOME/.config/omarchy/plugins/jonaprieto.tesela"
mkdir -p "$dest"
cp -r BarWidget.qml focus.py manifest.json i18n "$dest/"
omarchy plugin validate "$dest"
omarchy-shell shell reloadPlugins
omarchy bar put jonaprieto.tesela --section right
```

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

## Tests

Run `python3 -B -m unittest` in a desktop session or set XDG_RUNTIME_DIR to a temporary directory for the test process.

## Zen

The Zen total counts full sessions since tracking was installed. Pausing, stopping early or replacing the timer ends the session without credit. The total and last completed deadline are saved locally in `~/.config/omarchy/tesela-zen.json`.
