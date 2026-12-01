# Team Compass: Social Practice activity for Gigi

Gigi helps newly arrived international students practice everyday English
conversations: meeting someone new, asking for help, and making plans. Gigi
speaks, listens, reacts with facial expressions and servo gestures, gives
gentle hints, and explains the social convention behind each exchange.
Everything runs offline on the robot.

- Scenario design: `team/reference/scenario_design.md`
- Shared names and file formats: `team/CONTRACT.md`
- Your task: `team/tasks/<your-branch>.md`

## Roles

| Person | Branch | Task file | Builds |
|---|---|---|---|
| Pratham | `core` | `team/tasks/core.md` | Runner, answer matching, IR sensor, simulator, merging, robot deployment |
| Khushi | `scenarios` | `team/tasks/scenarios.md` | The three scenarios as JSON files, plus test cases and a validator |
| Ishika | `face-voice` | `team/tasks/face-voice.md` | Face expressions, face previewer, pronunciation fixes |
| Varuna | `gestures` | `team/tasks/gestures.md` | Servo gestures, gesture previewer |

Nobody except Pratham needs the robot before Saturday. Every task can be done
and checked on a normal laptop.

## Schedule

| Day | Khushi (scenarios) | Ishika (face and voice) | Varuna (gestures) | Pratham (core) |
|---|---|---|---|---|
| **Wed Dec 2** | Setup. Scenario 1 JSON + tests. Validator. | Setup. All 10 expressions. Previewer working. | Setup. All 12 gestures. Validation test. | Matcher + text simulator pushed to `main` by night. |
| **Thu Dec 3** | Scenarios 2 and 3 JSON + tests. Try S1 in the text simulator. | Preview GIFs committed. Pronunciation list from Khushi's lines. | Stick figure previewer + GIFs committed. | Robot runner: speak, face, gesture, listen. |
| **Fri Dec 4** | All 3 scenarios pass validator and matcher checks. **Pull request by 6 pm.** | Final tweaks. **Pull request by 6 pm.** | Final tweaks. **Pull request by 6 pm.** | IR sensor, entry point, merge all PRs, deploy to Gigi. |
| **Sat Dec 5** | Group session on Gigi: run every scenario, fix keywords. | Group session: check every face on the real screen. | Group session: check directions and speed of every gesture on the real servos. | Run the session, deploy fixes. **Feature freeze at end of day.** |
| **Sun Dec 6** | Group session: full run-throughs, last fixes. | Same. | Same. | Tag `demo-dec8`, auto-start on boot. |
| **Mon Dec 7** | Rehearsal with slides. Record backup video. | | | |
| **Tue Dec 8** | **Demo** | | | |

## One-time setup (everyone, about 15 minutes)

1. Install **Git** (https://git-scm.com/downloads), **GitHub Desktop**
   (https://desktop.github.com), and **Python 3.10, 3.11 or 3.12**
   (https://www.python.org/downloads, tick "Add Python to PATH" on Windows).
2. Accept the collaborator invite Pratham sends you on GitHub.
3. In GitHub Desktop: File > Clone repository > `pratham-mody/gigi`.
4. Switch to your branch: in GitHub Desktop click "Current branch" at the top
   and pick your branch (`scenarios`, `face-voice` or `gestures`).
5. Open the folder in your AI coding tool (Claude Code, Cursor, VS Code with
   Copilot, or similar).
6. You do NOT need to run `pip install -e .` or install Gigi. Your task only
   needs Python plus one or two small packages listed in your task file.

The repository has some large model files. If cloning is slow, that is normal
the first time.

## Starting a session with your AI assistant

Paste this as your first message every time:

> Read AGENTS.md, then team/CONTRACT.md, then the task file for my current
> git branch. Tell me in simple words what is already done and what the next
> unchecked item in the checklist is. Then do only that item, run its check,
> and show me the result.

If you use a chat website (ChatGPT, Claude.ai) instead of an editor tool,
upload or paste `AGENTS.md`, `team/CONTRACT.md` and your task file at the
start of the chat.

## Daily Git routine (GitHub Desktop)

1. **Start of the day:** click "Fetch origin", then "Pull origin".
   Then Branch > "Update from main" (gets everyone's merged work).
2. **While working:** after each finished checklist item, write a short
   summary (for example "Add sp_wave gesture") and click "Commit to
   <your branch>".
3. **End of the day:** click "Push origin".
4. **When your work is ready (Friday by 6 pm at the latest):** click
   "Create Pull Request", target branch `main`, and tell Pratham on the group
   chat.

Command-line version, if you prefer it:

```
git checkout <your-branch>
git pull
git merge origin/main
# ...work...
git add <your files>
git commit -m "Short description"
git push
```

## Rules that keep merging painless

- Only edit the files listed in your task file. If you think another file
  needs a change, message the owner.
- Use only names from `team/CONTRACT.md`.
- Commit small and often.
- If something is confusing, ask in the group chat before guessing.
