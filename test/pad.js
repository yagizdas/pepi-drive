// The controller (src/mods/pad.js) with a made-up one:  KIT=test/vehicles/_kit.js, see test/places/run.sh
const pad = { id: 'Xbox test', index: 0, connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, () => ({ pressed: false, value: 0 })), hums: 0, vibrationActuator: { playEffect: async () => { pad.hums++; } } };
let asked = 0, bad = 0; navigator.getGamepads = () => { asked++; return [pad, null, null, null]; };
const ok = (n, g, note = '') => { if (!g) { bad++; console.error('FAIL ' + n + ' ' + note); } else console.log('ok   ' + n + (note !== '' ? '  (' + note + ')' : '')); };
const btn = (i, v = 1) => { pad.buttons[i] = { pressed: v > .1, value: v }; }, hit = async i => { btn(i); await frames(3); btn(i, 0); await frames(3); }, sticks = (x = 0, y = 0, rx = 0, ry = 0) => { pad.axes = [x, y, rx, ry]; };
const key = code => dispatchEvent(new KeyboardEvent('keydown', { code })) && dispatchEvent(new KeyboardEvent('keyup', { code }));
// off: nobody looks for it, nothing reacts
btn(7); sticks(1, -1, 1, 0); const yaw0 = me.yaw; await frames(20); ok('off: no controller is looked for', asked === 0, asked); ok('off: nothing moves', me.yaw === yaw0 && !input.held('Mouse0') && !G.pad.car); btn(7, 0); sticks();
G.pad.set(1); await frames(5); ok('on: found, but the keyboard stays in charge until it is touched', asked > 0 && G.pad.found === 'yes' && !G.pad.used && G.pad.name('KeyE') === null);
sticks(.2, .2, .2, .2); await frames(10); ok('a worn stick does nothing', !G.pad.used && me.yaw === yaw0); sticks();
// on foot
const z = straight(1500, 700); await goTo(z); await run(.5); const far = async (y, s = 1) => { sticks(0, y); await frames(3); await run(.6); const a = me.pos.clone(); await run(s); const d = Math.hypot(me.pos.x - a.x, me.pos.z - a.z) / s; sticks(); await frames(3); await run(.5); return d; };
const slow = await far(-.5), full = await far(-1); ok('half the stick is a slow walk', slow > .8 && slow < full * .75 && full > 3.2 && full < 4, `${J(slow)} and ${J(full)} m/s`);
sticks(0, -1); await frames(3); await hit(10); ok('left stick pressed: run', input.held('ShiftLeft')); await run(.6); { const a = me.pos.clone(); await run(1); ok('running is fast', me.pos.distanceTo(a) > 5.2, J(me.pos.distanceTo(a))); } sticks(); await frames(3); ok('let go: no longer running', !input.held('ShiftLeft'));
const y1 = me.yaw; sticks(0, 0, 1, 0); await wait(400); sticks(); await frames(2); ok('right stick turns the head to the right', me.yaw < y1 - .4, J(me.yaw - y1)); ok('the screen names the buttons', G.pad.name('KeyE') === 'X' && G.pad.name('Mouse0') === 'RT');
key('KeyU'); await frames(2); ok('one key: the letters are back', G.pad.name('KeyE') === null);
const sel = () => G.pockets.bag(me).state.sel, s0 = sel(); await hit(15); const s1 = sel(); ok('cross right: next pocket', s1 !== s0, `${s0} to ${s1}`);
// at the wheel
const car = carAt('muckle', z); await run(1); P.sit(me, car, 0); btn(2); await frames(2); let t = 0; while (!car.state.on && t < 8) { await run(.1); t += .1; } btn(2, 0); await frames(3); ok('X starts the engine', car.state.on, J(t));
car.state.auto = true; btn(7, .4); await frames(3); await run(5); const soft = kmh(car); btn(7, 1); await frames(3); await run(5); const hard = kmh(car); ok('the trigger is a real pedal', soft > 5 && hard > soft + 10, `${J(soft)} then ${J(hard)} km/h`); ok('right trigger is not a click in the car', !input.held('Mouse0')); ok('the hints name the triggers', G.pad.name('KeyW') === 'RT' && G.pad.name('KeyS') === 'LT' && G.pad.name('KeyA') === 'Left stick');
sticks(.3); await frames(3); await run(.6); const st1 = car.rt.st; sticks(1); await frames(3); await run(.6); const st2 = car.rt.st; ok('the stick steers by degrees', st1 < -.02 && st2 < st1 * 2, `${J(st1)} then ${J(st2)}`);
press('KeyA'); await frames(2); ok('a held key beats the stick', G.driver(car).steer === 1); press('KeyA', false); await frames(2); sticks(); btn(7, 0); btn(6, 1); await frames(3); await run(6); ok('left trigger brakes, then reverses', kmh(car) < 0, J(kmh(car))); btn(6, 0); await run(3);
const l0 = car.state.lights; await hit(12); await run(.1); ok('cross up: lights', car.state.lights !== l0); const g0 = car.state.gear; car.state.auto = false; await hit(5); await run(.3); ok('right shoulder: a gear up', car.state.gear !== g0, `${g0} to ${car.state.gear}`);
const h0 = pad.hums; emit('crash', car, 9, car.p.clone(), null); await frames(3); ok('a crash is felt', pad.hums > h0);
btn(7, 1); btn(0); await frames(3); G.pad.set(0); const n = asked; await frames(10); ok('off again: everything let go', !G.pad.car && !input.held('Space') && asked === n && G.driver(car).gas === 0);
btn(7, 0); btn(0, 0); console.log(bad ? bad + ' FAILED' : 'pad: all good'); return { bad };
