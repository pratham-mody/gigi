# Instructions for AI coding assistants (Team Compass fork of Gigi)

This repository is a fork of the Gigi social robot platform (`gogordon-iu/gigi`).
Team Compass (Group 1, I440/540 Human-Robot Interaction, Indiana University) is
adding ONE new activity: **Social Practice**, where Gigi helps international
students practice everyday English conversations.

## Step 1: Find out which task you are working on

Run this command in the terminal:

```
git branch --show-current
```

The result is one of: `core`, `scenarios`, `face-voice`, `gestures`.

Then open and follow **exactly** the matching task file:

| Branch | Task file | Owner |
|---|---|---|
| `core` | `team/tasks/core.md` | Pratham |
| `scenarios` | `team/tasks/scenarios.md` | Khushi |
| `face-voice` | `team/tasks/face-voice.md`, then `team/tasks/face-voice-flat.md` | Ishika |
| `gestures` | `team/tasks/gestures.md` | Varuna |

If the branch is `main` or something else, STOP and ask the user which of the
four branches is theirs, then switch to it (`git checkout <branch>`). The user
may also tell you their branch directly in their first message; trust that.

## Step 2: Read the shared contract

`team/CONTRACT.md` defines the names and file formats that connect everyone's
work (face names, gesture names, scenario file format). **Never invent a new
face name, gesture name, or field name.** If the task seems to need one, stop
and tell the user to ask the owner listed in `team/CONTRACT.md`.

## Hard rules (apply to every branch)

1. **Only create or edit the files listed under "Files you own" in your task
   file.** Do not touch any other file in the repository, including existing
   Gigi code, `README.md`, `pyproject.toml`, or other people's files. This is
   what keeps merging painless.
2. Do not install, upgrade, or remove packages in `pyproject.toml`.
3. Do not add large files (models, videos, audio over 1 MB) to git.
4. Do not commit `motorData_calibrated.json`, `.env`, passwords, or keys.
5. Use plain ASCII straight quotes (`"` and `'`) in all code and JSON. Never
   use curly quotes.
6. Keep data files (`sp_expressions.py`, `sp_gestures.py`, scenario JSON)
   free of imports other than `typing`, so they can be loaded on any laptop
   without installing Gigi.
7. Before saying the work is done, run every check listed under "How to check
   your work" in the task file and show the user the output.
8. Explain to the user, in simple words, what you changed and why. The team
   members are not experienced programmers.
9. Git: commit only your own files, with a short clear message, and push to
   the user's branch (`scenarios`, `face-voice`, `gestures` or `core`).
   Never push to `main`, never create a new branch, and never open a pull
   request unless the user asks. If your tool forces a new branch, tell the
   user so they can let Pratham know.
10. Install only the packages your task file names (for example
    `pip install pillow`). Never run `pip install -e .` (Gigi itself is not
    needed for these tasks).

## Background you can rely on

- Robot: Orange Pi 5 Pro, 7 inch screen, USB mic, speaker, USB camera,
  4 servos: **neck (pans left/right), torso (pans left/right), left shoulder
  (up/down), right shoulder (up/down)**. There are **no elbow servos** and the
  neck **cannot tilt (no nodding with the head)**.
- Everything runs offline on the robot. No cloud APIs.
- The camera is NOT used to read emotions. Gigi never claims to understand the
  student's body language.
- Demo date: Tuesday, December 8, 2026. Full schedule: `team/README.md`.
