"""Unit tests for the Social Practice answer matcher (no gigi install needed)."""

import sys
import unittest
from pathlib import Path

COMMON_DIR = (
    Path(__file__).resolve().parent.parent
    / "src" / "gigi" / "activities" / "social_practice" / "common"
)
sys.path.insert(0, str(COMMON_DIR))

import sp_matcher as m  # noqa: E402


class NormalizeTests(unittest.TestCase):
    def test_lowercase_punctuation_and_apostrophes(self):
        self.assertEqual(m.normalize("Hi, I'm Alex! Nice to meet you."), "hi im alex nice to meet you")

    def test_curly_apostrophe(self):
        self.assertEqual(m.normalize("I’m fine"), "im fine")

    def test_number_words_and_split_tokens(self):
        self.assertEqual(m.normalize("How about two thirty p.m.?"), "how about 2 30 pm")
        self.assertEqual(m.normalize("three o clock"), "3 oclock")
        self.assertEqual(m.normalize("Saturday at 2pm"), "saturday at 2 pm")
        self.assertEqual(m.normalize("How about we do 5p? Yeah."), "how about we do 5 pm yeah")
        self.assertEqual(m.normalize("5 p.m works for me."), "5 pm works for me")

    def test_empty(self):
        self.assertEqual(m.normalize(""), "")
        self.assertEqual(m.normalize(None), "")
        self.assertEqual(m.normalize("?!"), "")
        self.assertEqual(m.word_count("  "), 0)


class PhraseTests(unittest.TestCase):
    def test_short_phrases_need_whole_words(self):
        self.assertTrue(m.phrase_in("im", "hi im alex"))
        self.assertFalse(m.phrase_in("im", "i like to swim"))
        self.assertFalse(m.phrase_in("no", "i know"))

    def test_long_phrases_tolerate_recognition_errors(self):
        self.assertTrue(m.phrase_in("nice to meet you", "nise to meat you"))
        self.assertFalse(m.phrase_in("nice to meet you", "see you later"))

    def test_phrase_is_normalized_too(self):
        self.assertTrue(m.phrase_in("I'm", "im alex"))


STEP = {
    "answers": [
        {"type": "positive_ask_back", "match_any": ["good", "great", "fine", "not bad"], "match_all": ["you"]},
        {"type": "negative", "match_any": ["tired", "bad", "not great"], "match_none": ["not bad", "not too bad"]},
        {"type": "positive", "match_any": ["good", "great", "fine", "not bad", "okay"]},
        {"type": "long", "match_any": [], "min_words": 9},
    ]
}


class ClassifyTests(unittest.TestCase):
    def check(self, text, expected):
        answer = m.classify(STEP, text)
        self.assertEqual(answer["type"] if answer else None, expected, text)

    def test_order_and_match_all(self):
        self.check("Pretty good, how about you?", "positive_ask_back")
        self.check("Pretty good!", "positive")

    def test_not_bad_trap(self):
        self.check("Not bad", "positive")
        self.check("Kind of bad, I'm tired", "negative")

    def test_word_limits_and_fallback(self):
        self.check("well I went to class and then I had lunch with friends", "long")
        self.check("what", None)
        self.check("", None)

    def test_max_words(self):
        answer = {"type": "short", "match_any": [], "max_words": 3}
        self.assertTrue(m.answer_matches(answer, "not much"))
        self.assertFalse(m.answer_matches(answer, "not much at all really"))


class SlotTests(unittest.TestCase):
    def test_name(self):
        self.assertEqual(m.extract_slot("name", "Hi, I'm Alex! Nice to meet you."), "Alex")
        self.assertEqual(m.extract_slot("name", "my name is priyanka sharma"), "Priyanka Sharma")
        self.assertEqual(m.extract_slot("name", "Alex"), "Alex")
        self.assertIsNone(m.extract_slot("name", "I'm good"))
        self.assertIsNone(m.extract_slot("name", "what?"))
        self.assertIsNone(m.extract_slot("name", "sorry can you repeat that"))
        # Laptop test: Whisper turned gibberish into "I'm going to..." / "I'm gonna make".
        self.assertIsNone(m.extract_slot("name", "I'm going to have a look"))
        self.assertIsNone(m.extract_slot("name", "and I'm gonna make a little"))
        self.assertIsNone(m.extract_slot("name", "I'm studying here"))

    def test_day(self):
        self.assertEqual(m.extract_slot("day", "How about Sunday?"), "Sunday")
        self.assertEqual(m.extract_slot("day", "maybe tomorrow"), "Tomorrow")
        self.assertIsNone(m.extract_slot("day", "sure"))

    def test_time(self):
        self.assertEqual(m.extract_slot("time", "two thirty pm"), "2:30 PM")
        self.assertEqual(m.extract_slot("time", "Saturday at 2pm"), "2 PM")
        self.assertEqual(m.extract_slot("time", "How about we do 5p? Yeah."), "5 PM")
        self.assertEqual(m.extract_slot("time", "3 o'clock"), "3 o'clock")
        self.assertIsNone(m.extract_slot("time", "in the afternoon"))
        self.assertIsNone(m.extract_slot("time", "13 pm"))

    def test_place(self):
        self.assertEqual(m.extract_slot("place", "meet at the campus coffee shop at 2"), "campus coffee shop")
        self.assertIsNone(m.extract_slot("place", "sure"))

    def test_unknown_slot(self):
        self.assertIsNone(m.extract_slot("color", "blue"))


if __name__ == "__main__":
    unittest.main()
