#!/usr/bin/env python3
"""Step-by-step checks on Gigi for the Saturday robot session.

Each check shows one item at a time and waits for you, so the team can watch
and note fixes. After each item: Enter = next, r = repeat, q = quit.

Usage, on Gigi (or a laptop with Gigi installed), from the repository root:

    python tools/sp_robot_check.py directions          # which way +values move each servo
    python tools/sp_robot_check.py gestures            # every sp_* gesture (Varuna)
    python tools/sp_robot_check.py gestures sp_wave    # just one
    python tools/sp_robot_check.py faces               # every expression (Ishika)
    python tools/sp_robot_check.py lines               # Gigi says every scenario line (voice sheet)
    python tools/sp_robot_check.py lines s1            # lines from one scenario
    python tools/sp_robot_check.py sensor              # IR distance for 15 s
    python tools/sp_robot_check.py mic                 # 3 listening tries with timings

Add ``--windowed`` on a laptop. Over SSH the face needs Gigi's display:
run ``export DISPLAY=:0`` first (see team/robot_session.md).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Callable, Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGE_DIR = REPO_ROOT / "src" / "gigi" / "activities" / "social_practice"
COMMON_DIR = PACKAGE_DIR / "common"
SCENARIO_DIR = PACKAGE_DIR / "scenarios"
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(COMMON_DIR))

import sp_proximity  # noqa: E402
import sp_runner  # noqa: E402


def step_through(items: list[Any], show: Callable[[Any], None], ask: Callable[[str], str] = input) -> None:
    """Show items one at a time: Enter = next, r = repeat, q = quit."""
    index = 0
    while index < len(items):
        item = items[index]
        print(f"\n[{index + 1}/{len(items)}] {item if isinstance(item, str) else item[0]}")
        show(item)
        answer = ask("  Enter = next, r = repeat, q = quit: ").strip().lower()
        if answer == "q":
            return
        if answer != "r":
            index += 1


def scenario_lines(only: str | None) -> list[tuple[str, str]]:
    """(label, text) for every line Gigi can say in the scenario files."""
    lines: list[tuple[str, str]] = []
    for path in sorted(SCENARIO_DIR.glob("s*.json")):
        key = path.stem.split("_", 1)[0]
        if only and only not in (key, path.stem):
            continue
        scenario = json.loads(path.read_text(encoding="utf-8"))
        for step_id, step in scenario.get("steps", {}).items():
            blocks: list[tuple[str, dict]] = [(step_id, step)]
            for answer in step.get("answers", []):
                blocks.append((f"{step_id}/{answer.get('type')}", answer))
            for name in ("fallback", "silence", "after_max_retries"):
                if name in step:
                    blocks.append((f"{step_id}/{name}", step[name]))
            for label, block in blocks:
                for field in ("say", "say_without_slot", "explain"):
                    text = block.get(field)
                    if text and "{" not in text:
                        lines.append((f"{key} {label} ({field})", text))
    return lines


def build_runner(windowed: bool) -> Any:
    from gigi.core.robot import GigiRobot

    face_character = sp_runner.choose_face_character()
    robot = GigiRobot(character_name=face_character, wakeup=True, activity="Social_Practice",
                      full_screen=not windowed)
    runner = sp_runner.SocialPracticeRunner(robot, face_character=face_character)
    runner.prepare_robot()
    return runner


def check_gestures(runner: Any, names: Iterable[str]) -> None:
    wanted = list(names) or sorted(runner.gestures)
    missing = [n for n in wanted if n not in runner.gestures]
    if missing:
        print(f"Not defined in sp_gestures.py: {', '.join(missing)}")
    items = [n for n in wanted if n in runner.gestures]
    if not items:
        print("No gestures to show (is sp_gestures.py merged?).")
        return

    def show(name: str) -> None:
        runner.move(name)
        # Return to neutral after the sleep pose so the next gesture starts centered.
        if name == "sp_sleep_pose" and "sp_home" in runner.gestures:
            runner.move("sp_home")

    step_through(items, show)


# Small, slow, safe moves: each servo to +0.3 and back. What you see tells
# Varuna how to set the direction constants at the top of sp_gestures.py.
DIRECTION_PROBES = [
    ("neck", "NECK_LEFT", "Did Gigi's HEAD turn to GIGI'S LEFT (your right, facing Gigi)?"),
    ("torso", "TORSO_LEFT", "Did Gigi's BODY turn to GIGI'S LEFT (your right, facing Gigi)?"),
    ("right_shoulder", "RIGHT_SHOULDER_UP", "Did Gigi's RIGHT arm go UP?"),
    ("left_shoulder", "LEFT_SHOULDER_UP", "Did Gigi's LEFT arm go UP?"),
]


def probe_gesture(motor: str, amount: float = 0.3) -> list[dict[str, Any]]:
    return [
        {"time": 1.5, "motors": {motor: amount}},
        {"time": 3.0, "motors": {motor: amount}},
        {"time": 4.0, "motors": {motor: 0.0}},
    ]


def check_directions(runner: Any, ask: Callable[[str], str] = input) -> dict[str, float]:
    """Move each servo to +0.3 and back; return suggested constants."""
    registry = runner.gesture_registry if runner.gesture_registry is not None else {}
    results: dict[str, float] = {}
    for motor, constant, question in DIRECTION_PROBES:
        name = f"sp_probe_{motor}"
        registry[name] = probe_gesture(motor)
        runner.gestures[name] = registry[name]
        while True:
            print(f"\nMoving {motor} to +0.3 and back...")
            runner.move(name)
            answer = ask(f"  {question} (y = yes, n = no, r = repeat, s = didn't move): ").strip().lower()
            if answer in ("y", "n", "s"):
                break
        if answer == "y":
            results[constant] = 1.0
        elif answer == "n":
            results[constant] = -1.0
        else:
            print(f"  {motor} did not move: check calibration and wiring before Saturday.")
    if results:
        print("\nSet these at the top of sp_gestures.py (send to Varuna):")
        for constant, value in results.items():
            print(f"  {constant} = {value}")
    return results


def check_faces(runner: Any) -> None:
    step_through(sorted(runner.expressions), runner.show_expression)


def check_lines(runner: Any, only: str | None) -> None:
    lines = scenario_lines(only)
    if not lines:
        print("No scenario lines found (are the scenario files merged?).")
        return
    print(f"{len(lines)} lines. Note problems in team/voice_check.md.")
    step_through(lines, lambda item: runner.say(item[1], face=None, gesture=None))


def check_sensor(seconds: float = 15.0) -> None:
    prox = sp_proximity.Proximity()
    if not prox.available:
        print(f"IR sensor not available: {prox.reason}")
        return
    end = time.time() + seconds
    while time.time() < end:
        distance = prox.distance_mm()
        marker = "  <-- would wake Gigi" if distance is not None and distance < sp_proximity.WAKE_DISTANCE_MM else ""
        print(f"  distance: {distance if distance is not None else 'no target'} mm{marker}")
        time.sleep(0.5)
    prox.close()


def check_mic(runner: Any) -> None:
    for i in range(1, 4):
        runner.say(f"Test {i}. Please say one short sentence.", face="listening", gesture=None)
        heard = runner.listen(12)
        print(f"  try {i}: '{heard}'")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("check", choices=["directions", "gestures", "faces", "lines", "sensor", "mic"])
    parser.add_argument("names", nargs="*", help="Gesture names, or a scenario id for 'lines'")
    parser.add_argument("--windowed", action="store_true")
    args = parser.parse_args(argv)

    if args.check == "sensor":
        check_sensor()
        return 0
    runner = build_runner(args.windowed)
    try:
        if args.check == "directions":
            check_directions(runner)
        elif args.check == "gestures":
            check_gestures(runner, args.names)
        elif args.check == "faces":
            check_faces(runner)
        elif args.check == "lines":
            check_lines(runner, args.names[0] if args.names else None)
        elif args.check == "mic":
            check_mic(runner)
    finally:
        try:
            runner.robot.stop_character()
        except Exception as exc:
            print(f"(stop warning: {exc})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
