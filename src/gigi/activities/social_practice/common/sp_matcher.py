"""Turn what a student said into one of a scenario step's answer types.

This module implements the matching rules in ``team/CONTRACT.md`` section 4.
It uses only the Python standard library and never imports ``gigi``, so it
runs in the text simulator, in CI, and on the robot alike.

Pipeline for a reply:

1. ``normalize`` lowercases the transcript, removes apostrophes and other
   punctuation, joins split tokens such as ``p m`` or ``o clock``, and turns
   number words into digits (``two thirty pm`` becomes ``2 30 pm``).
2. ``classify`` walks the step's ``answers`` in order and returns the first
   one whose rules all pass (``match_any``, ``match_all``, ``match_none``,
   ``min_words``, ``max_words``).
3. ``extract_slot`` pulls a detail (name, day, time, place) out of the reply
   for ``save_as`` steps. It returns ``None`` whenever it is unsure; the flow
   then uses ``say_without_slot`` instead of guessing.

Phrase matching:

* Phrases of 4 characters or fewer must match as whole words, so ``im`` does
  not match ``swim`` and ``no`` does not match ``know``.
* Longer phrases match as a whole-word substring, or fuzzily: a window of the
  same number of words slides over the reply and is accepted when
  ``difflib.SequenceMatcher`` gives a ratio of at least ``FUZZY_THRESHOLD``.
  This tolerates small speech-recognition spelling mistakes.
"""

from __future__ import annotations

import difflib
import re
from typing import Any

FUZZY_THRESHOLD = 0.85
SHORT_PHRASE_MAX_CHARS = 4

_NUMBER_WORDS = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4",
    "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
    "ten": "10", "eleven": "11", "twelve": "12", "thirteen": "13",
    "fourteen": "14", "fifteen": "15", "sixteen": "16", "seventeen": "17",
    "eighteen": "18", "nineteen": "19", "twenty": "20", "thirty": "30",
    "forty": "40", "fortyfive": "45", "fifty": "50",
}

_APOSTROPHES = "'‘’ʼ`"
_NON_WORD = re.compile(r"[^a-z0-9]+")
_SPACES = re.compile(r"\s+")


def normalize(text: str | None) -> str:
    """Return a lowercase, punctuation-free, digit-normalized transcript."""
    if not text:
        return ""
    lowered = text.lower()
    for mark in _APOSTROPHES:
        lowered = lowered.replace(mark, "")
    cleaned = _NON_WORD.sub(" ", lowered)
    cleaned = _SPACES.sub(" ", cleaned).strip()
    if not cleaned:
        return ""
    # Join tokens that speech recognition often splits.
    cleaned = re.sub(r"\b([ap]) m\b", r"\1m", cleaned)
    cleaned = re.sub(r"\bo clock\b", "oclock", cleaned)
    cleaned = re.sub(r"\bforty five\b", "fortyfive", cleaned)
    # "2pm" -> "2 pm" so time phrases match consistently.
    cleaned = re.sub(r"\b(\d{1,2})(am|pm)\b", r"\1 \2", cleaned)
    # Whisper sometimes writes "5p" / "5 p" for "5 pm" (laptop test).
    cleaned = re.sub(r"\b(\d{1,2}) ?([ap])\b", r"\1 \2m", cleaned)
    words = [_NUMBER_WORDS.get(word, word) for word in cleaned.split(" ")]
    return " ".join(words)


def word_count(text: str | None) -> int:
    """Number of words in the normalized text."""
    normalized = normalize(text)
    return len(normalized.split(" ")) if normalized else 0


def _contains_words(phrase: str, text: str) -> bool:
    return re.search(r"(?:^| )" + re.escape(phrase) + r"(?: |$)", text) is not None


def phrase_in(phrase: str, text: str) -> bool:
    """Whether ``phrase`` occurs in ``text`` (both normalized here).

    Short phrases (4 characters or fewer) need an exact whole-word match.
    Longer phrases also accept a near match of the same number of words.
    """
    phrase_n = normalize(phrase)
    text_n = normalize(text)
    if not phrase_n or not text_n:
        return False
    if _contains_words(phrase_n, text_n):
        return True
    if len(phrase_n) <= SHORT_PHRASE_MAX_CHARS:
        return False
    phrase_words = phrase_n.split(" ")
    text_words = text_n.split(" ")
    size = len(phrase_words)
    if size > len(text_words):
        return False
    for start in range(len(text_words) - size + 1):
        window = " ".join(text_words[start:start + size])
        if difflib.SequenceMatcher(None, phrase_n, window).ratio() >= FUZZY_THRESHOLD:
            return True
    return False


def answer_matches(answer: dict[str, Any], raw_text: str) -> bool:
    """Apply one answer type's rules to a reply."""
    text = normalize(raw_text)
    if not text:
        return False
    match_any = answer.get("match_any") or []
    if match_any and not any(phrase_in(p, text) for p in match_any):
        return False
    if not all(phrase_in(p, text) for p in answer.get("match_all") or []):
        return False
    if any(phrase_in(p, text) for p in answer.get("match_none") or []):
        return False
    count = len(text.split(" "))
    if "min_words" in answer and count < int(answer["min_words"]):
        return False
    if "max_words" in answer and count > int(answer["max_words"]):
        return False
    return True


def classify(step: dict[str, Any], raw_text: str) -> dict[str, Any] | None:
    """Return the first answer in ``step["answers"]`` that matches, or None."""
    for answer in step.get("answers") or []:
        if answer_matches(answer, raw_text):
            return answer
    return None


# --- Slot extraction ------------------------------------------------------

_NAME_STOPWORDS = {
    "a", "about", "actually", "again", "also", "am", "an", "and", "are", "bye",
    "call", "can", "do", "doing", "fine", "from", "gigi", "good", "great",
    "hello", "hey", "hi", "hmm", "how", "i", "im", "is", "it", "its", "just",
    "me", "meet", "meeting", "my", "name", "nice", "no", "not", "of", "ok",
    "okay", "oh", "pleasure", "please", "pretty", "really", "repeat", "say",
    "so", "sorry", "sure", "thank", "thanks", "that", "the", "this", "to",
    "too", "uh", "um", "very", "well", "what", "whats", "yeah", "yes", "you",
    "your", "going", "gonna", "gotta", "wanna", "trying", "here", "there",
    "fine", "busy", "tired", "happy", "glad", "ready", "back", "new", "done",
    "sure", "afraid", "still", "now", "right", "all", "on", "in", "at", "not",
    "an", "student", "international", "bad", "doing", "having", "working",
    "studying", "looking", "learning", "excited", "confused", "lost",
}
_NAME_PREFIXES = ["my name is", "name is", "call me", "this is", "i am", "im", "its"]

_DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
_DAY_PHRASES = ["this weekend", "next week", "tomorrow", "today", "tonight", "weekend"]

_TIME_PATTERN = re.compile(r"\b(\d{1,2})(?: (\d{2}))? (am|pm)\b")
_OCLOCK_PATTERN = re.compile(r"\b(\d{1,2}) oclock\b")
# Vague times ("afternoon") are deliberately not extracted: "Saturday at the
# afternoon" reads badly, so the flow uses say_without_slot for them instead.
_TIME_WORDS = ["noon", "midnight"]

_PLACE_STOP = {"at", "on", "in", "by", "and", "tomorrow", "today", "am", "pm", "then", "around"}


def _valid_name_word(word: str) -> bool:
    return (
        word.isalpha()
        and 2 <= len(word) <= 15
        and word not in _NAME_STOPWORDS
        and not (word.endswith("ing") and len(word) > 5)  # "im studying", not a name
    )


def _extract_name(text: str) -> str | None:
    words = text.split(" ")
    for prefix in _NAME_PREFIXES:
        match = re.search(r"(?:^| )" + re.escape(prefix) + r" (.+)$", text)
        if match:
            following = match.group(1).split(" ")
            name_words = []
            for word in following[:2]:
                if not _valid_name_word(word):
                    break
                name_words.append(word)
            if name_words:
                return " ".join(w.capitalize() for w in name_words)
    if 1 <= len(words) <= 2 and all(_valid_name_word(w) for w in words):
        return " ".join(w.capitalize() for w in words)
    return None


def _extract_day(text: str) -> str | None:
    for day in _DAYS:
        if _contains_words(day, text) or _contains_words(day + "s", text):
            return day.capitalize()
    for phrase in _DAY_PHRASES:
        if _contains_words(phrase, text):
            return phrase.capitalize()
    return None


def _extract_time(text: str) -> str | None:
    match = _TIME_PATTERN.search(text)
    if match:
        hour, minutes, suffix = match.group(1), match.group(2), match.group(3).upper()
        if 1 <= int(hour) <= 12 and (minutes is None or int(minutes) < 60):
            return f"{int(hour)}:{minutes} {suffix}" if minutes else f"{int(hour)} {suffix}"
    match = _OCLOCK_PATTERN.search(text)
    if match and 1 <= int(match.group(1)) <= 12:
        return f"{int(match.group(1))} o'clock"
    for word in _TIME_WORDS:
        if _contains_words(word, text):
            return word
    return None


def _extract_place(text: str) -> str | None:
    match = re.search(r"(?:^| )(?:at|in) the (.+)$", text)
    if not match:
        return None
    place_words = []
    for word in match.group(1).split(" ")[:4]:
        if word in _PLACE_STOP or word.isdigit():
            break
        place_words.append(word)
    return " ".join(place_words) if place_words else None


def extract_slot(slot: str, raw_text: str) -> str | None:
    """Pull a ``name``, ``day``, ``time`` or ``place`` out of a reply.

    Returns None when unsure, so callers fall back to ``say_without_slot``.
    """
    text = normalize(raw_text)
    if not text:
        return None
    if slot == "name":
        return _extract_name(text)
    if slot == "day":
        return _extract_day(text)
    if slot == "time":
        return _extract_time(text)
    if slot == "place":
        return _extract_place(text)
    return None
