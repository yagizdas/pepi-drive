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
4. If it works, push to main. Push small and often.

## Big or risky change (multiplayer, physics, new systems)

- Use a branch, for one day at most.
- Test it, merge it into main, delete the branch.

## Rules

- If main breaks, git revert first, fix later.
- Never force push to main.
- On a conflict, keep both people's work. If unsure, ask me.
- Don't reformat or clean up code you weren't asked to touch.
- src/art/cast.json (characters) and src/tapes.json (sounds): only one person changes these at a time. Ask me first.
- If you change what multiplayer syncs, raise PROTO in src/mods/net.js.
