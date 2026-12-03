"""Unit tests for the Social Practice scenario state machine (no gigi needed)."""

import copy
import sys
import unittest
from pathlib import Path

COMMON_DIR = (
    Path(__file__).resolve().parent.parent
    / "src" / "gigi" / "activities" / "social_practice" / "common"
)
sys.path.insert(0, str(COMMON_DIR))

import sp_flow  # noqa: E402

REACTION = {"face": "happy", "gesture": None}

SCENARIO = {
    "id": "t_test",
    "title": "Test",
    "learning_goal": "Test the flow.",
    "start_step": "intro",
    "steps": {
        "intro": {
            "say": "Let's practice.", "face": "happy", "gesture": "sp_wave",
            "listen": False, "explain": "This is a talk step.", "next": "greet",
        },
        "greet": {
            "say": "What's your name?", "face": "happy", "gesture": None,
            "listen": True, "save_as": "name",
            "answers": [
                {"type": "full_intro", "match_any": ["nice to meet you"],
                 "say": "Nice to meet you too, {name}!",
                 "say_without_slot": "Nice to meet you too!", "next": "plan", **REACTION},
                {"type": "name_only", "match_any": [], "max_words": 6,
                 "match_none": ["what", "sorry", "repeat"],
                 "say": "Hi {name}!", "say_without_slot": "Hi there!", "next": "plan", **REACTION},
            ],
            "fallback": {"say": "Try: I'm Alex.", "face": "encouraging", "gesture": "sp_shrug", "next": "RETRY"},
            "silence": {"say": "No rush!", "face": "encouraging", "gesture": None},
            "max_retries": 2,
            "after_max_retries": {"say": "Example: I'm Alex. Let's go on.", "face": "happy", "gesture": None, "next": "plan"},
        },
        "plan": {
            "say": "When are we meeting?", "face": "happy", "gesture": None,
            "listen": True, "save_as": "time", "listen_seconds": 10,
            "answers": [
                {"type": "has_time", "match_any": ["pm", "am"],
                 "say": "See you at {time}, {name}!", "say_without_slot": "See you then!",
                 "explain": "Repeating the time helps.", "next": "END", **REACTION},
                {"type": "wrong", "match_any": ["never"], "say": "Hmm, try again.", "next": "RETRY", **REACTION},
            ],
            "fallback": {"say": "Say a time.", "face": "encouraging", "gesture": None, "next": "RETRY"},
            "silence": {"say": "Take your time.", "face": "encouraging", "gesture": None},
            "max_retries": 1,
            "after_max_retries": {"say": "Like 2 PM. Bye!", "face": "happy", "gesture": None, "next": "END"},
        },
    },
}


def kinds(actions):
    return [a.kind for a in actions]


def texts(actions):
    return [a.text for a in actions if a.kind == "say"]


class FlowTests(unittest.TestCase):
    def setUp(self):
        self.flow = sp_flow.ScenarioFlow(copy.deepcopy(SCENARIO))

    def test_start_runs_talk_step_then_listens(self):
        actions = self.flow.start()
        self.assertEqual(kinds(actions), ["say", "say", "say", "listen"])
        self.assertEqual(texts(actions), ["Let's practice.", "This is a talk step.", "What's your name?"])
        self.assertEqual(actions[0].gesture, "sp_wave")
        self.assertIsNone(actions[1].gesture)  # explain never repeats the gesture
        self.assertEqual(actions[-1].listen_seconds, 12.0)
        self.assertEqual(self.flow.current, "greet")

    def test_slot_filled_and_reused(self):
        self.flow.start()
        actions = self.flow.on_reply("Hi I'm Alex, nice to meet you")
        self.assertEqual(texts(actions), ["Nice to meet you too, Alex!", "When are we meeting?"])
        self.assertEqual(actions[0].matched_type, "full_intro")
        self.assertEqual(actions[-1].listen_seconds, 10.0)
        actions = self.flow.on_reply("two pm")
        self.assertEqual(texts(actions), ["See you at 2 PM, Alex!", "Repeating the time helps."])
        self.assertEqual(actions[-1].kind, "end")
        self.assertTrue(self.flow.finished)
        self.assertEqual(self.flow.on_reply("anything"), [])

    def test_missing_slot_uses_say_without_slot(self):
        self.flow.start()
        actions = self.flow.on_reply("hi there friend")  # name_only, no clear name
        self.assertEqual(texts(actions)[0], "Hi there!")
        actions = self.flow.on_reply("at 3 pm")
        self.assertEqual(texts(actions)[0], "See you then!")  # name missing
        # explain has no placeholder, so it is still said.
        self.assertIn("Repeating the time helps.", texts(actions))

    def test_fallback_then_after_max_retries(self):
        self.flow.start()
        for _ in range(2):
            actions = self.flow.on_reply("sorry what")
            self.assertEqual(texts(actions), ["Try: I'm Alex."])
            self.assertEqual(kinds(actions)[-1], "listen")
            self.assertEqual(self.flow.current, "greet")
        actions = self.flow.on_reply("sorry what")
        self.assertEqual(texts(actions)[0], "Example: I'm Alex. Let's go on.")
        self.assertEqual(self.flow.current, "plan")

    def test_silence_once_then_counts_as_miss(self):
        self.flow.start()
        actions = self.flow.on_silence()
        self.assertEqual(texts(actions), ["No rush!"])
        self.assertEqual(kinds(actions)[-1], "listen")
        actions = self.flow.on_reply("")  # empty reply is silence too
        self.assertEqual(texts(actions), ["Try: I'm Alex."])

    def test_retry_answer_listens_again(self):
        self.flow.start()
        self.flow.on_reply("Alex")
        actions = self.flow.on_reply("never")
        self.assertEqual(texts(actions), ["Hmm, try again."])
        self.assertEqual(kinds(actions)[-1], "listen")
        self.assertEqual(self.flow.current, "plan")

    def test_slot_not_saved_from_fallback_reply(self):
        self.flow.start()
        self.flow.on_reply("sorry what is Maria")  # fallback (match_none: what/sorry)
        self.assertNotIn("name", self.flow.slots)

    def test_retry_answer_is_limited(self):
        # Reported by Khushi: a matched answer with next RETRY used to reset the
        # retry counter, so repeating the wrong answer looped forever.
        self.flow.start()
        self.flow.on_reply("Alex")
        actions = self.flow.on_reply("never")        # retry 1 of max 1
        self.assertEqual(self.flow.current, "plan")
        self.assertEqual(kinds(actions)[-1], "listen")
        actions = self.flow.on_reply("never")        # over the limit
        self.assertEqual(texts(actions), ["Hmm, try again.", "Like 2 PM. Bye!"])
        self.assertEqual(actions[-1].kind, "end")

    def test_operator_overrides(self):
        self.flow.start()
        actions = self.flow.force_first_answer()
        self.assertEqual(texts(actions)[0], "Nice to meet you too!")
        actions = self.flow.skip_step()
        self.assertEqual(actions[-1].kind, "end")

    def test_force_fallback(self):
        self.flow.start()
        actions = self.flow.force_fallback()
        self.assertEqual(texts(actions), ["Try: I'm Alex."])

    def test_log_is_text_only(self):
        self.flow.start()
        self.flow.on_reply("Alex")
        self.assertEqual(self.flow.log[0].step, "greet")
        self.assertEqual(self.flow.log[0].result, "name_only")
        self.assertEqual(self.flow.log[0].slots, {"name": "Alex"})

    def test_unknown_step_raises(self):
        bad = copy.deepcopy(SCENARIO)
        bad["steps"]["intro"]["next"] = "missing"
        with self.assertRaises(KeyError):
            sp_flow.ScenarioFlow(bad).start()


if __name__ == "__main__":
    unittest.main()
