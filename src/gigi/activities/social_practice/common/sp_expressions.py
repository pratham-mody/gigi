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
    "idle": [
        {"eyes": ["idle", "1"], "mouth": ["idle", "1"], "seconds": 1.0},
        {"eyes": ["blink", "3"], "mouth": ["idle", "1"], "seconds": 0.1},
        {"eyes": ["blink", "4"], "mouth": ["idle", "1"], "seconds": 0.1},
        {"eyes": ["blink", "3"], "mouth": ["idle", "1"], "seconds": 0.1},
        {"eyes": ["idle", "1"], "mouth": ["idle", "1"], "seconds": 0.8},
    ],
    "sleeping": [
        {"eyes": ["blink", "4"], "mouth": ["idle", "1"], "seconds": 1.0},
    ],
    "happy": [
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["happy", "16"], "mouth": ["smile", "8"], "seconds": 1.0},
        {"eyes": ["blink", "3"], "mouth": ["smile", "8"], "seconds": 0.1},
        {"eyes": ["happy", "16"], "mouth": ["smile", "8"], "seconds": 1.0},
    ],
    "listening": [
        {"eyes": ["idle", "1"], "mouth": ["idle", "1"], "seconds": 0.8},
        {"eyes": ["blink", "4"], "mouth": ["idle", "1"], "seconds": 0.1},
        {"eyes": ["idle", "1"], "mouth": ["idle", "1"], "seconds": 0.6},
        {"eyes": ["look_right", "10"], "mouth": ["idle", "1"], "seconds": 0.5},
        {"eyes": ["idle", "1"], "mouth": ["idle", "1"], "seconds": 0.6},
    ],
    "thinking": [
        {"eyes": ["look_left", "12"], "mouth": ["idle", "1"], "seconds": 0.5},
        {"eyes": ["look_left", "13"], "mouth": ["idle", "1"], "seconds": 0.5},
        {"eyes": ["look_up", "14"], "mouth": ["idle", "1"], "seconds": 0.8},
        {"eyes": ["look_left", "13"], "mouth": ["idle", "1"], "seconds": 0.4},
        {"eyes": ["look_up", "14"], "mouth": ["idle", "1"], "seconds": 0.8},
    ],
    "celebrating": [
        {"eyes": ["happy", "16"], "mouth": ["smile", "9"], "seconds": 0.5},
        {"eyes": ["idle", "1"], "mouth": ["smile", "9"], "seconds": 0.3},
        {"eyes": ["happy", "16"], "mouth": ["smile", "9"], "seconds": 0.5},
        {"eyes": ["idle", "1"], "mouth": ["smile", "9"], "seconds": 0.3},
        {"eyes": ["happy", "16"], "mouth": ["smile", "9"], "seconds": 1.0},
    ],
    "encouraging": [
        {"eyes": ["happy", "16"], "mouth": ["smile", "8"], "seconds": 0.5},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.5},
        {"eyes": ["look_right", "10"], "mouth": ["smile", "8"], "seconds": 0.4},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 1.0},
    ],
    "puzzled": [
        {"eyes": ["confused", "17"], "mouth": ["frown", "10"], "seconds": 0.8},
        {"eyes": ["look_up", "14"], "mouth": ["frown", "10"], "seconds": 0.5},
        {"eyes": ["confused", "17"], "mouth": ["frown", "10"], "seconds": 1.2},
    ],
    "understanding": [
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.4},
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.6},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 1.0},
    ],
    "nod": [
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.4},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.4},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.3},
        {"eyes": ["look_down", "15"], "mouth": ["smile", "8"], "seconds": 0.4},
        {"eyes": ["idle", "1"], "mouth": ["smile", "8"], "seconds": 0.5},
    ],
}
