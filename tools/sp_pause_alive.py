#!/usr/bin/env python3
"""Pause Gigi's idle "alive mode" so our tests can use the speaker and screen.

Gigi's background daemon runs alive mode (the idle face) whenever nothing else
is running. Alive mode holds the main speaker output ("gigi_out"), so any
other program falls back to an unused output and Gigi is silent. This sends
the daemon its "pause" command and waits until the speaker is free.

Safe to run any time: if the daemon is not running it just says so.
Resume alive mode later with:  python tools/sp_pause_alive.py --wake
"""

from __future__ import annotations

import json
import socket
import subprocess
import sys
import time

HOST, PORT = "127.0.0.1", 5005


def send(command: str, wait: float = 6.0) -> str:
    """Send one daemon command; return the status of its reply ("" if none)."""
    with socket.create_connection((HOST, PORT), timeout=3) as sock:
        sock.settimeout(wait)
        buffer = b""
        sock.sendall(json.dumps({"command": command}).encode() + b"\n")
        deadline = time.time() + wait
        while time.time() < deadline:
            try:
                chunk = sock.recv(4096)
            except socket.timeout:
                break
            if not chunk:
                break
            buffer += chunk
            for line in buffer.decode(errors="replace").splitlines():
                try:
                    status = json.loads(line).get("status", "")
                except ValueError:
                    continue
                if status and status != "ready":  # "ready" is the greeting
                    return status
    return ""


def audio_busy() -> bool:
    """True while another process still holds a sound device."""
    try:
        out = subprocess.run(["fuser", "/dev/snd/pcmC0D0p"], capture_output=True, text=True)
    except FileNotFoundError:
        return False
    return bool(out.stdout.strip())


def main() -> int:
    command = "wake" if "--wake" in sys.argv else "pause"
    try:
        status = send(command)
    except OSError:
        print("[pause] Gigi daemon not running; nothing to pause.")
        return 0
    if command == "wake":
        print(f"[pause] Alive mode resumed ({status or 'no reply'}).")
        return 0
    for _ in range(20):
        if not audio_busy():
            break
        time.sleep(0.25)
    print(f"[pause] Alive mode paused ({status or 'no reply'}); speaker "
          + ("still busy!" if audio_busy() else "free."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
