"""Tests for the IR sensor wrapper, the session loop and the entry point.

Uses a stand-in robot (from test_sp_runner), a fake sensor and a fake
operator console, so no hardware or Gigi install is needed.
"""

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
PACKAGE_DIR = TESTS_DIR.parent / "src" / "gigi" / "activities" / "social_practice"
sys.path.insert(0, str(PACKAGE_DIR / "common"))
sys.path.insert(0, str(TESTS_DIR))

import sp_proximity  # noqa: E402
import sp_runner  # noqa: E402
import sp_session  # noqa: E402
from test_sp_flow import SCENARIO  # noqa: E402
from test_sp_runner import GESTURES, FakeRobot  # noqa: E402


class FakeOperator:
    def __init__(self, commands=()):
        self.commands = list(commands)

    def poll(self):
        return self.commands.pop(0) if self.commands else None


class FakeSensor:
    def __init__(self, readings):
        self.readings = list(readings)
        self.closed = False

    def get_distance(self):
        if not self.readings:
            return 3000
        value = self.readings.pop(0)
        if isinstance(value, Exception):
            raise value
        return value

    def stop_ranging(self):
        pass

    def close(self):
        self.closed = True


def sensor_with(readings):
    sensor = FakeSensor(readings)
    return sp_proximity.Proximity(bus=3, opener=lambda bus, addr: sensor, verbose=False), sensor


class ProximityTests(unittest.TestCase):
    def test_missing_library_is_not_an_error(self):
        def opener(bus, addr):
            raise ImportError("no VL53L1X")
        prox = sp_proximity.Proximity(opener=opener, verbose=False)
        self.assertFalse(prox.available)
        self.assertIn("not installed", prox.reason)
        self.assertIsNone(prox.distance_mm())
        self.assertFalse(prox.is_close())

    def test_tries_several_buses(self):
        tried = []

        def opener(bus, addr):
            tried.append(bus)
            if bus != 1:
                raise OSError("no device")
            return FakeSensor([500])
        prox = sp_proximity.Proximity(opener=opener, verbose=False)
        self.assertTrue(prox.available)
        self.assertEqual(tried[:2], [3, 1])

    def test_readings_and_failure(self):
        prox, sensor = sensor_with([800, 0, OSError("i2c glitch")])
        self.assertTrue(prox.is_close())          # 800 mm < 1200 mm
        self.assertIsNone(prox.distance_mm())     # 0 = no target
        self.assertIsNone(prox.distance_mm())     # error disables the sensor
        self.assertFalse(prox.available)
        self.assertTrue(sensor.closed)

    def test_wait_until_farther_than(self):
        prox, _ = sensor_with([500, 500] + [2500] * 200)
        self.assertTrue(prox.wait_until_farther_than(mm=2000, seconds=1.0, timeout=10, sleep=lambda s: None))


class GreetingTests(unittest.TestCase):
    def test_wake_words(self):
        for text in ["Hi", "hey there", "Hello Gigi!", "Gigi", "hi gg", "Hey, Geegee"]:
            self.assertTrue(sp_session.is_greeting(text), text)
        for text in ["", "high five", "thank you", "the weather is nice", "this"]:
            self.assertFalse(sp_session.is_greeting(text), text)


def scenarios(*keys):
    return {key: dict(copy.deepcopy(SCENARIO), id=f"{key}_test", title=key.upper()) for key in keys}


def make_session(replies, keys=("s1", "s2"), proximity=None, wake_mode="auto", commands=()):
    robot = FakeRobot(replies)
    operator = FakeOperator(commands)
    runner = sp_runner.SocialPracticeRunner(
        robot, expressions={}, gestures=dict(GESTURES), pronunciation={},
        gesture_registry={}, operator=operator, verbose=False,
    )
    runner.prepare_robot()
    session = sp_session.SocialPracticeSession(
        runner, scenarios(*keys), proximity=proximity, wake_mode=wake_mode,
        operator=operator, sleep=lambda s: None, max_sessions=1,
    )
    return session, robot


def spoken(robot):
    return [c[1] for c in robot.calls if c[0] == "run" and c[1]]


class WakeModeTests(unittest.TestCase):
    def test_sources_follow_mode_and_sensor(self):
        working, _ = sensor_with([3000])
        broken = sp_proximity.Proximity(enabled=False, verbose=False)
        session, _ = make_session([], proximity=working)
        self.assertEqual(session.wake_sources, {"proximity", "voice", "keyboard"})
        session, _ = make_session([], proximity=broken)
        self.assertEqual(session.wake_sources, {"voice", "keyboard"})
        session, _ = make_session([], proximity=working, wake_mode="keyboard")
        self.assertEqual(session.wake_sources, {"keyboard"})
        session, _ = make_session([], proximity=broken, wake_mode="proximity")
        self.assertEqual(session.wake_sources, {"voice", "keyboard"})  # falls back

    def test_voice_wake_ignores_other_speech(self):
        session, robot = make_session(["what time is it", "", "hey gigi"])
        self.assertEqual(session.wait_for_student(), "voice")
        # Sleep-time listening is not recorded in the timing report.
        self.assertEqual(session.runner.listen_timings, [])

    def test_enter_key_wake(self):
        session, robot = make_session([], wake_mode="keyboard", commands=[None, "wake"])
        self.assertEqual(session.wait_for_student(), "keyboard")
        self.assertFalse(any(c[0] == "listen" for c in robot.calls))  # mic off in keyboard mode

    def test_proximity_wake(self):
        prox, _ = sensor_with([3000, 2500, 900])
        session, robot = make_session(["", "", ""], proximity=prox)
        self.assertEqual(session.wait_for_student(), "proximity")

    def test_quit_while_sleeping(self):
        session, _ = make_session([], wake_mode="keyboard", commands=["quit"])
        self.assertIsNone(session.wait_for_student())
        self.assertTrue(session.runner.quit_requested)


class SessionFlowTests(unittest.TestCase):
    def test_full_session(self):
        replies = [
            "hello",                         # wake
            "asking for help please",        # menu -> s2
            "Alex nice to meet you", "2 pm",  # the scenario
            "no thanks im done",             # another? -> no
        ]
        session, robot = make_session(replies)
        self.assertEqual(session.run(), 1)
        lines = spoken(robot)
        self.assertTrue(lines[0].startswith("Hi there! Want to practice a conversation?"))
        self.assertIn("We can practice meeting someone new or asking for help.", lines[0])
        self.assertIn("Great, let's practice asking for help!", lines)
        self.assertIn("It was nice practicing with you. See you next time!", lines)
        gestures = [c[3] for c in robot.calls if c[0] == "run" and c[3]]
        self.assertIn("sp_wave", gestures)
        self.assertEqual(session.wake_events, ["voice"])

    def test_unclear_menu_defaults_to_first(self):
        session, robot = make_session(["hi", "banana", "", "Alex", "3 pm", ""])
        session.run()
        lines = spoken(robot)
        self.assertIn("Let's start with meeting someone new!", lines)

    def test_another_scenario_by_name(self):
        replies = ["hi", "meeting", "Alex", "2 pm", "making plans", "Sam", "4 pm", "bye"]
        session, robot = make_session(replies, keys=("s1", "s3"))
        session.run()
        lines = spoken(robot)
        self.assertEqual(lines.count("What's your name?"), 2)

    def test_single_scenario_skips_menu(self):
        session, robot = make_session(["hi", "Alex", "2 pm", "no"], keys=("s1",))
        session.run()
        self.assertIn("Hi there! Let's practice meeting someone new!", spoken(robot))

    def test_no_scenarios(self):
        session, robot = make_session(["hi"], keys=())
        session.run()
        self.assertIn("Sorry, I don't have any practice conversations ready yet.", spoken(robot))


class EntryPointTests(unittest.TestCase):
    def test_load_scenarios(self):
        sys.path.insert(0, str(PACKAGE_DIR))
        import social_practice
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "s1_meeting_someone.json").write_text(json.dumps(SCENARIO))
            (folder / "s2_broken.json").write_text("{not json")
            (folder / "tests_s1.json").write_text("[]")
            loaded = social_practice.load_scenarios(folder=folder)
            self.assertEqual(list(loaded), ["s1"])
            self.assertEqual(social_practice.load_scenarios("s3", folder=folder), {})
        args = social_practice.build_parser().parse_args(["--keyboard-only", "--scenario", "s1"])
        self.assertTrue(args.keyboard_only)
        saved = sys.argv
        try:
            sys.argv = ["gigi", "run", "social_practice", "--windowed"]
            self.assertEqual(social_practice._script_args(None), ["--windowed"])
            sys.argv = ["social_practice.py", "--typed"]
            self.assertEqual(social_practice._script_args(None), ["--typed"])
        finally:
            sys.argv = saved

    def test_closing_returns_gigi_home(self):
        sys.path.insert(0, str(PACKAGE_DIR))
        import social_practice

        class Runner:
            def __init__(self, interrupts):
                self.moves, self.interrupts = [], interrupts

            def move(self, name):
                self.moves.append(name)
                if self.interrupts:
                    self.interrupts -= 1
                    raise KeyboardInterrupt

        calm = Runner(0)
        social_practice.return_home(calm)
        self.assertEqual(calm.moves, ["sp_home"])
        impatient = Runner(1)  # a second Ctrl+C during the move retries once
        social_practice.return_home(impatient)
        self.assertEqual(impatient.moves, ["sp_home", "sp_home"])


if __name__ == "__main__":
    unittest.main()
