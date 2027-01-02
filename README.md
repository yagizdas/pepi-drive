# PEPI: Drive

A first-person road trip in the browser. Get a worn-out car running, follow an endless deserted road, and find out where it goes.

**Play: https://yagizdas.github.io/pepi-drive/**

**Windows: [download PEPI-Drive-Setup.exe](https://github.com/yagizdas/pepi-drive/releases/latest/download/PEPI-Drive-Setup.exe)** (the same game in its own window; it fetches the newest version by itself, and works together with the browser version). The program is not signed, so Windows may say "Windows protected your PC": choose "More info", then "Run anyway".

- Needs a computer with keyboard and mouse. Tested in Chrome.
- Play alone or with up to six people: open "Play with friends" in the menu, open a room, and give your friends the five letters.
- Players connect directly to each other, with an encrypted relay as a fallback. There is no game server.

Built with [three.js](https://threejs.org) and [Rapier](https://rapier.rs). Sound recordings are listed in [CREDITS.md](docs/CREDITS.md).

## Build it yourself

Needs Node 22.

```sh
npm ci
npm run build
```

This writes `index.html`. Open it in Chrome.

## Work on it together

1. Make a branch, change files in `src/`, and run `npm run build` to try it.
2. Open a pull request. GitHub builds the page for every push and pull request; download it from the run's "Artifacts" section to play that version.
3. Merge into `main`. That publishes the game: a few minutes later everyone plays the new version.

`index.html` is not in git. It is one 13 MB file made from the source, so two people changing it would conflict every time. Edit `src/`, never the built page.

## Change buildings without code

Type `build` on the main screen of the game and press "Edit buildings". In Chrome, choose your copy of this repo once under "Choose the project folder"; the Windows program gives you the file to put into `src/art`. Or double-click `edit.cmd` (`npm run edit`), which saves by itself.

1. Choose a building on the left. It stands there alone. "Another version" shows how else the game may build it.
2. Hold the right mouse button to look around, fly with W A S D, Q and E.
3. Click something to select it. Drag moves it, arrow keys nudge it, R turns it, T and F tip it over, Alt and dragging turns or tips it freely, Delete removes it. "Add something" puts a new piece where you look. Ctrl+click selects several, and they move together. Ctrl+C and Ctrl+V copy to where the mouse points: furniture, pictures and spawners also into another building, what is built in only within its own kind. Ctrl+Z undoes.
4. Coloured boxes with a label are spawn areas: what may lie there and how likely. Click the label for the whole area, click one box again for a single spot. On the right you set the chance, the size (it then lies somewhere within that distance) and what spawns. New ones are under "Add something": "Spawners" for something by chance, "Items" for exactly one thing.
5. Click a sign to change its words on the right. They keep the size and colour of the old ones.
6. Pipes, machines, trim and other things built into the house can be moved, copied and removed. Drag an orange knob to stretch a single one, a hose up to the ceiling for example; signs and pictures too. Walls, floors and roofs stay. Doors and moving parts cannot be copied.
7. Lamps you put up give light and go with the switch in their room.
8. "Play" (P) lets you walk through the building as players get it, with everything that spawns. Esc leads back, and nothing you did there stays.
9. "Duplicate this building" makes a second motel (or laundry, or diner) that you can change on its own. By the road the game then uses both. Rooms of the motel can be chosen and duplicated in the same way.
10. "Published versions" at the bottom left shows how the buildings were before. You only look, until you press "Use this version".

Every change is saved at once in the file of that building, `src/art/places/<name>.json` (what stands by the road and a few special places: `src/art/arranged.json`). Commit and push, and a few minutes later everybody has it. The next person starts from your changes. Pull before you edit in a folder: the editor shows the files that lie there.

## Bug reports

Press 9 in the game, write what went wrong, and put the zip into a folder named `bugs` in your copy of this repo. Claude Code solves what lies there with its next task and removes the zip. Git ignores the folder.

## Where things are

| Folder | What is in it |
| --- | --- |
| `src/` | the game: `mods/` (features), `art/` (drawn things and characters), `tex/` (textures), `tapes.json` (sounds) |
| `docs/` | `CONTRACT.md` (how the parts fit together), `handoff/` (notes per area, start with its README), `CREDITS.md` |
| `test/` | check scripts; they expect Chrome at its usual place on a Mac |
| `tools/` | turns character models into `src/art/cast.json` |
| `app/` | the Windows program |
| `looks/` | the look comparison from which the gritty style was chosen |

## Before merging

The GitHub build only proves that the page builds; it does not play the game. Run the checks named under "Check before every release" in `docs/handoff/README.md` first. The Windows program loads the published page, so it only needs a new release when something in `app/` changes.

## Copyright

© 2026 [yagizdas](https://github.com/yagizdas) and [Badi-M](https://github.com/Badi-M). All rights reserved. You're welcome to read the code and suggest changes, but don't republish or sell the game or its parts without permission. Third-party parts keep their own licences. By contributing, you allow your changes to be used in the game, including in paid versions.
