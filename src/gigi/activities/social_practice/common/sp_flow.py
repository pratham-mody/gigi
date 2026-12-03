"""Scenario state machine for the Social Practice activity.

``ScenarioFlow`` plays one scenario file (format: ``team/CONTRACT.md``
section 4) without touching any hardware. It returns a list of ``Action``
objects after every event, and the caller performs them:

* the text simulator (``tools/sp_chat_sim.py``) prints them, and
* the robot runner (``sp_runner.py``) speaks, shows faces, moves servos and
  listens.

Because both use this same class, a scenario behaves identically in the
simulator and on Gigi.

Event methods:

* ``start()``: enter ``start_step``.
* ``on_reply(text)``: the student said something (empty text counts as
  silence).
* ``on_silence()``: the listening timer ran out with no speech.
* ``force_first_answer()`` / ``force_fallback()`` / ``skip_step()``: keyboard
  overrides for the demo operator.

Retry rules: a reply that matches no answer type gets the step's
``fallback``. The student may get ``max_retries`` fallbacks on one step; the
next miss uses ``after_max_retries``, which gives an example and moves on.
The first silence on a step plays ``silence`` and listens again; a second
silence on the same step counts as a miss.

This module never imports ``gigi``.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:  # Package import (robot runner, tests run as a package).
    from . import sp_matcher
except ImportError:  # Loaded as a plain module from tools/ or tests/.
    import sp_matcher  # type: ignore[no-redef]

END = "END"
RETRY = "RETRY"
DEFAULT_LISTEN_SECONDS = 12.0
SLOT_NAMES = ("name", "day", "time", "place")
_PLACEHOLDER = re.compile(r"\{(name|day|time|place)\}")


@dataclass
class Action:
    """One thing for the caller to do.

    kind: ``"say"`` (speak ``text`` with ``face`` and ``gesture``),
    ``"listen"`` (wait up to ``listen_seconds`` for a reply), or ``"end"``
    (scenario finished).
    """

    kind: str
    text: str | None = None
    face: str | None = None
    gesture: str | None = None
    listen_seconds: float | None = None
    step: str | None = None
    matched_type: str | None = None


@dataclass
class TurnLog:
    """Record of one student turn (text only, for the session log)."""

    step: str
    reply: str
    result: str
    slots: dict[str, str] = field(default_factory=dict)


def load_scenario(path: str | Path) -> dict[str, Any]:
    """Load a scenario JSON file and check the minimum needed to run it."""
    with open(path, encoding="utf-8") as handle:
        scenario = json.load(handle)
    if "steps" not in scenario or "start_step" not in scenario:
        raise ValueError(f"{path}: scenario needs 'steps' and 'start_step'")
    if scenario["start_step"] not in scenario["steps"]:
        raise ValueError(f"{path}: start_step '{scenario['start_step']}' is not a step")
    return scenario


class ScenarioFlow:
    """Plays one scenario dictionary as a sequence of actions."""

    MAX_TALK_STEPS_IN_A_ROW = 50  # Guards against a talk-step loop in bad data.

    def __init__(self, scenario: dict[str, Any]) -> None:
        self.scenario = scenario
        self.steps: dict[str, dict[str, Any]] = scenario["steps"]
        self.current: str | None = None
        self.slots: dict[str, str] = {}
        self.retries: dict[str, int] = {}
        self.silences: dict[str, int] = {}
        self.finished = False
        self.log: list[TurnLog] = []

    # --- Public events ----------------------------------------------------

    def start(self) -> list[Action]:
        self.finished = False
        return self._enter(self.scenario["start_step"])

    @property
    def is_listening(self) -> bool:
        return (
            not self.finished
            and self.current is not None
            and bool(self.steps[self.current].get("listen"))
        )

    def on_reply(self, text: str | None) -> list[Action]:
        if not self.is_listening:
            return []
        if not text or not sp_matcher.normalize(text):
            return self.on_silence()
        step_id = self.current
        step = self.steps[step_id]
        answer = sp_matcher.classify(step, text)
        slot = step.get("save_as")
        # Only keep a detail from a reply that matched an answer type: an
        # off-topic or misheard reply must not leave a wrong name behind.
        if answer is not None and slot in SLOT_NAMES:
            value = sp_matcher.extract_slot(slot, text)
            if value:
                self.slots[slot] = value
        if answer is None:
            self.log.append(TurnLog(step_id, text, "FALLBACK", dict(self.slots)))
            return self._miss()
        self.log.append(TurnLog(step_id, text, answer["type"], dict(self.slots)))
        return self._react(answer, matched_type=answer["type"])

    def on_silence(self) -> list[Action]:
        if not self.is_listening:
            return []
        step_id = self.current
        step = self.steps[step_id]
        self.silences[step_id] = self.silences.get(step_id, 0) + 1
        if self.silences[step_id] == 1:
            self.log.append(TurnLog(step_id, "", "SILENCE", dict(self.slots)))
            actions = self._say_block(step["silence"], step_id, matched_type="SILENCE")
            return actions + [self._listen_action(step_id)]
        self.silences[step_id] = 0
        self.log.append(TurnLog(step_id, "", "SILENCE_FALLBACK", dict(self.slots)))
        return self._miss()

    def force_first_answer(self) -> list[Action]:
        """Operator override: act as if the first answer type matched."""
        if not self.is_listening:
            return []
        answer = self.steps[self.current]["answers"][0]
        self.log.append(TurnLog(self.current, "<override>", answer["type"], dict(self.slots)))
        return self._react(answer, matched_type=answer["type"] + " (override)")

    def force_fallback(self) -> list[Action]:
        """Operator override: act as if nothing matched."""
        if not self.is_listening:
            return []
        self.log.append(TurnLog(self.current, "<override>", "FALLBACK", dict(self.slots)))
        return self._miss()

    def skip_step(self) -> list[Action]:
        """Operator override: move on silently, as after_max_retries would."""
        if not self.is_listening:
            return []
        target = self.steps[self.current]["after_max_retries"]["next"]
        self.log.append(TurnLog(self.current, "<skip>", "SKIP", dict(self.slots)))
        return self._goto(target)

    # --- Internals --------------------------------------------------------

    def _fill(self, text: str | None, alternative: str | None) -> str | None:
        """Fill {slot} placeholders, or use the alternative if any is missing."""
        if not text:
            return text
        needed = _PLACEHOLDER.findall(text)
        if all(name in self.slots for name in needed):
            return _PLACEHOLDER.sub(lambda m: self.slots[m.group(1)], text)
        if alternative and not _PLACEHOLDER.findall(alternative):
            return alternative
        if alternative:
            return self._fill(alternative, None)
        # No usable alternative: drop the placeholders and tidy punctuation.
        stripped = _PLACEHOLDER.sub("", text)
        stripped = re.sub(r"\s+([,!?.])", r"\1", stripped)
        stripped = re.sub(r",\s*([!?.])", r"\1", stripped)
        return re.sub(r"\s{2,}", " ", stripped).strip()

    def _say_block(
        self, obj: dict[str, Any], step_id: str, matched_type: str | None = None
    ) -> list[Action]:
        actions = [
            Action(
                "say",
                text=self._fill(obj.get("say"), obj.get("say_without_slot")),
                face=obj.get("face"),
                gesture=obj.get("gesture"),
                step=step_id,
                matched_type=matched_type,
            )
        ]
        explain = obj.get("explain")
        if explain:
            needed = _PLACEHOLDER.findall(explain)
            if all(name in self.slots for name in needed):
                actions.append(
                    Action(
                        "say",
                        text=self._fill(explain, None),
                        face=obj.get("face"),
                        gesture=None,
                        step=step_id,
                    )
                )
        return actions

    def _listen_action(self, step_id: str) -> Action:
        seconds = self.steps[step_id].get("listen_seconds", DEFAULT_LISTEN_SECONDS)
        return Action("listen", listen_seconds=float(seconds), step=step_id)

    def _react(self, obj: dict[str, Any], matched_type: str | None) -> list[Action]:
        step_id = self.current
        self.silences[step_id] = 0
        actions = self._say_block(obj, step_id, matched_type=matched_type)
        if obj["next"] == RETRY:
            # A matched answer that asks to try again (e.g. a wrong direction)
            # counts as a retry, so it cannot loop forever.
            self.retries[step_id] = self.retries.get(step_id, 0) + 1
            step = self.steps[step_id]
            if self.retries[step_id] > int(step.get("max_retries", 2)):
                after = step["after_max_retries"]
                self.retries[step_id] = 0
                return actions + self._say_block(after, step_id, matched_type="AFTER_MAX_RETRIES") + self._goto(after["next"])
            return actions + self._goto(RETRY)
        self.retries[step_id] = 0
        return actions + self._goto(obj["next"])

    def _miss(self) -> list[Action]:
        step_id = self.current
        step = self.steps[step_id]
        self.retries[step_id] = self.retries.get(step_id, 0) + 1
        if self.retries[step_id] > int(step.get("max_retries", 2)):
            obj = step["after_max_retries"]
            self.retries[step_id] = 0
            self.silences[step_id] = 0
            return self._say_block(obj, step_id, matched_type="AFTER_MAX_RETRIES") + self._goto(obj["next"])
        obj = step["fallback"]
        return self._say_block(obj, step_id, matched_type="FALLBACK") + self._goto(obj["next"])

    def _goto(self, target: str) -> list[Action]:
        if target == RETRY:
            return [self._listen_action(self.current)]
        return self._enter(target)

    def _enter(self, step_id: str) -> list[Action]:
        actions: list[Action] = []
        for _ in range(self.MAX_TALK_STEPS_IN_A_ROW):
            if step_id == END:
                self.finished = True
                self.current = None
                actions.append(Action("end"))
                return actions
            if step_id not in self.steps:
                raise KeyError(f"Scenario refers to unknown step '{step_id}'")
            self.current = step_id
            step = self.steps[step_id]
            self.retries.setdefault(step_id, 0)
            self.silences[step_id] = 0
            actions.extend(self._say_block(step, step_id))
            if step.get("listen"):
                actions.append(self._listen_action(step_id))
                return actions
            step_id = step["next"]
        raise RuntimeError("Too many talk steps in a row; check the scenario's 'next' links")
