"""Unit tests for the Social Practice face expression data (no gigi needed).

The data file is loaded by file path, so Gigi does not have to be installed.
"""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = (
    ROOT / "src" / "gigi" / "activities" / "social_practice"
    / "common" / "sp_expressions.py"
)
FACE_CHARACTER = "flat"
FACE_DIR = ROOT / "Assets" / "face" / FACE_CHARACTER

# Sprites the flat face has (animation -> allowed frame numbers). The mouth
# "talk" animation exists but is reserved for lip sync, so it is not listed.
ALLOWED_EYES = {
    "idle": {"1"},
    "blink": {"1", "2", "3", "4", "5", "6", "7"},
    "look_right": {"10", "11"},
    "look_left": {"12", "13"},
    "look_up": {"14"},
    "look_down": {"15"},
    "happy": {"16"},
    "confused": {"17"},
}
ALLOWED_MOUTH = {
    "idle": {"1"},
    "smile": {"8", "9"},
    "frown": {"10"},
}

EXPECTED_NAMES = {
    "idle", "sleeping", "happy", "listening", "thinking",
    "celebrating", "encouraging", "puzzled", "understanding", "nod",
}


def load_expressions():
    spec = importlib.util.spec_from_file_location("sp_expressions", DATA_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.EXPRESSIONS


class TestExpressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.expressions = load_expressions()

    def test_names_are_exactly_the_ten_contract_names(self):
        self.assertEqual(set(self.expressions), EXPECTED_NAMES)

    def test_each_expression_has_one_to_eight_frames(self):
        for name, frames in self.expressions.items():
            with self.subTest(expression=name):
                self.assertIsInstance(frames, list)
                self.assertTrue(1 <= len(frames) <= 8, len(frames))

    def test_each_frame_has_exactly_eyes_mouth_seconds(self):
        for name, frames in self.expressions.items():
            for i, frame in enumerate(frames):
                with self.subTest(expression=name, frame=i):
                    self.assertEqual(set(frame), {"eyes", "mouth", "seconds"})

    def test_eyes_and_mouth_images_exist(self):
        for name, frames in self.expressions.items():
            for i, frame in enumerate(frames):
                for part, folder in (("eyes", "Eyes"), ("mouth", "Mouth")):
                    with self.subTest(expression=name, frame=i, part=part):
                        value = frame[part]
                        self.assertIsInstance(value, list)
                        self.assertEqual(len(value), 2)
                        self.assertTrue(all(isinstance(v, str) for v in value))
                        path = FACE_DIR / folder / f"{value[0]}_slice_{value[1]}.png"
                        self.assertTrue(path.is_file(), f"missing {path}")

    def test_sprites_are_in_the_allowed_lists(self):
        for name, frames in self.expressions.items():
            for i, frame in enumerate(frames):
                for part, allowed in (("eyes", ALLOWED_EYES), ("mouth", ALLOWED_MOUTH)):
                    with self.subTest(expression=name, frame=i, part=part):
                        animation, number = frame[part]
                        self.assertIn(animation, allowed)
                        self.assertIn(number, allowed[animation])

    def test_talk_mouth_is_not_used(self):
        for name, frames in self.expressions.items():
            for i, frame in enumerate(frames):
                with self.subTest(expression=name, frame=i):
                    self.assertNotEqual(frame["mouth"][0], "talk")

    def test_seconds_is_a_number_between_0_1_and_3_0(self):
        for name, frames in self.expressions.items():
            for i, frame in enumerate(frames):
                with self.subTest(expression=name, frame=i):
                    seconds = frame["seconds"]
                    self.assertIsInstance(seconds, (int, float))
                    self.assertNotIsInstance(seconds, bool)
                    self.assertTrue(0.1 <= seconds <= 3.0, seconds)


if __name__ == "__main__":
    unittest.main()
