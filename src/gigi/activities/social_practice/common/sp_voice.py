"""Pronunciation fixes for Gigi's voice (data only, no imports).

Keys are words exactly as written in the scenario files. Values are how to
spell them so the text-to-speech engine says them correctly. Before Gigi
speaks, the runner replaces WHOLE WORDS only, ignoring upper/lower case. The
scenario files themselves are not changed.

Careful: because matching ignores case, do not add a key that is also an
ordinary word. "AM" is left out on purpose: it would turn "I am" into
"I A M".

Source of the word list: Khushi's pronunciation checklist (Dec 3), built
from the final scenario files. The spellings are a starting point; confirm
each one on the robot and record the result in team/voice_check.md.

Left out on purpose (add only if it sounds wrong on the robot):
  "I'd" (S3 tip "I'd love to"): try "I would" if it sounds like "eyed".
  "Alex" and "Tip:" need no fix.
"""

PRONUNCIATION_FIXES = {
    # Gigi's name, said "Gee-gee". The first thing every student hears.
    "Gigi": "Gee-gee",
    # Times such as "2 PM" are read as the letters P and M. Also covers the
    # time Gigi repeats back from the student's answer.
    "PM": "P M",
    # The casual greeting should sound like one relaxed phrase.
    "What's up": "Whats up",
}
