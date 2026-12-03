"""The full Social Practice session loop: sleep, wake, menu, practice, goodbye.

``SocialPracticeSession`` wraps a ``SocialPracticeRunner``. It:

1. puts Gigi to sleep (``sleeping`` face, ``sp_sleep_pose``),
2. waits for a student using the wake sources for the chosen mode,
3. turns to the front, offers the available scenarios and runs the chosen one,
4. offers another scenario, then says goodbye and goes back to sleep once the
   student has left.

Wake sources (``wake_mode``):

* ``auto`` (default): the IR sensor if it works, plus a spoken greeting, plus
  the Enter key.
* ``voice``: a spoken greeting or the Enter key.
* ``keyboard``: the Enter key only (for a noisy room).
* ``proximity``: the IR sensor or the Enter key.

A spoken greeting is any reply containing one of ``WAKE_WORDS`` (hi, hey,
hello, Gigi, and common mishearings of "Gigi"). While asleep, Gigi listens in
short bursts and discards everything it hears; nothing is logged or printed.

This module does not import ``gigi``.
"""

from __future__ import annotations

import time
from typing import Any, Callable

try:
    from . import sp_matcher
except ImportError:
    import sp_matcher  # type: ignore[no-redef]

WAKE_WORDS = [
    "hi", "hey", "hello", "gigi",
    # Ways Whisper may write "Gigi".
    "gg", "geegee", "gee gee", "jiji", "giggy", "gigie", "ggi",
]

MENU_LABELS = {
    "s1": "meeting someone new",
    "s2": "asking for help",
    "s3": "making plans",
}

CHOICE_ANSWERS = [
    {"type": "s1", "match_any": ["meet", "meeting", "someone new", "new people", "introduce", "first", "1"]},
    {"type": "s2", "match_any": ["help", "directions", "library", "lost", "ask", "asking", "second", "2"]},
    {"type": "s3", "match_any": ["plan", "plans", "planning", "coffee", "weekend", "hang out", "third", "3"]},
]
YES_ANSWER = {"type": "yes", "match_any": ["yes", "yeah", "sure", "another", "ok", "okay", "more", "again"]}
NO_ANSWER = {"type": "no", "match_any": ["no", "nope", "not now", "bye", "done", "later", "stop", "thats all", "im good"]}

MENU_LISTEN_SECONDS = 12.0
# Each listening burst reopens the mic and Whisper only transcribes 2 s audio
# buffers, so a greeting near the end of a short burst was cut off before it
# was transcribed. 10 s bursts make that much less likely.
VOICE_WAKE_BURST_SECONDS = 10.0
AWAY_COOLDOWN_SECONDS = 5.0


def is_greeting(text: str) -> bool:
    """True if the reply contains a wake word (whole words only)."""
    return any(sp_matcher.phrase_in(word, text) for word in WAKE_WORDS)


class SocialPracticeSession:
    """Runs Social Practice until the operator quits."""

    def __init__(
        self,
        runner: Any,
        scenarios: dict[str, dict[str, Any]],
        proximity: Any = None,
        wake_mode: str = "auto",
        operator: Any = None,
        sleep: Callable[[float], None] = time.sleep,
        max_sessions: int | None = None,
    ) -> None:
        if wake_mode not in ("auto", "voice", "keyboard", "proximity"):
            raise ValueError(f"Unknown wake mode '{wake_mode}'")
        self.runner = runner
        self.scenarios = dict(sorted(scenarios.items()))
        self.proximity = proximity
        self.wake_mode = wake_mode
        self.operator = operator if operator is not None else getattr(runner, "operator", None)
        self.sleep = sleep
        self.max_sessions = max_sessions
        self.sessions_run = 0
        self.wake_events: list[str] = []

    # --- Wake ---------------------------------------------------------------

    @property
    def wake_sources(self) -> set[str]:
        sensor_ok = self.proximity is not None and getattr(self.proximity, "available", False)
        if self.wake_mode == "keyboard":
            return {"keyboard"}
        if self.wake_mode == "voice":
            return {"voice", "keyboard"}
        if self.wake_mode == "proximity":
            return {"proximity", "keyboard"} if sensor_ok else {"voice", "keyboard"}
        sources = {"voice", "keyboard"}
        if sensor_ok:
            sources.add("proximity")
        return sources

    def describe_wake(self) -> str:
        names = {"proximity": "walking up (IR sensor)", "voice": "saying hi / hey / hello / Gigi",
                 "keyboard": "pressing Enter"}
        return ", ".join(names[s] for s in ("proximity", "voice", "keyboard") if s in self.wake_sources)

    def _poll(self) -> str | None:
        return self.operator.poll() if self.operator is not None else None

    def wait_for_student(self) -> str | None:
        """Block until a wake source fires; None means quit."""
        sources = self.wake_sources
        self.runner._print(f"Sleeping. Wake Gigi by {self.describe_wake()}.")
        while not self.runner.quit_requested:
            command = self._poll()
            if command == "quit":
                self.runner.quit_requested = True
                return None
            if command == "wake" and "keyboard" in sources:
                return "keyboard"
            if "proximity" in sources and self.proximity.is_close():
                return "proximity"
            if "voice" in sources:
                heard = self.runner.listen(VOICE_WAKE_BURST_SECONDS, record=False)
                if self.runner.quit_requested:
                    return None
                if self.runner.typed_input is not None and not heard:
                    return "keyboard"  # Typed mode: an empty line is the Enter key.
                if heard and is_greeting(heard):
                    return "voice"
                if heard:  # Content is not shown or kept, only that speech was heard.
                    self.runner._print("Heard speech while asleep, but no greeting (say hi / hey / hello / Gigi).")
            else:
                self.sleep(0.25)
        return None

    # --- Menu ---------------------------------------------------------------

    def _menu_text(self) -> str:
        labels = [MENU_LABELS.get(key, self.scenarios[key].get("title", key)) for key in self.scenarios]
        if len(labels) == 1:
            return f"Let's practice {labels[0]}!"
        listed = ", ".join(labels[:-1]) + f", or {labels[-1]}" if len(labels) > 2 else " or ".join(labels)
        return f"We can practice {listed}. Which one would you like?"

    def _classify_choice(self, text: str, extra: list[dict[str, Any]]) -> str | None:
        answers = [a for a in CHOICE_ANSWERS if a["type"] in self.scenarios] + extra
        answer = sp_matcher.classify({"answers": answers}, text)
        return answer["type"] if answer else None

    def choose_scenario(self, greet: bool = True) -> str | None:
        """Ask which scenario to practice. Returns a scenario key or None."""
        if not self.scenarios:
            self.runner.say("Sorry, I don't have any practice conversations ready yet.", "encouraging", None)
            return None
        if len(self.scenarios) == 1:
            key = next(iter(self.scenarios))
            if greet:
                self.runner.say(f"Hi there! {self._menu_text()}", "happy", "sp_wave")
            return key
        opening = f"Hi there! Want to practice a conversation? {self._menu_text()}" if greet else self._menu_text()
        self.runner.say(opening, "happy", "sp_wave" if greet else None)
        for attempt in range(2):
            heard = self.runner.listen(MENU_LISTEN_SECONDS)
            if self.runner.quit_requested:
                return None
            choice = self._classify_choice(heard, [NO_ANSWER]) if heard else None
            if choice == "no":
                return None
            if choice in self.scenarios:
                label = MENU_LABELS.get(choice, self.scenarios[choice].get("title", choice))
                self.runner.say(f"Great, let's practice {label}!", "celebrating", None)
                return choice
            if attempt == 0:
                hint = " or ".join(f"'{MENU_LABELS.get(k, k)}'" for k in self.scenarios)
                self.runner.say(f"No problem. You can say {hint}.", "encouraging", "sp_small_neck_move")
        first = next(iter(self.scenarios))
        self.runner.say(f"Let's start with {MENU_LABELS.get(first, first)}!", "happy", None)
        return first

    def ask_another(self) -> str | None:
        self.runner.say("Want to try another one, or are you done for now?", "happy", None)
        heard = self.runner.listen(MENU_LISTEN_SECONDS)
        if self.runner.quit_requested or not heard:
            return None
        choice = self._classify_choice(heard, [NO_ANSWER, YES_ANSWER])
        if choice in self.scenarios:
            return choice
        if choice == "yes":
            return self.choose_scenario(greet=False)
        return None

    # --- Session --------------------------------------------------------------

    def go_to_sleep(self) -> None:
        self.runner.show_expression("sleeping")
        self.runner.move("sp_sleep_pose")

    def goodbye(self) -> None:
        self.runner.say("It was nice practicing with you. See you next time!", "happy", "sp_wave_goodbye")

    def wait_until_gone(self) -> None:
        if "proximity" in self.wake_sources:
            self.proximity.wait_until_farther_than()
        else:
            self.sleep(AWAY_COOLDOWN_SECONDS)
        while True:  # Drop Enter presses made while Gigi was talking, keep a quit.
            command = self._poll()
            if command is None:
                break
            if command == "quit":
                self.runner.quit_requested = True

    def run(self) -> int:
        """Main loop. Returns the number of sessions completed."""
        self.go_to_sleep()
        while not self.runner.quit_requested:
            source = self.wait_for_student()
            if source is None:
                break
            self.wake_events.append(source)
            self.runner.move("sp_turn_to_student")
            choice = self.choose_scenario(greet=True)
            while choice and not self.runner.quit_requested:
                self.runner.run_scenario(self.scenarios[choice])
                if self.runner.quit_requested:
                    break
                choice = self.ask_another()
            if self.runner.quit_requested:
                break
            self.goodbye()
            self.go_to_sleep()
            self.sessions_run += 1
            if self.max_sessions is not None and self.sessions_run >= self.max_sessions:
                break
            self.wait_until_gone()
        self.go_to_sleep()
        return self.sessions_run
