#!/usr/bin/env python3
"""Build the full-frame images Gigi's face engine needs for the "flat" face.

Gigi's face engine (``gigi.expression.face_display.Face``) does not just load
the sprite slices. On every startup it opens the FULL frames
``Assets/face/flat face.NNN.png`` (1280x720) and re-cuts the slices from them.
Without the full frames the robot crashes at startup.

This script stacks Ishika's slices (``Assets/face/flat/<Part>/...``) back into
those full frames, one per frame number used by the "flat" character
(1 to 17). Then it re-cuts the slices exactly like the engine does and saves
them, so the files in the repository always match what the robot will show.

One engine rule to know: a frame number holds ONE picture per part. Mouth
frame 1 is both "idle" and "talk 1", so "talk 1" becomes the idle mouth (the
closed mouth in the lip-sync cycle; the fuzzy face works the same way). For
any shared frame number the "idle" picture wins.

Run it after every change to the flat sprites (after sp_draw_flat_face.py):

    python tools/sp_draw_flat_face.py
    python tools/sp_build_flat_frames.py
"""

from __future__ import annotations

import ast
import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FACE_DIR = ROOT / "Assets" / "face"
DEFINITIONS = ROOT / "src" / "gigi" / "expression" / "face_definitions.py"
CHARACTER = "flat"
PARTS_TOP_TO_BOTTOM = ("Eyes", "Nose", "Mouth")


def load_character(name: str = CHARACTER) -> dict:
    """Read the character entry from face_definitions.py without importing gigi."""
    tree = ast.parse(DEFINITIONS.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            for key, value in zip(node.keys, node.values):
                if isinstance(key, ast.Constant) and key.value == name and isinstance(value, ast.Dict):
                    src = ast.get_source_segment(DEFINITIONS.read_text(encoding="utf-8"), value)
                    return eval(src, {"range": range, "list": list})  # trusted repo file
    raise SystemExit(f'Character "{name}" not found in {DEFINITIONS}')


def frame_numbers(character: dict) -> list[int]:
    return sorted({n for seq in character["part_sequence"].values() for _, frames in seq for n in frames})


def slice_for(character: dict, part: str, frame: int) -> Path:
    """The slice picture a part shows in full frame ``frame`` ("idle" wins ties)."""
    # "all" is a catch-all eye animation (every frame); it never decides a picture.
    owners = [anim for anim, frames in character["part_sequence"][part]
              if frame in frames and anim != "all"]
    if "idle" in owners or not owners:
        return FACE_DIR / CHARACTER / part / "idle_slice_1.png"
    return FACE_DIR / CHARACTER / part / f"{owners[0]}_slice_{frame}.png"


def main() -> int:
    character = load_character()
    base = FACE_DIR / character["base_image_name"]  # e.g. Assets/face/"flat face."
    missing = sorted({str(slice_for(character, p, n)) for n in frame_numbers(character)
                      for p in PARTS_TOP_TO_BOTTOM if not slice_for(character, p, n).exists()})
    if missing:
        print("Missing slices (run tools/sp_draw_flat_face.py first):", *missing, sep="\n  ")
        return 1

    # 1. Stack slices into full frames.
    for n in frame_numbers(character):
        strips = [Image.open(slice_for(character, p, n)).convert("RGB") for p in PARTS_TOP_TO_BOTTOM]
        width = strips[0].width
        frame = Image.new("RGB", (width, sum(s.height for s in strips)))
        y = 0
        for strip in strips:
            frame.paste(strip, (0, y))
            y += strip.height
        path = Path(f"{base}{n:03}.png")
        frame.save(path, optimize=True)
        print("frame ", path.relative_to(ROOT), frame.size)

    # 2. Re-cut slices exactly like Face.initialize_character(save=True).
    changed = []
    for part, sequence in character["part_sequence"].items():
        top, bottom = character["part_slices"][part]
        for anim, frames in sequence:
            for n in frames:
                image = Image.open(f"{base}{n:03}.png")
                w, h = image.size
                cut = image.crop((0, math.floor(h * top), w, math.floor(h * bottom)))
                out = FACE_DIR / CHARACTER / part / f"{anim}_slice_{n}.png"
                old = Image.open(out).convert("RGB") if out.exists() else None
                if old is None or old.size != cut.size or old.tobytes() != cut.convert("RGB").tobytes():
                    changed.append(out.relative_to(ROOT))
                    cut.save(out, optimize=True)

    print(f"{len(frame_numbers(character))} full frames written")
    if changed:
        print("Slices updated to match what the robot shows:", *changed, sep="\n  ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
