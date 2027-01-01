---
name: pepi-drive-workflow
description: Use when changing anything in the pepi-drive game repo (code, models, sounds, commits, pushes).
---

# Working on pepi-drive

Two people work on this repo at the same time, both with AI.
Every push to main goes live to players within minutes.

## Before starting

- Run git pull --rebase.
- Look in the bugs folder and follow the pepi-drive-bugs skill, even if nobody mentioned bugs.
- Ask which area I'm working on (cargo, sound, cars...) and remind me to tell the other person. Stay in that area.

## Small or medium change

1. Make the change in src/. Never edit the built index.html.
2. Commit, then git pull --rebase.
3. Run npm ci if packages changed, then npm run build. Have me open index.html in Chrome and drive for 30 seconds.
4. Test it as the pepi-drive-testing skill says: a minute here, the rest on GitHub's computers in the background.
5. If it works, push to main. Push small and often. Do not wait for the long tests.

## Big or risky change (multiplayer, physics, new systems)

- Use a branch, for one day at most.
- Test it, merge it into main, delete the branch.

## Say how far you are

- During longer work, end some of your messages with a rough share of everything asked for, on a line of its own after an empty line: `60% done`.
- Only at checkpoints (a bug solved, tests started, tests through), when you are writing something anyway. Not in every message, and no message only for this.
- A rough guess is enough, do not measure or run anything for it. Count testing, notes and the push as well, not only the code.
- It may go down: new work came in, a test failed, something takes longer than thought. Then say why in a few words: `45% done (two new bugs came in)`.
- 100% only when nothing is left to do, not while tests still run or a push waits for a yes.

## Rules

- If main breaks, git revert first, fix later.
- Never force push to main.
- On a conflict, keep both people's work. If unsure, ask me.
- Don't reformat or clean up code you weren't asked to touch.
- src/art/cast.json (characters) and src/tapes.json (sounds): only one person changes these at a time. Ask me first.
- If you change what multiplayer syncs, raise PROTO in src/mods/net.js.

## Versions

MAJOR.MINOR.PATCH, set in src/version.js.

| Part | Goes up for |
| --- | --- |
| PATCH | bug fixes, balance, speed, texts, better models or sounds, more of something that already exists (another car, house or part). By itself, with every commit. |
| MINOR | a new system or mechanic, a new kind of enemy, landscape or goal, a core system rebuilt (road, damage, cargo, ending), or old saves that no longer load. |
| MAJOR | 1.0 is the release. After that: a new chapter or a game rebuilt from the ground up. |

Stages:

- Alpha, 0.x: systems are still being added and may change. We are here.
- Beta, the last 0.x before release, shown as "beta" beside the number: everything planned is in. Only fixes, balance, speed and polish, no new systems.
- Release, 1.0: the whole trip works from start to end, alone and with friends, with no known bug that stops a trip or loses a save.

The parts are counters, not decimals: 0.9 is followed by 0.10, and 0.23 is fine. Never jump to 1.0 because the numbers run out.

Several MINOR changes pushed together count as one step. In doubt it is a PATCH. Name the new version when you ask to push a MINOR; moving to beta or 1.0 is decided by both people. A new MINOR starts a new What's new list.
