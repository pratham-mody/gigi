"""Face expressions for the Social Practice activity (data only).

Each expression is a list of 1 to 8 frames. A frame has exactly the keys
"eyes", "mouth" and "seconds". "eyes" and "mouth" are
[animation_name, frame_number_as_string]. After the last frame the face
stays on the last frame. See team/CONTRACT.md section 2.

The talking mouth (lip sync) and the listening ear icon are added
automatically by the runner. Do not add them here.
"""

from typing import Dict, List

EXPRESSIONS: Dict[str, List[dict]] = {
    # Neutral resting face.
    "idle": [
        {"eyes": ["idle", "1"], "mouth": ["idle", "1"], "seconds": 1.0},
    ],
    # Eyes closed. Nobody nearby, or the session has finished.
    "sleeping": [
        {"eyes": ["blink", "4"], "mouth": ["idle", "1"], "seconds": 1.0},
    ],
    # Friendly smile. Greetings, introductions, positive moments.
    "happy": [
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 1.0},
    ],
    # Attentive neutral face while the student talks.
    "listening": [
        {"eyes": ["idle", "1"], "mouth": ["idle", "1"], "seconds": 1.0},
    ],
    # Looking up and to the side. Processing, or a deliberate pause.
    "thinking": [
        {"eyes": ["look_up", "14"], "mouth": ["idle", "1"], "seconds": 0.8},
        {"eyes": ["look_left", "12"], "mouth": ["idle", "1"], "seconds": 0.8},
        {"eyes": ["look_up", "14"], "mouth": ["idle", "1"], "seconds": 0.6},
    ],
    # Big smile with lively eyes. A good answer or a completed task.
    "celebrating": [
        {"eyes": ["look_up", "14"], "mouth": ["smile", "9"], "seconds": 0.4},
        {"eyes": ["idle", "1"], "mouth": ["smile", "9"], "seconds": 0.4},
        {"eyes": ["look_up", "14"], "mouth": ["smile", "9"], "seconds": 0.4},
        {"eyes": ["idle", "1"], "mouth": ["smile", "9"], "seconds": 1.0},
    ],
    # Gentle, warm smile. Incomplete answer, retry prompt, "no rush".
    "encouraging": [
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.5},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 1.0},
    ],
    # Eyes to one side, neutral mouth. Answer unclear, or Gigi asks to clarify.
    "puzzled": [
        {"eyes": ["look_left", "12"], "mouth": ["idle", "1"], "seconds": 0.6},
        {"eyes": ["look_left", "13"], "mouth": ["idle", "1"], "seconds": 0.8},
    ],
    # Soft smile with a small downward glance. Calm acceptance, for example
    # when the student declines an invitation.
    "understanding": [
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.6},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 1.0},
    ],
    # Animated nod with the eyes (down, up, down, up) and a smile.
    # Acknowledging the student.
    "nod": [
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.5},
    ],
}
