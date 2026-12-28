"""Blank the displays without suspending. Hyprland handles input wake."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import time
import sys
import signal


def keyboard():
    for node in Path("/sys/class/hidraw").glob("hidraw*"):
        try:
            info = (node / "device/uevent").read_text().splitlines()
            if "HID_ID=0003:00001462:00001563" in info:
                return (Path("/dev") / node.name).open("r+b", buffering=0)
        except OSError as error:
            print(error, file=sys.stderr)
    return None


def packet(device, command, payload=b""):
    # Linux HIDIOCSFEATURE / HIDIOCGFEATURE, 64-byte MysticLight reports.
    report = bytes([2, command]) + payload
    fcntl.ioctl(device, 0xC0404806, report.ljust(64, bytes(1)))
    fcntl.ioctl(device, 0xC0404807, bytes([1]) + bytes(63))


def lights(device, restore):
    if device is None:
        return
    try:
        if restore:
            packet(device, 0xB0)  # Load the saved profile. Never write flash.
        else:
            packet(device, 1, bytes([255]))  # All zones
            packet(device, 2, bytes.fromhex("00 2c 01 00 00 0f 01 01 00 00 00 00 64 00 00 00"))
    except OSError as error:
        print("MysticLight:", error, file=sys.stderr)


def display(action):
    subprocess.run(["omarchy-brightness-display", action], timeout=5, check=True)


def lit():
    monitors = json.loads(subprocess.check_output(["hyprctl", "monitors", "-j"], timeout=3))
    return not monitors or any(m["dpmsStatus"] for m in monitors)


def blank():
    time.sleep(0.35)  # Let the click release and popup dismissal finish.
    device = keyboard()
    try:
        lights(device, False)
        display("off")
        time.sleep(0.25)
        while not lit():
            time.sleep(0.4)
    finally:
        lights(device, True)
        if device is not None:
            device.close()
        display("on")


if __name__ == "__main__":
    with (Path(os.environ["XDG_RUNTIME_DIR"]) / "tesela-blank.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
        blank()
