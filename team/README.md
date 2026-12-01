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

## One-time setup (everyone, about 10 minutes)

We use an AI coding agent that works on GitHub directly: it opens the repo,
edits files, runs the checks, and pushes to your branch. Nothing to install
on your laptop.

1. Accept the collaborator invite Pratham sends you (email or
   https://github.com/notifications).
2. Open your agent and connect GitHub:
   - **Claude Pro:** go to https://claude.ai/code, connect your GitHub
     account, and give it access to `pratham-mody/gigi`.
   - **ChatGPT Plus:** go to https://chatgpt.com/codex, connect your GitHub
     account, and set up an environment for `pratham-mody/gigi`.
3. Pick the repository `pratham-mody/gigi` and **your branch**:
   `scenarios` (Khushi), `face-voice` (Ishika) or `gestures` (Varuna).
4. You do NOT need to install Gigi. Your task file lists the one or two small
   packages your checks need; the agent installs them itself.

## Starting a session with your AI agent

Paste this as your first message every time (replace `<branch>` with your
branch name):

> I'm working on the `<branch>` branch of this repo. Read AGENTS.md, then
> team/CONTRACT.md, then team/tasks/`<branch>`.md. Tell me in simple words
> what is already done and what the next unchecked item in the checklist is.
> Then do only that item, run its check, show me the result, and commit and
> push it to the `<branch>` branch. Do not create a new branch.

Tips:
- One checklist item per session keeps the agent focused.
- Always look at the check output it shows you. If a check fails, say
  "the check failed, fix it and run it again".
- If the agent pushed to a new branch anyway (Codex sometimes does), tell
  Pratham; it is easy to fix.
- To see the preview GIFs, open them on github.com in your branch
  (`team/previews/...`).

## Start of each day

Ask your agent: "Update my branch with the latest main, then tell me what is
next in my checklist." This brings in everyone's merged work.

## Friday: open your pull request

On https://github.com/pratham-mody/gigi click **Pull requests > New pull
request**, set base `main` and compare `<your branch>`, click **Create pull
request**, and tell Pratham in the group chat. Deadline: Friday 6 pm.

## Rules that keep merging painless

- Only edit the files listed in your task file. If you think another file
  needs a change, message the owner.
- Use only names from `team/CONTRACT.md`.
- Commit small and often.
- If something is confusing, ask in the group chat before guessing.
