"""Animate every Social Practice gesture as a stick figure GIF (laptop only).

Owner: Varuna. Reads src/gigi/activities/social_practice/common/sp_gestures.py
and writes team/previews/gestures/<name>.gif. No gigi install needed, only:

    pip install matplotlib pillow

Usage:
    python tools/sp_preview_gestures.py            (all gestures)
    python tools/sp_preview_gestures.py sp_wave    (one or more gestures)

The drawing shows what each gesture is MEANT to do (it divides by the
direction constants), so "up" is always drawn up and "Gigi's left" is always
drawn on Gigi's left, whatever the constants are set to.
"""

import importlib.util
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files only, no window needed

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402
from matplotlib.patches import Circle, FancyArrow, Rectangle  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
GESTURES_PATH = (
    REPO_ROOT / "src" / "gigi" / "activities" / "social_practice" / "common" / "sp_gestures.py"
)
OUTPUT_DIR = REPO_ROOT / "team" / "previews" / "gestures"

FPS = 20
EXTRA_SECONDS = 0.5   # keep showing the final pose for this long
MOTORS = ["neck", "torso", "right_shoulder", "left_shoulder"]

# Drawing sizes (front view).
BODY_WIDTH = 1.0
BODY_HEIGHT = 1.4
HEAD_RADIUS = 0.35
ARM_LENGTH = 0.8
TURN_SHIFT = 0.6        # how far a full turn (1.0) shifts the body or head sideways
ARM_HANGING_DEG = -70.0
ARM_RANGE_DEG = 140.0   # up amount 1.0 adds this many degrees


def load_gestures():
    """Load sp_gestures.py by file path (no gigi import needed)."""
    spec = importlib.util.spec_from_file_location("sp_gestures", GESTURES_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def gesture_duration(keyframes):
    return max(frame["time"] for frame in keyframes)


def motor_value_at(keyframes, motor, t):
    """Value of one motor at time t: starts at 0.0 at time 0, straight lines
    between the keyframes that mention it, then holds its last value."""
    points = [(0.0, 0.0)]
    for frame in keyframes:
        if motor in frame["motors"]:
            points.append((frame["time"], float(frame["motors"][motor])))
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t <= t1:
            if t1 == t0:
                return v1
            fraction = max(0.0, (t - t0) / (t1 - t0))
            return v0 + (v1 - v0) * fraction
    return points[-1][1]


def meanings_at(keyframes, constants, t):
    """Convert raw motor values to meaning: turn-left and up amounts."""
    raw = {motor: motor_value_at(keyframes, motor, t) for motor in MOTORS}
    return {
        "neck_left": raw["neck"] / constants.NECK_LEFT,
        "torso_left": raw["torso"] / constants.TORSO_LEFT,
        "right_up": raw["right_shoulder"] / constants.RIGHT_SHOULDER_UP,
        "left_up": raw["left_shoulder"] / constants.LEFT_SHOULDER_UP,
    }


def arm_end(shoulder_x, shoulder_y, up_amount, outward):
    """End point of an arm line. outward is -1 (screen left) or +1 (screen right)."""
    angle = math.radians(ARM_HANGING_DEG + up_amount * ARM_RANGE_DEG)
    return (
        shoulder_x + outward * ARM_LENGTH * math.cos(angle),
        shoulder_y + ARM_LENGTH * math.sin(angle),
    )


def make_animation(name, keyframes, constants):
    duration = gesture_duration(keyframes)
    frame_count = int(round((duration + EXTRA_SECONDS) * FPS)) + 1

    fig, (front, top) = plt.subplots(1, 2, figsize=(8, 4), dpi=80)
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.05, top=0.85, wspace=0.1)

    # ---- Front view (we look AT Gigi, so Gigi's left is on the screen's right) ----
    front.set_xlim(-2.2, 2.2)
    front.set_ylim(-1.6, 1.9)
    front.set_aspect("equal")
    front.axis("off")
    front.set_title("Front view", fontsize=10)
    front.text(-2.1, -1.5, "Gigi's right", fontsize=8, color="grey")
    front.text(2.1, -1.5, "Gigi's left", fontsize=8, color="grey", ha="right")
    front.axvline(0.0, color="#dddddd", lw=1, zorder=0)

    body = Rectangle((0, 0), BODY_WIDTH, BODY_HEIGHT, fc="#cfd8dc", ec="black", lw=1.5)
    front.add_patch(body)
    head = Circle((0, 0), HEAD_RADIUS, fc="#bbdefb", ec="black", lw=1.5)
    front.add_patch(head)
    (eye_left,) = front.plot([], [], "ko", ms=3)
    (eye_right,) = front.plot([], [], "ko", ms=3)
    (right_arm,) = front.plot([], [], color="#d32f2f", lw=4, solid_capstyle="round")
    (left_arm,) = front.plot([], [], color="#1976d2", lw=4, solid_capstyle="round")
    front.text(-2.1, 1.75, "right arm", fontsize=8, color="#d32f2f")
    front.text(2.1, 1.75, "left arm", fontsize=8, color="#1976d2", ha="right")

    # ---- Top view (seen from above; Gigi faces down the screen, toward the viewer) ----
    top.set_xlim(-1.4, 1.4)
    top.set_ylim(-1.4, 1.4)
    top.set_aspect("equal")
    top.axis("off")
    top.set_title("Top view (student is below)", fontsize=10)
    top.add_patch(Circle((0, 0), 1.2, fill=False, ec="#dddddd", lw=1))
    top.text(-1.35, 0.05, "Gigi's right", fontsize=8, color="grey")
    top.text(1.35, 0.05, "Gigi's left", fontsize=8, color="grey", ha="right")
    top.text(0, -1.38, "student", fontsize=8, color="grey", ha="center")
    top.text(-1.35, 1.25, "grey = torso", fontsize=8, color="grey")
    top.text(-1.35, 1.08, "blue = head", fontsize=8, color="#1976d2")
    arrows = []

    title = fig.suptitle("", fontsize=12)

    def direction(turn_left):
        # 0 = facing down the screen; turning to Gigi's left swings toward screen right.
        angle = math.radians(turn_left * 90.0)
        return math.sin(angle), -math.cos(angle)

    def draw(index):
        t = min(index / FPS, duration + EXTRA_SECONDS)
        m = meanings_at(keyframes, constants, t)

        body_x = m["torso_left"] * TURN_SHIFT
        body.set_xy((body_x - BODY_WIDTH / 2, -BODY_HEIGHT / 2 - 0.2))
        head_x = body_x + m["neck_left"] * TURN_SHIFT
        head_y = BODY_HEIGHT / 2 - 0.2 + HEAD_RADIUS + 0.05
        head.center = (head_x, head_y)
        # Eyes slide toward the side the head is turned to.
        eye_shift = (m["torso_left"] + m["neck_left"]) * 0.3
        eye_left.set_data([head_x + 0.12 + eye_shift], [head_y + 0.05])
        eye_right.set_data([head_x - 0.12 + eye_shift], [head_y + 0.05])

        shoulder_y = BODY_HEIGHT / 2 - 0.35
        right_x = body_x - BODY_WIDTH / 2  # Gigi's right is on the screen's left
        left_x = body_x + BODY_WIDTH / 2
        rx, ry = arm_end(right_x, shoulder_y, m["right_up"], -1)
        lx, ly = arm_end(left_x, shoulder_y, m["left_up"], +1)
        right_arm.set_data([right_x, rx], [shoulder_y, ry])
        left_arm.set_data([left_x, lx], [shoulder_y, ly])

        for arrow in arrows:
            arrow.remove()
        arrows.clear()
        tx, ty = direction(m["torso_left"])
        # The head's direction on top of the torso's.
        hx, hy = direction(m["torso_left"] + m["neck_left"])
        arrows.append(top.add_patch(FancyArrow(
            0, 0, tx * 1.0, ty * 1.0, width=0.08, head_width=0.22, color="grey")))
        arrows.append(top.add_patch(FancyArrow(
            0, 0, hx * 0.6, hy * 0.6, width=0.05, head_width=0.16, color="#1976d2")))

        title.set_text(name + "   t = " + format(t, ".2f") + " s")
        return []

    animation = FuncAnimation(fig, draw, frames=frame_count, interval=1000 / FPS)
    return fig, animation


def summary_row(name, keyframes):
    used = []
    largest = 0.0
    for frame in keyframes:
        for motor, value in frame["motors"].items():
            if motor not in used:
                used.append(motor)
            largest = max(largest, abs(value))
    return name, gesture_duration(keyframes), ", ".join(used), largest


def main(argv):
    module = load_gestures()
    gestures = module.SP_GESTURES
    names = argv if argv else list(gestures)
    unknown = [name for name in names if name not in gestures]
    if unknown:
        print("Unknown gesture name(s): " + ", ".join(unknown))
        print("Known names: " + ", ".join(gestures))
        return 1

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in names:
        keyframes = gestures[name]
        fig, animation = make_animation(name, keyframes, module)
        path = OUTPUT_DIR / (name + ".gif")
        animation.save(str(path), writer=PillowWriter(fps=FPS))
        plt.close(fig)
        print("saved " + str(path.relative_to(REPO_ROOT)))
        rows.append(summary_row(name, keyframes))

    print()
    print(format("gesture", "<22") + format("duration (s)", ">13") + "  " + format("largest", ">7") + "  motors used")
    print("-" * 80)
    for name, duration, used, largest in rows:
        print(format(name, "<22") + format(duration, ">13.2f") + "  " + format(largest, ">7.2f") + "  " + used)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
