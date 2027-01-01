---
name: pepi-drive-testing
description: Use whenever a change to pepi-drive has to be tested, before saying it is done or pushing it, when a bug should be found or reproduced, and when a new test is written. Says what to run here, what to send to GitHub's computers, and that nobody waits for it.
---

# Testing without making anybody wait

The game runs without a browser, faster than real time, with friends too (docs/handoff/fast.md). The same seed gives the same result, so a failure is a bug and not bad luck.

## After a change

1. **Think first, before any test runs.** What can this change really break, for somebody who plays? Then pick the tests that would notice exactly that. `PLAN=1 npm test` lists what the change can reach: that is a list to pick from, not an order. It names nearly everything as soon as a line changes that runs while the game loads. These tests draw nothing, so a change of looks, shaders or sound alone needs none of them, only a picture or a listen.
2. The choice is yours: do not ask and do not wait for an answer, start right away. Note it with the reason in one line of what you write anyway: "Tests: tornoff, tear, bonds, because only parts that come off behave differently."
3. Where they run:
   - **Up to 10**: here, by name: `JOBS=2 node test/fast.mjs test/<script> test/<script>`.
   - **More than 10**: on GitHub, `node tools/cloud.mjs` in the background. It always runs all of them, about four minutes, nothing goes live.
   - **A big update** (multiplayer, physics, saves, core.js, a new system, or many areas at once): all of them, on GitHub.
4. Say that it is done, what to try and what is still being tested. Then go on, nobody waits for GitHub. Push first, repair afterwards like a hotfix. Only what cannot be repaired later (old saves, what multiplayer sends) waits for the result before the push. GitHub once per finished piece of work, not after every small change: a new run stops the older one.
5. Something failed: repair it, run only that test again, say in one line what it was. The whole list once more only at the very end.

More than 10 are refused here. `HERE=1` lifts that: only when the person you work for asked for it, or when GitHub cannot be used and the change really needs more than 10 (say so, no need to ask). Not while the game is open on this computer.

A hotfix goes live after the tests of step 3 that run here. The tests never block a push.

## Which test for what

- Rules, physics, money, saves, friends: the fast tests.
- Pictures, sound, frame rate, a real connection: Chrome (`test/shot.mjs`, `test/net/live.mjs`), and only if that is what changed. No full runs in Chrome.
- "Did my change do anything else?": `AGAINST=origin/main node test/fast.mjs test/<script>` shows every line that came out differently.
- A big or risky change, or a hunt for bugs: `node tools/cloud.mjs night`. It also runs by itself every night on main if something changed; GitHub mails the result if it fails.

## Rules that must always hold

These tests need no new lines when something new is added to the game, they find it by themselves:

- `items/every.js`, `net/every.mjs`: every thing, everything it offers, alone and done by a friend.
- `places/every.js`: everything in every kind of place.
- `places/comeback.js`, `places/saveload.mjs`: whoever comes back or loads finds the world as it was.
- `vehicles/anycar.mjs`: any body with any parts drives and survives saving.
- `net/dropout.mjs`, `net/chaos.mjs`: nothing is lost or doubled, everybody sees the same.

`ONLY=<kind>` tries one thing, `LOUD=1` (`SAY=1` with friends) says every step, `SEED` another world.

## Writing one

- Prefer a rule for everything over a check of one thing. Add it to `test/fast/good.txt`, a wide version of it to `night.txt`.
- A test that did nothing must fail. Put the bug back once and see that the test notices.
- When a new test fails, suspect the test first: still rolling, not built yet, player in an impossible spot. Then the game.
- A repaired bug gets a test only if none of the rules above would have caught it.

## Mind

- `tools/cloud.mjs` sends what is in the folder to a short-lived side branch of a public repo: nothing private in there.
- Two tests at a time on a computer somebody is working on.
