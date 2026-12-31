---
name: pepi-drive-bugs
description: Use at the start of EVERY task on the pepi-drive game, even when nobody mentions bugs. Checks the bugs folder, solves the reports in it along with the asked work, and removes the solved zips.
---

# The bugs folder

Players' bug reports (key 9 in the game) are dropped as zips into `bugs/` in the main checkout.

1. At the start of every task, look in there. Empty or missing: just go on.
2. Read each report (`tools/report.mjs` helps) and solve it along with what was asked. Unclear, or a big change to the game: ask first.
3. Once it is solved and checked, delete that zip. Keep the folder and every unsolved zip.
4. Say at the end what each report was and what changed.

Never push the folder or anything from it: reports hold saved trips and this repo is public.
