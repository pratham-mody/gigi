"""Play Social Practice scenarios on Gigi (speech, face, gestures, listening).

``SocialPracticeRunner`` drives a ``ScenarioFlow`` (``sp_flow.py``) with a
real ``GigiRobot``. The flow decides WHAT happens; this module decides HOW it
happens on the hardware:

* **say**: apply pronunciation fixes (``sp_voice.py``), speak with lip sync
  while the eyes of the requested expression show and the gesture runs, then
  play the full expression (``sp_expressions.py``) as Gigi's reaction face.
* **listen**: show the listening ear, run Gigi's Whisper + VAD listener for up
  to ``listen_seconds``, and return the transcript ("" means silence).
* **operator overrides**: optional keyboard commands typed in the terminal
  (``n`` first answer, ``f`` fallback, ``s`` skip step, ``q`` quit).

Privacy (matches our HRI ethics statement): ``prepare_robot`` disables the
camera pipeline (face tracking and emotion classification) and speaker
voice-print recognition. Only text logs are written, and only when asked.

Teammates' data files are optional at import time: if ``sp_expressions.py``
or ``sp_gestures.py`` is missing, built-in fallbacks are used (simple faces,
no movement), so the runner works before every branch is merged.

This module does not import ``gigi`` at import time, so it can be unit tested
with a stand-in robot (``tests/test_sp_runner.py``).
"""

from __future__ import annotations

import json
import queue
import re
import sys
import threading
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable

try:  # Package import (robot).
    from . import sp_flow
except ImportError:  # Plain-module import (tools, tests).
    import sp_flow  # type: ignore[no-redef]


def _optional_attr(module_name: str, attr: str, default: Any) -> Any:
    """Import ``attr`` from a teammate's data module if it exists yet."""
    try:
        if __package__:
            module = __import__(f"{__package__}.{module_name}", fromlist=[attr])
        else:
            module = __import__(module_name)
        return getattr(module, attr, default)
    except ImportError:
        return default
    except Exception as exc:  # A teammate file exists but is broken.
        print(f"[SocialPractice] WARNING: could not load {module_name}.py ({exc}); using defaults.")
        return default


# Fallback faces (used for any name missing from sp_expressions.py). Same
# format as team/CONTRACT.md section 2; only sprites that exist for "fuzzy".
DEFAULT_EXPRESSIONS: dict[str, list[dict[str, Any]]] = {
    "idle": [{"eyes": ["idle", "1"], "mouth": ["idle", "1"], "seconds": 0.5}],
    "sleeping": [{"eyes": ["blink", "4"], "mouth": ["idle", "1"], "seconds": 0.5}],
    "happy": [{"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.6}],
    "listening": [{"eyes": ["idle", "1"], "mouth": ["idle", "1"], "seconds": 0.3}],
    "thinking": [
        {"eyes": ["look_up", "14"], "mouth": ["idle", "1"], "seconds": 0.6},
        {"eyes": ["look_left", "12"], "mouth": ["idle", "1"], "seconds": 0.6},
    ],
    "celebrating": [
        {"eyes": ["look_up", "14"], "mouth": ["smile", "9"], "seconds": 0.4},
        {"eyes": ["idle", "1"], "mouth": ["smile", "9"], "seconds": 0.6},
    ],
    "encouraging": [
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.4},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.5},
    ],
    "puzzled": [{"eyes": ["look_left", "12"], "mouth": ["idle", "1"], "seconds": 0.7}],
    "understanding": [
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.5},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.5},
    ],
    "nod": [
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.3},
    ],
}

# --- Face character ---------------------------------------------------------
# Sprites each face character provides (mirrors CHARACTERS in
# gigi/expression/face_definitions.py). "flat" is the team's non-humanoid
# robot face (Assets/face/flat/); "fuzzy" is Gigi's default and the fallback.
FACE_SPRITES: dict[str, dict[str, dict[str, list[str]]]] = {
    "fuzzy": {
        "Eyes": {"idle": ["1"], "blink": [str(i) for i in range(1, 8)],
                 "look_right": ["10", "11"], "look_left": ["12", "13"],
                 "look_down": ["15"], "look_up": ["14"]},
        "Mouth": {"idle": ["1"], "talk": ["1", "2", "3", "4"], "smile": ["8", "9"]},
        "Nose": {"idle": ["1"]},
    },
}
FACE_SPRITES["flat"] = {
    "Eyes": dict(FACE_SPRITES["fuzzy"]["Eyes"], happy=["16"], confused=["17"],
                 all=[str(i) for i in range(1, 18)]),
    "Mouth": dict(FACE_SPRITES["fuzzy"]["Mouth"], frown=["10"]),
    "Nose": {"idle": ["1"]},
}
PREFERRED_FACE = "flat"
FALLBACK_FACE = "fuzzy"


def face_files(character: str, assets_dir: Path) -> list[Path]:
    """Every file Gigi's face engine opens for ``character`` at startup.

    The engine re-cuts the slices from the full frames
    ``Assets/face/<character> face.NNN.png`` on every start, so both the full
    frames and the slices must exist (see tools/sp_build_flat_frames.py).
    """
    root = assets_dir / "face" / character
    slices = [
        root / part / f"{animation}_slice_{frame}.png"
        for part, animations in FACE_SPRITES[character].items()
        for animation, frames in animations.items()
        for frame in frames
    ]
    numbers = sorted({int(f) for animations in FACE_SPRITES[character].values()
                      for frames in animations.values() for f in frames})
    frames = [assets_dir / "face" / f"{character} face.{n:03}.png" for n in numbers]
    return frames + slices


def choose_face_character(assets_dir: Path | None = None, preferred: str = PREFERRED_FACE) -> str:
    """Use the flat face only if every one of its sprites exists.

    Gigi's face engine loads all sprites of a character at startup and fails
    on a missing file, so a half-drawn face must never be selected.
    """
    if assets_dir is None:
        assets_dir = Path(__file__).resolve().parents[5] / "Assets"
    if preferred in FACE_SPRITES:
        missing = [p for p in face_files(preferred, assets_dir) if not p.exists()]
        if not missing:
            return preferred
        print(f"[SocialPractice] Face '{preferred}' incomplete ({len(missing)} sprites missing, "
              f"e.g. {missing[0].relative_to(assets_dir)}); using '{FALLBACK_FACE}'.")
    return FALLBACK_FACE


def fit_expressions(expressions: dict[str, Any], character: str) -> dict[str, Any]:
    """Replace frames that use sprites the character lacks with a neutral frame.

    Keeps the activity running if, for example, the flat-only "happy" eyes are
    used while the fuzzy fallback face is active.
    """
    sprites = FACE_SPRITES.get(character, FACE_SPRITES[FALLBACK_FACE])
    fitted: dict[str, Any] = {}
    for name, frames in expressions.items():
        new_frames = []
        for frame in frames:
            eyes, mouth = frame["eyes"], frame["mouth"]
            ok_eyes = str(eyes[1]) in sprites["Eyes"].get(eyes[0], [])
            ok_mouth = str(mouth[1]) in sprites["Mouth"].get(mouth[0], [])
            new_frames.append({
                "eyes": list(eyes) if ok_eyes else ["idle", "1"],
                "mouth": list(mouth) if ok_mouth else ["idle", "1"],
                "seconds": frame["seconds"],
            })
        fitted[name] = new_frames
    return fitted


TEAM_EXPRESSIONS: dict[str, Any] = _optional_attr("sp_expressions", "EXPRESSIONS", {})
TEAM_GESTURES: dict[str, Any] = _optional_attr("sp_gestures", "SP_GESTURES", {})
TEAM_PRONUNCIATION: dict[str, str] = _optional_attr("sp_voice", "PRONUNCIATION_FIXES", {})

# Pause that ends the student's turn. Gigi's Whisper listener only refreshes
# its "speech seen" time once per 2 s audio buffer (WhisperAudioProcessor
# buffer_duration=2.0 in hearing.py), plus transcription time. A pause at or
# below ~2 s therefore stops listening mid-sentence (seen in the laptop test
# with 1.5 s). 3.0 s leaves room for that; Gigi's own default is 3.5 s.
DEFAULT_SILENCE_SECONDS = 3.0


# Gigi's VAD counts an audio chunk as speech when 10% of its frames look like
# speech (webrtcvad mode 2). In the laptop test, room noise passed that test,
# so the listener never saw 3 s of "silence" and every turn ran to the full
# 12 s, and Whisper turned noise into phrases like "Thank you for watching".
# Stricter defaults: the most aggressive VAD mode, and 15% speech frames.
# 30% was tried first, but a short word ("hi", "yes", "left") fills only about
# 20% of a 2 s chunk, so Gigi never heard "Hi Gigi" while asleep. Long noisy
# turns are now ended by EndOfTurnWatch instead of a high threshold.
DEFAULT_VAD_MODE = 3
DEFAULT_SPEECH_THRESHOLD = 0.15


# End a turn once Whisper has produced no new words for this long. Gigi's own
# end-of-turn check relies on VAD silence, which room noise keeps resetting
# (laptop test: most turns still ran the full 12 s after the VAD change).
# New words arrive about every 2 to 3 s while someone keeps talking (2 s audio
# buffers plus transcription), so 3 s without new words means they stopped.
DEFAULT_WORDS_STABLE_SECONDS = 3.0


class EndOfTurnWatch:
    """Ends Gigi's listening once transcribed words stop arriving.

    Wraps ``hearing.transcribe_with_dedup`` for one listen to note when words
    arrive. A background thread then backdates ``hearing.last_vad_speech_time``
    once no new words have come for ``stable_seconds``, which makes Gigi's
    Whisper loop take its normal "silence detected" exit. Everything is
    restored by ``stop()``.
    """

    def __init__(self, hearing: Any, stable_seconds: float, clock: Callable[[], float] = time.time) -> None:
        self.hearing = hearing
        self.stable_seconds = stable_seconds
        self.clock = clock
        self.last_words_at: float | None = None
        self.triggered = False
        self._original: Any = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> "EndOfTurnWatch":
        original = getattr(self.hearing, "transcribe_with_dedup", None)
        if original is None:
            return self
        self._original = original

        def wrapped(*args: Any, **kwargs: Any) -> Any:
            result = original(*args, **kwargs)
            if isinstance(result, str) and result.strip():
                self.last_words_at = self.clock()
            return result

        self.hearing.transcribe_with_dedup = wrapped
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self

    def tick(self) -> bool:
        """Apply the rule once; True when the turn has been ended."""
        if self.last_words_at is None:
            return False
        if self.clock() - self.last_words_at >= self.stable_seconds:
            # Old enough for Gigi's check (silence_duration) to pass.
            self.hearing.last_vad_speech_time = self.clock() - 1000.0
            self.triggered = True
            return True
        return False

    def _run(self) -> None:
        while not self._stop.is_set():
            self.tick()
            self._stop.wait(0.1)

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=1.0)
        if self._original is not None:
            try:
                del self.hearing.transcribe_with_dedup  # back to the class method
            except AttributeError:
                self.hearing.transcribe_with_dedup = self._original


class _NullLogger:
    """Stands in for Gigi's InteractionLogger so no conversation text is saved."""

    def __getattr__(self, name: str) -> Callable[..., None]:
        return lambda *args, **kwargs: None


def apply_pronunciation(text: str, fixes: dict[str, str]) -> str:
    """Replace whole words/phrases (case-insensitive) for text-to-speech only."""
    for written, spoken in sorted(fixes.items(), key=lambda item: -len(item[0])):
        pattern = r"(?<![A-Za-z0-9])" + re.escape(written) + r"(?![A-Za-z0-9])"
        text = re.sub(pattern, spoken, text, flags=re.IGNORECASE)
    return text


def frame_to_parts(frame: dict[str, Any]) -> dict[str, tuple[str, list[str]]]:
    """Convert a contract frame to Gigi's face ``parts_selected`` format."""
    eyes, mouth = frame["eyes"], frame["mouth"]
    return {"Eyes": (eyes[0], [str(eyes[1])]), "Mouth": (mouth[0], [str(mouth[1])])}


class OperatorConsole:
    """Reads one-letter override commands from the terminal in the background.

    ``n`` = treat the reply as the first answer type, ``f`` = fallback,
    ``s`` = skip the step, ``q`` = quit, and a plain Enter = wake Gigi while
    it is asleep. Commands are applied after the current listening window
    ends. Say out loud if you use one in the demo.
    """

    COMMANDS = {"n": "first", "f": "fallback", "s": "skip", "q": "quit"}

    def __init__(self, stream: Any = None) -> None:
        self._queue: "queue.Queue[str]" = queue.Queue()
        self._stream = stream if stream is not None else sys.stdin
        self._thread = threading.Thread(target=self._read, daemon=True)

    def start(self) -> "OperatorConsole":
        self._thread.start()
        print("[Operator] Enter = wake Gigi | n = first answer, f = fallback, s = skip step, q = quit (then Enter)")
        return self

    def _read(self) -> None:
        for line in self._stream:
            text = line.strip().lower()
            command = "wake" if not text else self.COMMANDS.get(text[:1])
            if command:
                self._queue.put(command)

    def poll(self) -> str | None:
        try:
            return self._queue.get_nowait()
        except queue.Empty:
            return None


class SocialPracticeRunner:
    """Runs scenarios on a Gigi robot (or a stand-in with the same methods)."""

    def __init__(
        self,
        robot: Any,
        expressions: dict[str, Any] | None = None,
        face_character: str = FALLBACK_FACE,
        gestures: dict[str, Any] | None = None,
        pronunciation: dict[str, str] | None = None,
        gesture_registry: dict[str, Any] | None = None,
        operator: OperatorConsole | None = None,
        typed_input: Callable[[str], str] | None = None,
        silence_seconds: float = DEFAULT_SILENCE_SECONDS,
        vad_mode: int = DEFAULT_VAD_MODE,
        words_stable_seconds: float | None = DEFAULT_WORDS_STABLE_SECONDS,
        speech_threshold: float = DEFAULT_SPEECH_THRESHOLD,
        log_dir: str | Path | None = None,
        verbose: bool = True,
    ) -> None:
        self.robot = robot
        merged = dict(DEFAULT_EXPRESSIONS)
        merged.update(TEAM_EXPRESSIONS if expressions is None else expressions)
        self.face_character = face_character
        self.expressions = fit_expressions(merged, face_character)
        self.gestures = dict(TEAM_GESTURES if gestures is None else gestures)
        self.pronunciation = dict(TEAM_PRONUNCIATION if pronunciation is None else pronunciation)
        self.gesture_registry = gesture_registry
        self.operator = operator
        self.typed_input = typed_input
        self.silence_seconds = silence_seconds
        self.vad_mode = vad_mode
        self.words_stable_seconds = words_stable_seconds
        self.speech_threshold = speech_threshold
        self.log_dir = Path(log_dir) if log_dir else None
        self.verbose = verbose
        self.quit_requested = False
        self.listen_timings: list[dict[str, Any]] = []

    # --- Setup ---------------------------------------------------------------

    def _print(self, message: str) -> None:
        if self.verbose:
            print(f"[SocialPractice] {message}", flush=True)

    def prepare_robot(self) -> None:
        """Privacy settings, gesture registration and turn-taking timing."""
        robot = self.robot
        # Camera off: no face tracking or emotion classification.
        robot.vision = None
        if getattr(robot, "face", None) is not None:
            robot.face.vision = None
        robot.disable_face_tracking = True
        robot.show_camera_feed = False
        # No voice-print speaker recognition.
        robot.voice_encoder = None
        # Gigi's own InteractionLogger saves every conversation line under
        # data/users/. Keep nothing unless a text log was explicitly requested.
        if self.log_dir is None:
            robot.logger = _NullLogger()
        # End the student's turn after a short pause instead of 3.5 s.
        if getattr(robot, "hearing", None) is not None:
            robot.hearing.silence_duration = self.silence_seconds
            self._tune_vad(robot.hearing)
        self._register_gestures()

    def _tune_vad(self, hearing: Any) -> None:
        """Make Gigi's voice activity detection ignore background noise."""
        if hasattr(hearing, "speech_threshold"):
            hearing.speech_threshold = self.speech_threshold
        if getattr(hearing, "vad", None) is not None:
            try:
                import webrtcvad
                hearing.vad = webrtcvad.Vad(self.vad_mode)
            except Exception as exc:  # Keep Gigi's own VAD if this fails.
                self._print(f"Could not set VAD mode {self.vad_mode} ({exc}); keeping Gigi's default.")

    def _register_gestures(self) -> None:
        registry = self.gesture_registry
        if registry is None:
            try:
                from gigi.expression.gesture_definitions import BASIC_GESTURES
                registry = BASIC_GESTURES
            except ImportError:
                self._print("Gigi gesture registry not available; gestures disabled.")
                self.gestures = {}
                return
        registry.update(self.gestures)
        self.gesture_registry = registry
        if self.gestures:
            self._print(f"Registered {len(self.gestures)} gestures: {', '.join(sorted(self.gestures))}")
        else:
            self._print("No sp_gestures.py yet; Gigi will not move.")

    # --- Expression, speech, movement ------------------------------------------

    def _frames(self, face_name: str | None) -> list[dict[str, Any]]:
        if not face_name:
            return []
        frames = self.expressions.get(face_name)
        if not frames:
            self._print(f"Unknown face '{face_name}', using idle.")
            frames = self.expressions["idle"]
        return frames

    def show_expression(self, face_name: str | None) -> None:
        """Play an expression's frames on the face (main thread)."""
        face = getattr(self.robot, "face", None)
        if face is None:
            return
        for frame in self._frames(face_name):
            try:
                face.generate_face(parts_selected=frame_to_parts(frame), delay=float(frame["seconds"]))
            except (KeyError, ValueError, TypeError) as exc:
                self._print(f"Face frame {frame} failed ({exc}); skipping.")

    def _speaking_eyes(self, face_name: str | None, text: str = "") -> dict[str, Any] | None:
        """Eye frames played while Gigi talks.

        Gigi's face engine plays ``parts`` frames at 0.5 s each alongside the
        lip-sync mouth, one animation name per part. The flat face has an
        "all" eye animation holding every eye frame, so the expression's eye
        movements loop for the whole sentence (about 0.07 s per character) and
        end on its last frame. Other faces hold the last frame's eyes.
        """
        frames = self._frames(face_name)
        if not frames:
            return None
        estimated_seconds = max(1.0, 0.07 * len(text))
        slots = int(estimated_seconds / 0.5) + 1
        loop_sprites = FACE_SPRITES.get(self.face_character, {}).get("Eyes", {}).get("all")
        if loop_sprites and len(frames) > 1:
            cycle = []
            for frame in frames:
                cycle += [str(frame["eyes"][1])] * max(1, round(float(frame["seconds"]) / 0.5))
            sequence = (cycle * (slots // len(cycle) + 1))[:max(slots - len(cycle), 0)] + cycle
            return {"parts": {"Eyes": ("all", sequence)}}
        eyes = frames[-1]["eyes"]
        return {"parts": {"Eyes": (eyes[0], [str(eyes[1])] * slots)}}

    def say(self, text: str, face: str | None = None, gesture: str | None = None) -> None:
        spoken = apply_pronunciation(text, self.pronunciation)
        movement = gesture if gesture and gesture in self.gestures else None
        if gesture and movement is None:
            self._print(f"Gesture '{gesture}' not defined yet; skipping movement.")
        self._print(f"[{face or '-'} | {movement or '-'}] Gigi: {text}")
        self.robot.run_character(
            viseme_data={"text": spoken, "file": None},
            face_data=self._speaking_eyes(face, spoken),
            movement_data=movement,
        )
        self.show_expression(face)

    def move(self, gesture: str) -> None:
        """Run a gesture without speech (e.g. sleep pose), if defined."""
        if gesture in self.gestures:
            self.robot.run_character(movement_data=gesture)

    # --- Listening ----------------------------------------------------------------

    def listen(self, seconds: float, record: bool = True) -> str:
        """Return what the student said within ``seconds`` ('' = silence).

        ``record=False`` (used while Gigi sleeps and listens for a greeting)
        keeps the transcript out of the timing report and the console.
        """
        if self.typed_input is not None:
            try:
                return self.typed_input("You (typed): ").strip()
            except (EOFError, KeyboardInterrupt):
                self.quit_requested = True
                return ""
        robot = self.robot
        hearing = getattr(robot, "hearing", None)
        if hearing is None:
            self._print("No hearing subsystem; treating as silence.")
            return ""
        hearing.texts = []
        # Gigi's listener shows the listening ear itself when it starts.
        started = time.time()
        watch = EndOfTurnWatch(hearing, self.words_stable_seconds).start() if self.words_stable_seconds else None
        try:
            robot.listen_backchannel(timeout=seconds, show_camera_feed=False)
        finally:
            if watch is not None:
                watch.stop()
            if getattr(robot, "face", None) is not None:
                robot.face.feedback_state = None
        waited = time.time() - started
        text = " ".join(t.strip() for t in hearing.texts if t and t.strip()).strip()
        hearing.texts = []
        if record:
            self.listen_timings.append({"limit": seconds, "waited": round(waited, 2), "heard": text})
            self._print(f"Heard ({waited:.1f} s of {seconds:g} s): '{text}'")
        return text

    # --- Scenario loop ------------------------------------------------------------

    def _perform(self, actions: list[sp_flow.Action]) -> tuple[bool, float | None]:
        """Do the say/end actions; return (ended, listen_seconds or None)."""
        for action in actions:
            if action.kind == "say" and action.text:
                if action.matched_type:
                    self._print(f"({action.matched_type})")
                self.say(action.text, action.face, action.gesture)
            elif action.kind == "listen":
                return False, action.listen_seconds
            elif action.kind == "end":
                return True, None
        return False, None

    def play(self, flow: sp_flow.ScenarioFlow) -> list[sp_flow.TurnLog]:
        """Play a scenario to the end (or until the operator quits)."""
        ended, listen_for = self._perform(flow.start())
        while not ended and not self.quit_requested:
            if listen_for is None:
                break
            reply = self.listen(listen_for)
            if self.quit_requested:
                break
            command = self.operator.poll() if self.operator else None
            while command == "wake":  # Enter during a scenario means nothing.
                command = self.operator.poll()
            if command == "quit":
                self.quit_requested = True
                break
            if command == "first":
                actions = flow.force_first_answer()
            elif command == "fallback":
                actions = flow.force_fallback()
            elif command == "skip":
                actions = flow.skip_step()
            else:
                actions = flow.on_reply(reply)
            ended, listen_for = self._perform(actions)
        self._write_log(flow)
        return flow.log

    def run_scenario(self, scenario: dict[str, Any]) -> list[sp_flow.TurnLog]:
        return self.play(sp_flow.ScenarioFlow(scenario))

    def _write_log(self, flow: sp_flow.ScenarioFlow) -> None:
        """Text-only session log, written only when a log_dir was given."""
        if not self.log_dir:
            return
        self.log_dir.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        path = self.log_dir / f"{stamp}_{flow.scenario.get('id', 'scenario')}.json"
        payload = {
            "scenario": flow.scenario.get("id"),
            "turns": [asdict(turn) for turn in flow.log],
            "listen_timings": self.listen_timings,
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        self._print(f"Text log saved: {path}")
