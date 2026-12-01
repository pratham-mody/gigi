#!/usr/bin/env python3
"""Check every scenario test case against the answer matcher.

Usage (from the repository root):

    python tools/sp_check_matching.py

For each ``scenarios/tests_sN.json`` it loads the matching ``sN_*.json``
scenario, classifies every ``student_says`` on its ``step``, and compares the
result with ``expect_type`` (an answer type, or ``FALLBACK`` when nothing
should match). Prints PASS/FAIL per case and a summary; exits with code 1 if
any case fails or a file cannot be checked. Only the standard library is
needed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGE_DIR = REPO_ROOT / "src" / "gigi" / "activities" / "social_practice"
SCENARIO_DIR = PACKAGE_DIR / "scenarios"
sys.path.insert(0, str(PACKAGE_DIR / "common"))

import sp_matcher  # noqa: E402


def check_file(test_path: Path) -> tuple[int, int, list[str]]:
    """Return (passed, failed, messages) for one tests_*.json file."""
    prefix = test_path.stem.replace("tests_", "", 1)  # "s1"
    scenarios = [p for p in SCENARIO_DIR.glob(f"{prefix}_*.json")]
    if len(scenarios) != 1:
        return 0, 1, [f"ERROR {test_path.name}: expected one scenario file named {prefix}_*.json, found {len(scenarios)}"]
    scenario = json.loads(scenarios[0].read_text(encoding="utf-8"))
    cases = json.loads(test_path.read_text(encoding="utf-8"))
    passed, failed, messages = 0, 0, []
    for case in cases:
        step_id = case.get("step")
        said = case.get("student_says", "")
        expected = case.get("expect_type")
        step = scenario.get("steps", {}).get(step_id)
        if step is None or not step.get("listen"):
            failed += 1
            messages.append(f"FAIL {test_path.name} {step_id}: not a listen step in {scenarios[0].name}")
            continue
        answer = sp_matcher.classify(step, said)
        got = answer["type"] if answer else "FALLBACK"
        if got == expected:
            passed += 1
            messages.append(f"PASS {step_id}: \"{said}\" -> {got}")
        else:
            failed += 1
            messages.append(f"FAIL {step_id}: \"{said}\" expected {expected} got {got}")
    return passed, failed, messages


def main() -> int:
    test_files = sorted(SCENARIO_DIR.glob("tests_*.json")) if SCENARIO_DIR.exists() else []
    if not test_files:
        print(f"No test files yet in {SCENARIO_DIR.relative_to(REPO_ROOT)}")
        return 0
    total_pass = total_fail = 0
    for test_path in test_files:
        print(f"== {test_path.name}")
        try:
            passed, failed, messages = check_file(test_path)
        except (OSError, ValueError) as exc:
            passed, failed, messages = 0, 1, [f"ERROR {test_path.name}: {exc}"]
        for message in messages:
            print("  " + message)
        total_pass += passed
        total_fail += failed
    print(f"\n{total_pass} passed, {total_fail} failed")
    return 1 if total_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
