#!/usr/bin/env python3
"""Play a Social Practice scenario in the terminal, without the robot.

Usage (from the repository root):

    python tools/sp_chat_sim.py s1_meeting_someone
    python tools/sp_chat_sim.py path/to/any_scenario.json

Gigi's lines are printed as ``[face | gesture] Gigi: text``. Type the
student's reply after ``You:``.

* Press Enter on an empty line to simulate silence.
* ``/first`` = operator override "treat as the first answer type"
* ``/fallback`` = operator override "treat as no match"
* ``/skip`` = operator override "skip this step"
* ``/slots`` shows saved details (name, day, time, place)
* ``/quit`` exits

After each reply the simulator prints which answer type matched, so you can
tune the phrases in the scenario file. It uses the same state machine
(``sp_flow.py``) as the robot, so behavior here is what Gigi will do.
Only the Python standard library is needed.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGE_DIR = REPO_ROOT / "src" / "gigi" / "activities" / "social_practice"
SCENARIO_DIR = PACKAGE_DIR / "scenarios"
sys.path.insert(0, str(PACKAGE_DIR / "common"))

import sp_flow  # noqa: E402  (path set up above; no gigi install needed)

USE_COLOR = sys.stdout.isatty()


def _dim(text: str) -> str:
    return f"\033[2m{text}\033[0m" if USE_COLOR else text


def _bold(text: str) -> str:
    return f"\033[1m{text}\033[0m" if USE_COLOR else text


def resolve_scenario(arg: str) -> Path:
    candidate = Path(arg)
    if candidate.suffix == ".json" and candidate.exists():
        return candidate
    by_id = SCENARIO_DIR / f"{arg}.json"
    if by_id.exists():
        return by_id
    matches = sorted(SCENARIO_DIR.glob(f"{arg}*.json")) if SCENARIO_DIR.exists() else []
    matches = [m for m in matches if not m.name.startswith("tests_")]
    if len(matches) == 1:
        return matches[0]
    available = sorted(
        p.stem for p in SCENARIO_DIR.glob("s*.json")
    ) if SCENARIO_DIR.exists() else []
    raise SystemExit(
        f"Scenario '{arg}' not found. Available: {', '.join(available) or '(none yet)'}"
    )


def show(actions: list[sp_flow.Action]) -> bool:
    """Print actions. Return True when the scenario has ended."""
    for action in actions:
        if action.kind == "say":
            if action.matched_type:
                print(_dim(f"    ({action.matched_type})"))
            tags = f"[{action.face or '-'} | {action.gesture or '-'}]"
            print(f"{_dim(tags)} {_bold('Gigi:')} {action.text}")
        elif action.kind == "listen":
            print(_dim(f"    (listening up to {action.listen_seconds:g} s on step '{action.step}')"))
        elif action.kind == "end":
            print(_dim("    (scenario finished)"))
            return True
    return False


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    path = resolve_scenario(argv[0])
    scenario = sp_flow.load_scenario(path)
    print(_bold(f"=== {scenario.get('title', path.stem)} ({path.name}) ==="))
    print(_dim("Enter = silence, /first /fallback /skip /slots /quit"))
    flow = sp_flow.ScenarioFlow(scenario)
    if show(flow.start()):
        return 0
    while True:
        try:
            reply = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        command = reply.strip().lower()
        if command == "/quit":
            return 0
        if command == "/slots":
            print(_dim(f"    slots: {flow.slots or '{}'}"))
            continue
        if command == "/first":
            actions = flow.force_first_answer()
        elif command == "/fallback":
            actions = flow.force_fallback()
        elif command == "/skip":
            actions = flow.skip_step()
        else:
            before = dict(flow.slots)
            actions = flow.on_reply(reply)
            for key, value in flow.slots.items():
                if before.get(key) != value:
                    print(_dim(f"    (saved {key} = {value})"))
        if show(actions):
            return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
