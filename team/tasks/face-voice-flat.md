# Task: Flat robot face (owner: Ishika, branch: `face-voice`)

Added Dec 3 (approved by Pratham). Do this after the items in
`team/tasks/face-voice.md`. It replaces Gigi's human-like "fuzzy" face, for the
Social Practice activity only, with a flat, non-humanoid robot face: a dark
screen with simple cyan shapes (see the reference below). Interviewees asked
for a less humanoid robot.

Pratham has already done the engine side:

- `src/gigi/expression/face_definitions.py` has a new character `"flat"`.
- `sp_runner.py` uses the flat face automatically **only when every sprite
  file listed below exists**; otherwise it falls back to `fuzzy`. So you can
  never break the demo by being half done.
- Any expression frame that uses a sprite the active face does not have is
  replaced by a neutral frame, so your `sp_expressions.py` is always safe.

You do NOT draw anything by hand and you do NOT use an AI image generator.
You write one Python script that draws every sprite with Pillow, so the face
is crisp, consistent, and easy to tweak by changing numbers.

## Files you own for this task (create or edit only these)

- `tools/sp_draw_flat_face.py` (new: draws all sprites)
- `Assets/face/flat/` (new folder: the generated PNG files; commit them)
- `src/gigi/activities/social_practice/common/sp_expressions.py` (update)
- `tools/sp_preview_faces.py`, `tests/test_sp_expressions.py` (point them at `flat`)
- `team/previews/faces/` (regenerated GIFs and PNG)

Do not touch `Assets/face/fuzzy/` or any other existing asset.

## Reference look

Dark slate background, every feature in one light cyan, rounded ends, no
nose, no eyebrows (except the confused face). Neutral = two upright rounded
"pill" eyes and a short flat mouth line. Happy = upside-down U eyes (^ ^) and a
U smile. Speaking = open D-shaped mouth. Confused = one normal eye, one small
round eye with a slanted brow above it, and a frown.

## Exact sprite specification

### Canvas and slices

Gigi's face engine stacks three horizontal strips, all 1280 pixels wide:

| Part | Height (px) | Covers face rows |
|---|---|---|
| Eyes | 295 | 0 to 295 |
| Nose | 173 | 295 to 468 |
| Mouth | 252 | 468 to 720 |

Every file is a PNG of exactly that width and height, mode `RGB` (no
transparency), saved as:

```
Assets/face/flat/<Part>/<animation>_slice_<frame>.png
```

### Colors and stroke

```python
BACKGROUND = (31, 40, 48)      # dark slate, fills every strip completely
FEATURE = (160, 233, 246)      # light cyan for every shape
STROKE = 22                    # line width for arcs and lines (px)
SUPERSAMPLE = 4                # draw at 4x size, then resize down with LANCZOS (smooth edges)
```

### Required files (exactly these 25; the engine fails if one is missing)

**Eyes** (strip 1280 x 295). Two eyes, centers at x = 440 and x = 840,
y = 170. Default eye = filled rounded rectangle ("pill") 96 wide x 150 tall,
corner radius 48.

| File | Drawing |
|---|---|
| `idle_slice_1.png` | both pills, default size |
| `blink_slice_1.png` ... `blink_slice_7.png` | pill heights 150, 110, 60, 14, 60, 110, 150 (frame 4 = closed: a 96 x 14 bar) |
| `look_right_slice_10.png`, `look_right_slice_11.png` | both pills shifted to the viewer's LEFT by 35 px (10) and 70 px (11) (Gigi looks to its own right) |
| `look_left_slice_12.png`, `look_left_slice_13.png` | both pills shifted to the viewer's RIGHT by 35 px (12) and 70 px (13) |
| `look_up_slice_14.png` | pills 96 x 130, centers moved up 40 px |
| `look_down_slice_15.png` | pills 96 x 130, centers moved down 35 px |
| `happy_slice_16.png` | each eye an upside-down U arc (like ^), 130 wide, 70 tall, stroke STROKE, rounded caps |
| `confused_slice_17.png` | left eye: pill 84 x 120; right eye: filled circle 70 across, center 20 px lower; above the right eye a straight brow line 140 long, STROKE thick, rounded caps, tilted about 15 degrees (higher on the outer end) |

**Nose** (strip 1280 x 173)

| File | Drawing |
|---|---|
| `idle_slice_1.png` | background only (no nose) |

**Mouth** (strip 1280 x 252). Center x = 640, y = 80.

| File | Drawing |
|---|---|
| `idle_slice_1.png` | horizontal rounded bar 150 x STROKE |
| `smile_slice_8.png` | U-shaped arc 220 wide, 90 tall, stroke STROKE, rounded caps (small smile) |
| `smile_slice_9.png` | filled D shape: lower half of an ellipse 240 wide x 150 tall, flat edge on top (big open smile) |
| `talk_slice_1.png` ... `talk_slice_4.png` | filled lower half-ellipse 200 wide, heights 40, 80, 120, 80 (lip sync cycles through these) |
| `frown_slice_10.png` | upside-down U arc 180 wide, 70 tall, stroke STROKE, rounded caps |

Tips for the script: draw on an image `SUPERSAMPLE` times larger, multiply
every number by `SUPERSAMPLE`, then resize to the final size. Rounded caps =
draw a circle of diameter STROKE at each end of an arc or line. Keep every
number above as a named constant at the top of the script so the team can
tweak sizes on Saturday.

---

## Checklist

- [x] **1. Drawing script** `tools/sp_draw_flat_face.py`

  `python tools/sp_draw_flat_face.py` writes all 25 files above (creating
  folders), prints each path, and prints `25 sprites written`. Pillow only.

  **Check:** run it; then
  `python -c "import sys; sys.path.insert(0,'src/gigi/activities/social_practice/common'); import sp_runner; print(sp_runner.choose_face_character())"`
  prints `flat`.

- [x] **2. Point the test and previewer at the flat face.** In
  `tests/test_sp_expressions.py` and `tools/sp_preview_faces.py`, change the
  sprite folder from `Assets/face/fuzzy` to `Assets/face/flat` (one constant
  each, `FACE_CHARACTER = "flat"`). Add the new animations to the allowed
  lists: Eyes `happy` (16) and `confused` (17); Mouth `frown` (10).

- [x] **3. Update expressions** in `sp_expressions.py` to use the new shapes.
  Starting design:

  | Name | Frames (eyes / mouth / seconds) |
  |---|---|
  | `idle` | idle 1 / idle 1 / 1.0 |
  | `sleeping` | blink 4 / idle 1 / 1.0 |
  | `happy` | happy 16 / smile 8 / 1.0 |
  | `listening` | idle 1 / idle 1 / 1.0 |
  | `thinking` | look_up 14 / idle 1 / 0.8, then look_left 12 / idle 1 / 0.8, then look_up 14 / idle 1 / 0.6 |
  | `celebrating` | happy 16 / smile 9 / 0.4, idle 1 / smile 9 / 0.3, happy 16 / smile 9 / 1.0 |
  | `encouraging` | idle 1 / smile 8 / 0.5, happy 16 / smile 8 / 1.0 |
  | `puzzled` | confused 17 / frown 10 / 1.2 |
  | `understanding` | look_down 15 / smile 8 / 0.6, idle 1 / smile 8 / 1.0 |
  | `nod` | look_down 15 / smile 8 / 0.3, idle 1 / smile 8 / 0.3, look_down 15 / smile 8 / 0.3, idle 1 / smile 8 / 0.5 |

  **Check:** `python -m unittest tests.test_sp_expressions -v` passes.

- [x] **4. Regenerate previews:** `python tools/sp_preview_faces.py`, open
  `team/previews/faces/all_expressions.png` and compare with the reference.
  Adjust numbers in the drawing script until it matches, re-run 1 and 4.

- [x] **5. Commit** the script, all 25 PNGs, the updated expressions, test,
  previewer and previews; push; tell Pratham.

**After any change to the sprites** (for example on Saturday), run both:
`python tools/sp_draw_flat_face.py` then `python tools/sp_build_flat_frames.py`.
The second one builds the full-frame images (`Assets/face/flat face.NNN.png`)
that Gigi's face engine actually loads at startup; without them the robot
falls back to the fuzzy face. Commit both the frames and the slices.

On Saturday, check every face on Gigi's real screen from about 1 m away. If
something is too small, change the constant in the script, re-run it, commit.
