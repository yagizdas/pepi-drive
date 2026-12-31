---
name: pepi-drive-lean-work
description: Use for any list of changes to pepi-drive that should be finished in one go without wasting tokens or time. Says when to use subagents, how to test, how to look at pictures and how to finish. Also use when somebody says "same protocol", "lean" or "efficient".
---

# Doing a list of changes without waste

Follow pepi-drive-workflow for pulling, pushing and the shared files. This page is about how to work.

## Start

1. Read docs/handoff/README.md and only the handoff pages of the areas you will touch. They are shorter than the code.
2. Put the points in order: what players are blocked by first, small fixes together, the big one last.
3. Something unclear that changes what gets built: ask once, at the start, all questions together. Otherwise pick the sensible answer and say so at the end.

## Subagents

- Do the work yourself by default. A subagent has to learn the code from nothing, and that is the expensive part.
- Use one only as a throwaway context window: a separate piece that needs a lot of reading or many pictures, and whose result fits in a few lines (a new model, a hunt for one bug, checking a long log).
- Give it the exact files, the rules that matter, what to hand back and in how many lines. Never two agents in the same file.

## While working

- Find with grep and line ranges. Do not read whole files that are not going to change much.
- Make all edits for one point together, then build once.
- One script that checks five things is better than five scripts. Aim for about a minute.
- Run checks that do not depend on each other at the same time, four browsers at most.
- Pictures: glue many into one sheet and look at that. Single pictures only for a detail.
- When a check fails twice for the same reason, stop and find the cause before running it again.

## Tests worth knowing

- `npm test` first: the whole game without a browser, also with friends, and only what the change can reach. `node test/fast.mjs test/<script>` runs one, `AGAINST=origin/main` shows what a change changed (docs/handoff/fast.md). Use a real browser only for what is seen or heard.
- `sh test/places/run.sh script.js outdir` runs a script inside the whole game, with helpers from test/places/_real.js
- `node test/menu.mjs`, `node test/net/guest.mjs`, `node test/net/coop.mjs`
- Change what friends see: run at least one test from test/net.

## Finish

1. Run the tests of every area you touched. Say plainly what failed or was not run.
2. Write what the next person cannot see from the code into the handoff page of that area, a few lines.
3. Commit. Push only if the person you work for has said so for this work. Then look whether the page really went live.
4. Report in a few lines: what changed, what to try, which files the other person should know about.

This repo is public: no names, addresses, keys or private notes in code, commits or docs.
