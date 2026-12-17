#!/usr/bin/env python3
"""Keep the PC and its monitor awake until you press Ctrl+C.

No extra packages needed. Run it on the PC you want to keep awake:
    Windows:  python keep_awake.py
    macOS:    python3 keep_awake.py
    Linux:    python3 keep_awake.py

Closing the window (or pressing Ctrl+C) lets the PC sleep normally again.
"""

import platform
import subprocess
import sys
import time


def keep_awake_windows():
    import ctypes

    ES_CONTINUOUS = 0x80000000
    ES_SYSTEM_REQUIRED = 0x00000001   # no system sleep
    ES_DISPLAY_REQUIRED = 0x00000002  # no monitor turn-off
    flags = ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED

    kernel32 = ctypes.windll.kernel32
    if not kernel32.SetThreadExecutionState(flags):
        sys.exit("Windows refused the request to stay awake.")

    print("Windows: monitor and PC will stay awake. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(60)
            kernel32.SetThreadExecutionState(flags)  # re-assert the request
    except KeyboardInterrupt:
        pass
    finally:
        kernel32.SetThreadExecutionState(ES_CONTINUOUS)  # back to normal power rules
        print("Power settings restored.")


def keep_awake_macos():
    print("macOS: monitor and PC will stay awake. Press Ctrl+C to stop.")
    # caffeinate -d stops display sleep, -i stops idle sleep.
    proc = subprocess.Popen(["caffeinate", "-d", "-i"])
    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        print("Power settings restored.")


def keep_awake_linux():
    print("Linux: asking the system to stay awake. Press Ctrl+C to stop.")
    print("(On some desktops the screen may still blank; see the note in the chat.)")
    try:
        proc = subprocess.Popen([
            "systemd-inhibit",
            "--what=idle:sleep",
            "--who=keep_awake.py",
            "--why=Keep monitor on",
            "--mode=block",
            "sleep", "infinity",
        ])
    except FileNotFoundError:
        sys.exit("systemd-inhibit was not found. Use your desktop's power settings instead.")
    try:
        code = proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        print("Power settings restored.")
        return
    if code > 0:  # systemd-inhibit itself failed (a Ctrl+C gives a negative code)
        sys.exit(f"systemd-inhibit failed (exit {code}). Run this from a desktop login session.")


if __name__ == "__main__":
    system = platform.system()
    if system == "Windows":
        keep_awake_windows()
    elif system == "Darwin":
        keep_awake_macos()
    elif system == "Linux":
        keep_awake_linux()
    else:
        sys.exit(f"Unsupported system: {system}")
