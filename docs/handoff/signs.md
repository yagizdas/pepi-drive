# The menu of road signs (2027-01-01)
Two menus, H changes between them (also the small words at the bottom left, and on the sign Other). The choice stays on this computer: `classic` in localStorage `pepi-drive.menu`. New players get the signs. `?classic` in the address forces the old one; every test that clicks buttons in `#menu` uses it.

- `src/mods/signs.js`: the signs, the drives between them, the wreck that comes by, keyboard, mouse, controller, sounds. `src/art/signs.js`: what a sign is made of. Road, sky and hours are those of `lobby.js`, without the camp (user: only the road and the signs).
- **Signs do nothing by themselves.** They call `G.menu.does` in menu.js. Something new in the menu: put it into menu.js first, then add a `put(…)` to a sign. Six settings stand on the sign, all of them on the board behind "All settings", which is the ordinary page of menu.js. Photos, What's new, bug reports and the steering wheel are such boards too (`over` in menu.js).
- **Esc in the game** opens the plain list over the frozen world, never the road: it has to be quick. With the new menu it only wears other colours (`body.enamel`). The HUD is not touched (user).
- **Into the game**: `G.signs.leave(then)` drives out (2 s), it gets black, then `then()` asks for the mouse. The browser only gives it within 5 s of a click, so do not make the drive much longer. Black stays until the world draws eight quick pictures in a row (`settle`), the world is paused until then. Whatever goes wrong: `stay()` goes back to the sign and `note` stands on it in red.
- **New trip** drives out too, saves `pepi-drive.again` and `pepi-drive.trip` in sessionStorage and reloads; the page then starts in the game and not in the menu. `trip` shows the blinking line of the road on the black; the trip after the last machine has none, that one is wholly black on purpose.
- `#boot` (template, style.css) is the loading screen. It only uses transform, because the page is busy while it loads.
- A plank is only painted again when what its `looks()` returns has changed. Far signs take turns.
- Seen from far away two faces close together flicker: `camera.near` is .3 on this road because of that.
- The freeze a second or two after the first start with a cold shader cache (up to 12 s on Windows) was there before, in both menus: ready.js prepares the world.
- Check: `TEST=1 node build.mjs x.html && node test/signmenu.mjs x.html <out>` (real Chrome, pictures of every sign).
- Not tried: a real controller on the signs, the Windows program. `app/test.mjs` still clicks the old list: press H there first, or set `classic`.
