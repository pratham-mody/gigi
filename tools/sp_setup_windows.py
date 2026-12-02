#!/usr/bin/env python3
"""Install Gigi into the current Python environment on a Windows laptop.

Used by ``team/run_gigi_laptop_test.bat`` so the Social Practice runner can be
tried with Gigi's real speech, face and hearing (servos are simulated).

Why not just ``pip install -e .``:

* ``webrtcvad`` has no Windows wheels and needs a C compiler; the drop-in
  ``webrtcvad-wheels`` package provides the same ``webrtcvad`` module.
* On Windows, Gigi speaks with Silero TTS, which needs PyTorch (not listed in
  ``pyproject.toml``). The small CPU-only build is installed.
* ``omegaconf`` is needed by the Silero TTS model code downloaded via
  ``torch.hub``.
* ``mediapipe`` (optional ``perception`` extra) is installed so Gigi's vision
  module imports cleanly, even though Social Practice turns the camera off.
* The Silero repository is pre-trusted for ``torch.hub`` so the first run does
  not stop to ask.

``--update`` skips the big installs and only adds missing extras and
re-links the repository (used when the environment already exists).

Run from the repository root with the target Python:

    python tools/sp_setup_windows.py
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REPLACEMENTS = {"webrtcvad": "webrtcvad-wheels"}
EXTRA = ["mediapipe>=0.10.0", "omegaconf>=2.1"]
TRUSTED_HUB_REPOS = ["snakers4_silero-models"]
TORCH = ["torch", "torchaudio"]
TORCH_INDEX = "https://download.pytorch.org/whl/cpu"


def base_dependencies() -> list[str]:
    text = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    block = re.search(r"^dependencies = \[(.*?)^\]", text, flags=re.S | re.M)
    if not block:
        raise SystemExit("Could not find dependencies in pyproject.toml")
    deps = re.findall(r'"([^"]+)"', block.group(1))
    result = []
    for dep in deps:
        name = re.split(r"[<>=!~ ]", dep, maxsplit=1)[0].lower()
        result.append(REPLACEMENTS.get(name, dep))
    return result


def pip(*args: str) -> None:
    command = [sys.executable, "-m", "pip", *args]
    print("\n>>> " + " ".join(command), flush=True)
    subprocess.run(command, check=True)


def trust_silero() -> None:
    """Add Silero to torch.hub's trusted list (same file torch itself writes)."""
    try:
        import torch.hub
    except ImportError:
        return
    trusted = Path(torch.hub.get_dir()) / "trusted_list"
    trusted.parent.mkdir(parents=True, exist_ok=True)
    existing = trusted.read_text(encoding="utf-8").split() if trusted.exists() else []
    missing = [repo for repo in TRUSTED_HUB_REPOS if repo not in existing]
    if missing:
        with trusted.open("a", encoding="utf-8") as handle:
            for repo in missing:
                handle.write(repo + "\n")
        print(f"Trusted for torch.hub: {', '.join(missing)}")


def main() -> int:
    if "--update" in sys.argv[1:]:
        pip("install", *EXTRA)
        pip("install", "-e", str(REPO_ROOT), "--no-deps")
        trust_silero()
        return 0
    version = sys.version_info
    print(f"Python {version.major}.{version.minor} at {sys.executable}")
    if not ((3, 10) <= (version.major, version.minor) <= (3, 12)):
        print("WARNING: Gigi is tested on Python 3.10 to 3.12; some packages may fail on this version.")
    pip("install", "--upgrade", "pip")
    pip("install", *TORCH, "--index-url", TORCH_INDEX)
    pip("install", *base_dependencies(), *EXTRA)
    pip("install", "-e", str(REPO_ROOT), "--no-deps")
    trust_silero()
    print("\nGigi installed. Next: python tools/sp_try_runner.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
