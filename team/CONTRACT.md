# Team Contract: shared names and file formats

This file is the single source of truth for how the four parts of the Social
Practice activity connect. Everyone (and every AI assistant) must use exactly
these names and formats. Only Pratham changes this file. If you need a change,
message Pratham first.

---

## 1. Folder layout and who owns what

All new code lives in one folder:
`src/gigi/activities/social_practice/`

| Path | Owner | What it is |
|---|---|---|
| `src/gigi/activities/social_practice/social_practice.py` | Pratham | Entry point. `gigi run social_practice` starts it. |
| `src/gigi/activities/social_practice/common/sp_runner.py` | Pratham | Runs a scenario on the robot (speak, face, gesture, listen). |
| `src/gigi/activities/social_practice/common/sp_matcher.py` | Pratham | Turns what the student said into an answer type. |
| `src/gigi/activities/social_practice/common/sp_flow.py` | Pratham | Scenario state machine with no robot code (shared by the simulator and the robot runner). |
| `src/gigi/activities/social_practice/__init__.py`, `common/__init__.py` | Pratham | Package markers. |
| `src/gigi/activities/social_practice/common/sp_proximity.py` | Pratham | VL53L1X IR distance sensor (wake-up). |
| `tools/sp_chat_sim.py` | Pratham | Text-only simulator: play a scenario in the terminal. |
| `tools/sp_check_matching.py` | Pratham | Runs the scenario test cases against the matcher. |
| `tests/test_sp_matcher.py`, `tests/test_sp_flow.py` | Pratham | Unit tests for the matcher and the state machine. |
| `src/gigi/activities/social_practice/scenarios/s1_meeting_someone.json` | Khushi | Scenario 1 |
| `src/gigi/activities/social_practice/scenarios/s2_asking_for_help.json` | Khushi | Scenario 2 |
| `src/gigi/activities/social_practice/scenarios/s3_making_plans.json` | Khushi | Scenario 3 |
| `src/gigi/activities/social_practice/scenarios/tests_s1.json` (and `tests_s2.json`, `tests_s3.json`) | Khushi | Example student replies and the answer type each one should get. |
| `tools/sp_validate_scenarios.py` | Khushi | Checks scenario files follow this contract. |
| `tests/test_sp_scenarios.py` | Khushi | Runs the validator as a unit test. |
| `src/gigi/activities/social_practice/common/sp_expressions.py` | Ishika | Face expressions (data only). |
| `src/gigi/activities/social_practice/common/sp_voice.py` | Ishika | Pronunciation fixes and voice settings (data only). |
| `tools/sp_draw_flat_face.py`, `Assets/face/flat/` | Ishika | Draws and stores the flat robot face sprites (see `team/tasks/face-voice-flat.md`). |
| `src/gigi/expression/face_definitions.py` (`"flat"` entry only) | Pratham | Registers the flat face with Gigi's face engine. |
| `tools/sp_build_flat_frames.py`, `Assets/face/flat face.NNN.png` | Pratham | Builds the full frames the face engine loads at startup from Ishika's slices. |
| `tools/sp_preview_faces.py` | Ishika | Renders every expression to a GIF on a laptop. |
| `tests/test_sp_expressions.py` | Ishika | Checks the expression data. |
| `src/gigi/activities/social_practice/common/sp_gestures.py` | Varuna | Servo gestures (data only). |
| `tools/sp_preview_gestures.py` | Varuna | Animates every gesture as a stick figure GIF on a laptop. |
| `tests/test_sp_gestures.py` | Varuna | Checks the gesture data. |
| `team/previews/faces/*.gif` | Ishika | Output of the face previewer (commit these). |
| `team/voice_check.md` | Ishika | Sheet for checking every spoken line on the robot. |
| `team/previews/gestures/*.gif` | Varuna | Output of the gesture previewer (commit these). |

Why helpers live in a folder called `common/`: Gigi's activity launcher treats
every `.py` file under `src/gigi/activities/` as a launchable activity, except
files inside folders named `common`. Keeping helpers in `common/` means only
`social_practice.py` shows up as an activity.

---

## 2. Face expression names (owner: Ishika, used by: Khushi, Pratham)

Use exactly these strings in scenario files (`"face": "..."`).

| Name | Meaning / when to use |
|---|---|
| `idle` | Neutral resting face. |
| `sleeping` | Eyes closed. Nobody nearby, or session finished. |
| `happy` | Friendly smile. Greetings, introductions, positive moments. |
| `listening` | Attentive neutral face while the student talks. |
| `thinking` | Looking up / to the side. Processing, or during a deliberate pause. |
| `celebrating` | Big smile with lively eyes. A good answer or completed task. |
| `encouraging` | Gentle, warm smile. Incomplete answer, retry prompt, "no rush". |
| `puzzled` | Eyes to one side, neutral mouth. The answer was unclear, or Gigi asks for clarification. |
| `understanding` | Soft smile with a small downward glance. Calm acceptance (for example when the student declines an invitation). |
| `nod` | Animated nod using the eyes (down, up, down, up) with a smile. Acknowledging the student. |

Notes:
- The talking mouth while Gigi speaks is automatic (lip sync). Do NOT add a
  `speaking` face.
- The listening ear icon is shown automatically by the runner whenever Gigi is
  listening. Do NOT try to add it in expressions or scenarios.

### Expression data format (in `sp_expressions.py`)

```python
EXPRESSIONS = {
    "happy": [
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 1.0},
    ],
    "nod": [
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.3},
    ],
}
```

- Each expression is a list of 1 to 8 frames, shown in order.
- Each frame has exactly the keys `eyes`, `mouth`, `seconds`.
- `eyes` and `mouth` are `[animation_name, frame_number_as_string]` and must be
  one of the allowed sprites below.
- **Which face:** Social Practice uses the team's **flat** robot face
  (`Assets/face/flat/`, dark screen with cyan shapes) when all its sprites
  exist, otherwise Gigi's default **fuzzy** face. Frame numbers are the same
  for both; the flat face adds the sprites marked "flat only". If a frame uses
  a sprite the active face lacks, the runner shows a neutral frame instead.
- `seconds` is a number from 0.1 to 3.0.
- After the last frame, the face stays on the last frame.

Allowed `eyes` values:

| animation | frames | looks like |
|---|---|---|
| `idle` | `1` | open, looking forward |
| `blink` | `1` to `7` | `1` open, `4` fully closed, `7` open again |
| `look_right` | `10`, `11` | looking to the side |
| `look_left` | `12`, `13` | looking to the other side |
| `look_up` | `14` | looking up |
| `look_down` | `15` | looking down |
| `happy` | `16` | flat only: ^ ^ happy eyes |
| `confused` | `17` | flat only: one small eye with a slanted brow |

Allowed `mouth` values:

| animation | frames | looks like |
|---|---|---|
| `idle` | `1` | closed, neutral |
| `smile` | `8`, `9` | `8` small smile, `9` big smile |
| `talk` | `1` to `4` | open mouth shapes (avoid; used by lip sync) |
| `frown` | `10` | flat only: small frown |

---

## 3. Gesture names (owner: Varuna, used by: Khushi, Pratham)

Use exactly these strings in scenario files (`"gesture": "..."`), or `null`
for no movement.

| Name | Servos used | When to use |
|---|---|---|
| `sp_home` | all to center | Reset to neutral. |
| `sp_turn_to_student` | torso and neck to center (facing front), slowly | Start of every interaction. |
| `sp_sleep_pose` | torso turned slightly away, neck slightly away, shoulders down | Going to sleep / idle. |
| `sp_wave` | right shoulder raises, small up-down 2 to 3 times, lowers | Greeting. |
| `sp_wave_goodbye` | same as `sp_wave`, then torso turns slightly away and back | Goodbye. |
| `sp_celebrate` | both shoulders up, hold about 1 s, down | Good answer. |
| `sp_shrug` | both shoulders quickly up and down once | Gentle "not quite", always followed by a hint. |
| `sp_head_shake` | neck small left-right-left, back to center | Modeling a polite "no". Use rarely. |
| `sp_thinking_look` | neck slowly to one side and back | Thinking, deliberate pause. |
| `sp_small_neck_move` | neck small move to one side and back | Clarifying, understanding, gentle reaction. |
| `sp_invite` | right shoulder raises a little and lowers | Suggesting an activity. |
| `sp_explain_direction` | neck pans to one side, holds, returns | Giving directions ("turn left at..."). |

### Gesture data format (in `sp_gestures.py`)

Same format as Gigi's built-in `BASIC_GESTURES`:

```python
SP_GESTURES = {
    "sp_celebrate": [
        {"time": 0.6, "motors": {"right_shoulder": 0.5, "left_shoulder": -0.5}},
        {"time": 1.6, "motors": {"right_shoulder": 0.5, "left_shoulder": -0.5}},
        {"time": 2.4, "motors": {"right_shoulder": 0.0, "left_shoulder": 0.0}},
    ],
}
```

- `time` = seconds since the gesture started (cumulative, strictly increasing).
- `motors` keys allowed: `neck`, `torso`, `left_shoulder`, `right_shoulder`
  only. Never `left_elbow` / `right_elbow` (Gigi has no elbows).
- Values are normalized from -1.0 to 1.0 (0.0 = center). Safety limits for
  this project: shoulders at most 0.6 in either direction, neck and torso at
  most 0.5.
- Direction conventions (from Gigi's existing gestures, to be confirmed on
  the robot on Saturday): neck positive = look left; right shoulder positive
  = up; left shoulder NEGATIVE = up (mirrored). `sp_gestures.py` must define
  these as constants at the top so they can be flipped in one place.
- Every gesture except `sp_sleep_pose` ends with all used motors back at 0.0.
- Total gesture length at most 4.0 seconds.

---

## 4. Scenario file format (owner: Khushi, read by: Pratham's runner)

One JSON file per scenario. Plain JSON: double quotes, no comments, no
trailing commas.

### Top level

```json
{
  "id": "s1_meeting_someone",
  "title": "Meeting and Talking to Someone New",
  "learning_goal": "One sentence from the design document.",
  "start_step": "greet",
  "steps": { "greet": { ... }, "small_talk": { ... } }
}
```

| Field | Required | Rule |
|---|---|---|
| `id` | yes | Same as the file name without `.json`. |
| `title` | yes | Human readable title. |
| `learning_goal` | yes | One sentence. |
| `start_step` | yes | Must be a key in `steps`. |
| `steps` | yes | Object. Keys are step ids: lowercase letters, digits and underscores only. |

### A step

There are two kinds of steps: **talk steps** (Gigi says something and moves
on) and **listen steps** (Gigi says something, then waits for the student).

```json
"greet": {
  "say": "Hi! I'm Gigi. I don't think we've met before. What's your name?",
  "face": "happy",
  "gesture": "sp_wave",
  "listen": true,
  "answers": [
    {
      "type": "full_intro",
      "match_any": ["nice to meet you"],
      "say": "Nice to meet you too! That's a friendly way to introduce yourself.",
      "face": "celebrating",
      "gesture": "sp_celebrate",
      "next": "small_talk"
    },
    {
      "type": "name_only",
      "match_any": [],
      "max_words": 6,
      "match_none": ["what", "sorry", "repeat", "pardon"],
      "say": "Nice to meet you! You can also say 'Nice to meet you!' back.",
      "face": "nod",
      "gesture": null,
      "next": "small_talk"
    }
  ],
  "fallback": {
    "say": "That's okay! You can say: Hi, I'm Alex. Nice to meet you!",
    "face": "encouraging",
    "gesture": "sp_shrug",
    "next": "RETRY"
  },
  "silence": {
    "say": "No rush! You can just say your name.",
    "face": "encouraging",
    "gesture": "sp_thinking_look"
  },
  "max_retries": 2,
  "after_max_retries": {
    "say": "Here's one way to say it: Hi, I'm Alex, nice to meet you! Let's keep going.",
    "face": "happy",
    "gesture": null,
    "next": "small_talk"
  }
}
```

A **talk step** has only: `say`, `face`, `gesture`, `listen` (false),
optional `explain`, optional `say_without_slot`, and `next`.

```json
"explain_pauses": {
  "say": "Sometimes conversations have little pauses. That's completely normal!",
  "face": "happy",
  "gesture": null,
  "listen": false,
  "next": "campus_question"
}
```

### Step fields

| Field | Talk step | Listen step | Rule |
|---|---|---|---|
| `say` | required | required | What Gigi says. 1 to 3 short sentences. |
| `face` | required | required | A face name from section 2. |
| `gesture` | required | required | A gesture name from section 3, or `null`. |
| `listen` | `false` | `true` | |
| `next` | required | not allowed | Step id, or `END`. |
| `explain` | optional | optional | Extra sentence Gigi says after `say` (the "why" behind the social rule). |
| `say_without_slot` | see slot rule | see slot rule | Required when `say` or `explain` contains a placeholder (section "Slot placeholders"). |
| `save_as` | not allowed | optional | One of `day`, `time`, `place` (never `name`, see "Slot placeholders"). The runner tries to pull this detail out of the student's reply. |
| `answers` | not allowed | required | List of 1 to 8 answer types, checked in order; the first one that matches wins. Put the most specific first. |
| `fallback` | not allowed | required | Used when no answer type matches. |
| `silence` | not allowed | required | Said once if the student says nothing for the whole listening time (12 seconds by default). Then Gigi listens again. |
| `max_retries` | not allowed | required | Number from 1 to 3. |
| `after_max_retries` | not allowed | required | Used when fallback has happened `max_retries` times. Must give an example answer and move on. |
| `listen_seconds` | not allowed | optional | How long to wait for an answer, default 12. Normal replies end earlier: Gigi stops listening about 3 seconds after the student stops talking. |

### Answer type fields

| Field | Required | Rule |
|---|---|---|
| `type` | yes | Short id, lowercase with underscores, unique within the step. |
| `match_any` | yes (can be `[]`) | Phrases. Matches if ANY phrase appears in the reply. `[]` means "no requirement". |
| `match_all` | no | Phrases. ALL must appear. |
| `match_none` | no | Phrases. If ANY appears, this type does NOT match. |
| `min_words` / `max_words` | no | Word count limits for the reply. |
| `say`, `face`, `gesture` | yes | Gigi's reaction. |
| `say_without_slot` | required if `say` contains `{day}`, `{time}` or `{place}` | Used when the detail could not be found. |
| `explain` | no | Extra "why" sentence after `say`. |
| `next` | yes | Step id, `RETRY` (ask the same step again), or `END`. |

Matching rules the runner uses (so you can write good phrases):
- The reply is lowercased, punctuation and apostrophes removed, and number
  words turned into digits ("two pm" becomes "2 pm", "I'm" becomes "im").
  Write phrases in lowercase with no punctuation or apostrophes: `"im"`,
  `"thats"`, `"dont"`, `"2 pm"`.
- Phrases match inside longer replies ("good" matches "pretty good thanks").
- Small speech-recognition spelling mistakes are tolerated.
- Write several short variants instead of one long phrase:
  `["good", "great", "fine", "not bad", "well"]`.

`fallback`, `silence`, and `after_max_retries` use the same `say` / `face` /
`gesture` fields. `fallback.next` must be `RETRY` or a step id.
`after_max_retries.next` must be a step id or `END`. `silence` has no `next`.

### Slot placeholders

**Gigi never says the student's name back** (team decision, Dec 2). In the
laptop test, speech recognition heard "Pratham" as "Bratang", and most of our
users have non-English names. Saying a wrong name is worse than saying none,
so `{name}` and `save_as: "name"` are not used in scenario files.

`{day}`, `{time}`, `{place}` can be used in any `say` text **after**
the step that captured them with `save_as`. Every `say` that contains a
placeholder must have a matching `say_without_slot`.

### Special `next` values

- `RETRY`: say the reaction, then listen on the same step again.
- `END`: the scenario is finished. The runner then says goodbye or offers
  another scenario.

---

## 5. Test cases format (owner: Khushi, checked by Pratham's matcher)

`tests_s1.json` (one per scenario):

```json
[
  {"step": "greet", "student_says": "hi im alex nice to meet you", "expect_type": "full_intro"},
  {"step": "greet", "student_says": "alex", "expect_type": "name_only"},
  {"step": "greet", "student_says": "what", "expect_type": "FALLBACK"}
]
```

- `expect_type` is an answer `type` from that step, or `FALLBACK`.
- Aim for at least 4 test cases per listen step: a perfect answer, a short
  answer, an off-topic or unclear answer (`FALLBACK`), and one typical
  speech-recognition mistake (missing words, wrong spelling).

---

## 6. What the runner does automatically (do not script these)

- Shows the listening ear icon while listening.
- Lip sync while Gigi talks.
- Sleeps until a student arrives, then turns to the front and asks which
  scenario to practice. Wake-up is chosen automatically: the IR sensor if it
  is fitted and working, a spoken greeting ("hi", "hey", "hello", "Gigi"), or
  the Enter key. While asleep, Gigi discards everything it hears.
- Offers another scenario after `END`, then says goodbye.
- Silence timer (12 s default) and retry counting.
- Never moves two gestures at once; waits for a gesture to finish.
- Ignores the microphone while Gigi is talking.
- Saves only text logs, never audio or video.
