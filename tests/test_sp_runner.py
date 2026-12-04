"""Tests for the Social Practice robot runner, using a stand-in robot.

The stand-in records every call the runner makes (speech, face frames,
gestures, listening), so the runner logic is tested without hardware or a
Gigi install.
"""

import copy
import io
import sys
import tempfile
import unittest
from pathlib import Path

COMMON_DIR = (
    Path(__file__).resolve().parent.parent
    / "src" / "gigi" / "activities" / "social_practice" / "common"
)
sys.path.insert(0, str(COMMON_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import sp_runner  # noqa: E402
from test_sp_flow import SCENARIO  # noqa: E402


class FakeFace:
    def __init__(self):
        self.frames = []
        self.feedback_states = []
        self._feedback = None
        self.vision = "camera"

    @property
    def feedback_state(self):
        return self._feedback

    @feedback_state.setter
    def feedback_state(self, value):
        self._feedback = value
        self.feedback_states.append(value)

    def generate_face(self, parts_selected, delay=0.5, **kwargs):
        self.frames.append((parts_selected, delay))


class FakeHearing:
    def __init__(self):
        self.texts = []
        self.silence_duration = 3.5
        self.speech_threshold = 0.10
        self.vad = None


class FakeRobot:
    """Records calls in self.calls; replies come from self.replies."""

    def __init__(self, replies):
        self.face = FakeFace()
        self.hearing = FakeHearing()
        self.vision = "camera"
        self.voice_encoder = "encoder"
        self.replies = list(replies)
        self.calls = []

    def run_character(self, viseme_data=None, face_data=None, movement_data=None, **kwargs):
        self.calls.append(("run", viseme_data["text"] if viseme_data else None, face_data, movement_data))

    def listen_backchannel(self, timeout=15, show_camera_feed=True):
        self.calls.append(("listen", timeout, show_camera_feed))
        reply = self.replies.pop(0) if self.replies else ""
        self.hearing.texts = [reply] if reply else []


GESTURES = {"sp_wave": [{"time": 1.0, "motors": {"right_shoulder": 0.5}}],
            "sp_shrug": [{"time": 0.5, "motors": {"right_shoulder": 0.3}}]}


def make_runner(robot, **kwargs):
    registry = {"home": []}
    options = dict(expressions={}, gestures=GESTURES, pronunciation={"Gigi": "Gee-gee"},
                   gesture_registry=registry, verbose=False)
    options.update(kwargs)
    runner = sp_runner.SocialPracticeRunner(robot, **options)
    runner.prepare_robot()
    return runner, registry


class PrepareTests(unittest.TestCase):
    def test_privacy_and_timing_settings(self):
        robot = FakeRobot([])
        runner, registry = make_runner(robot)
        self.assertIsNone(robot.vision)
        self.assertIsNone(robot.face.vision)
        self.assertIsNone(robot.voice_encoder)
        self.assertTrue(robot.disable_face_tracking)
        self.assertEqual(robot.hearing.silence_duration, sp_runner.DEFAULT_SILENCE_SECONDS)
        self.assertEqual(robot.hearing.speech_threshold, 0.15)
        self.assertIn("sp_wave", registry)
        self.assertIn("home", registry)
        # Gigi's conversation logger is replaced by a no-op unless logging was asked for.
        self.assertIsNone(robot.logger.log_conversation("User", "secret"))
        robot2 = FakeRobot([])
        robot2.logger = "real"
        make_runner(robot2, log_dir="/tmp/sp_logs_test")
        self.assertEqual(robot2.logger, "real")

    def test_default_expressions_cover_contract_names(self):
        names = {"idle", "sleeping", "happy", "listening", "thinking", "celebrating",
                 "encouraging", "puzzled", "understanding", "nod"}
        self.assertEqual(set(sp_runner.DEFAULT_EXPRESSIONS), names)


class FaceCharacterTests(unittest.TestCase):
    def test_flat_only_when_every_sprite_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            assets = Path(tmp)
            files = sp_runner.face_files("flat", assets)
            for path in files[:-1]:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"png")
            self.assertEqual(sp_runner.choose_face_character(assets), "fuzzy")
            files[-1].parent.mkdir(parents=True, exist_ok=True)
            files[-1].write_bytes(b"png")
            self.assertEqual(sp_runner.choose_face_character(assets), "flat")

    def test_flat_needs_full_frames_too(self):
        names = [p.name for p in sp_runner.face_files("flat", Path("A"))]
        self.assertIn("flat face.001.png", names)
        self.assertIn("flat face.017.png", names)

    def test_repo_flat_face_is_robot_ready(self):
        """The engine re-cuts slices from full frames; they must match the slices."""
        import math
        from PIL import Image
        assets = COMMON_DIR.parents[4] / "Assets"
        missing = [str(p) for p in sp_runner.face_files("flat", assets) if not p.exists()]
        self.assertEqual(missing, [], "run tools/sp_build_flat_frames.py")
        bounds = {"Eyes": (0, 0.41), "Nose": (0.41, 0.65), "Mouth": (0.65, 1)}
        for part, animations in sp_runner.FACE_SPRITES["flat"].items():
            top, bottom = bounds[part]
            for animation, frames in animations.items():
                for n in frames:
                    full = Image.open(assets / "face" / f"flat face.{int(n):03}.png").convert("RGB")
                    w, h = full.size
                    cut = full.crop((0, math.floor(h * top), w, math.floor(h * bottom)))
                    sprite = Image.open(assets / "face" / "flat" / part / f"{animation}_slice_{n}.png").convert("RGB")
                    self.assertEqual(cut.tobytes(), sprite.tobytes(), f"{part} {animation} {n}")

    def test_fit_expressions_replaces_unknown_sprites(self):
        expressions = {"happy": [{"eyes": ["happy", "16"], "mouth": ["smile", "8"], "seconds": 1.0}]}
        on_fuzzy = sp_runner.fit_expressions(expressions, "fuzzy")
        self.assertEqual(on_fuzzy["happy"][0]["eyes"], ["idle", "1"])
        self.assertEqual(on_fuzzy["happy"][0]["mouth"], ["smile", "8"])
        on_flat = sp_runner.fit_expressions(expressions, "flat")
        self.assertEqual(on_flat["happy"][0]["eyes"], ["happy", "16"])

    def test_sprite_lists_match_gigi_face_definitions(self):
        import ast
        source = (COMMON_DIR.parents[2] / "expression" / "face_definitions.py").read_text()
        tree = ast.parse(source)
        characters = None
        for node in tree.body:
            if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "CHARACTERS":
                characters = node.value
        self.assertIsNotNone(characters)
        safe = {"list": list, "range": range}
        defs = eval(compile(ast.Expression(characters), "face_definitions", "eval"), safe)  # noqa: S307
        for name in ("fuzzy", "flat"):
            expected = {
                part: {anim: [str(f) for f in frames] for anim, frames in seq}
                for part, seq in defs[name]["part_sequence"].items()
            }
            self.assertEqual(expected, sp_runner.FACE_SPRITES[name], name)


class EndOfTurnWatchTests(unittest.TestCase):
    def test_ends_turn_after_words_stop(self):
        class Hearing:
            last_vad_speech_time = None

            def transcribe_with_dedup(self, audio, language="en"):
                return audio

        hearing = Hearing()
        now = [100.0]
        watch = sp_runner.EndOfTurnWatch(hearing, 3.0, clock=lambda: now[0])
        watch.start()
        self.assertFalse(watch.tick())                      # no words yet: keep listening
        hearing.transcribe_with_dedup("")                   # noise: no words
        self.assertIsNone(watch.last_words_at)
        hearing.transcribe_with_dedup("my name is")
        now[0] = 102.0
        self.assertFalse(watch.tick())                      # still talking
        hearing.transcribe_with_dedup("Pratham")
        now[0] = 104.9
        self.assertFalse(watch.tick())
        now[0] = 105.1
        self.assertTrue(watch.tick())                       # 3 s without new words
        self.assertLess(hearing.last_vad_speech_time, 0)
        watch.stop()
        self.assertNotIn("transcribe_with_dedup", vars(hearing))  # wrapper removed

    def test_no_transcriber_is_harmless(self):
        watch = sp_runner.EndOfTurnWatch(object(), 3.0).start()
        self.assertFalse(watch.tick())
        watch.stop()


class HelperTests(unittest.TestCase):
    def test_pronunciation_whole_words_only(self):
        fixes = {"Gigi": "Gee-gee", "PM": "P M"}
        self.assertEqual(sp_runner.apply_pronunciation("Hi, I'm Gigi! See you at 2 PM.", fixes),
                         "Hi, I'm Gee-gee! See you at 2 P M.")
        self.assertEqual(sp_runner.apply_pronunciation("Gigis pm", {"Gigi": "X"}), "Gigis pm")

    def test_frame_to_parts(self):
        parts = sp_runner.frame_to_parts({"eyes": ["blink", "4"], "mouth": ["smile", 8], "seconds": 1})
        self.assertEqual(parts, {"Eyes": ("blink", ["4"]), "Mouth": ("smile", ["8"])})


class PlayTests(unittest.TestCase):
    def test_full_scenario_calls(self):
        robot = FakeRobot(["Hi I'm Alex, nice to meet you", "two pm"])
        runner, _ = make_runner(robot)
        log = runner.run_scenario(copy.deepcopy(SCENARIO))
        spoken = [c[1] for c in robot.calls if c[0] == "run"]
        self.assertEqual(spoken[:3], ["Let's practice.", "This is a talk step.", "What's your name?"])
        self.assertIn("Nice to meet you too, Alex!", spoken)
        self.assertIn("See you at 2 PM, Alex!", spoken)
        # Gesture passed through only when defined.
        first = robot.calls[0]
        self.assertEqual(first[3], "sp_wave")
        # Listening uses the step's seconds and never the camera feed.
        listens = [c for c in robot.calls if c[0] == "listen"]
        self.assertEqual([c[1] for c in listens], [12.0, 10.0])
        self.assertTrue(all(c[2] is False for c in listens))
        self.assertIn(None, robot.face.feedback_states)  # ear cleared after listening
        self.assertEqual([t.result for t in log], ["full_intro", "has_time"])

    def test_speaking_eyes_and_reaction_face(self):
        robot = FakeRobot([])
        runner, _ = make_runner(robot)
        runner.say("Great job!", face="celebrating", gesture=None)
        _, text, face_data, movement = robot.calls[-1]
        eyes = face_data["parts"]["Eyes"]
        self.assertEqual(eyes[0], "idle")
        self.assertTrue(len(eyes[1]) >= 3 and set(eyes[1]) == {"1"})  # held during speech
        self.assertIsNone(movement)
        self.assertEqual(len(robot.face.frames), len(sp_runner.DEFAULT_EXPRESSIONS["celebrating"]))

    def test_flat_face_loops_eye_movements_while_talking(self):
        robot = FakeRobot([])
        faces = {"thinking": [
            {"eyes": ["look_left", "12"], "mouth": ["idle", "1"], "seconds": 0.5},
            {"eyes": ["look_up", "14"], "mouth": ["idle", "1"], "seconds": 1.0},
        ]}
        runner, _ = make_runner(robot, expressions=faces, face_character="flat")
        runner.say("Hmm, let me think about that for a moment, okay?", face="thinking")
        eyes = robot.calls[-1][2]["parts"]["Eyes"]
        self.assertEqual(eyes[0], "all")
        self.assertEqual(set(eyes[1]), {"12", "14"})       # both movements appear
        self.assertEqual(eyes[1][-3:], ["12", "14", "14"])  # ends on the expression's last frame

    def test_unknown_gesture_and_face_do_not_crash(self):
        robot = FakeRobot([])
        runner, _ = make_runner(robot)
        runner.say("Hello Gigi", face="not_a_face", gesture="sp_not_defined")
        _, text, _, movement = robot.calls[-1]
        self.assertEqual(text, "Hello Gee-gee")
        self.assertIsNone(movement)

    def test_silence_then_fallbacks(self):
        robot = FakeRobot(["", "", "sorry what", "sorry what", "sorry what"])
        runner, _ = make_runner(robot)
        runner.run_scenario(copy.deepcopy(SCENARIO))
        spoken = [c[1] for c in robot.calls if c[0] == "run"]
        self.assertIn("No rush!", spoken)
        self.assertIn("Example: I'm Alex. Let's go on.", spoken)

    def test_typed_input_mode(self):
        robot = FakeRobot([])
        replies = iter(["Alex", "3 pm"])
        runner, _ = make_runner(robot, typed_input=lambda prompt: next(replies))
        log = runner.run_scenario(copy.deepcopy(SCENARIO))
        self.assertEqual([t.result for t in log], ["name_only", "has_time"])
        self.assertFalse(any(c[0] == "listen" for c in robot.calls))

    def test_operator_override_and_quit(self):
        robot = FakeRobot(["mumble", "mumble"])
        console = sp_runner.OperatorConsole(stream=io.StringIO(""))
        console._queue.put("first")
        runner, _ = make_runner(robot, operator=console)
        log = runner.run_scenario(copy.deepcopy(SCENARIO))
        self.assertEqual(log[0].result, "full_intro")

        robot2 = FakeRobot(["mumble"])
        console2 = sp_runner.OperatorConsole(stream=io.StringIO(""))
        console2._queue.put("quit")
        runner2, _ = make_runner(robot2, operator=console2)
        runner2.run_scenario(copy.deepcopy(SCENARIO))
        self.assertTrue(runner2.quit_requested)

    def test_text_log_written_only_when_requested(self):
        with tempfile.TemporaryDirectory() as tmp:
            robot = FakeRobot(["Alex", "2 pm"])
            runner, _ = make_runner(robot, log_dir=tmp)
            runner.run_scenario(copy.deepcopy(SCENARIO))
            files = list(Path(tmp).glob("*.json"))
            self.assertEqual(len(files), 1)
            self.assertIn("listen_timings", files[0].read_text())


if __name__ == "__main__":
    unittest.main()
