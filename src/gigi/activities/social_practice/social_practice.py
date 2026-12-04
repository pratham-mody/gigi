"""Entry point for the Team Compass Social Practice activity.

Gigi helps newly arrived international students practice everyday English
conversations (meeting someone new, asking for help, making plans). The
scenarios live in ``scenarios/s*.json`` and follow ``team/CONTRACT.md``.

Gigi sleeps until a student arrives, wakes, offers the available scenarios,
runs the chosen one, offers another, then says goodbye and sleeps again.

Wake-up (``--wake``, chosen automatically by default):

* ``auto``: the VL53L1X IR sensor if it is connected and working, plus a
  spoken greeting (hi, hey, hello, Gigi), plus the Enter key.
* ``voice``: spoken greeting or Enter.
* ``keyboard`` (or ``--keyboard-only``): Enter only, for a noisy room.
* ``proximity``: IR sensor or Enter.

Run it::

    gigi run social_practice
    python src/gigi/activities/social_practice/social_practice.py --windowed
    python src/gigi/activities/social_practice/social_practice.py --scenario s1 --keyboard-only

Keys in the terminal while it runs: Enter = wake Gigi, n = treat the reply as
the first answer, f = fallback, s = skip step, q = quit (each followed by
Enter). If you use an override during the demo, say so out loud.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
COMMON_DIR = PACKAGE_DIR / "common"
SCENARIO_DIR = PACKAGE_DIR / "scenarios"
# Gigi's launcher runs this file as a script, so load helpers by path.
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))

import sp_flow  # noqa: E402
import sp_proximity  # noqa: E402
import sp_runner  # noqa: E402
import sp_session  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gigi Social Practice: conversation practice for international students."
    )
    parser.add_argument("--scenario", help="Offer only this scenario, e.g. s1 or s1_meeting_someone.")
    parser.add_argument("--wake", choices=["auto", "voice", "keyboard", "proximity"], default="auto",
                        help="How Gigi wakes up (default: auto).")
    parser.add_argument("--keyboard-only", action="store_true", help="Same as --wake keyboard.")
    parser.add_argument("--no-proximity", action="store_true", help="Do not try the IR sensor.")
    parser.add_argument("--typed", action="store_true",
                        help="Type replies instead of speaking (testing). Empty line = Enter.")
    parser.add_argument("--windowed", action="store_true", help="Face in a window instead of full screen.")
    parser.add_argument("--silence", type=float, default=sp_runner.DEFAULT_SILENCE_SECONDS,
                        help="Seconds of quiet that end a student's turn.")
    parser.add_argument("--speech-threshold", type=float, default=sp_runner.DEFAULT_SPEECH_THRESHOLD,
                        help="Share of audio frames that must be speech (higher ignores more noise).")
    parser.add_argument("--log", help="Folder for text-only session logs (off by default).")
    parser.add_argument("--sessions", type=int, help="Stop after this many students (testing).")
    return parser


def load_scenarios(only: str | None = None, folder: Path = SCENARIO_DIR) -> dict[str, dict]:
    """Load s*.json files keyed by prefix ("s1"); skip broken files with a warning."""
    scenarios: dict[str, dict] = {}
    for path in sorted(folder.glob("s*.json")) if folder.exists() else []:
        key = path.stem.split("_", 1)[0]
        if only and only not in (key, path.stem):
            continue
        try:
            scenarios[key] = sp_flow.load_scenario(path)
        except (OSError, ValueError) as exc:
            print(f"[SocialPractice] WARNING: skipping {path.name}: {exc}")
    return scenarios


def build_robot(windowed: bool, face_character: str):
    from gigi.core.robot import GigiRobot

    return GigiRobot(character_name=face_character, wakeup=True, activity="Social_Practice",
                     full_screen=not windowed)


def _script_args(argv: Sequence[str] | None) -> list[str]:
    """Arguments meant for this activity.

    ``gigi run social_practice`` runs this file with runpy, so ``sys.argv``
    still starts with ``run social_practice``; drop everything up to the
    activity name.
    """
    if argv is not None:
        return list(argv)
    args = sys.argv[1:]
    if "social_practice" in args:
        args = args[args.index("social_practice") + 1:]
    return args


def return_home(runner: "sp_runner.SocialPracticeRunner") -> None:
    """Bring Gigi out of the turned-away sleep pose (torso and neck to center)
    when the activity closes, including after Ctrl+C."""
    print("[SocialPractice] Returning to the home position...")
    for _ in range(2):  # a second Ctrl+C during the move would cut it short
        try:
            runner.move("sp_home")
            return
        except KeyboardInterrupt:
            print("[SocialPractice] Still centering, please wait...")
        except Exception as exc:
            print(f"[SocialPractice] home warning: {exc}")
            return


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(_script_args(argv))
    wake_mode = "keyboard" if args.keyboard_only else args.wake

    scenarios = load_scenarios(args.scenario)
    names = ", ".join(f"{k} ({v.get('title', '?')})" for k, v in scenarios.items()) or "none"
    print(f"[SocialPractice] Scenarios: {names}")

    use_sensor = not args.no_proximity and wake_mode in ("auto", "proximity")
    proximity = sp_proximity.Proximity(enabled=use_sensor) if use_sensor else None

    face_character = sp_runner.choose_face_character()
    print(f"[SocialPractice] Face: {face_character}")
    robot = build_robot(args.windowed, face_character)
    operator = None if args.typed else sp_runner.OperatorConsole().start()
    runner = sp_runner.SocialPracticeRunner(
        robot,
        face_character=face_character,
        operator=operator,
        typed_input=input if args.typed else None,
        silence_seconds=args.silence,
        speech_threshold=args.speech_threshold,
        log_dir=args.log,
    )
    runner.prepare_robot()
    session = sp_session.SocialPracticeSession(
        runner, scenarios, proximity=proximity, wake_mode=wake_mode,
        operator=operator, max_sessions=args.sessions,
    )
    try:
        done = session.run()
        print(f"[SocialPractice] Finished after {done} session(s).")
    except KeyboardInterrupt:
        print("\n[SocialPractice] Stopped.")
    finally:
        if proximity is not None:
            proximity.close()
        return_home(runner)
        try:
            robot.stop_character()
        except Exception as exc:
            print(f"[SocialPractice] stop warning: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
