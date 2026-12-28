"""Tesela and jonaprieto.timer share the Timer 0.3 runtime format."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time

runtime = Path(os.environ["XDG_RUNTIME_DIR"])
timer = runtime / "jonaprieto.timer.json"
status = runtime / "jonaprieto.tesela.json"
prefs = Path.home() / ".config/omarchy/tesela-dim"
hover_pref = prefs.with_name("tesela-hover")
levels = (0, 15, 30, 45)


def write(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data) + "\n")
    tmp.replace(path)


def read(path, fallback):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return fallback


def run(*args):
    return subprocess.check_output(args, text=True, timeout=5).strip()


def dim(level):
    assert level in (*levels, 65)
    enabled = "true" if level else "false"
    run("hyprctl", "eval", "hl.config({ decoration = { dim_inactive = "
        + enabled + ", dim_strength = " + str(level / 100) + " } })")


def silence(value):
    if run("omarchy-shell", "notifications", "setDnd", value) != value:
        raise RuntimeError("Could not set notification mode")


def pointer(action):
    # Without a local preference, leave the compositor's own policy alone.
    setting = read(hover_pref, None)
    if action in ("hover-on", "hover-off"):
        setting = action == "hover-on"
    if type(setting) is bool:
        mode = int(setting)
        run("hyprctl", "eval", "hl.config({ input = { follow_mouse = %d, "
            "float_switch_override_focus = %d } })" % (mode, mode))
        if action != "sync":
            write(hover_pref, setting)
        return setting
    return json.loads(run("hyprctl", "-j", "getoption", "input:follow_mouse"))["int"] == 1


def has_focus_keys():
    binds = json.loads(run("hyprctl", "-j", "binds"))
    return all(any(b["modmask"] == 65 and b["key"].upper() == key and
                   not b.get("submap") and b["description"] == "Focus on " + direction + " window"
                   for b in binds) for key, direction in zip("HJKL", ("left", "below", "above", "right")))


def completed(data, end):
    if time.time() * 1000 < end:
        return False
    if data.get("endsAt") == end:
        return True
    # Timer clears its file on both finish and stop. Reject a stop that
    # happened just before the deadline, even if the watcher woke later.
    return (all(data.get(k) == 0 for k in ("endsAt", "totalMs", "pausedMs"))
            and timer.stat().st_mtime_ns >= end * 1_000_000)


def update(action):
    state = read(status, {})
    hover = state.get("hover", False)
    keys = has_focus_keys() if action == "sync" else state.get("vimKeys", False)
    if action in ("sync", "hover-on", "hover-off"):
        hover = pointer(action)
    level = read(prefs, 15)
    if type(level) is not int or level not in levels:
        level = 15
    history = prefs.with_name("tesela-zen.json")
    stats = read(history, {"count": 0})
    data = read(timer, {})
    if action in map(str, levels):
        level = int(action)
        write(prefs, level)
    if action == "start" and not state.get("end"):
        if data.get("totalMs") or data.get("pausedMs") or data.get("endsAt"):
            return "busy"
        if not any(row.split()[:2] == ["jonaprieto.timer", "enabled"]
                   for row in run("omarchy", "plugin", "list").splitlines()):
            return "missing"
        prior = run("omarchy-shell", "notifications", "isDnd")
        if prior not in ("on", "off"):
            raise RuntimeError("Unknown notification mode")
        duration = 25 * 60000
        end = int(time.time() * 1000) + duration
        state = dict(end=end, prior=prior, level=level)
        write(status, dict(state, hover=hover, vimKeys=keys, completed=stats["count"]))
        try:
            dim(65)
            if prior == "off":
                silence("on")
            write(timer, dict(totalMs=duration, pausedMs=0, endsAt=end))
        except Exception:
            update("stop")
            raise
        return "watch"
    end = state.get("end")
    if end and (action == "stop" or data.get("endsAt") != end or time.time()*1000 >= end):
        # Record the deadline with the total so a cleanup retry is idempotent.
        if action != "stop" and stats.get("lastEnd") != end and completed(data, end):
            stats = {"count": stats["count"] + 1, "lastEnd": end}
            write(history, stats)
        if state["prior"] == "off":
            silence("off")
        if action == "stop" and data.get("endsAt") == end:
            write(timer, dict(totalMs=0, pausedMs=0, endsAt=0))
        state = {}
    if action != "tick" or (end and not state):
        dim(65 if state.get("end") else level)
        write(status, {"end": 0, **state, "level": level, "hover": hover, "vimKeys": keys,
                       "completed": stats["count"]})
    return "active" if state.get("end") else "idle"


def locked(action):
    with (runtime / "tesela.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return update(action)


if __name__ == "__main__":
    result = locked(sys.argv[1])
    if result == "watch":
        # Outlive popup and shell reloads. Only check while Zen is active.
        while True:
            time.sleep(1)
            try:
                if locked("tick") == "idle":
                    break
            except (OSError, subprocess.SubprocessError, RuntimeError):
                time.sleep(4)
    elif result in ("busy", "missing"):
        run("omarchy-notification-send", "Tesela",
            "Finish or stop your current timer first." if result == "busy"
            else "Enable jonaprieto.timer first.")
