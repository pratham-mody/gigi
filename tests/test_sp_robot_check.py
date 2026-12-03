"""Tests for the Saturday robot-check tool (no robot needed)."""

import copy
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS_DIR))
spec = importlib.util.spec_from_file_location("sp_robot_check", TESTS_DIR.parent / "tools" / "sp_robot_check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

from test_sp_flow import SCENARIO  # noqa: E402


class FakeRunner:
    def __init__(self):
        self.gestures = {"sp_wave": [], "sp_home": [], "sp_sleep_pose": []}
        self.expressions = {"happy": [], "idle": []}
        self.moves, self.faces, self.said = [], [], []

    def move(self, name):
        self.moves.append(name)

    def show_expression(self, name):
        self.faces.append(name)

    def say(self, text, face=None, gesture=None):
        self.said.append(text)


class RobotCheckTests(unittest.TestCase):
    def test_step_through_repeat_and_quit(self):
        shown = []
        answers = iter(["", "r", "", "q"])
        check.step_through(["a", "b", "c", "d"], shown.append, ask=lambda prompt: next(answers))
        self.assertEqual(shown, ["a", "b", "b", "c"])

    def test_gestures_skip_missing_and_reset_after_sleep(self):
        runner = FakeRunner()
        original = check.step_through
        check.step_through = lambda items, show, ask=None: [show(i) for i in items]
        try:
            check.check_gestures(runner, ["sp_sleep_pose", "sp_wave", "sp_missing"])
        finally:
            check.step_through = original
        self.assertEqual(runner.moves, ["sp_sleep_pose", "sp_home", "sp_wave"])

    def test_directions_suggest_constants(self):
        runner = FakeRunner()
        runner.gesture_registry = {}
        answers = iter(["r", "y", "n", "y", "s"])
        result = check.check_directions(runner, ask=lambda prompt: next(answers))
        self.assertEqual(result, {"NECK_LEFT": 1.0, "TORSO_LEFT": -1.0, "RIGHT_SHOULDER_UP": 1.0})
        self.assertEqual(runner.moves.count("sp_probe_neck"), 2)  # repeated once
        self.assertIn("sp_probe_left_shoulder", runner.gesture_registry)

    def test_scenario_lines_skip_placeholders(self):
        scenario = copy.deepcopy(SCENARIO)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "s1_test.json").write_text(json.dumps(scenario))
            original = check.SCENARIO_DIR
            check.SCENARIO_DIR = folder
            try:
                lines = check.scenario_lines(None)
                self.assertEqual(check.scenario_lines("s2"), [])
            finally:
                check.SCENARIO_DIR = original
        texts = [text for _, text in lines]
        self.assertIn("What's your name?", texts)
        self.assertIn("Nice to meet you too!", texts)       # say_without_slot is spoken
        self.assertNotIn("Nice to meet you too, {name}!", texts)  # placeholders skipped
        self.assertIn("No rush!", texts)


if __name__ == "__main__":
    unittest.main()
