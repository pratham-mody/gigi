# Task: Gestures (owner: Varuna, branch: `gestures`)

You design Gigi's 12 servo gestures as data, build a previewer that animates
them as a stick figure on your laptop, and write a safety test. On Saturday
you tune them on the real robot. **Read `team/CONTRACT.md` section 3 before
starting.**

## Files you own (create or edit only these)

- `src/gigi/activities/social_practice/common/sp_gestures.py`
- `tools/sp_preview_gestures.py`
- `tests/test_sp_gestures.py`
- `team/previews/gestures/` (generated GIFs; commit them)

## What you need installed

Python 3.10 or newer, plus: `pip install matplotlib pillow`
(You do NOT need to install Gigi itself.)

## Deadline

Pull request into `main` by **Friday, December 4, 6 pm**.

---

## How Gigi's servos work (background for your AI)

Gigi has 4 servos, each controlled with a number from -1.0 to 1.0
(0.0 = center):

| Motor name | Moves | Direction (from Gigi's existing code, confirm Saturday) |
|---|---|---|
| `neck` | head pans left/right | positive = Gigi looks to its left |
| `torso` | body pans left/right | assumed positive = turns to its left |
| `right_shoulder` | right arm up/down | positive = up |
| `left_shoulder` | left arm up/down | NEGATIVE = up (mirrored) |

There are no elbows and the head cannot tilt.

A gesture is a list of keyframes. `time` is seconds since the gesture started
(cumulative). Gigi's movement engine smoothly moves each listed motor from
where it is to the new value, arriving at that time. Motors not listed in a
keyframe stay where they are. Example from Gigi's own code
(`src/gigi/expression/gesture_definitions.py`, read-only for you):

```python
BASIC_GESTURES["look_from_side_to_side"] = [
    {"time": 1.0, "motors": {"neck": -0.8}},
    {"time": 2.0, "motors": {"neck": 0.8}},
    {"time": 3.0, "motors": {"neck": 0.0}},
]
```

Pratham's runner adds your `SP_GESTURES` to Gigi's gesture list at startup;
you never call the motors yourself.

---

## Checklist (do these in order; tick each box when done)

### Wednesday, December 2

- [x] **1. Gesture data** `sp_gestures.py`

  Pure data: no imports except `from typing import Any, Dict, List`.

  At the top, define the direction constants (so a wrong direction can be
  fixed on Saturday by changing ONE number):

  ```python
  NECK_LEFT = 1.0          # neck: +1.0 means Gigi looks to its left
  TORSO_LEFT = 1.0         # torso: +1.0 means Gigi turns to its left
  RIGHT_SHOULDER_UP = 1.0  # right shoulder: +1.0 means up
  LEFT_SHOULDER_UP = -1.0  # left shoulder: -1.0 means up (mirrored)
  ```

  Every motor value in the file must be written as `<amount> * <CONSTANT>`
  (for example `0.5 * RIGHT_SHOULDER_UP`) or `0.0`, never a bare number with a
  sign. Then one variable `SP_GESTURES: Dict[str, List[Dict[str, Any]]]` with
  exactly these 12 gestures. Starting design (tune freely after previewing;
  the rules in step 2 must still pass):

  | Name | Keyframes (time: motor = amount) |
  |---|---|
  | `sp_home` | 1.0: neck 0, torso 0, right_shoulder 0, left_shoulder 0 |
  | `sp_turn_to_student` | 1.5: torso 0, neck 0 |
  | `sp_sleep_pose` | 1.5: torso 0.3 left, neck 0.2 left, both shoulders 0 (ends turned away: the ONLY gesture that does not end at 0) |
  | `sp_wave` | right shoulder: 0.6: 0.5 up, 0.9: 0.35 up, 1.2: 0.5 up, 1.5: 0.35 up, 1.8: 0.5 up, 2.4: 0 |
  | `sp_wave_goodbye` | same as `sp_wave`, then 2.9: torso 0.2 left, 3.6: torso 0 |
  | `sp_celebrate` | both shoulders: 0.6: 0.5 up, 1.6: 0.5 up (hold), 2.3: 0 |
  | `sp_shrug` | both shoulders: 0.35: 0.4 up, 0.8: 0 |
  | `sp_head_shake` | neck: 0.4: 0.2 left, 0.9: 0.2 right, 1.4: 0.2 left, 1.8: 0 |
  | `sp_thinking_look` | neck: 1.2: 0.3 left, 2.0: 0.3 left (hold), 3.0: 0 |
  | `sp_small_neck_move` | neck: 0.5: 0.15 left, 1.1: 0 |
  | `sp_invite` | right shoulder: 0.6: 0.3 up, 1.3: 0 |
  | `sp_explain_direction` | neck: 1.0: 0.3 right (Gigi's right is the student's left, matching "turn left"), 2.5: 0.3 right (hold), 3.3: 0 |

  "0.3 right" for the neck means `-0.3 * NECK_LEFT`.

  Add a short comment above each gesture saying when it is used (copy the
  meaning from the contract).

- [x] **2. Unit test** `tests/test_sp_gestures.py`

  `unittest.TestCase` that loads `sp_gestures.py` **by file path** with
  `importlib.util.spec_from_file_location` (never `import gigi...`), and checks:
  1. The constants `NECK_LEFT`, `TORSO_LEFT`, `RIGHT_SHOULDER_UP`,
     `LEFT_SHOULDER_UP` exist and are each `1.0` or `-1.0`.
  2. The keys of `SP_GESTURES` are exactly the 12 names in the table.
  3. Each gesture is a non-empty list of keyframes; each keyframe has exactly
     the keys `time` and `motors`.
  4. Motor names are only `neck`, `torso`, `right_shoulder`, `left_shoulder`
     (an elbow name fails the test).
  5. Limits: shoulders between -0.6 and 0.6; neck and torso between -0.5 and
     0.5.
  6. `time` values are strictly increasing, the first is at least 0.2, every
     gap between keyframes is at least 0.2 s, and the last is at most 4.0.
  7. Every gesture except `sp_sleep_pose` ends with every motor it used at
     0.0 (the last value of each motor across the keyframes is 0.0).

  **Check:** `python -m unittest tests.test_sp_gestures -v` passes.

### Thursday, December 3

- [x] **3. Gesture previewer** `tools/sp_preview_gestures.py`

  Usage: `python tools/sp_preview_gestures.py` (all gestures) or
  `python tools/sp_preview_gestures.py sp_wave` (one gesture).

  - Find the repository root from the script location
    (`pathlib.Path(__file__).resolve().parent.parent`); load `SP_GESTURES`
    and the constants by file path.
  - For each gesture, compute every motor's value over time at 20 frames per
    second: all motors start at 0.0 at time 0, and each motor moves in a
    straight line between the keyframes that mention it; after its last
    keyframe it holds its value. Show 0.5 s extra at the end.
  - Convert to "meaning" before drawing, using the constants: shoulder up
    amount = value / RIGHT_SHOULDER_UP (right) or value / LEFT_SHOULDER_UP
    (left); turn-left amount = value / NECK_LEFT (neck) or
    value / TORSO_LEFT (torso). That way the drawing always shows the
    intended direction.
  - Draw with matplotlib, two panels side by side:
    - **Front view:** a rectangle body, a circle head, two arm lines from the
      shoulders. Arm angle = -70 degrees (hanging) + up amount x 140 degrees.
      Shift the head left/right by the neck turn amount and the body by the
      torso turn amount so turning is visible. Label "Gigi's left" and
      "Gigi's right" (Gigi's left is the viewer's right).
    - **Top view:** two arrows from the same point: torso direction (long,
      grey) and head direction (short, blue). Angle = turn amount x 90
      degrees, 0 = facing the viewer (down on the screen).
  - Title: gesture name and the current time in seconds.
  - Save `team/previews/gestures/<name>.gif` with
    `matplotlib.animation.PillowWriter(fps=20)`.
  - Print a summary table: name, duration (s), motors used, largest value.

  **Check:** run it and open every GIF. Each gesture should clearly show its
  meaning, move slowly and smoothly, and never look jerky.

- [x] **4. Commit the GIFs** in `team/previews/gestures/`.

### Friday, December 4

- [ ] **5. Final pass:** re-read the scenario design
  (`team/reference/scenario_design.md`, "Reusable nonverbal behavior library")
  and make sure each gesture matches its description. Re-run the test and the
  previewer.
- [ ] **6. Pull request** into `main` by 6 pm.

### Saturday and Sunday (group robot session)

Pratham runs each gesture on Gigi. For each one, check and note:

1. **Direction:** does `sp_wave` raise the RIGHT arm UP? Does
   `sp_thinking_look` turn the head to Gigi's LEFT? If a direction is wrong,
   flip the matching constant (for example `LEFT_SHOULDER_UP = 1.0`). Never
   change individual numbers to fix a direction.
2. **Size:** too small to notice, or too big? Change the amounts, keeping the
   limits.
3. **Speed:** anything sudden or jerky? Spread the times out.
4. **Noise and strain:** if a servo buzzes or strains at a position, reduce
   that amount.

Re-run the test after every change. Pratham deploys the updated file.

---

## Rules

- Do not edit `src/gigi/expression/gesture_definitions.py`,
  `motorData*.json`, or any existing Gigi file. Only the files listed above.
- Do not add new gesture names. If a scenario needs a different movement,
  change an existing gesture or ask Pratham.
- Keep `sp_gestures.py` free of imports (other than `typing`).
