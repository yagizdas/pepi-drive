// Scrap plates welded onto a car. car.state.weld = { n, t, l, r } layers (0..3) on nose, tail, left, right. Built by art/weld.js.
// Each plate takes one rod of a welder (welding.js). A layer takes part of every blow from its side (softcar.js, carwreck.js), the nose hurts what it hits and spikes hurt what holds on (mobs.js). A hard crash tears layers off again.
import * as T from 'three';
import { G, on, emit, get, is, touch, spawn, remove, act } from '../core.js';
import { drop } from '../player.js';
import { input } from '../input.js';
import { clamp } from '../lib.js';
import { CARS } from '../cardata.js';
import { K, shift } from '../carwreck.js';
import { weldMesh } from '../art/weld.js';

const MAX = 3, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), q = new T.Quaternion(), rand = Math.random, NONE = { n: 0, t: 0, l: 0, r: 0 };
const carOf = e => { while (e?.mount) e = get(e.mount.to); return e?.def.parts && e.state.body ? e : null; };
const zoneAt = (e, x, z) => { const c = CARS[e.state.body], m = Math.min(.5, c.L * .14); return z > c.L / 2 - m ? 'n' : z < m - c.L / 2 ? 't' : x > 0 ? 'l' : 'r'; };
const zoneTo = d => Math.abs(d.z) > Math.abs(d.x) * .9 ? d.z > 0 ? 'n' : 't' : d.x > 0 ? 'l' : 'r';           // d in the car's own axes, pointing outwards
const local = (e, p) => a.copy(p).sub(e.p).applyQuaternion(q.copy(e.q).invert());

function weld(e, p, z) {
  const it = p && get(p.held); if (!G.host || !it || it.kind !== 'scrapplate' || !(z in NONE)) return; const w = { ...NONE, ...e.state.weld }; if (w[z] >= MAX || !G.rig?.auto && !G.welding.use(p)) return; w[z]++; e.state.weld = w; drop(p); it.holder = null; remove(it); if (e.rt) e.rt.dirty = true; e.body?.wakeUp(); touch(e);
  const at = place(e, z); G.sfx.play('weld', at, .9, .7); G.sfx.play('metal_dent', at, .6, .8); emit('noise', at, .3, p); emit('welded', e, z, w[z], p);
}
const place = (e, z) => { const c = CARS[e.state.body]; return V(z === 'l' ? c.W / 2 : z === 'r' ? -c.W / 2 : 0, c.bumperY, z === 'n' ? c.L / 2 + .2 : z === 't' ? -c.L / 2 - .2 : 0).applyQuaternion(e.q).add(e.p); };

G.weld = {
  MAX, level: (e, z) => e?.state.weld?.[z] || 0, zoneTo,
  mass: e => { const w = e.state.weld; return w ? (w.n + w.t + w.l + w.r) * 16 : 0; },
  toward: (e, dir) => { const w = e?.state.weld; return w ? w[zoneTo(a.copy(dir).applyQuaternion(q.copy(e.q).invert()))] : 0; },         // layers on the side that faces dir (world)
  // a blow of en at a point of the car: what is left of it, and perhaps a plate goes flying
  blow(e, g) {
    const w = e.state.weld; if (!w) return 1; const z = Math.abs(g.d.y) > .75 * g.d.length() ? null : zoneTo(a.copy(g.d).negate()), n = z && w[z]; if (!n) return 1; const k = 1 - .17 * n;
    if (G.host && g.en > 26 && rand() < clamp((g.en - 26) / 130, .1, .8)) { e.state.weld = { ...w, [z]: n - 1 }; e.rt.dirty = true; const at = place(e, z), l = e.body?.linvel() || a.set(0, 0, 0); spawn('scrapplate', { pos: at.toArray().map((v, i) => v + (i === 1 ? .35 : (rand() - .5) * .3)), vel: [l.x * .6 + (rand() - .5) * 5, 2.5 + rand() * 3, l.z * .6 + (rand() - .5) * 5] }); G.sfx.play('part_rip', at, 1, .9); touch(e); }
    return k;
  },
};

/* ---------- in your hands ---------- */
let lit = 0;
(G.handy ||= []).push((p, L, held, list) => {
  if (held?.kind !== 'scrapplate' || p.seat || !L?.p) return; const e = carOf(L.e); if (!e || (e.rt?.vs || 0) > 1) return; const at = local(e, L.p), z = zoneAt(e, at.x, at.z); if ((e.state.weld?.[z] || 0) >= MAX) return;
  const byHand = !G.rig?.auto; if (byHand && !G.welding.find(p)) return void list.push({ key: 'KeyE', icon: 'wrench', text: 'Needs a welder', shown: true });
  for (let i = list.length; i--;) if ((list[i].key || 'KeyE') === 'KeyE') list.splice(i, 1); list.push({ key: 'KeyE', icon: 'wrench', text: 'Weld it on', hold: byHand ? .35 : 1.5, e, id: 'weld', arg: z, ...(byHand && { run: () => G.welding.begin({ p, e: held, to: e, plate: z, send: () => act(e, 'weld', z) }) }) });
  if (!byHand && input.held('KeyE') && G.time > lit) { lit = G.time + .05; for (let i = 0; i < 3; i++) K.spark?.(L.p, (rand() - .5) * 2, 1.5, (rand() - .5) * 2); if (rand() < .3) G.sfx.play('weld', L.p, .35, .9 + rand() * .4); }
});

/* ---------- what everybody sees ---------- */
on('spawn', e => {
  const d = e.def; if (!d.parts || d.welds) return; d.welds = true; const old = d.act; d.act = (x, id, p, arg) => id === 'weld' ? weld(x, p, arg) : old?.(x, id, p, arg);
});
G.weld.show = e => {
  const w = e.state.weld, key = w ? `${w.n}${w.t}${w.l}${w.r}` : ''; if ((e.weldKey ?? '') === key) return; e.weldKey = key; if (e.weldMesh) { e.weldMesh.traverse(o => { o.userData.unbent?.dispose(); o.geometry?.dispose(); }); e.weldMesh.removeFromParent(); e.weldMesh = null; }
  if (w && w.n + w.t + w.l + w.r) { e.mesh.add(e.weldMesh = weldMesh(e.state.body, w, e.id)); e.dentShown = e.bendShown = -1; e.readyN = 0; if (e.bending) e.bending = null; }
};
