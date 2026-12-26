// The last machine as you hear and feel it: asleep. A hum in the ground that comes and goes with its breath, a long sigh, now and then a groan. Nothing louder. What it looks like: src/art/sleeper.js.
// Its recordings have a file of their own (src/machine-tapes.json, CC0, see docs/CREDITS.md) and are played by sound.js like all others.
import * as T from 'three';
import { G, system } from '../core.js';
import { smooth, lerp, clamp } from '../lib.js';
import TAPES from '../tapes.json'; import OWN from '../machine-tapes.json';
import { run, LOOKS_AT, PASS } from '../art/beyond.js';
import { GREEN } from '../art/green.js';
Object.assign(TAPES, OWN);

const { sin, exp, random } = Math, v = new T.Vector3(), w = new T.Vector3(), u = new T.Vector3(), u2 = new T.Vector3();
// single sounds: loudness, metres at which it is still full, versions, seconds, what stands in for it if the recording fails. Loops: the same without versions
const SHOTS = { machine_steam: [.12, 40, 1, 2.3, 'steam_puff'], machine_groan: [.17, 60, 3, 4.1, 'metal_groan'] }, LOOPS = { machine_hum: [.2, 60, 8, 'hum'], machine_birds: [.13, 26, 14, 'insects'], machine_pass: [.3, 16, 4, 't_road', '@t_road'] };
let known = false; function learn() {
  const X = G.sfx?.studio; if (known || !X) return known; known = true;
  for (const [k, [loud, reach, n, len, like]] of Object.entries(SHOTS)) { X.SHOT[k] = { len, loud, reach, n, make: () => X.SHOT[like].make() }; G.sfx.names.push(k); }
  for (const [k, [loud, reach, len, like, tape]] of Object.entries(LOOPS)) { X.TRACK[k] = { len, loud, tape, make: () => X.TRACK[like].make() }; X.LOOP[k] = { reach, parts: [k], mix(s, g, r) { g[0] = 1; r[0] = s.pitch; return 18000; } }; G.sfx.loops.push(k); } return true;
}

let turns = 0, shut = 0, drone = null, seen = 0, groan = 14, soon = [];
const quiet = () => { if (drone) for (const l of drone) l.stop(); drone = null; soon = []; };
const at = (m, x, y, z) => new T.Vector3(x, y, z).applyQuaternion(m.q).add(m.p);
function later(name, p, vol, pitch, wait = 0) { soon.push({ name, p, vol, pitch, left: wait + p.distanceTo(G.camera.position) / 340 }); }        // sound is slow: from far away you see it move before you hear it

/* once per picture. t: seconds since it woke (0: asleep), end: 1 once everything has gone black */
export function moan(m, t, dt, end = 0) {
  const c = G.camera.position, d = Math.hypot(c.x - m.p.x, c.z - m.p.z), rig = m.mesh.userData.rig, out = run(rig, G.time, t, dt), near = smooth(520, 410, d) * (1 - end), foot = smooth(110, 18, d), up = smooth(1, 12, t); seen = performance.now();
  if (near <= 0) { if (drone) quiet(); return; } if (!learn()) return; if (G.paused) return;
  if (!drone) { const low = () => m.gone ? w.copy(c) : v.copy(m.p).setY(clamp(c.y, m.p.y + 2, m.p.y + 45)); drone = [G.sfx.loop('machine_hum', low, { deep: true }), G.sfx.loop('machine_birds', () => u.copy(at(m, 0, 5, -13)), { deep: true }), G.sfx.loop('machine_pass', () => rig.car ? u2.copy(rig.car.p) : m.p, { deep: true })]; for (const k in SHOTS) G.sfx.cook(k); G.sfx.cook('machine_stretch'); }
  drone[0].set({ vol: near * lerp(1, 1.5, smooth(70, 380, d)) * (.55 + .55 * rig.air) * (1 + .3 * up), pitch: .70 + .07 * rig.air + .16 * up });       // the hum is its breath

  drone[1].set({ vol: rig.green ? near * smooth(190, 25, d) * smooth(.9, .1, t) : 0, pitch: 1 });       // birds, from the picture. They are the first to notice the road
  drone[2].set({ vol: rig.car && t > 0 ? near * smooth(1, 6, t) * rig.car.k : 0, pitch: t > PASS - .35 ? .80 : 1.12 });
  if (t < GREEN.off[0]) shut = 0; else if (!shut) { shut = 1; if (rig.green && t < GREEN.off[0] + 1) G.sfx.clear?.('click', null, 1.3, .55); }
  if (out) { later('machine_steam', at(m, 0, 16, -16), .55 + .35 * foot + .3 * up, .40 + .06 * up); later('machine_steam', at(m, 0, 30, 40), .4, .31, .35); }      // out: a long low sigh, from the opening and from far in front
  if ((groan -= dt) < 0) { groan = lerp(24 + random() * 26, 9 + random() * 9, up); later('machine_groan', at(m, (random() - .5) * 36, 20 + random() * 25, random() * 30), .4 + random() * .3 + .4 * up, .48 + random() * .16); }      // now and then it moves in its sleep
  if (t <= 0) turns = 0; else [LOOKS_AT.to[0], LOOKS_AT.back[0]].forEach((s, i) => { if (t > s - .3 && turns === i) { turns = i + 1; if (t < s + 2) later('machine_stretch', at(m, 4, 48, 48), i ? .8 : 1, i ? .86 : .97); } });      // its neck, when the head comes round and when it goes back
  if (soon.length) soon = soon.filter(o => (o.left -= dt) > 0 || (G.sfx.play(o.name, o.p, o.vol * near, o.pitch), false));

  const a = foot * foot * .0009 * (.4 + rig.air) * (1 + up); c.y += sin(G.time * 27) * a; c.x += sin(G.time * 19 + 1) * a * .5;       // you feel it in the ground, hardly
}
system({ name: 'lastmachine', order: 61, init: learn, frame() { if (drone && performance.now() - seen > 400) quiet(); } });       // the machine itself is gone
