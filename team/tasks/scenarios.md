# Task: Scenarios (owner: Khushi, branch: `scenarios`)

You turn the three scenarios in `team/reference/scenario_design.md` into JSON
files that Gigi's runner can play, write test cases for them, and build a small
checker script. **Read `team/CONTRACT.md` section 4 and 5 before starting.**
Everything here runs on a normal laptop with only Python installed.

## Files you own (create or edit only these)

- `src/gigi/activities/social_practice/scenarios/s1_meeting_someone.json`
- `src/gigi/activities/social_practice/scenarios/s2_asking_for_help.json`
- `src/gigi/activities/social_practice/scenarios/s3_making_plans.json`
- `src/gigi/activities/social_practice/scenarios/tests_s1.json`
- `src/gigi/activities/social_practice/scenarios/tests_s2.json`
- `src/gigi/activities/social_practice/scenarios/tests_s3.json`
- `tools/sp_validate_scenarios.py`
- `tests/test_sp_scenarios.py`

## What you need installed

Python 3.10 or newer. No extra packages (use only the Python standard
library: `json`, `pathlib`, `re`, `sys`, `unittest`).

## Deadline

Pull request into `main` by **Friday, December 4, 6 pm**.

---

## Checklist (do these in order; tick each box in this file when done)

### Wednesday, December 2

- [x] **1. Validator script** `tools/sp_validate_scenarios.py`

  Usage: `python tools/sp_validate_scenarios.py`

  It finds every `s*.json` and `tests_*.json` file in
  `src/gigi/activities/social_practice/scenarios/` (path relative to the
  repository root; compute it from the script's own location with
  `pathlib.Path(__file__).resolve().parent.parent`), checks them, prints
  `OK: <file>` or a numbered list of problems per file, and exits with code 0
  if everything passes, 1 otherwise. Use only the standard library.

  Hard-code these two lists exactly (copied from `team/CONTRACT.md`):

  ```python
  FACES = ["idle", "sleeping", "happy", "listening", "thinking", "celebrating",
           "encouraging", "puzzled", "understanding", "nod"]
  GESTURES = ["sp_home", "sp_turn_to_student", "sp_sleep_pose", "sp_wave",
              "sp_wave_goodbye", "sp_celebrate", "sp_shrug", "sp_head_shake",
              "sp_thinking_look", "sp_small_neck_move", "sp_invite",
              "sp_explain_direction"]
  SLOTS = ["day", "time", "place"]  # never "name" (see CONTRACT.md)
  ```

  Checks for each scenario file (`s*.json`):
  1. File is valid JSON and contains no curly quotes (`‘ ’ “ ”`).
  2. Top-level keys are exactly `id`, `title`, `learning_goal`, `start_step`,
     `steps`. `id` equals the file name without `.json`.
  3. `start_step` exists in `steps`. Step ids match `^[a-z0-9_]+$`.
  4. Every step has `say` (non-empty string, at most 300 characters), `face`
     (in FACES), `gesture` (in GESTURES or null), `listen` (true or false).
     Optional on any step: `explain`, `say_without_slot`. Any key not named
     in checks 4 to 6 is an error (catches typos like `gestures`).
  5. Talk steps (`listen` false): have `next`; must NOT have `answers`,
     `fallback`, `silence`, `max_retries`, `after_max_retries`, `save_as`.
  6. Listen steps (`listen` true): must NOT have `next`; must have `answers`
     (list of 1 to 8), `fallback`, `silence`, `max_retries` (integer 1 to 3),
     `after_max_retries`. Optional `save_as` must be in SLOTS. Optional
     `listen_seconds` must be a number from 4 to 20.
  7. Every answer has `type` (matches `^[a-z0-9_]+$`, unique in its step),
     `match_any` (list of strings, may be empty), `say`, `face`, `gesture`,
     `next`. Optional: `match_all`, `match_none` (lists of strings),
     `min_words`, `max_words` (positive integers, min <= max), `explain`,
     `say_without_slot`. No other keys allowed.
  8. Every phrase in `match_any`, `match_all`, `match_none` is lowercase and
     contains only letters, digits and spaces (no punctuation, no apostrophes).
  9. An answer with an empty `match_any` must have at least one of
     `match_all`, `match_none`, `min_words`, `max_words` (otherwise it would
     match everything).
  10. `fallback` has `say`, `face`, `gesture`, `next` (`RETRY` or a step id).
      `silence` has `say`, `face`, `gesture` and no `next`.
      `after_max_retries` has `say`, `face`, `gesture`, `next` (step id or `END`).
  11. Every `next` is `END`, `RETRY` (answers and fallback only), or an
      existing step id.
  12. Any `say` or `explain` containing `{day}`, `{time}` or `{place}` must
      have `say_without_slot` in the same object, and that slot must be
      captured by some step's `save_as` in the same file. `{name}` and any
      other placeholder are errors (Gigi never says the student's name back).
  13. Every step is reachable from `start_step`, and `END` is reachable.

  Checks for each test file (`tests_*.json`):
  1. Valid JSON list of objects with exactly `step`, `student_says`,
     `expect_type`.
  2. The matching scenario file exists (`tests_s1.json` goes with the
     `s1_*.json` file).
  3. `step` exists and is a listen step; `expect_type` is one of that step's
     answer types or `FALLBACK`.
  4. Every listen step has at least 4 test cases.

  **Check:** run it now (no scenario files yet); it should print
  `No scenario files found` and exit 1.

- [x] **2. Unit test** `tests/test_sp_scenarios.py`

  A `unittest.TestCase` that runs the validator's checking function on all
  files and fails if any problem is returned. Import the validator by file
  path with `importlib.util.spec_from_file_location` (do not import the
  `gigi` package).

  **Check:** `python -m unittest tests.test_sp_scenarios -v`

- [ ] **3. Scenario 1 JSON** `s1_meeting_someone.json` using the step map below.
- [ ] **4. Scenario 1 tests** `tests_s1.json` (at least 4 per listen step).

  **Check:** `python tools/sp_validate_scenarios.py` prints `OK` for both files.

### Thursday, December 3

- [ ] **5. Scenario 2 JSON + tests.**
- [ ] **6. Scenario 3 JSON + tests.**
- [ ] **7. Play Scenario 1 in the text simulator** (Pratham pushes it to `main`
  on Wednesday night). Update your branch from `main` first, then:
  `python tools/sp_chat_sim.py s1_meeting_someone`
  Type replies like a real student would, including bad and silent ones (press
  Enter with no text = silence). Fix any reply that sounds wrong or robotic.

### Friday, December 4

- [ ] **8. Matching check passes:** `python tools/sp_check_matching.py`
  (from Pratham) shows every test case passing. If one fails, change the
  phrases in the scenario (not the test) unless the test was wrong.
- [ ] **9. Read every line out loud once.** If it's hard to say, Gigi's voice
  will make it worse. Shorten it.
- [ ] **10. Send Ishika the list of unusual words** (names, "Gigi", "what's
  up", times) by Friday noon so she can add pronunciation fixes.
- [ ] **11. Pull request** into `main` by 6 pm.

---

## Writing rules

- Take the wording from `team/reference/scenario_design.md`, including the
  "Implementation adjustments" section at the end. Keep every Gigi line to 1
  to 3 short sentences.
- Gigi always explains WHY (use `explain`) after the student gets something
  right: this is the "social convention" part of the project.
- Never make mistakes sound bad. Fallbacks start with "That's okay", "Good
  try", "No problem", or similar, then give a concrete example to copy.
- Phrases: lowercase, no punctuation, no apostrophes (`"im"`, `"whats up"`,
  `"dont know"`). Several short variants beat one long phrase.
- Order answers from most specific to most general. The first match wins.
  Watch for traps: `"bad"` is inside `"not bad"`, `"sure"` is inside
  `"not sure"`. Use `match_none` or put the more specific type first.
- Every listen step's `after_max_retries` gives an example answer and moves
  forward so the student never gets stuck.
- Use faces and gestures from the contract only, matching the design document
  (for example, `sp_wave` when greeting, `sp_celebrate` + `celebrating` for a
  good answer, `sp_shrug` + `encouraging` for "not quite",
  `sp_wave_goodbye` at the end).

---

## Step maps (use these exact step ids and answer types)

The wording comes from the design document; the structure below is fixed so
Pratham's runner and tests line up. "L" = listen step, "T" = talk step.

### Scenario 1: `s1_meeting_someone`, start step `greet`

| Step id | Kind | Gigi says (from design) | Answer types in this order -> next |
|---|---|---|---|
| `greet` | L | "Hi! I'm Gigi. I don't think we've met before. What's your name?" (face `happy`, gesture `sp_wave`). Reactions never repeat the name: "Nice to meet you too!" | `full_intro` (says nice to meet you) -> `small_talk`; `name_only` (empty `match_any`, `max_words` 6, `match_none` what/sorry/repeat/pardon) -> `small_talk` |
| `small_talk` | L | "So, how's your day going?" | `positive_ask_back` (match_any good/great/fine/well/not bad/pretty good, match_all `you`) -> `whats_up`; `negative` (tired/bad/stressed/long day/not great/awful, match_none not bad/not too bad) -> `whats_up`; `positive` (good/great/fine/well/not bad/okay) -> `whats_up` |
| `whats_up` | L | "When a classmate says 'What's up?', what would you say?" | `short_casual` (not much/nothing much/nothing/just/chilling/heading, `max_words` 8) -> `pause_intro`; `long_answer` (empty match_any, `min_words` 9) -> `pause_intro` |
| `pause_intro` | T | "Sometimes conversations have little pauses. That's completely normal! You can ask a simple question to keep things going." (face `thinking`, gesture `sp_thinking_look`) | next `campus_question` |
| `campus_question` | L | "What do you like doing around campus?" | `library_study` -> `closing`; `gym_sports` -> `closing`; `food_coffee` -> `closing`; `dont_know` (dont know/not sure/nothing really) -> `closing`; `any_activity` (empty match_any, `min_words` 2, match_none what/sorry/repeat) -> `closing` (generic reply "That sounds fun! How did you get into that?" is NOT a question to answer; write it as "That sounds fun! That's a great thing to bring up in small talk.") |
| `closing` | L | "It was nice meeting you! I'll see you around." | `friendly_goodbye` (nice meeting you/nice to meet you/see you/bye/take care/later) -> `END` with `explain` about closing phrases |

### Scenario 2: `s2_asking_for_help`, start step `set_scene`

| Step id | Kind | Gigi says | Answer types in this order -> next |
|---|---|---|---|
| `set_scene` | T | "Imagine you're on campus and you're trying to find the library. You see someone nearby. I'll be that person!" (gesture `sp_turn_to_student`) | next `ask_help` |
| `ask_help` | L | "Hi there! Can I help you with something?" (gesture `sp_wave`) | `polite_request` (could you/can you/would you/do you know/please/excuse me) -> `check_clear`; `direct_question` (where is/wheres/library/how do i get) -> `check_clear`. Both reactions give the directions: "Of course! Walk straight ahead and turn left at the student center. The library will be on your right." (gesture `sp_explain_direction`); `direct_question` adds the tip from the design's response table. |
| `check_clear` | L | "Does that make sense?" | `asks_repeat` (repeat/again/sorry/pardon/say that again/slower) -> `repeat_directions`; `dont_understand` (dont understand/what do you mean/confused/not sure) -> `repeat_directions`; `understood` (yes/yeah/makes sense/got it/okay/ok/sure/thanks) -> `check_understanding` |
| `repeat_directions` | T | "Of course! No problem. Walk straight ahead, then turn left at the student center." + `explain` "It's always okay to ask someone to repeat instead of pretending to understand." | next `check_understanding` |
| `check_understanding` | L | "So, which way do you turn at the student center?" | `correct_left` (left, match_none right) -> `thanking` ("Exactly! You've got it.", `celebrating` + `sp_celebrate`); `wrong_direction` (right/straight) -> `RETRY` ("Close! It's left at the student center.", `encouraging` + `sp_shrug`) |
| `thanking` | L | "Is there anything else I can help with?" | `says_thanks` (thank/thanks/appreciate) -> `closing` ("You're welcome! Happy to help."); `no_thanks_word` (no/nope/im good/thats all/thats it) -> `closing` ("You're welcome! Tip: adding 'thank you' is always a nice touch.") |
| `closing` | L | "Good luck finding the library! Have a great day." | `you_too` (you too/same to you/thanks/thank you/bye) -> `END` with `explain` that "you too" is a friendly way to end |

### Scenario 3: `s3_making_plans`, start step `week_check`

| Step id | Kind | Gigi says | Answer types in this order -> next |
|---|---|---|---|
| `week_check` | L | "Imagine you've gotten to know a classmate, and you want to spend some time together outside class. Hey! How's your week going?" | `positive_ask_back` -> `suggest`; `negative` -> `suggest`; `positive` -> `suggest` (same traps as S1 `small_talk`). Reactions end with "I was thinking about doing something fun this weekend." |
| `suggest` | L | "Would you like to grab coffee sometime?" (gesture `sp_invite`) | `maybe` (maybe/not sure/possibly/might) -> `closing_soft` ("No worries! Want to try another day?"); `decline` (cant/cannot/busy/sorry/no thanks/not this) -> `closing_soft` (face `understanding`, gesture `sp_small_neck_move`, "No problem! It's okay to say no."); `accept` (sure/yes/yeah/love to/sounds fun/sounds good/okay/ok/definitely) -> `ask_day` |
| `ask_day` | L, `save_as: "day"` | "Great! Are you free on Saturday?" | `yes_free` (yes/yeah/free/works/sure, match_none not free/cant/busy) -> `ask_time`; `other_day` (monday ... sunday/tomorrow/weekend/next week) -> `ask_time` ("{day} works for me!" + without slot); `not_free` (not free/cant/busy/no) -> `RETRY` ("No problem, what day works for you?") |
| `ask_time` | L, `save_as: "time"` | "How about 2 PM?" | `other_time` (am/pm/oclock/noon/morning/afternoon/evening) -> `confirm_plan` ("{time} works! Let's meet at the campus coffee shop." + without slot); `accept_time` (works/sounds good/perfect/okay/ok/sure/yes/yeah) -> `confirm_plan` ("Perfect! Let's meet at the campus coffee shop.") |
| `confirm_plan` | L | "So, when are we meeting?" | `has_time` (pm/am/oclock/noon/1 ... 12) -> `closing` ("Exactly! {day} at {time} at the campus coffee shop. See you there!" + without slot "Exactly! See you at the campus coffee shop!", `explain` about repeating time and place); `day_only` (monday ... sunday/tomorrow) -> `RETRY` ("Almost! Don't forget the time too.") |
| `closing` | L | "Looking forward to it! See you later!" | `goodbye` (see you/bye/later/sounds good/looking forward) -> `END` |
| `closing_soft` | T | "Sounds good! Let's catch up another time. See you later!" (gesture `sp_wave_goodbye`) | next `END` |

You choose: the exact fallback, silence and after_max_retries lines (use the
design's "response handling" tables), faces and gestures for each reaction,
and extra phrase variants. Keep the step ids and answer type names exactly as
above.
