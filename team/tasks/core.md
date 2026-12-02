# Task: Core (owner: Pratham, branch: `core`)

You build the parts that connect everything: answer matching, the scenario
state machine, a text simulator for Khushi, the robot runner, the IR sensor,
and the entry point. You also merge everyone's pull requests and deploy to
Gigi. **Read `team/CONTRACT.md` in full first; your code must accept exactly
the formats defined there.**

## Files you own

- `src/gigi/activities/social_practice/__init__.py` (empty)
- `src/gigi/activities/social_practice/social_practice.py` (entry point)
- `src/gigi/activities/social_practice/common/__init__.py` (empty)
- `src/gigi/activities/social_practice/common/sp_matcher.py`
- `src/gigi/activities/social_practice/common/sp_flow.py`
- `src/gigi/activities/social_practice/common/sp_runner.py`
- `src/gigi/activities/social_practice/common/sp_proximity.py`
- `tools/sp_chat_sim.py`, `tools/sp_check_matching.py`, `tools/sp_try_runner.py`,
  `tools/sp_setup_windows.py`, `tools/sp_robot_check.py`
- `tests/test_sp_matcher.py`, `tests/test_sp_flow.py`
- `.github/workflows/team-checks.yml` (fast CI for our files; Gigi's own CI
  workflow currently fails on Ubuntu 24.04 at `libgl1-mesa-glx`, unrelated to us)
- `team/` docs (`README.md`, `CONTRACT.md`, `tasks/`, `reference/`,
  `robot_session.md`), `AGENTS.md`, `CLAUDE.md`,
  `.github/copilot-instructions.md`

Do not edit existing Gigi files. Everything here is additive, which keeps the
fork easy to update from `gogordon-iu/gigi`.

## Constraints

- No new dependencies in `pyproject.toml`. Fuzzy matching uses the standard
  library (`difflib`); the IR sensor library is installed on the robot only
  and imported inside `try/except`.
- `sp_matcher.py` and `sp_flow.py` must not import `gigi` (they run in the
  simulator on any laptop and in CI).
- Data files from teammates (`sp_expressions.py`, `sp_gestures.py`,
  `sp_voice.py`) are imported normally inside the package at runtime, and by
  file path in tools.

---

## Tuesday night, December 1 (setup)

- [ ] Fork `gogordon-iu/gigi` to `pratham-mody/gigi`.
- [ ] Commit the team files (`AGENTS.md`, `CLAUDE.md`,
  `.github/copilot-instructions.md`, `team/`) to `main`.
- [ ] Create branches `core`, `scenarios`, `face-voice`, `gestures` from `main`.
- [ ] Add Khushi, Ishika and Varuna as collaborators (Settings >
  Collaborators). Enable Actions on the fork (Actions tab > enable) so CI runs
  on pull requests.
- [ ] Protect `main` lightly: Settings > Branches > require a pull request
  before merging (so nobody pushes to `main` by accident).
- [ ] Send the group the repo link and `team/README.md`.

## Wednesday, December 2 (laptop only)

- [x] **1. Package skeleton.** The two empty `__init__.py` files and a
  placeholder `social_practice.py` with a `main()` and
  `if __name__ == "__main__": main()`. Do not add the activity to
  `gigi/activities/__init__.py`.

- [x] **2. `sp_matcher.py`** (no `gigi` imports)
  - `normalize(text) -> str`: lowercase; remove apostrophes first (`i'm` to
    `im`), then replace other punctuation with spaces; number words to digits
    (`one` ... `twelve`, `thirty`, `fifteen`, so `two thirty pm` becomes
    `2 30 pm`); collapse spaces.
  - `word_count(text) -> int` on the normalized text.
  - `phrase_in(phrase, text) -> bool`: phrases of 4 characters or fewer
    must match as whole words (`im` must not match `swim`); longer phrases
    match as a substring, or fuzzily: slide a window of the same number of
    words over the text and accept if `difflib.SequenceMatcher(None, phrase,
    window).ratio() >= 0.85`.
  - `classify(step: dict, raw_text: str) -> dict | None`: returns the first
    answer in `step["answers"]` whose rules all pass (`match_any` (empty =
    pass), `match_all`, `match_none`, `min_words`, `max_words`), else `None`.
  - `extract_slot(slot: str, raw_text: str) -> str | None`:
    - `name`: after `my name is`, `im`, `i am`, `call me`, `this is`, `its`;
      or the whole reply if it is 1 to 2 words. Accept only alphabetic words
      of 2 to 15 letters that are not in a stop list (`hi`, `hello`, `hey`,
      `yes`, `no`, `nice`, `to`, `meet`, `you`, `what`, `sorry`, `the` ...).
      Return Title Case, or `None` when unsure. Unsure is fine: the runner
      then uses `say_without_slot`.
    - `day`: weekday names, `tomorrow`, `today`, `this weekend`,
      `next week`, returned in Title Case.
    - `time`: `(\d{1,2})( \d{2})? ?(am|pm)` to `2 PM` / `2:30 PM`; also `noon`,
      `morning`, `afternoon`, `evening`.
    - `place`: words after `at the` / `in the` (up to 4 words).

- [x] **3. `sp_flow.py`** (no `gigi` imports): the scenario state machine
  shared by the simulator and the robot runner, so both behave identically.
  - `@dataclass Action`: `kind` (`"say"`, `"listen"`, `"end"`), `text`,
    `face`, `gesture`, `listen_seconds`, `matched_type` (for logs).
  - `class ScenarioFlow(scenario: dict)` with `start()`, `on_reply(text)`,
    `on_silence()`; each returns a list of `Action`.
  - Talk step: say (`explain` as a second say with `face` unchanged and
    `gesture` None), then continue to `next` automatically.
  - Listen step: say, then `Action("listen", listen_seconds=step.get(
    "listen_seconds", 8))`.
  - `on_reply`: if `save_as`, try `extract_slot` and store it (do not
    overwrite a stored value with `None`). Classify; matched answer: say
    reaction (+ explain), go to `next`; no match: fallback, count a retry;
    when retries reach `max_retries`, use `after_max_retries` instead.
  - `on_silence`: first silence on a step says `silence` and listens again;
    a second silence on the same step counts as a fallback.
  - Placeholders: fill `{name}` etc. from stored slots; if any placeholder in
    a text is missing, use `say_without_slot` instead.
  - `END`: return `Action("end")`.

- [x] **4. `tools/sp_chat_sim.py`**: `python tools/sp_chat_sim.py
  s1_meeting_someone`. Loads the scenario JSON by path, drives
  `ScenarioFlow`, prints `[face | gesture] Gigi: text`, reads `You: ` input
  (empty line = silence, `/quit` exits), and prints `(matched: <type>)` or
  `(fallback)` after each reply. Import `sp_matcher` / `sp_flow` by file path.

- [x] **5. `tools/sp_check_matching.py`**: runs every `tests_*.json` against
  `classify`, prints `PASS` / `FAIL step: "reply" expected X got Y`, a summary,
  and exits 1 on any failure.

- [x] **6. Tests** `tests/test_sp_matcher.py`, `tests/test_sp_flow.py`:
  normalization, the `not bad` / `not sure` traps, short-phrase word
  boundaries, slot extraction, retry and silence behavior, placeholder
  fallback. Use a small inline scenario dict, not Khushi's files.

- [ ] **7. Merge `core` into `main`** (pull request, CI green) by Wednesday
  night and tell Khushi the simulator is ready.

## Thursday, December 3 (laptop, then robot if possible)

- [x] **8. `sp_runner.py`**: plays a `ScenarioFlow` on the robot. Test on your
  laptop first with `GIGI_IS_ROBOT=false` (webcam mic and speakers; servos
  are simulated). Facts from the Gigi codebase you will need:

  - Construct: `from gigi.core.robot import GigiRobot` then
    `robot = GigiRobot(character_name="fuzzy", wakeup=True,
    activity="Social_Practice", full_screen=True)` (`core/robot.py` line ~150).
  - **Privacy: disable the camera.** `listen_backchannel` starts vision if
    `robot.vision` exists (`core/robot.py` ~line 760), and vision includes
    face tracking and emotion classification, which our ethics statement
    says we do not use. After construction set `robot.vision = None` and
    `robot.face.vision = None`, then confirm nothing crashes. Also set
    `robot.voice_encoder = None` so `_speaker_recognition_worker`
    (`core/robot.py` ~1108) exits early (it returns when there is no
    encoder, line ~1133) and no voice prints are computed.
  - **Gestures:** `from gigi.expression.gesture_definitions import
    BASIC_GESTURES` then `BASIC_GESTURES.update(SP_GESTURES)` at startup.
    `Movement.movement_thread` looks up string names in `BASIC_GESTURES`
    (`expression/movement.py` ~656). If the robot is uncalibrated, movement
    is silently blocked (Movement lockout); check
    `motorData_calibrated.json` has `"system_calibrated": true`.
  - **Expressions:** convert each frame `{"eyes": [a, f], "mouth": [b, g],
    "seconds": s}` to `{"Eyes": (a, [f]), "Mouth": (b, [g])}` and call
    `robot.face.generate_face(parts_selected=..., delay=s)` once per frame
    (`expression/face_display.py` ~869). Play the expression right before
    speaking; speaking itself uses lip sync.
  - **Speaking:** apply `PRONUNCIATION_FIXES` from `sp_voice.py` (whole
    words, case-insensitive), then `robot.run_character(viseme_data={"text":
    text, "file": None}, movement_data=gesture_name_or_None)` (`core/robot.py`
    ~325). This blocks until speech and the gesture thread finish.
  - **Listening:** `robot.hearing.texts = []`,
    `robot.face.feedback_state = "listening"`,
    `robot.disable_face_tracking = True`,
    `robot.listen_backchannel(timeout=listen_seconds, show_camera_feed=False)`,
    then `robot.face.feedback_state = None` and
    `text = " ".join(robot.hearing.texts).strip()`. Empty text means silence.
  - **Measure turn-taking:** does `listen_backchannel` return when the
    student stops talking, or always after the full timeout? (It uses a timer;
    `perception/hearing.py` has `SILENCE_DURATION = 3.5`.) If it always waits
    the full timeout, use the hearing thread with your own stop event set
    about 1.2 s after the first non-empty transcript (see
    `Hearing.hearing_fluid_thread` / `listen_fluid`, `hearing.py` ~1581).
    A student should not wait more than about 2 s after answering.
  - **Keyboard override:** a background thread reading the SSH terminal:
    `n` = treat as the first answer type, `f` = fallback, `s` = skip to the
    next step, `q` = quit. If used during the demo, say so out loud.
  - **Logs:** text only (Gigi's `InteractionLogger` logs conversation text;
    confirm no audio or video is saved).

- [ ] **9. Run Scenario 1 end to end on your laptop** with Khushi's file.

## Friday, December 4

- [x] **10. `sp_proximity.py`**: VL53L1X on the same I2C bus as the PCA9685
  (Gigi uses `/dev/i2c-3`; check with `sudo i2cdetect -y 3`: expect `0x29`
  for the sensor and `0x40` for the servo board). Library: `pip install
  vl53l1x` in the robot's `.venv` (needs internet on the robot once: Ethernet
  or phone hotspot). API: `Proximity.available`,
  `distance_mm() -> int | None`, `wait_until_closer_than(mm=1200,
  timeout=None) -> bool`, `wait_until_farther_than(mm=2000, seconds=20)`.
  Wrap everything in `try/except`; if the sensor or library is missing,
  `available = False` and the entry point falls back to "say hi or press
  Enter to start". Never crash the activity because of the sensor.

- [x] **11. `social_practice.py` entry point**
  - Args: `--scenario <id>` (skip the menu), `--no-proximity`.
  - Startup: robot, disable vision, register gestures, `sleeping` face,
    `sp_sleep_pose`.
  - Loop: wait for a student (IR under 1.2 m, or fallback) >
    `sp_turn_to_student` + `happy` + "Hi! I'm Gigi. Want to practice? We can
    practice meeting someone new, asking for help, or making plans. Which
    one?" > listen and map keywords (`meet`, `new`, `hello` > s1; `help`,
    `directions`, `library` > s2; `plan`, `plans`, `coffee`, `weekend` > s3)
    > run the scenario > "Want to try another one, or are you done for
    now?" > another scenario, or goodbye (`sp_wave_goodbye`) and back to
    sleep after the student walks away (IR over 2 m for 20 s).
  - Must work with `gigi run social_practice` (Gigi's launcher discovers
    `social_practice.py` automatically; helpers in `common/` are excluded)
    and from the Gigi Web App's activity list.

- [ ] **12. Merge pull requests** in this order, each with CI green and its
  own test run locally: `gestures`, `face-voice`, `scenarios`. Then update
  `core` from `main` and run
  `python -m unittest discover -s tests -p "test_sp_*.py" -v` and
  `python tools/sp_check_matching.py`. Fix anything broken, then merge `core`.

- [ ] **13. Deploy to Gigi over Bluetooth**
  - Bridge: `python tools/bt_ssh.py --name gigi-XXX` (see
    `docs/BLUETOOTH_SSH_GUIDE.md`), `~/.ssh/config` entry `gigi-bt` (127.0.0.1, port
    2222, user `orangepi`).
  - Set up an SSH key once so copies don't prompt: `ssh-keygen`, then append
    your public key to `/home/orangepi/.ssh/authorized_keys` on Gigi.
  - Copy only our folder (small, fast, does not touch the robot's other code):
    `scp -r src/gigi/activities/social_practice gigi-bt:/home/orangepi/Code/gigi/src/gigi/activities/`
    Do NOT use `tools/sync_to_robot.py` (it copies all of `src/` and `Setup/`,
    restarts `gigi-bluetooth.service`, and assumes port 22).
  - On Gigi: `cd ~/Code/gigi && git log -1` to see which version the robot
    runs; if older than our fork, confirm the APIs above exist there.
  - Run it: easiest from the Gigi Web App activity list (the daemon already
    has the right display and audio environment). From SSH you need the same
    environment as the service: check `systemctl cat gigi-bluetooth.service`
    for `DISPLAY` / `XAUTHORITY` / audio variables.
  - Calibration: if `motorData_calibrated.json` is missing or uncalibrated,
    run `gigi calibrate` tonight, not Saturday.

- [x] **14. Write `team/robot_session.md`**: the Saturday run sheet (who does
  what, in what order, and how to log fixes).

## Saturday, December 5 (group on Gigi)

1. Gestures with Varuna: run each `sp_*` gesture alone; fix direction
   constants first, then sizes and speeds.
2. Faces with Ishika: each expression on the real screen.
3. Scenarios with Khushi: each scenario 3 times with different people;
   add phrases for every misheard reply (log the real transcripts).
4. Voice sheet: fill `team/voice_check.md`.
5. End of day: **feature freeze**, merge everything, deploy, tag `demo-dec8`.

## Sunday, December 6

Full run-throughs, last fixes only. Set the activity to auto-start (or be
one tap away in the Web App). Mon Dec 7: rehearsal and backup video.
