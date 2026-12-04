"""Unit test: the Social Practice gestures follow the contract and safety limits.

Checks src/gigi/activities/social_practice/common/sp_gestures.py against
team/CONTRACT.md section 3. No gigi install needed.

    python -m unittest tests.test_sp_gestures -v
"""

import importlib.util
import unittest
from pathlib import Path

GESTURES_PATH = (
    Path(__file__).resolve().parent.parent
    / "src" / "gigi" / "activities" / "social_practice" / "common" / "sp_gestures.py"
)

# Load the gesture file by file path (so the gigi package is not needed).
_spec = importlib.util.spec_from_file_location("sp_gestures", GESTURES_PATH)
sp_gestures = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp_gestures)

EXPECTED_NAMES = {
    "sp_home",
    "sp_turn_to_student",
    "sp_sleep_pose",
    "sp_wave",
    "sp_wave_goodbye",
    "sp_celebrate",
    "sp_shrug",
    "sp_head_shake",
    "sp_thinking_look",
    "sp_small_neck_move",
    "sp_invite",
    "sp_explain_direction",
}

# Largest allowed value (in either direction) for each motor.
MOTOR_LIMITS = {
    "neck": 0.5,
    "torso": 0.5,
    "right_shoulder": 0.6,
    "left_shoulder": 0.6,
}

DIRECTION_CONSTANTS = ["NECK_LEFT", "TORSO_LEFT", "RIGHT_SHOULDER_UP", "LEFT_SHOULDER_UP"]

FIRST_TIME_MIN = 0.2   # first keyframe at least this many seconds in
MIN_GAP = 0.2          # at least this many seconds between keyframes
MAX_DURATION = 4.0     # whole gesture at most this long

# The only gesture allowed to end away from center.
ENDS_AWAY_FROM_CENTER = {"sp_sleep_pose"}

# Small allowance for floating point rounding (for example 0.1 + 0.2).
EPSILON = 1e-9


class GestureDataTest(unittest.TestCase):
    def test_1_direction_constants(self):
        for name in DIRECTION_CONSTANTS:
            with self.subTest(constant=name):
                self.assertTrue(
                    hasattr(sp_gestures, name),
                    name + " is missing at the top of sp_gestures.py",
                )
                value = getattr(sp_gestures, name)
                self.assertIn(value, (1.0, -1.0), name + " must be 1.0 or -1.0, not " + repr(value))

    def test_2_gesture_names(self):
        names = set(sp_gestures.SP_GESTURES)
        self.assertEqual(
            names,
            EXPECTED_NAMES,
            "Missing: " + str(sorted(EXPECTED_NAMES - names))
            + "  Not in the contract: " + str(sorted(names - EXPECTED_NAMES)),
        )

    def test_3_keyframe_shape(self):
        for name, keyframes in sp_gestures.SP_GESTURES.items():
            with self.subTest(gesture=name):
                self.assertIsInstance(keyframes, list, name + " must be a list of keyframes")
                self.assertGreater(len(keyframes), 0, name + " has no keyframes")
                for index, frame in enumerate(keyframes):
                    self.assertIsInstance(frame, dict, name + " keyframe " + str(index) + " is not a dict")
                    self.assertEqual(
                        set(frame),
                        {"time", "motors"},
                        name + " keyframe " + str(index) + " must have exactly 'time' and 'motors'",
                    )
                    self.assertIsInstance(frame["motors"], dict)
                    self.assertGreater(len(frame["motors"]), 0, name + " keyframe " + str(index) + " moves no motor")

    def test_4_motor_names(self):
        for name, keyframes in sp_gestures.SP_GESTURES.items():
            for index, frame in enumerate(keyframes):
                for motor in frame["motors"]:
                    with self.subTest(gesture=name, keyframe=index, motor=motor):
                        self.assertIn(
                            motor,
                            MOTOR_LIMITS,
                            name + " uses unknown motor '" + motor + "' (Gigi has no elbows)",
                        )

    def test_5_safety_limits(self):
        for name, keyframes in sp_gestures.SP_GESTURES.items():
            for index, frame in enumerate(keyframes):
                for motor, value in frame["motors"].items():
                    if motor not in MOTOR_LIMITS:
                        continue  # reported by test_4
                    with self.subTest(gesture=name, keyframe=index, motor=motor):
                        self.assertIsInstance(value, (int, float))
                        limit = MOTOR_LIMITS[motor]
                        self.assertLessEqual(
                            abs(value),
                            limit + EPSILON,
                            name + ": " + motor + " = " + str(value) + " is past the limit of " + str(limit),
                        )

    def test_6_timing(self):
        for name, keyframes in sp_gestures.SP_GESTURES.items():
            with self.subTest(gesture=name):
                times = [frame["time"] for frame in keyframes]
                self.assertGreaterEqual(
                    times[0], FIRST_TIME_MIN - EPSILON,
                    name + ": first keyframe at " + str(times[0]) + " s is too sudden",
                )
                for earlier, later in zip(times, times[1:]):
                    self.assertGreaterEqual(
                        later - earlier,
                        MIN_GAP - EPSILON,
                        name + ": keyframes at " + str(earlier) + " s and " + str(later)
                        + " s are less than " + str(MIN_GAP) + " s apart (or out of order)",
                    )
                self.assertLessEqual(
                    times[-1], MAX_DURATION,
                    name + " lasts " + str(times[-1]) + " s, longer than " + str(MAX_DURATION) + " s",
                )

    def test_7_ends_at_center(self):
        for name, keyframes in sp_gestures.SP_GESTURES.items():
            if name in ENDS_AWAY_FROM_CENTER:
                continue
            last_value = {}
            for frame in keyframes:
                last_value.update(frame["motors"])
            for motor, value in last_value.items():
                with self.subTest(gesture=name, motor=motor):
                    self.assertEqual(
                        value, 0.0,
                        name + " leaves " + motor + " at " + str(value) + " instead of 0.0",
                    )


if __name__ == "__main__":
    unittest.main()
