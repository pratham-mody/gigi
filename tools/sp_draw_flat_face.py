"""Draw every sprite of the flat robot face (Social Practice only).

Usage:  python tools/sp_draw_flat_face.py

Needs only Python 3.10+ and Pillow (pip install pillow). Writes 25 PNG files
to Assets/face/flat/<Part>/<animation>_slice_<frame>.png. Every number that
controls the look is a named constant below, so sizes can be tweaked and the
script re-run.

Each strip is 1280 pixels wide: Eyes 295 tall, Nose 173 tall, Mouth 252 tall.
Gigi's face engine stacks them top to bottom (see team/tasks/face-voice-flat.md).
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "Assets" / "face" / "flat"

# --- Colors, line width, smoothing ---
BACKGROUND = (31, 40, 48)      # dark slate, fills every strip completely
FEATURE = (160, 233, 246)      # light cyan for every shape
STROKE = 22                    # line width for arcs and lines (px)
SUPERSAMPLE = 4                # draw 4x larger, then shrink with LANCZOS

# --- Strip sizes (px) ---
STRIP_WIDTH = 1280
EYES_HEIGHT = 295
NOSE_HEIGHT = 173
MOUTH_HEIGHT = 252

# --- Eyes ---
EYE_LEFT_X = 440
EYE_RIGHT_X = 840
EYE_Y = 170
EYE_WIDTH = 96
EYE_HEIGHT = 150
BLINK_HEIGHTS = [150, 110, 60, 14, 60, 110, 150]   # frames 1 to 7
LOOK_SIDE_SHIFTS = {10: 35, 11: 70}                # px, look_right (to viewer's left)
LOOK_LEFT_SHIFTS = {12: 35, 13: 70}                # px, look_left (to viewer's right)
LOOK_UP_HEIGHT = 130
LOOK_UP_MOVE = 40
LOOK_DOWN_HEIGHT = 130
LOOK_DOWN_MOVE = 35
HAPPY_EYE_WIDTH = 130
HAPPY_EYE_HEIGHT = 70
CONFUSED_LEFT_WIDTH = 84
CONFUSED_LEFT_HEIGHT = 120
CONFUSED_RIGHT_DIAMETER = 70
CONFUSED_RIGHT_DROP = 20        # right eye center is this much lower
CONFUSED_BROW_LENGTH = 140
CONFUSED_BROW_ANGLE = 15        # degrees; outer (right) end is higher
CONFUSED_BROW_ABOVE = 90        # brow center is this far above the right eye center

# --- Mouth ---
MOUTH_X = 640
MOUTH_Y = 80
MOUTH_BAR_WIDTH = 150
SMALL_SMILE_WIDTH = 220
SMALL_SMILE_HEIGHT = 90
BIG_SMILE_WIDTH = 240
BIG_SMILE_HEIGHT = 150
BIG_SMILE_TOP = 50              # y of the flat top edge of the D shape
TALK_WIDTH = 200
TALK_HEIGHTS = [40, 80, 120, 80]   # frames 1 to 4 (lip sync cycles through these)
TALK_TOP = 60                      # y of the flat top edge of the talking mouth
FROWN_WIDTH = 180
FROWN_HEIGHT = 70

S = SUPERSAMPLE


class Canvas:
    """A strip drawn at SUPERSAMPLE times the final size."""

    def __init__(self, height):
        self.size = (STRIP_WIDTH, height)
        self.image = Image.new("RGB", (STRIP_WIDTH * S, height * S), BACKGROUND)
        self.draw = ImageDraw.Draw(self.image)

    def pill(self, cx, cy, width, height):
        """Filled rounded rectangle (rounded as far as its size allows)."""
        radius = min(width, height) / 2
        self.draw.rounded_rectangle(
            [(cx - width / 2) * S, (cy - height / 2) * S,
             (cx + width / 2) * S, (cy + height / 2) * S],
            radius=radius * S, fill=FEATURE,
        )

    def dot(self, cx, cy, diameter):
        r = diameter / 2
        self.draw.ellipse(
            [(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=FEATURE
        )

    def line(self, x1, y1, x2, y2):
        """Straight line with rounded caps."""
        self.draw.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=FEATURE, width=STROKE * S)
        self.dot(x1, y1, STROKE)
        self.dot(x2, y2, STROKE)

    def arc(self, cx, y_ends, width, height, upside_down):
        """Half-ellipse line with rounded caps.

        upside_down=True draws an upside-down U (like ^): both ends at
        y_ends, apex height pixels above. False draws a U (a smile): apex
        below the ends.
        """
        sign = -1 if upside_down else 1
        steps = 120
        for i in range(steps + 1):
            angle = math.pi * i / steps            # 0 to pi across the arc
            x = cx + (width / 2) * math.cos(math.pi - angle)
            y = y_ends + sign * height * math.sin(angle)
            self.dot(x, y, STROKE)

    def half_ellipse(self, cx, top_y, width, height):
        """Filled lower half of an ellipse with a flat edge on top (a D on its side)."""
        self.draw.pieslice(
            [(cx - width / 2) * S, (top_y - height) * S,
             (cx + width / 2) * S, (top_y + height) * S],
            start=0, end=180, fill=FEATURE,
        )

    def save(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.image.resize(self.size, Image.LANCZOS).save(path)


# --- Eye drawings ---

def eyes_pills(height, dx=0, dy=0, width=EYE_WIDTH):
    c = Canvas(EYES_HEIGHT)
    for x in (EYE_LEFT_X, EYE_RIGHT_X):
        c.pill(x + dx, EYE_Y + dy, width, height)
    return c


def eyes_happy():
    c = Canvas(EYES_HEIGHT)
    for x in (EYE_LEFT_X, EYE_RIGHT_X):
        c.arc(x, EYE_Y + HAPPY_EYE_HEIGHT / 2, HAPPY_EYE_WIDTH, HAPPY_EYE_HEIGHT, True)
    return c


def eyes_confused():
    c = Canvas(EYES_HEIGHT)
    c.pill(EYE_LEFT_X, EYE_Y, CONFUSED_LEFT_WIDTH, CONFUSED_LEFT_HEIGHT)
    right_y = EYE_Y + CONFUSED_RIGHT_DROP
    c.dot(EYE_RIGHT_X, right_y, CONFUSED_RIGHT_DIAMETER)
    half = CONFUSED_BROW_LENGTH / 2
    rise = half * math.sin(math.radians(CONFUSED_BROW_ANGLE))
    run = half * math.cos(math.radians(CONFUSED_BROW_ANGLE))
    brow_y = right_y - CONFUSED_BROW_ABOVE
    c.line(EYE_RIGHT_X - run, brow_y + rise, EYE_RIGHT_X + run, brow_y - rise)
    return c


# --- Mouth drawings ---

def mouth_idle():
    c = Canvas(MOUTH_HEIGHT)
    c.pill(MOUTH_X, MOUTH_Y, MOUTH_BAR_WIDTH, STROKE)
    return c


def mouth_small_smile():
    c = Canvas(MOUTH_HEIGHT)
    c.arc(MOUTH_X, MOUTH_Y - SMALL_SMILE_HEIGHT / 2, SMALL_SMILE_WIDTH,
          SMALL_SMILE_HEIGHT, False)
    return c


def mouth_big_smile():
    c = Canvas(MOUTH_HEIGHT)
    c.half_ellipse(MOUTH_X, BIG_SMILE_TOP, BIG_SMILE_WIDTH, BIG_SMILE_HEIGHT)
    return c


def mouth_talk(height):
    c = Canvas(MOUTH_HEIGHT)
    c.half_ellipse(MOUTH_X, TALK_TOP, TALK_WIDTH, height)
    return c


def mouth_frown():
    c = Canvas(MOUTH_HEIGHT)
    c.arc(MOUTH_X, MOUTH_Y + FROWN_HEIGHT / 2, FROWN_WIDTH, FROWN_HEIGHT, True)
    return c


def all_sprites():
    """Yield (relative path, canvas) for each of the 25 sprites."""
    eyes = OUT_DIR / "Eyes"
    nose = OUT_DIR / "Nose"
    mouth = OUT_DIR / "Mouth"

    yield eyes / "idle_slice_1.png", eyes_pills(EYE_HEIGHT)
    for frame, height in enumerate(BLINK_HEIGHTS, start=1):
        yield eyes / f"blink_slice_{frame}.png", eyes_pills(height)
    for frame, shift in LOOK_SIDE_SHIFTS.items():
        yield eyes / f"look_right_slice_{frame}.png", eyes_pills(EYE_HEIGHT, dx=-shift)
    for frame, shift in LOOK_LEFT_SHIFTS.items():
        yield eyes / f"look_left_slice_{frame}.png", eyes_pills(EYE_HEIGHT, dx=shift)
    yield eyes / "look_up_slice_14.png", eyes_pills(LOOK_UP_HEIGHT, dy=-LOOK_UP_MOVE)
    yield eyes / "look_down_slice_15.png", eyes_pills(LOOK_DOWN_HEIGHT, dy=LOOK_DOWN_MOVE)
    yield eyes / "happy_slice_16.png", eyes_happy()
    yield eyes / "confused_slice_17.png", eyes_confused()

    yield nose / "idle_slice_1.png", Canvas(NOSE_HEIGHT)   # background only

    yield mouth / "idle_slice_1.png", mouth_idle()
    yield mouth / "smile_slice_8.png", mouth_small_smile()
    yield mouth / "smile_slice_9.png", mouth_big_smile()
    for frame, height in enumerate(TALK_HEIGHTS, start=1):
        yield mouth / f"talk_slice_{frame}.png", mouth_talk(height)
    yield mouth / "frown_slice_10.png", mouth_frown()


def main():
    count = 0
    for path, canvas in all_sprites():
        canvas.save(path)
        print(path)
        count += 1
    print(f"{count} sprites written")


if __name__ == "__main__":
    main()
