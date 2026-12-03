"""Check Social Practice scenario files and test case files.

Usage (from anywhere):
    python tools/sp_validate_scenarios.py

It checks every s*.json (scenario) and tests_*.json (test cases) file in
src/gigi/activities/social_practice/scenarios/ against team/CONTRACT.md
sections 4 and 5. It prints "OK: <file>" or a numbered list of problems for
each file, and exits with code 0 if everything passes, 1 otherwise.

Only the Python standard library is used, so this runs on any laptop.
"""

import json
import pathlib
import re
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCENARIO_DIR = REPO_ROOT / "src" / "gigi" / "activities" / "social_practice" / "scenarios"

# Copied from team/CONTRACT.md. Do not add names here without asking the owner.
FACES = ["idle", "sleeping", "happy", "listening", "thinking", "celebrating",
         "encouraging", "puzzled", "understanding", "nod"]
GESTURES = ["sp_home", "sp_turn_to_student", "sp_sleep_pose", "sp_wave",
            "sp_wave_goodbye", "sp_celebrate", "sp_shrug", "sp_head_shake",
            "sp_thinking_look", "sp_small_neck_move", "sp_invite",
            "sp_explain_direction"]
SLOTS = ["day", "time", "place"]  # never "name" (see CONTRACT.md)

# Curly quotes, written as escapes so this file stays plain ASCII.
CURLY_QUOTES = ["\u2018", "\u2019", "\u201c", "\u201d"]

ID_RE = re.compile(r"^[a-z0-9_]+$")
PHRASE_RE = re.compile(r"^[a-z0-9 ]+$")
PLACEHOLDER_RE = re.compile(r"\{([^{}]*)\}")

MAX_SAY_LENGTH = 300

TOP_KEYS = ["id", "title", "learning_goal", "start_step", "steps"]
STEP_COMMON_KEYS = ["say", "face", "gesture", "listen", "explain", "say_without_slot"]
TALK_ONLY_KEYS = ["next"]
LISTEN_ONLY_KEYS = ["answers", "fallback", "silence", "max_retries",
                    "after_max_retries", "save_as", "listen_seconds"]
ANSWER_REQUIRED_KEYS = ["type", "match_any", "say", "face", "gesture", "next"]
ANSWER_OPTIONAL_KEYS = ["match_all", "match_none", "min_words", "max_words",
                        "explain", "say_without_slot"]
REACTION_OPTIONAL_KEYS = ["explain", "say_without_slot"]
TEST_KEYS = ["step", "student_says", "expect_type"]
MIN_TESTS_PER_LISTEN_STEP = 4


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

class DuplicateKeyError(ValueError):
    pass


def _no_duplicate_keys(pairs):
    """json hook: fail on duplicate keys (JSON would silently keep the last)."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError("duplicate key " + repr(key))
        result[key] = value
    return result


def load_json(path, problems):
    """Read a JSON file. Adds problems and returns None if it cannot be used."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        problems.append("Cannot read file: " + str(error))
        return None
    for quote in CURLY_QUOTES:
        if quote in text:
            line = text[:text.index(quote)].count("\n") + 1
            problems.append("Curly quote " + repr(quote) + " found (first on line "
                            + str(line) + "). Use plain ' or \" instead.")
    try:
        return json.loads(text, object_pairs_hook=_no_duplicate_keys)
    except DuplicateKeyError as error:
        problems.append("Not valid JSON: " + str(error))
    except json.JSONDecodeError as error:
        problems.append("Not valid JSON: " + error.msg + " (line " + str(error.lineno)
                        + ", column " + str(error.colno) + ")")
    return None


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _check_text(obj, key, where, problems, required):
    """Check that obj[key] is a non-empty string of at most 300 characters."""
    if key not in obj:
        if required:
            problems.append(where + ": missing '" + key + "'.")
        return
    value = obj[key]
    if not isinstance(value, str) or not value.strip():
        problems.append(where + ": '" + key + "' must be a non-empty text.")
    elif len(value) > MAX_SAY_LENGTH:
        problems.append(where + ": '" + key + "' is " + str(len(value))
                        + " characters long (at most " + str(MAX_SAY_LENGTH) + ").")


def _check_face_gesture(obj, where, problems):
    if "face" not in obj:
        problems.append(where + ": missing 'face'.")
    elif obj["face"] not in FACES:
        problems.append(where + ": face " + repr(obj["face"])
                        + " is not in the contract. Allowed: " + ", ".join(FACES) + ".")
    if "gesture" not in obj:
        problems.append(where + ": missing 'gesture' (use null for no movement).")
    elif obj["gesture"] is not None and obj["gesture"] not in GESTURES:
        problems.append(where + ": gesture " + repr(obj["gesture"])
                        + " is not in the contract. Allowed: null, "
                        + ", ".join(GESTURES) + ".")


def _check_unknown_keys(obj, allowed, where, problems):
    for key in obj:
        if key not in allowed:
            problems.append(where + ": unknown field '" + key + "' (typo?).")


def _check_next(obj, where, step_ids, allowed_special, problems):
    """Check obj['next'] is an existing step id or an allowed special value."""
    if "next" not in obj:
        problems.append(where + ": missing 'next'.")
        return
    value = obj["next"]
    if value in allowed_special:
        return
    if isinstance(value, str) and value in step_ids:
        return
    choices = ["a step id"] + list(allowed_special)
    problems.append(where + ": next " + repr(value) + " must be " + " or ".join(choices)
                    + " (no step with that id).")


def _check_phrases(answer, key, where, problems):
    if key not in answer:
        return
    phrases = answer[key]
    if not isinstance(phrases, list):
        problems.append(where + ": '" + key + "' must be a list of phrases.")
        return
    for phrase in phrases:
        if not isinstance(phrase, str):
            problems.append(where + ": '" + key + "' contains " + repr(phrase)
                            + ", which is not text.")
        elif not PHRASE_RE.match(phrase) or not phrase.strip():
            problems.append(where + ": phrase " + repr(phrase) + " in '" + key
                            + "' must be lowercase letters, digits and spaces only"
                            + " (no punctuation or apostrophes).")


def _check_slots(obj, where, captured_slots, problems):
    """Check 12: placeholders in say / explain need say_without_slot and save_as."""
    found_slot = False
    for key in ["say", "explain"]:
        text = obj.get(key)
        if not isinstance(text, str):
            continue
        for name in PLACEHOLDER_RE.findall(text):
            if name == "name":
                problems.append(where + ": '" + key + "' uses {name}. Gigi never"
                                + " says the student's name back (see CONTRACT.md).")
            elif name not in SLOTS:
                problems.append(where + ": '" + key + "' uses unknown placeholder {"
                                + name + "}. Allowed: {day}, {time}, {place}.")
            else:
                found_slot = True
                if name not in captured_slots:
                    problems.append(where + ": '" + key + "' uses {" + name
                                    + "} but no step has save_as \"" + name + "\".")
    if found_slot and "say_without_slot" not in obj:
        problems.append(where + ": uses a placeholder, so it needs 'say_without_slot'.")
    fallback_text = obj.get("say_without_slot")
    if isinstance(fallback_text, str) and PLACEHOLDER_RE.search(fallback_text):
        problems.append(where + ": 'say_without_slot' must not contain placeholders.")


def _check_reaction(obj, where, step_ids, allowed_next, extra_keys, problems):
    """Check a fallback / silence / after_max_retries object.

    allowed_next is None for silence (which must not have 'next').
    """
    if not isinstance(obj, dict):
        problems.append(where + " must be an object with say, face, gesture.")
        return
    _check_text(obj, "say", where, problems, required=True)
    _check_text(obj, "explain", where, problems, required=False)
    _check_text(obj, "say_without_slot", where, problems, required=False)
    _check_face_gesture(obj, where, problems)
    allowed = ["say", "face", "gesture"] + REACTION_OPTIONAL_KEYS + extra_keys
    if allowed_next is None:
        if "next" in obj:
            problems.append(where + ": must not have 'next'.")
    else:
        allowed = allowed + ["next"]
        _check_next(obj, where, step_ids, allowed_next, problems)
    _check_unknown_keys(obj, allowed + (["next"] if allowed_next is None else []),
                        where, problems)


# ---------------------------------------------------------------------------
# Scenario files
# ---------------------------------------------------------------------------

def check_scenario(data, file_stem):
    """Return a list of problems for already-loaded scenario data."""
    problems = []

    # Check 2: top-level keys and id.
    if not isinstance(data, dict):
        return ["The file must contain one JSON object ({ ... })."]
    for key in TOP_KEYS:
        if key not in data:
            problems.append("Missing top-level field '" + key + "'.")
    for key in data:
        if key not in TOP_KEYS:
            problems.append("Unknown top-level field '" + key + "'. Allowed: "
                            + ", ".join(TOP_KEYS) + ".")
    if "id" in data and data["id"] != file_stem:
        problems.append("id is " + repr(data["id"]) + " but must equal the file name '"
                        + file_stem + "'.")
    for key in ["title", "learning_goal"]:
        if key in data and (not isinstance(data[key], str) or not data[key].strip()):
            problems.append("'" + key + "' must be a non-empty text.")

    steps = data.get("steps")
    if not isinstance(steps, dict) or not steps:
        problems.append("'steps' must be an object with at least one step.")
        return problems

    # Check 3: start_step and step ids.
    step_ids = set(steps)
    for step_id in steps:
        if not ID_RE.match(step_id):
            problems.append("Step id " + repr(step_id)
                            + " must use only lowercase letters, digits and underscores.")
    start = data.get("start_step")
    if "start_step" in data and start not in step_ids:
        problems.append("start_step " + repr(start) + " is not a step in 'steps'.")

    captured_slots = set()
    for step in steps.values():
        if isinstance(step, dict) and step.get("save_as") in SLOTS:
            captured_slots.add(step["save_as"])

    for step_id, step in steps.items():
        where = "Step '" + step_id + "'"
        if not isinstance(step, dict):
            problems.append(where + " must be an object.")
            continue

        # Check 4: fields every step has.
        _check_text(step, "say", where, problems, required=True)
        _check_text(step, "explain", where, problems, required=False)
        _check_text(step, "say_without_slot", where, problems, required=False)
        _check_face_gesture(step, where, problems)
        if "listen" not in step:
            problems.append(where + ": missing 'listen' (true or false).")
            continue
        if not isinstance(step["listen"], bool):
            problems.append(where + ": 'listen' must be true or false.")
            continue
        _check_unknown_keys(step, STEP_COMMON_KEYS + TALK_ONLY_KEYS + LISTEN_ONLY_KEYS,
                            where, problems)
        _check_slots(step, where, captured_slots, problems)

        if not step["listen"]:
            # Check 5: talk steps.
            for key in LISTEN_ONLY_KEYS:
                if key in step:
                    problems.append(where + ": talk step (listen false) must not have '"
                                    + key + "'.")
            _check_next(step, where, step_ids, ["END"], problems)
            continue

        # Check 6: listen steps.
        if "next" in step:
            problems.append(where + ": listen step must not have 'next'"
                            + " (each answer has its own 'next').")
        for key in ["answers", "fallback", "silence", "max_retries", "after_max_retries"]:
            if key not in step:
                problems.append(where + ": listen step is missing '" + key + "'.")
        if "max_retries" in step:
            value = step["max_retries"]
            if not _is_int(value) or not 1 <= value <= 3:
                problems.append(where + ": max_retries must be a whole number from 1 to 3.")
        if "save_as" in step and step["save_as"] not in SLOTS:
            problems.append(where + ": save_as " + repr(step["save_as"])
                            + " must be one of: " + ", ".join(SLOTS)
                            + " (never \"name\").")
        if "listen_seconds" in step:
            value = step["listen_seconds"]
            if not _is_number(value) or not 4 <= value <= 20:
                problems.append(where + ": listen_seconds must be a number from 4 to 20.")

        # Check 7 to 9, 11, 12: answers.
        answers = step.get("answers")
        if "answers" in step:
            if not isinstance(answers, list) or not 1 <= len(answers) <= 8:
                problems.append(where + ": 'answers' must be a list of 1 to 8 answer types.")
                answers = answers if isinstance(answers, list) else []
            seen_types = set()
            for index, answer in enumerate(answers, start=1):
                a_where = where + ", answer " + str(index)
                if not isinstance(answer, dict):
                    problems.append(a_where + " must be an object.")
                    continue
                answer_type = answer.get("type")
                if isinstance(answer_type, str):
                    a_where = where + ", answer '" + answer_type + "'"
                for key in ANSWER_REQUIRED_KEYS:
                    if key not in answer:
                        problems.append(a_where + ": missing '" + key + "'.")
                if "type" in answer:
                    if not isinstance(answer_type, str) or not ID_RE.match(answer_type):
                        problems.append(a_where + ": type " + repr(answer_type)
                                        + " must use only lowercase letters, digits"
                                        + " and underscores.")
                    elif answer_type in seen_types:
                        problems.append(a_where + ": type is used twice in this step.")
                    else:
                        seen_types.add(answer_type)
                _check_unknown_keys(answer, ANSWER_REQUIRED_KEYS + ANSWER_OPTIONAL_KEYS,
                                    a_where, problems)
                for key in ["match_any", "match_all", "match_none"]:
                    _check_phrases(answer, key, a_where, problems)
                for key in ["min_words", "max_words"]:
                    if key in answer and (not _is_int(answer[key]) or answer[key] < 1):
                        problems.append(a_where + ": " + key
                                        + " must be a positive whole number.")
                if (_is_int(answer.get("min_words")) and _is_int(answer.get("max_words"))
                        and answer["min_words"] > answer["max_words"]):
                    problems.append(a_where + ": min_words is bigger than max_words.")
                if answer.get("match_any") == [] and not any(
                        key in answer for key in ["match_all", "match_none",
                                                  "min_words", "max_words"]):
                    problems.append(a_where + ": match_any is empty, so it needs at"
                                    + " least one of match_all, match_none, min_words,"
                                    + " max_words (otherwise it matches everything).")
                _check_text(answer, "say", a_where, problems, required=False)
                _check_text(answer, "explain", a_where, problems, required=False)
                _check_text(answer, "say_without_slot", a_where, problems, required=False)
                if "face" in answer or "gesture" in answer:
                    _check_face_gesture(answer, a_where, problems)
                if "next" in answer:
                    _check_next(answer, a_where, step_ids, ["RETRY", "END"], problems)
                _check_slots(answer, a_where, captured_slots, problems)

        # Check 10 to 12: fallback, silence, after_max_retries.
        if "fallback" in step:
            _check_reaction(step["fallback"], where + ", fallback", step_ids,
                            ["RETRY"], [], problems)
            if isinstance(step["fallback"], dict):
                _check_slots(step["fallback"], where + ", fallback", captured_slots,
                             problems)
        if "silence" in step:
            _check_reaction(step["silence"], where + ", silence", step_ids,
                            None, [], problems)
            if isinstance(step["silence"], dict):
                _check_slots(step["silence"], where + ", silence", captured_slots,
                             problems)
        if "after_max_retries" in step:
            _check_reaction(step["after_max_retries"], where + ", after_max_retries",
                            step_ids, ["END"], [], problems)
            if isinstance(step["after_max_retries"], dict):
                _check_slots(step["after_max_retries"], where + ", after_max_retries",
                             captured_slots, problems)

    # Check 13: every step reachable from start_step, and END reachable.
    if start in step_ids:
        reached = set()
        end_reached = False
        to_visit = [start]
        while to_visit:
            step_id = to_visit.pop()
            if step_id in reached:
                continue
            reached.add(step_id)
            for target in _next_targets(steps[step_id]):
                if target == "END":
                    end_reached = True
                elif target in step_ids and target not in reached:
                    to_visit.append(target)
        for step_id in steps:
            if step_id not in reached:
                problems.append("Step '" + step_id + "' can never be reached from"
                                + " start_step '" + start + "'.")
        if not end_reached:
            problems.append("No path from start_step '" + start + "' ever reaches END.")

    return problems


def _next_targets(step):
    """All 'next' values a step can lead to."""
    if not isinstance(step, dict):
        return []
    targets = [step.get("next")]
    answers = step.get("answers")
    if isinstance(answers, list):
        targets += [a.get("next") for a in answers if isinstance(a, dict)]
    for key in ["fallback", "after_max_retries"]:
        if isinstance(step.get(key), dict):
            targets.append(step[key].get("next"))
    return [t for t in targets if isinstance(t, str)]


def check_scenario_file(path):
    problems = []
    data = load_json(path, problems)
    if data is not None:
        problems += check_scenario(data, path.stem)
    return problems


# ---------------------------------------------------------------------------
# Test case files
# ---------------------------------------------------------------------------

def find_scenario_for_tests(test_path):
    """tests_s1.json goes with s1_*.json. Returns a list of matching paths."""
    prefix = test_path.stem[len("tests_"):]
    return sorted(test_path.parent.glob(prefix + "_*.json"))


def check_tests(cases, scenario):
    """Return a list of problems for loaded test cases against a loaded scenario."""
    problems = []
    if not isinstance(cases, list):
        return ["The file must contain one JSON list ([ ... ]) of test cases."]

    steps = scenario.get("steps") if isinstance(scenario, dict) else None
    if not isinstance(steps, dict):
        steps = {}
    listen_steps = {}
    for step_id, step in steps.items():
        if isinstance(step, dict) and step.get("listen") is True:
            answers = step.get("answers")
            types = set()
            if isinstance(answers, list):
                types = {a.get("type") for a in answers if isinstance(a, dict)}
            listen_steps[step_id] = types

    counts = {step_id: 0 for step_id in listen_steps}
    for index, case in enumerate(cases, start=1):
        where = "Test " + str(index)
        if not isinstance(case, dict):
            problems.append(where + " must be an object.")
            continue
        for key in TEST_KEYS:
            if key not in case:
                problems.append(where + ": missing '" + key + "'.")
            elif not isinstance(case[key], str):
                problems.append(where + ": '" + key + "' must be text.")
        for key in case:
            if key not in TEST_KEYS:
                problems.append(where + ": unknown field '" + key + "'. Allowed: "
                                + ", ".join(TEST_KEYS) + ".")
        step_id = case.get("step")
        if not isinstance(step_id, str):
            continue
        if step_id not in steps:
            problems.append(where + ": step " + repr(step_id)
                            + " does not exist in the scenario.")
            continue
        if step_id not in listen_steps:
            problems.append(where + ": step " + repr(step_id)
                            + " is a talk step; tests are only for listen steps.")
            continue
        counts[step_id] += 1
        expect = case.get("expect_type")
        if isinstance(expect, str) and expect != "FALLBACK" \
                and expect not in listen_steps[step_id]:
            allowed = sorted(t for t in listen_steps[step_id] if isinstance(t, str))
            problems.append(where + ": expect_type " + repr(expect) + " is not an answer"
                            + " type of step '" + step_id + "'. Allowed: "
                            + ", ".join(allowed + ["FALLBACK"]) + ".")

    for step_id, count in counts.items():
        if count < MIN_TESTS_PER_LISTEN_STEP:
            problems.append("Listen step '" + step_id + "' has " + str(count)
                            + " test case(s); it needs at least "
                            + str(MIN_TESTS_PER_LISTEN_STEP) + ".")
    return problems


def check_test_file(path):
    problems = []
    cases = load_json(path, problems)
    matches = find_scenario_for_tests(path)
    if not matches:
        prefix = path.stem[len("tests_"):]
        problems.append("No scenario file " + prefix + "_*.json found for this test file.")
        return problems
    if len(matches) > 1:
        problems.append("More than one scenario file matches: "
                        + ", ".join(m.name for m in matches) + ".")
        return problems
    if cases is None:
        return problems
    scenario = load_json(matches[0], [])
    if scenario is None:
        problems.append("Cannot check test cases: " + matches[0].name
                        + " is not valid JSON (see its own problems).")
        return problems
    problems += check_tests(cases, scenario)
    return problems


# ---------------------------------------------------------------------------
# Whole folder
# ---------------------------------------------------------------------------

def find_files(folder=SCENARIO_DIR):
    """Return (scenario_files, test_files) in the folder, sorted by name."""
    folder = pathlib.Path(folder)
    if not folder.is_dir():
        return [], []
    return sorted(folder.glob("s*.json")), sorted(folder.glob("tests_*.json"))


def check_all(folder=SCENARIO_DIR):
    """Check every file. Returns a list of (path, problems) in a stable order.

    Returns an empty list if there are no scenario files at all.
    """
    scenario_files, test_files = find_files(folder)
    if not scenario_files:
        return []
    results = [(path, check_scenario_file(path)) for path in scenario_files]
    results += [(path, check_test_file(path)) for path in test_files]
    return results


def _display(path):
    try:
        return path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return str(path)


def main():
    results = check_all()
    if not results:
        print("No scenario files found in " + _display(SCENARIO_DIR))
        return 1
    failed = False
    for path, problems in results:
        if not problems:
            print("OK: " + _display(path))
            continue
        failed = True
        print("PROBLEMS in " + _display(path) + ":")
        for number, problem in enumerate(problems, start=1):
            print("  " + str(number) + ". " + problem)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
