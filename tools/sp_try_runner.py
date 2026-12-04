#!/usr/bin/env python3
"""Try the Social Practice runner with Gigi's real speech, face and hearing.

Run this on your laptop (servos are simulated there) or on Gigi itself to
check the parts that unit tests cannot: the voice, the face window, the
listening ear, and how quickly Gigi notices that you stopped talking.

Needs Gigi installed in your Python environment (``pip install -e .`` from
the repository root; this is the heavy install your teammates skip).

Usage, from the repository root:

    python tools/sp_try_runner.py                 # built-in 2-question demo, microphone
    python tools/sp_try_runner.py --typed         # type replies instead of speaking
    python tools/sp_try_runner.py s1_meeting_someone
    python tools/sp_try_runner.py --mic-check     # only measure listening, 3 tries
    python tools/sp_try_runner.py --log logs/     # also save a text-only log

On a Linux laptop (not Gigi), start it with ``GIGI_IS_ROBOT=false`` in front,
otherwise Gigi's code assumes it is running on the robot.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
COMMON_DIR = REPO_ROOT / "src" / "gigi" / "activities" / "social_practice" / "common"
SCENARIO_DIR = COMMON_DIR.parent / "scenarios"
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(COMMON_DIR))

DEMO_SCENARIO = {
    "id": "demo_try_runner",
    "title": "Runner check (built-in demo)",
    "learning_goal": "Check voice, face, gestures and listening.",
    "start_step": "greet",
    "steps": {
        "greet": {
            "say": "Hi! I'm Gigi. What's your name?", "face": "happy", "gesture": "sp_wave",
            "listen": True,
            "answers": [
                {"type": "any_name", "match_any": [], "max_words": 8,
                 "match_none": ["what", "sorry", "repeat"],
                 "say": "Nice to meet you!",
                 "face": "celebrating", "gesture": "sp_celebrate", "next": "day"},
            ],
            "fallback": {"say": "That's okay! You can say: I'm Alex.", "face": "encouraging",
                         "gesture": "sp_shrug", "next": "RETRY"},
            "silence": {"say": "No rush! Just say your name.", "face": "encouraging",
                        "gesture": "sp_thinking_look"},
            "max_retries": 1,
            "after_max_retries": {"say": "Let's keep going.", "face": "happy",
                                  "gesture": None, "next": "day"},
        },
        "day": {
            "say": "So, how's your day going?", "face": "listening", "gesture": None,
            "listen": True,
            "answers": [
                {"type": "positive", "match_any": ["good", "great", "fine", "well", "not bad", "okay"],
                 "say": "That's good! Asking back keeps a conversation going.",
                 "face": "nod", "gesture": None, "next": "END"},
                {"type": "anything", "match_any": [], "min_words": 1,
                 "say": "Thanks for telling me!", "face": "understanding",
                 "gesture": "sp_small_neck_move", "next": "END"},
            ],
            "fallback": {"say": "That's okay.", "face": "encouraging", "gesture": None, "next": "END"},
            "silence": {"say": "Take your time.", "face": "encouraging", "gesture": None},
            "max_retries": 1,
            "after_max_retries": {"say": "Okay!", "face": "happy", "gesture": None, "next": "END"},
        },
    },
}

WHAT_TO_WATCH = """
=== What to watch for (write down anything that looks wrong) ===
1. VOICE: Gigi's lines are spoken clearly; "Gigi" is pronounced right.
2. FACE: the face window opens; the mouth moves while Gigi talks; after each
   line the reaction face plays (smile for happy, look-up for celebrating).
3. LISTENING: the listening ear appears while Gigi waits for you, and NOT
   while Gigi is talking.
4. TURN-TAKING: after you stop talking, Gigi should answer within about 3 to
   5 seconds, and must NOT cut you off mid-sentence. The report shows timings.
5. SILENCE: stay quiet once; Gigi should say a "no rush" line and listen again.
6. GESTURES: on a laptop servos are simulated, so nothing moves; check the
   console for "Gesture ... not defined yet" lines until sp_gestures.py exists.
==================================================================
"""


def load_scenario(arg: str | None) -> dict:
    if not arg:
        return DEMO_SCENARIO
    path = Path(arg)
    if not (path.suffix == ".json" and path.exists()):
        path = SCENARIO_DIR / f"{arg}.json"
    if not path.exists():
        raise SystemExit(f"Scenario '{arg}' not found in {SCENARIO_DIR}")
    return json.loads(path.read_text(encoding="utf-8"))


def build_robot():
    if platform.system() == "Linux" and "GIGI_IS_ROBOT" not in os.environ:
        print("NOTE: on a Linux laptop, run with GIGI_IS_ROBOT=false (ignore this on Gigi).")
    try:
        from gigi.core.robot import GigiRobot
    except ImportError as exc:
        raise SystemExit(
            f"Gigi is not installed in this Python ({exc}). From the repository root run:\n"
            "    pip install -e ."
        )
    import sp_runner

    return GigiRobot(character_name=sp_runner.choose_face_character(), wakeup=True,
                     activity="Social_Practice", full_screen=False)


def mic_check(runner, tries: int = 3) -> None:
    print("\nMIC CHECK: each time Gigi asks, say one short sentence, then stop talking.")
    for i in range(1, tries + 1):
        runner.say(f"Test {i}. Please say a short sentence.", face="listening", gesture=None)
        started = time.time()
        heard = runner.listen(10)
        print(f"  try {i}: heard '{heard}' after {time.time() - started:.1f} s")


def report(runner) -> None:
    if not runner.listen_timings:
        return
    print("\n=== Listening report ===")
    for i, t in enumerate(runner.listen_timings, 1):
        status = "silence" if not t["heard"] else "heard"
        warn = ""
        if t["heard"] and t["waited"] >= t["limit"] - 0.3:
            warn = "  <-- used the FULL time even though you spoke: end-of-turn detection is not working"
        print(f"  {i}. {status}: waited {t['waited']} s of {t['limit']} s  '{t['heard']}'{warn}")
    print("A good result: each 'heard' line waits only a couple of seconds longer than you spoke.")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scenario", nargs="?", help="Scenario id or JSON path (default: built-in demo)")
    parser.add_argument("--typed", action="store_true", help="Type replies instead of using the microphone")
    parser.add_argument("--mic-check", action="store_true", help="Only measure listening (3 tries)")
    parser.add_argument("--silence", type=float, default=3.0, help="Pause in seconds that ends a turn (default 3.0)")
    parser.add_argument("--speech-threshold", type=float, default=0.15,
                        help="Share of audio frames that must be speech (default 0.15)")
    parser.add_argument("--log", help="Folder for a text-only session log")
    args = parser.parse_args(argv)

    import sp_runner  # noqa: E402  (after sys.path setup)

    scenario = load_scenario(args.scenario)
    print(WHAT_TO_WATCH)
    robot = build_robot()
    runner = sp_runner.SocialPracticeRunner(
        robot,
        face_character=getattr(getattr(robot, "face", None), "character", {}).get("name", "fuzzy"),
        operator=sp_runner.OperatorConsole().start() if not args.typed else None,
        typed_input=input if args.typed else None,
        silence_seconds=args.silence,
        speech_threshold=args.speech_threshold,
        log_dir=args.log,
    )
    runner.prepare_robot()
    try:
        if args.mic_check:
            mic_check(runner)
        else:
            print(f"\n=== Running: {scenario.get('title', scenario.get('id'))} ===")
            log = runner.run_scenario(scenario)
            print("\n=== Turns ===")
            for turn in log:
                print(f"  {turn.step}: '{turn.reply}' -> {turn.result}")
        report(runner)
    finally:
        try:
            robot.stop_character()
        except Exception as exc:  # Shutdown problems should not hide the report.
            print(f"(stop_character warning: {exc})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
