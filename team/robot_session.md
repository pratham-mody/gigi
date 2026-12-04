# Robot session run sheet (Saturday Dec 5 and Sunday Dec 6)

Goal: by the end of Saturday, all three scenarios run on Gigi end to end, and
the code is frozen (`demo-dec8` tag). Sunday is for full run-throughs only.

Roles during the session:

| Person | Owns | Also |
|---|---|---|
| Pratham | Laptop connected to Gigi; runs every command; deploys fixes | Timekeeper |
| Varuna | Gesture checks; edits `sp_gestures.py` | Films each gesture on a phone |
| Ishika | Face checks; voice sheet; edits `sp_expressions.py`, `sp_voice.py` | Writes the fix log |
| Khushi | Scenario runs; edits scenario JSON phrases | Plays "student" first |

Rule for fixes during the session: the owner edits their own file on their
branch (AI agent or GitHub web editor), pushes, and tells Pratham. Pratham
merges into `main`, pulls on the laptop, and redeploys (block 0, step 6).
Small typo-level fixes can be made by Pratham directly on the laptop and
committed afterwards.

---

## Before Saturday (Friday night, Pratham)

- [ ] All pull requests merged into `main`; `python -m unittest discover -s tests -p "test_sp_*.py"` passes; `python tools/sp_check_matching.py` passes.
- [ ] Laptop has the latest `main` and the Bluetooth bridge works (`docs/BLUETOOTH_SSH_GUIDE.md`).
- [ ] Phone charged for filming; Gigi's battery charged.

## Block 0: setup (20 min, Pratham; everyone else reads their section below)

Commands marked "on Gigi" run in the SSH shell from `~/Code/gigi`. Tests and
`git` commands run on the laptop.

1. **Power:** Gigi on its charger or full battery. Board on a 5V 5A supply if available.
2. **Connect:** `python tools/bt_ssh.py --name gigi-XXX --auto-enable`, then in a second terminal `ssh gigi-bt`.
3. **Calibration** (Gigi will not move without it):
   `ls ~/Code/gigi/motorData_calibrated.json` must exist and contain `"system_calibrated": true`. If not: `cd ~/Code/gigi && gigi calibrate`.
4. **Gigi's code version:** `cd ~/Code/gigi && git log -1 --oneline`. Write it in the fix log.
5. **IR sensor** (skip if not fitted): `sudo i2cdetect -y 3` (also try `1` and `5`) should show `29` (sensor) and `40` (servo board). Then `.venv/bin/pip install vl53l1x` (needs internet once) and `.venv/bin/python tools/sp_robot_check.py sensor`.
6. **Deploy our folder** (from the laptop, repository root):
   `scp -r src/gigi/activities/social_practice gigi-bt:/home/orangepi/Code/gigi/src/gigi/activities/`
   `scp tools/sp_robot_check.py gigi-bt:/home/orangepi/Code/gigi/tools/`
   Flat face (all three are needed, or Gigi falls back to the fuzzy face):
   `scp src/gigi/expression/face_definitions.py gigi-bt:/home/orangepi/Code/gigi/src/gigi/expression/`
   `scp -r Assets/face/flat "Assets/face/flat face."*.png gigi-bt:/home/orangepi/Code/gigi/Assets/face/`
   Easiest on Windows: `team\gigi_robot_session.bat`, option 3, does all of this.
7. **Display for SSH runs:** on Gigi, `systemctl cat gigi-bluetooth.service` and copy its `DISPLAY` / `XAUTHORITY` values, then `export DISPLAY=:0` (and `XAUTHORITY=...` if listed) in the SSH shell. Alternative: launch from the Gigi Web App.
8. **Smoke test:** `cd ~/Code/gigi && .venv/bin/python src/gigi/activities/social_practice/social_practice.py --keyboard-only --scenario s1`. Press Enter; Gigi should wake, turn and talk. Press `q` then Enter to stop.

## Block 1: gestures (30 min, Varuna)

`.venv/bin/python tools/sp_robot_check.py gestures`

For each gesture, check in this order and log anything wrong:

1. **Direction:** `sp_wave` raises the RIGHT arm UP; `sp_thinking_look` turns the head to Gigi's LEFT. Wrong? Flip the constant at the top of `sp_gestures.py` (never individual numbers).
2. **Size:** too small to notice or too big? Change the amounts (limits: shoulders 0.6, neck/torso 0.5).
3. **Speed:** anything sudden? Spread the times out.
4. **Strain:** a servo buzzing or straining? Reduce that amount.

Run `python -m unittest tests.test_sp_gestures` after every change, push, redeploy, recheck.

## Block 2: faces (20 min, Ishika)

`.venv/bin/python tools/sp_robot_check.py faces`

> **Speaker silent or "Device or resource busy" in the output?** Gigi's idle
> "alive mode" is holding the speaker. The session menu pauses it before every
> test (`tools/sp_pause_alive.py`). By hand: `.venv/bin/python tools/sp_pause_alive.py`
> on Gigi; resume it after the session with `--wake`.

The terminal should print `[SocialPractice] Face: flat` when the activity
starts. If it says `fuzzy`, the flat face files did not reach Gigi: redeploy.

Stand about 1 m away (where a student sits). Each face should be readable at
that distance. If one is too subtle (for example `puzzled`), change its frames
or make it last longer.

## Block 3: voice (20 min, Ishika and Khushi)

`.venv/bin/python tools/sp_robot_check.py lines`

Fill `team/voice_check.md` for every line. Mispronounced word? Add it to
`PRONUNCIATION_FIXES` in `sp_voice.py`. Line too long or awkward? Khushi
shortens it in the scenario file.

## Block 4: scenarios (60 min, Khushi leads)

For each scenario, three runs with different "students" (Khushi, Varuna,
Ishika), with text logs on:

`.venv/bin/python src/gigi/activities/social_practice/social_practice.py --keyboard-only --scenario s1 --log ~/sp_logs`

Each run, try: one perfect answer, one short answer, one silence, one
off-topic answer. After each run, open the newest file in `~/sp_logs` and look
at the `turns`:

- A reasonable reply that got `FALLBACK`? Add its words to `match_any` and add
  it to `tests_sN.json`.
- A reply that matched the wrong type? Reorder the answers or add `match_none`.
- Run `python tools/sp_check_matching.py` after edits.

Then the same for `s2` and `s3`.

Delete `~/sp_logs` at the end of the day (it contains what people said).

## Block 5: the full session (20 min)

`.venv/bin/python src/gigi/activities/social_practice/social_practice.py`

1. Wake by saying "Hi Gigi" (and with the IR sensor if fitted, by walking up).
2. Choose a scenario by voice, finish it, choose another, then say "no".
3. Gigi says goodbye and goes back to sleep.
4. Repeat once with `--keyboard-only` (the demo-day backup).

## End of Saturday

- [ ] All fixes merged into `main`, tests pass, deployed.
- [ ] Tag: `git tag demo-dec8 && git push origin demo-dec8`.
- [ ] Decide the demo-day wake mode (auto with voice, or `--keyboard-only`).
- [ ] Decide who plays the student in the demo, and which scenario(s) to show.

## Sunday

Full run-throughs of the demo exactly as it will be shown, with the slides.
Only fix real bugs. Record the backup video on Monday at the latest.

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| Gigi doesn't move at all | Not calibrated (movement lockout) | Block 0 step 3 |
| A gesture prints "not defined yet" | `sp_gestures.py` not deployed or name typo | Redeploy; check the name in the contract |
| No face on Gigi's screen from SSH | `DISPLAY` not set | Block 0 step 7, or use the Web App |
| No sound | Wrong audio output | Check the service's audio variables (Block 0 step 7) |
| Gigi cuts students off | End-of-turn pause too short | Add `--silence 3.5` |
| Gigi waits long after students finish | Pause too long, or noisy room | Try `--silence 2.5`; use `--keyboard-only` in noise |
| Gigi wakes up by itself | Room noise heard as "hi" | Use `--keyboard-only` |
| Bluetooth SSH drops | Bridge closed | Re-run the bridge command; reconnect |
| IR sensor "not available" | Library missing, wrong bus, wiring | Block 0 step 5; Gigi still wakes by voice or Enter |

## Fix log

| Time | Who | What was wrong | Fix | Deployed? |
|---|---|---|---|---|
| | | | | |
