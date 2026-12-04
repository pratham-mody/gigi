# Task: Face and voice (owner: Ishika, branch: `face-voice`)

> **Update Dec 3:** after this checklist, continue with
> `team/tasks/face-voice-flat.md` (the flat, non-humanoid robot face).

You design Gigi's 10 facial expressions using the face images that already
exist in the repository, build a previewer that turns them into GIFs on your
laptop, and prepare pronunciation fixes for Gigi's voice.
**Read `team/CONTRACT.md` section 2 before starting.**

## Files you own (create or edit only these)

- `src/gigi/activities/social_practice/common/sp_expressions.py`
- `src/gigi/activities/social_practice/common/sp_voice.py`
- `tools/sp_preview_faces.py`
- `tests/test_sp_expressions.py`
- `team/previews/faces/` (generated GIFs and PNG; commit them)
- `team/voice_check.md`

## What you need installed

Python 3.10 or newer, plus Pillow: `pip install pillow`
(You do NOT need to install Gigi itself.)

## Deadline

Pull request into `main` by **Friday, December 4, 6 pm**.

---

## How Gigi's face works (background for your AI)

Gigi's face (character `fuzzy`) is built from three horizontal image strips
stacked top to bottom: **Eyes**, **Nose**, **Mouth**. Each strip is a PNG
that is 1280 pixels wide:

```
Assets/face/fuzzy/Eyes/<animation>_slice_<frame>.png
Assets/face/fuzzy/Nose/idle_slice_1.png        (the nose never changes)
Assets/face/fuzzy/Mouth/<animation>_slice_<frame>.png
```

Existing files (these are the ONLY images you may use):

- Eyes: `idle_slice_1`, `blink_slice_1` ... `blink_slice_7` (`4` is fully
  closed), `look_right_slice_10`, `look_right_slice_11`,
  `look_left_slice_12`, `look_left_slice_13`, `look_up_slice_14`,
  `look_down_slice_15`
- Mouth: `idle_slice_1`, `smile_slice_8` (small smile), `smile_slice_9` (big
  smile), `talk_slice_1` ... `talk_slice_4` (do not use; lip sync uses these)
- Nose: `idle_slice_1`

An expression is a short list of frames (see the format in
`team/CONTRACT.md`). Pratham's runner turns your data into calls to Gigi's
face engine; you never call the face engine yourself.

---

## Checklist (do these in order; tick each box when done)

### Wednesday, December 2

- [x] **1. Expression data** `sp_expressions.py`

  Pure data: no imports except `from typing import Dict, List`. One
  top-level variable `EXPRESSIONS` with exactly these 10 keys:
  `idle`, `sleeping`, `happy`, `listening`, `thinking`, `celebrating`,
  `encouraging`, `puzzled`, `understanding`, `nod`.

  Starting design (change it freely after previewing, as long as the format
  rules in the contract hold):

  | Name | Frames (eyes / mouth / seconds) |
  |---|---|
  | `idle` | idle 1 / idle 1 / 1.0 |
  | `sleeping` | blink 4 / idle 1 / 1.0 |
  | `happy` | idle 1 / smile 8 / 1.0 |
  | `listening` | idle 1 / idle 1 / 1.0 |
  | `thinking` | look_up 14 / idle 1 / 0.8, then look_left 12 / idle 1 / 0.8, then look_up 14 / idle 1 / 0.6 |
  | `celebrating` | look_up 14 / smile 9 / 0.4, idle 1 / smile 9 / 0.4, look_up 14 / smile 9 / 0.4, idle 1 / smile 9 / 1.0 |
  | `encouraging` | look_down 15 / smile 8 / 0.5, idle 1 / smile 8 / 1.0 |
  | `puzzled` | look_left 12 / idle 1 / 0.6, look_left 13 / idle 1 / 0.8 |
  | `understanding` | look_down 15 / smile 8 / 0.6, idle 1 / smile 8 / 1.0 |
  | `nod` | look_down 15 / smile 8 / 0.3, idle 1 / smile 8 / 0.3, look_down 15 / smile 8 / 0.3, idle 1 / smile 8 / 0.5 |

  Add a short comment above each expression saying when it is used (copy the
  meaning from the contract).

- [x] **2. Unit test** `tests/test_sp_expressions.py`

  `unittest.TestCase` that loads `sp_expressions.py` **by file path** with
  `importlib.util.spec_from_file_location` (never `import gigi...`), and checks:
  1. The keys of `EXPRESSIONS` are exactly the 10 names above.
  2. Each value is a list of 1 to 8 frames.
  3. Each frame has exactly the keys `eyes`, `mouth`, `seconds`.
  4. `eyes` and `mouth` are 2-item lists of strings, and the file
     `Assets/face/fuzzy/Eyes/<eyes[0]>_slice_<eyes[1]>.png` (and the Mouth
     one) exists. Mouth animation `talk` is not allowed.
  5. `seconds` is a number between 0.1 and 3.0.

  **Check:** `python -m unittest tests.test_sp_expressions -v` passes.

- [x] **3. Face previewer** `tools/sp_preview_faces.py`

  Usage: `python tools/sp_preview_faces.py`

  - Find the repository root from the script location
    (`pathlib.Path(__file__).resolve().parent.parent`).
  - Load `EXPRESSIONS` by file path (same as the test).
  - For each frame, open the Eyes, Nose (`idle_slice_1`) and Mouth images
    with Pillow, convert to RGB, paste them stacked vertically in the order
    Eyes, Nose, Mouth into one image, then resize to 50 percent.
  - Save one animated GIF per expression to
    `team/previews/faces/<name>.gif` (frame durations = `seconds` x 1000 ms;
    make the last frame 1000 ms longer so the GIF pauses before looping;
    `loop=0`).
  - Also save `team/previews/faces/all_expressions.png`: a grid (5 columns, 2
    rows) showing the LAST frame of every expression with its name written
    underneath (Pillow `ImageDraw`, default font is fine).
  - Print the path of every file written.

  **Check:** run it and open the GIFs. Every expression should look like its
  meaning. Adjust frames in `sp_expressions.py` until they do.

### Thursday, December 3

- [x] **4. Commit the GIFs and PNG** in `team/previews/faces/` (the team uses
  them in the slides).
- [x] **5. Voice data** `sp_voice.py`

  Pure data, no imports. One variable:

  ```python
  PRONUNCIATION_FIXES = {
      "Gigi": "Gee-gee",
  }
  ```

  Keys are words exactly as written in the scenario files; values are how to
  spell them so a text-to-speech engine says them correctly. The runner
  replaces whole words only (case-insensitive) right before Gigi speaks; the
  scenario files themselves stay unchanged. Start with likely problems:
  "Gigi", "PM" / "AM" (for example "2 PM" spoken as "2 P M"), "what's up",
  and any names in Khushi's lines. Ask Khushi on Thursday for her unusual
  words.

- [ ] **6. Voice check sheet** `team/voice_check.md`

  A table the team fills in during the Saturday robot session: one row per
  line Gigi says in all three scenarios (copy from Khushi's JSON files on
  Thursday or Friday), with columns `Scenario`, `Step`, `Line`,
  `Sounds right? (yes/no)`, `Fix`. Put the 10 most important lines (greetings,
  names, times) at the top.

### Friday, December 4

- [x] **7. Final pass:** update `sp_voice.py` with Khushi's word list (she
  sends it by Friday noon), re-run the previewer and the test.
- [ ] **8. Pull request** into `main` by 6 pm.

### Saturday and Sunday (group robot session)

- Check every expression on Gigi's real screen with the team. If one looks
  wrong at a distance (for example eyes too subtle), change its frames or
  timing in `sp_expressions.py`; Pratham deploys the change.
- Fill in `team/voice_check.md` while Gigi speaks every line.

---

## Rules

- Do not edit `Assets/face/...` images or any existing Gigi file. Only the
  files listed above.
- Do not add new face names. If a scenario needs a different look, change the
  frames of an existing name, or ask Pratham.
- Keep `sp_expressions.py` and `sp_voice.py` free of imports (other than
  `typing`) so they load on any laptop.
