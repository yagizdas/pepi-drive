// The last machine as you feel it: a hum in the ground long before you see it, two rams that never stopped, steam, steel that shifts its weight, chain. What it looks like: src/art/behemoth.js.
// Its recordings have a file of their own (src/machine-tapes.json, CC0, see docs/CREDITS.md) and are played by sound.js like all others.
import * as T from 'three';
import { G, system } from '../core.js';
import { smooth, lerp, clamp } from '../lib.js';
import TAPES from '../tapes.json'; import OWN from '../machine-tapes.json';
import { run } from '../art/beyond.js';
Object.assign(TAPES, OWN);

const { sin, exp, random } = Math, v = new T.Vector3(), w = new T.Vector3(), DUST = '#6b5a48';
// single sounds: loudness, metres at which it is still full, versions, seconds, what stands in for it if the recording fails. Loops: the same without versions
const SHOTS = { machine_ram: [.36, 34, 2, 2.6, 'thunder_far'], machine_steam: [.12, 22, 1, 2.3, 'steam_puff'], machine_groan: [.17, 60, 3, 4.1, 'metal_groan'], machine_chain: [.15, 30, 3, 1.25, 'chain'] }, LOOPS = { machine_hum: [.2, 60, 8, 'hum'], machine_works: [.1, 24, 5.5, 'machine'] };
let known = false; function learn() {
  const X = G.sfx?.studio; if (known || !X) return known; known = true;
  for (const [k, [loud, reach, n, len, like]] of Object.entries(SHOTS)) { X.SHOT[k] = { len, loud, reach, n, make: () => X.SHOT[like].make() }; G.sfx.names.push(k); }
  for (const [k, [loud, reach, len, like]] of Object.entries(LOOPS)) { X.TRACK[k] = { len, loud, make: () => X.TRACK[like].make() }; X.LOOP[k] = { reach, parts: [k], mix(s, g, r) { g[0] = 1; r[0] = s.pitch; return 18000; } }; G.sfx.loops.push(k); } return true;
}

let drone = null, seen = 0, knock = 0, side = 0, groan = 9, chain = 5, soon = [];
const quiet = () => { if (drone) for (const l of drone) l.stop(); drone = null; soon = []; knock = 0; };
const at = (m, x, y, z) => new T.Vector3(x, y, z).applyQuaternion(m.q).add(m.p);
function later(name, p, vol, pitch, wait = 0) { soon.push({ name, p, vol, pitch, left: wait + p.distanceTo(G.camera.position) / 340 }); }        // sound is slow: from far away you see the blow before you hear it, and feel it first

/* once per picture. t: seconds since it woke (0: idling), end: 1 once everything has gone black */
export function moan(m, t, dt, end = 0) {
  const c = G.camera.position, d = Math.hypot(c.x - m.p.x, c.z - m.p.z), hit = run(m.mesh.userData.rig, G.time, t, dt), near = smooth(520, 410, d) * (1 - end), foot = smooth(110, 18, d), up = smooth(1, 12, t); seen = performance.now();
  if (near <= 0) { if (drone) quiet(); return; } if (!learn()) return; if (G.paused) return;
  if (!drone) { const low = () => m.gone ? w.copy(c) : v.copy(m.p).setY(clamp(c.y, m.p.y + 2, m.p.y + 45)); drone = ['machine_hum', 'machine_works'].map(n => G.sfx.loop(n, low, { deep: true })); for (const k in SHOTS) G.sfx.cook(k); }
  drone[0].set({ vol: near * lerp(1, 1.7, smooth(70, 380, d)) * (1 + .15 * foot) * (1 + .15 * up), pitch: .86 + .16 * up + .012 * sin(G.time * .37) }); drone[1].set({ vol: near * lerp(.6, 1, foot) * (1 + .3 * up), pitch: .8 + .3 * up + .015 * sin(G.time * .23 + 2) });

  if (hit) {
    const p = at(m, hit * 13.7, 3, -12.6); later('machine_ram', p, 1.2 - .4 * up, .94 - .06 * up); if (random() < .6 - .3 * up) later('machine_steam', at(m, hit * 13.7, 9, -16), .8, .85 + random() * .2, .9); knock = smooth(150, 14, p.distanceTo(c)); side = hit;
    if (d < 90) for (let i = 0; i < 5; i++) G.breaks?.mist(v.set((random() - .5) * 26, 11.4, -16 + random() * 24).applyQuaternion(m.q).add(m.p), DUST, 2, .5, .16, null, 2.4, 1.6); if (d < 60) G.breaks?.mist(p.clone().setY(m.p.y + .4), DUST, 9, 3.4, .32);
  }
  if ((groan -= dt) < 0) { groan = lerp(12 + random() * 18, 6 + random() * 8, up); later('machine_groan', at(m, (random() - .5) * 50, 20 + random() * 40, random() * 30), .8 + random() * .5 + .3 * up, .62 + random() * .3); }      // so much steel cannot stand still quietly
  if ((chain -= dt) < 0) { chain = 4 + random() * 9; const s = random() < .5 ? -1 : 1; later('machine_chain', at(m, s * 20, 5, -14 + random() * 44), .6 + random() * .5, .7 + random() * .3); }
  if (soon.length) soon = soon.filter(o => (o.left -= dt) > 0 || (G.sfx.play(o.name, o.p, o.vol * near, o.pitch), false));

  knock *= exp(-dt * 9); const a = knock * .032 + foot * foot * .0007 * (1 + up); c.y += sin(G.time * 41) * a - knock * .012; c.x += (sin(G.time * 29 + 1) * a + side * knock * .006) * .5;       // gone within half a second, and never enough to feel sick
}
system({ name: 'lastmachine', order: 61, init: learn, frame() { if (drone && performance.now() - seen > 400) quiet(); } });       // the machine itself is gone
