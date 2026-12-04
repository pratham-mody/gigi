"""Servo gestures for the Social Practice activity (data only).

Owner: Varuna. Format and names: team/CONTRACT.md section 3.

Each gesture is a list of keyframes. "time" is seconds since the gesture
started (cumulative). Each listed motor moves smoothly from where it is to the
new value, arriving at that time. Motors not listed stay where they are.

Values go from -1.0 to 1.0 (0.0 = center). Safety limits for this project:
shoulders at most 0.6, neck and torso at most 0.5 (in either direction).

Every motor value is written as "<amount> * <CONSTANT>" (or 0.0), so if a
motor moves the wrong way on the real robot, flip ONE constant below.
"""

from typing import Any, Dict, List

# Direction constants. Change ONLY these to fix a wrong direction on the robot.
NECK_LEFT = 1.0          # neck: +1.0 means Gigi looks to its left
TORSO_LEFT = 1.0         # torso: +1.0 means Gigi turns to its left
RIGHT_SHOULDER_UP = 1.0  # right shoulder: +1.0 means up
LEFT_SHOULDER_UP = -1.0  # left shoulder: -1.0 means up (mirrored)

SP_GESTURES: Dict[str, List[Dict[str, Any]]] = {
    # Reset to neutral: all motors to center.
    "sp_home": [
        {"time": 1.0, "motors": {
            "neck": 0.0, "torso": 0.0,
            "right_shoulder": 0.0, "left_shoulder": 0.0,
        }},
    ],

    # Start of every interaction: torso and neck slowly to center (face front).
    # Design doc: the torso turns toward the student first, THEN the neck
    # centers (the neck holds still while the torso moves).
    "sp_turn_to_student": [
        {"time": 1.5, "motors": {"torso": 0.0}},
        {"time": 2.3, "motors": {"neck": 0.0}},
    ],

    # Going to sleep / idle: torso and neck turned slightly away, shoulders
    # down. The ONLY gesture that does not end at 0.0.
    "sp_sleep_pose": [
        {"time": 1.5, "motors": {
            "torso": 0.3 * TORSO_LEFT, "neck": 0.2 * NECK_LEFT,
            "right_shoulder": 0.0, "left_shoulder": 0.0,
        }},
    ],

    # Greeting: right shoulder raises, small up-down 2 to 3 times, lowers.
    "sp_wave": [
        {"time": 0.6, "motors": {"right_shoulder": 0.5 * RIGHT_SHOULDER_UP}},
        {"time": 0.9, "motors": {"right_shoulder": 0.35 * RIGHT_SHOULDER_UP}},
        {"time": 1.2, "motors": {"right_shoulder": 0.5 * RIGHT_SHOULDER_UP}},
        {"time": 1.5, "motors": {"right_shoulder": 0.35 * RIGHT_SHOULDER_UP}},
        {"time": 1.8, "motors": {"right_shoulder": 0.5 * RIGHT_SHOULDER_UP}},
        {"time": 2.4, "motors": {"right_shoulder": 0.0}},
    ],

    # Goodbye: same as sp_wave, then torso turns slightly away and back.
    "sp_wave_goodbye": [
        {"time": 0.6, "motors": {"right_shoulder": 0.5 * RIGHT_SHOULDER_UP}},
        {"time": 0.9, "motors": {"right_shoulder": 0.35 * RIGHT_SHOULDER_UP}},
        {"time": 1.2, "motors": {"right_shoulder": 0.5 * RIGHT_SHOULDER_UP}},
        {"time": 1.5, "motors": {"right_shoulder": 0.35 * RIGHT_SHOULDER_UP}},
        {"time": 1.8, "motors": {"right_shoulder": 0.5 * RIGHT_SHOULDER_UP}},
        {"time": 2.4, "motors": {"right_shoulder": 0.0, "torso": 0.0}},
        {"time": 2.9, "motors": {"torso": 0.2 * TORSO_LEFT}},
        {"time": 3.6, "motors": {"torso": 0.0}},
    ],

    # Good answer: both shoulders up, hold about 1 s, down.
    "sp_celebrate": [
        {"time": 0.6, "motors": {
            "right_shoulder": 0.5 * RIGHT_SHOULDER_UP,
            "left_shoulder": 0.5 * LEFT_SHOULDER_UP,
        }},
        {"time": 1.6, "motors": {
            "right_shoulder": 0.5 * RIGHT_SHOULDER_UP,
            "left_shoulder": 0.5 * LEFT_SHOULDER_UP,
        }},
        {"time": 2.3, "motors": {"right_shoulder": 0.0, "left_shoulder": 0.0}},
    ],

    # Gentle "not quite", always followed by a hint: both shoulders quickly
    # up and down once.
    "sp_shrug": [
        {"time": 0.35, "motors": {
            "right_shoulder": 0.4 * RIGHT_SHOULDER_UP,
            "left_shoulder": 0.4 * LEFT_SHOULDER_UP,
        }},
        {"time": 0.8, "motors": {"right_shoulder": 0.0, "left_shoulder": 0.0}},
    ],

    # Modeling a polite "no" (use rarely): neck small left-right-left, center.
    "sp_head_shake": [
        {"time": 0.4, "motors": {"neck": 0.2 * NECK_LEFT}},
        {"time": 0.9, "motors": {"neck": -0.2 * NECK_LEFT}},
        {"time": 1.4, "motors": {"neck": 0.2 * NECK_LEFT}},
        {"time": 1.8, "motors": {"neck": 0.0}},
    ],

    # Thinking, deliberate pause: neck slowly to one side and back.
    "sp_thinking_look": [
        {"time": 1.2, "motors": {"neck": 0.3 * NECK_LEFT}},
        {"time": 2.0, "motors": {"neck": 0.3 * NECK_LEFT}},
        {"time": 3.0, "motors": {"neck": 0.0}},
    ],

    # Clarifying, understanding, gentle reaction: neck small move to one side
    # and back. Design doc: "small, slow neck movement" (calm, not a jolt).
    "sp_small_neck_move": [
        {"time": 0.8, "motors": {"neck": 0.15 * NECK_LEFT}},
        {"time": 1.6, "motors": {"neck": 0.0}},
    ],

    # Suggesting an activity: right shoulder raises a little and lowers.
    "sp_invite": [
        {"time": 0.6, "motors": {"right_shoulder": 0.3 * RIGHT_SHOULDER_UP}},
        {"time": 1.3, "motors": {"right_shoulder": 0.0}},
    ],

    # Giving directions ("turn left at..."): neck pans to one side, holds,
    # returns. Gigi's right is the student's left, matching "turn left".
    "sp_explain_direction": [
        {"time": 1.0, "motors": {"neck": -0.3 * NECK_LEFT}},
        {"time": 2.5, "motors": {"neck": -0.3 * NECK_LEFT}},
        {"time": 3.3, "motors": {"neck": 0.0}},
    ],
}
