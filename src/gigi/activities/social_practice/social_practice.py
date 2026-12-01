"""Entry point for the Team Compass Social Practice activity.

Gigi helps newly arrived international students practice everyday English
conversations (meeting someone new, asking for help, making plans). The
scenarios live in ``scenarios/*.json`` and follow ``team/CONTRACT.md``.

Run it with::

    gigi run social_practice
    python -m gigi.activities.social_practice.social_practice --scenario s1_meeting_someone

This is a placeholder. The full robot loop (IR wake-up, scenario menu,
runner) is added on Friday, December 4 (see ``team/tasks/core.md``).
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gigi Social Practice: conversation practice for international students."
    )
    parser.add_argument(
        "--scenario",
        help="Scenario id to run directly, e.g. s1_meeting_someone (skips the menu).",
    )
    parser.add_argument(
        "--no-proximity",
        action="store_true",
        help="Do not use the VL53L1X IR sensor; start when the student says hi.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    print("Social Practice is not wired to the robot yet.")
    print(f"Requested scenario: {args.scenario or '(menu)'}; proximity: {not args.no_proximity}")
    print("For now, try the text simulator: python tools/sp_chat_sim.py <scenario_id>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
