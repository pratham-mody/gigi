"""Render every Social Practice face expression to a GIF on a laptop.

Usage:  python tools/sp_preview_faces.py

Needs only Python 3.10+ and Pillow (pip install pillow). Gigi itself is not
needed. Writes to team/previews/faces/:
  * <name>.gif          one animated GIF per expression
  * all_expressions.png a grid (5 columns, 2 rows) of the last frame of each
"""

import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = (
    ROOT / "src" / "gigi" / "activities" / "social_practice"
    / "common" / "sp_expressions.py"
)
FACE_CHARACTER = "flat"
FACE_DIR = ROOT / "Assets" / "face" / FACE_CHARACTER
OUT_DIR = ROOT / "team" / "previews" / "faces"

LAST_FRAME_EXTRA_MS = 1000  # pause before the GIF loops
GRID_COLUMNS = 5
LABEL_HEIGHT = 24
PADDING = 8


def load_expressions():
    spec = importlib.util.spec_from_file_location("sp_expressions", DATA_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.EXPRESSIONS


def open_part(folder, animation, frame):
    path = FACE_DIR / folder / f"{animation}_slice_{frame}.png"
    return Image.open(path).convert("RGB")


def render_frame(frame):
    """Stack Eyes, Nose, Mouth top to bottom, then shrink to 50 percent."""
    eyes = open_part("Eyes", *frame["eyes"])
    nose = open_part("Nose", "idle", "1")
    mouth = open_part("Mouth", *frame["mouth"])
    width = max(eyes.width, nose.width, mouth.width)
    face = Image.new("RGB", (width, eyes.height + nose.height + mouth.height))
    face.paste(eyes, (0, 0))
    face.paste(nose, (0, eyes.height))
    face.paste(mouth, (0, eyes.height + nose.height))
    return face.resize((face.width // 2, face.height // 2), Image.LANCZOS)


def save_gif(name, frames):
    images = [render_frame(f) for f in frames]
    durations = [int(round(f["seconds"] * 1000)) for f in frames]
    durations[-1] += LAST_FRAME_EXTRA_MS
    path = OUT_DIR / f"{name}.gif"
    images[0].save(
        path, save_all=True, append_images=images[1:],
        duration=durations, loop=0, disposal=2,
    )
    return path, images[-1]


def save_grid(last_frames):
    names = list(last_frames)
    cell_w, cell_h = last_frames[names[0]].size
    rows = (len(names) + GRID_COLUMNS - 1) // GRID_COLUMNS
    grid = Image.new(
        "RGB",
        (GRID_COLUMNS * (cell_w + PADDING) + PADDING,
         rows * (cell_h + LABEL_HEIGHT + PADDING) + PADDING),
        "white",
    )
    draw = ImageDraw.Draw(grid)
    for i, name in enumerate(names):
        x = PADDING + (i % GRID_COLUMNS) * (cell_w + PADDING)
        y = PADDING + (i // GRID_COLUMNS) * (cell_h + LABEL_HEIGHT + PADDING)
        grid.paste(last_frames[name], (x, y))
        draw.text((x + 4, y + cell_h + 6), name, fill="black")
    path = OUT_DIR / "all_expressions.png"
    grid.save(path)
    return path


def main():
    expressions = load_expressions()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    last_frames = {}
    for name, frames in expressions.items():
        path, last = save_gif(name, frames)
        last_frames[name] = last
        print(path)
    print(save_grid(last_frames))


if __name__ == "__main__":
    main()
