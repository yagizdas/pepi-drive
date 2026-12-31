// What makes a building work: current (a generator that burns petrol, or a fuse box), running water, toilets that flush, an alarm, keys. Things like those in places.js, added to the same tables.
//   A place whose b.grid is set (art/homes.js) has current only while its generator runs or its fuse box is on: p.mains. Lamps, signs, fridges, pumps, washing machines and alarms all ask for it.
import * as T from 'three';
import { G, STEP, system, get, on, emit, touch } from '../core.js';
import { clamp, smooth, damp, PI, TAU } from '../lib.js';
import * as A from '../art/buildings.js';
import { post, count } from '../art/pumps.js';
import * as R3 from '../art/real.js'; const { rb, cy } = R3;
import { LOGIC, BOLTS, keep, live, rec, props } from './places.js';

const snd = (n, p, v = 1, r = 1) => G.sfx.play(n, p, v, r), sum = t => { let n = 0; for (const k in t?.mix || {}) n += t.mix[k]; return n; }, a = new T.Vector3(), all = (l, u = {}) => { const g = new T.Group(); g.add(...l); Object.assign(g.userData, u); return g; }, at = (o, x, y, z) => { o.position.set(x, y, z); return o; };
const placeOf = e => live.get(e.state.at), mains = e => G.mains(placeOf(e)), near = (e, d) => [...G.players.values()].some(p => p.pos.distanceToSquared(e.p) < d * d);
const wetM = (o = {}) => new T.MeshStandardMaterial({ color: '#bfd6da', roughness: .06, transparent: true, opacity: .55, depthWrite: false, ...o });
const box = (w, h, d, x, y, z) => ({ w, h, d, at: [x, y + h / 2, z] }), glow = c => new T.MeshBasicMaterial({ color: c, toneMapped: false });

/* ---------- current ---------- */
LOGIC.generator = {
  icon: 'turn', keep: ['on', 'tank', 'n'], loopOn: ['gen', .75, 1],
  list(e, p) { const s = e.state, h = get(p.held); return s.on ? [{ id: 'use', icon: 'turn', text: 'Stop' }] : [...(h?.state.tank?.mix.petrol > .1 && sum(s.tank) < s.tank.cap - .1 ? [{ id: 'fill', icon: 'drop', hold: .8, text: 'Fill up' }] : []), { id: 'use', icon: 'turn', hold: .7, text: 'Start' }]; },
  act(e, p, arg, id) {
    const s = e.state; if (id === 'fill') { const h = get(p.held), n = Math.min(h?.state.tank?.mix.petrol || 0, 2, s.tank.cap - sum(s.tank)); if (n <= 0) return; h.state.tank.mix.petrol -= n; s.tank.mix.petrol = (s.tank.mix.petrol || 0) + n; touch(h); snd('glug', e.p, .7); return keep(e); }
    if (s.on) { s.on = 0; snd('engine_off', e.p, .7, 1.3); return keep(e); } s.n = (s.n || 0) + 1; e.pull = G.time; if (sum(s.tank) < .02) { snd('starter_weak', e.p, .5, 1.3); return keep(e); } if (s.n % 3 && Math.random() < .55) { snd('starter_weak', e.p, .7, 1.2); emit('noise', e.p, .3, p); return keep(e); }
    snd('gen_start', e.p, .9); s.on = 1; keep(e); emit('noise', e.p, .6, p);
  },
  fixed(e) { const s = e.state; if (!s.on) return; if (s.tank.mix.petrol > 0) s.tank.mix.petrol = Math.max(0, s.tank.mix.petrol - .0022 * STEP); else { s.on = 0; snd('engine_off', e.p, .8, 1.1); keep(e); } if (G.time > (e.loud || 0)) { e.loud = G.time + 3; emit('noise', e.p, .3); } },
  kick(e) { if (e.state.on) { e.state.on = 0; snd('stall', e.p, .8); keep(e); } },
  frame(e, dt) { const s = e.state, p = placeOf(e), u = e.mesh.userData; if (p?.b?.grid?.by === 'gen') p.mains = !!s.on; u.m.position.y = s.on ? Math.sin(G.time * 70) * .0025 : 0; if (s.on && (u.t = (u.t || 0) + dt) > .22) { u.t = 0; G.puff?.(a.set(-.42, .3, .1).applyQuaternion(e.q).add(e.p), (Math.random() - .5) * .2, .55, (Math.random() - .5) * .2, '#5a5653', .09, 1.7, 1.6, .22); } },
};
A.MODEL.generator = () => { const m = R3.thingOf('portable_generator'); return all([m], { m }); }; A.SHAPE.generator = () => [box(.78, .55, .5, 0, 0, 0)]; BOLTS.generator = [1.2e4, 46];
LOGIC.fuses = {
  keep: ['on'], icon: 'turn', is: e => e.state.on === undefined ? !!placeOf(e)?.b?.grid?.on : !!e.state.on, list(e) { return [{ id: 'use', icon: 'turn', hold: .3, text: this.is(e) ? 'Switch off' : 'Switch on' }]; }, act(e) { e.state.on = this.is(e) ? 0 : 1; snd('lever', e.p, .9, .8); if (e.state.on) snd('zap', e.p, .35, .8); keep(e); emit('noise', e.p, .15); },
  frame(e, dt) { const on = this.is(e), p = placeOf(e), u = e.mesh.userData; if (p?.b?.grid?.by === 'box') p.mains = on; u.l.rotation.x = damp(u.l.rotation.x, on ? -.75 : .75, 16, dt); u.g.visible = on; },
};
A.MODEL.fuses = () => { const l = at(R3.partOf([R3.rb(.024, .17, .024, .008, '#8d2a1e', 0, .06, 0), R3.cy(.018, .018, .05, '#55585a', 0, 0, 0, { rz: PI / 2 })]), .215, .24, .04), g = at(new T.Mesh(new T.SphereGeometry(.009, 8, 6), glow('#7dff8a')), .1, .44, .11); return all([R3.thingOf('power_box_01'), l, g], { l, g }); }; A.SHAPE.fuses = () => [box(.44, .5, .12, .03, 0, .05)];
G.mains = p => !p || p.mains !== false && !p.dark;

// the telephone on the wall, and a pump with a counter that runs
BOLTS.phone = [1.4e4, 14]; A.MODEL.phone = () => { const h = new T.Group(); return all([at(R3.thingOf('korean_public_payphone_01'), 0, -.12, 0), h], { hand: h }); }; A.SHAPE.phone = () => [box(.4, .72, .28, 0, -.12, 0)];
const pumpWas = A.MODEL.pump, shapeWas = A.SHAPE.pump; A.SHAPE.pump = s => s.style === 'post' ? [box(.62, 1.66, .46, 0, 0, 0), box(.3, .4, .18, 0, 1.66, 0), box(.12, .56, .36, -.38, .64, .16)] : shapeWas(s); A.MODEL.pump = s => s.style === 'post' ? post(s) : pumpWas(s);
const oldFrame = LOGIC.pump.frame; LOGIC.pump.frame = (e, dt) => { oldFrame(e, dt); const u = e.mesh.userData, d = u.digits; if (!d) return; if (e.state.on || (e.state.dry && G.time - e.state.dry < .8)) u.n = (u.n || 0) + dt * 9; count(d, u.n || 0); };

/* ---------- water ---------- */
const streamG = new T.CylinderGeometry(.0065, .0095, 1, 8, 6).translate(0, -.5, 0), tapAct = (e, on) => { e.state.on = on ? 1 : 0; e.t0 = G.time; snd('squeak', e.p, .35, 1.2); if (e.state.dry && on) snd('dry_mouth', e.p, .5, .8); keep(e); };
const tap = {
  keep: ['on', 'dry'], icon: 'drop', list: e => [{ id: 'use', icon: 'drop', text: e.state.on ? 'Turn off' : 'Turn on' }], act(e) { tapAct(e, !e.state.on); }, loopIf: s => s.on && !s.dry, loopOn: ['tap', .8, 1],
  fixed(e) { const s = e.state; if (!s.on) return; if (s.dry) { if (G.time - (e.t0 || 0) > 1.2) { s.on = 0; keep(e); } return; } for (const p of G.players.values()) { const h = get(p.held), t = h?.state.tank; if (!t || !h.def.cap || h.p.distanceTo(e.p) > 1.7 || sum(t) >= h.def.cap) continue; t.mix.water = (t.mix.water || 0) + .3 * STEP; if ((e.k = (e.k || 0) + 1) % 30 === 0) touch(h); } },
  frame(e, dt) {                                                       // the first of it is brown
    const s = e.state, u = e.mesh.userData, on = s.on && !s.dry; u.run = damp(u.run || 0, on ? 1 : 0, on ? 9 : 14, dt); u.age = on ? (u.age || 0) + dt : 0; if (!on) u.old = Math.max(0, (u.old ?? 1)); else u.old = Math.max(0, (u.old ?? 1) - dt * .3);
    for (const [i, m] of u.jets.entries()) { m.visible = u.run > .03; const j = 1 + Math.sin(G.time * 31 + i * 9) * .09; m.scale.set(u.run * j, m.userData.l * clamp(u.age * 6 + (on ? 0 : 1)), u.run * (2 - j)); m.material.color.setRGB(.78 - .1 * u.old, .86 - .32 * u.old, .88 - .62 * u.old); }
    if (u.pool) { u.fill = damp(u.fill || 0, on ? 1 : 0, on ? .5 : .35, dt); u.pool.visible = u.fill > .02; u.pool.position.y = u.y0 + u.fill * .045; u.pool.scale.setScalar(.35 + u.fill * .65); u.pool.material.color.copy(u.jets[0].material.color); u.pool.rotation.y += dt * 2.2 * u.run; }
    if (on && u.splash && (u.t = (u.t || 0) + dt) > .1) { u.t = 0; G.cargo?.puff?.(a.set(0, u.splash, u.sz).applyQuaternion(e.q).add(e.p), 1, { c: ['#cfe2e6'], size: .012, up: .55, speed: .25, g: 5, life: .3, grow: 0 }); }
  } };
const hexOf = c => '#' + new T.Color(c).multiplyScalar(.8).getHexString();
const jet = (l, x, y, z, w = 1) => { const m = new T.Mesh(streamG, wetM({ opacity: .7 })); m.userData.l = l; m.position.set(x, y, z); if (w !== 1) { m.geometry = streamG.clone().scale(w, 1, w); } m.visible = false; return m; };
// a drinks machine: glass front, rows of cans and bottles behind it, a tray to reach into
A.MODEL.vending = s => { const c = s.c || '#8a3a2c', d = '#1c1b1a', body = [rb(.98, 1.84, .7, .035, c, 0, .96, -.01), rb(.9, .07, .62, .02, d, 0, .035, 0), rb(.9, .03, .02, .008, '#b9b4a6', 0, 1.62, .345)], steel = [rb(.17, .52, .03, .01, '#8d9090', .345, 1.18, .345), rb(.11, .2, .02, .008, '#6b6e6e', .345, 1.06, .362), cy(.012, .012, .02, '#d8d4c8', .345, 1.23, .362, { rx: PI / 2 }), rb(.05, .008, .02, .003, d, .345, 1.32, .361), ...[0, 1, 2, 3, 4, 5].map(i => cy(.011, .011, .012, '#cfcabb', .315 + (i % 3) * .03, 1.11 - Math.floor(i / 3) * .04, .372, { rx: PI / 2 })), rb(.62, .02, .03, .008, '#8d9090', -.11, .56, .345), rb(.62, .02, .03, .008, '#8d9090', -.11, 1.585, .345), rb(.02, 1.05, .03, .008, '#8d9090', -.42, 1.07, .345), rb(.02, 1.05, .03, .008, '#8d9090', .2, 1.07, .345)], dark = [rb(.6, 1.02, .02, .005, '#101314', -.11, 1.07, .336), rb(.5, .2, .03, .02, '#0c0b0a', -.11, .33, .338)], goods = [], C5 = ['#8a2f24', '#2f5f58', '#b58a34', '#c9c2ae', '#33506b', '#5d6a35'];
  for (let i = 0; i < 5; i++) { steel.push(rb(.58, .012, .03, .004, '#6b6e6e', -.11, .615 + i * .195, .352)); for (let j = 0; j < 6; j++) { if ((i * 5 + j * 3 + 1) % 8 === 0) continue; const q = C5[(i * 2 + (j >> 1)) % 6], x = -.355 + j * .098, y = .62 + i * .195; if (i % 2) goods.push(cy(.026, .026, .115, q, x, y + .06, .35, { seg: 14 }), cy(.022, .026, .008, '#c9c9c4', x, y + .121, .35, { seg: 14 })); else goods.push(cy(.027, .027, .1, q, x, y + .052, .35, { seg: 14 }), cy(.01, .026, .04, q, x, y + .122, .35, { seg: 14 }), cy(.011, .011, .014, '#d8d4c8', x, y + .148, .35, { seg: 10 })); } }
  const g = new T.Group(), glass = R3.partOf([rb(.6, 1.02, .006, .002, '#cfe0e2', -.11, 1.07, .385)], 'glass'), glow = at(new T.Mesh(new T.PlaneGeometry(.6, 1.02), new T.MeshBasicMaterial({ color: '#bfe0e4', transparent: true, opacity: .16, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false })), -.11, 1.07, .3835), top = at(A.label('COLD DRINKS', .84, .17, { bg: '#d9d2bd', fg: hexOf(c), lit: true }), 0, 1.745, .347); g.add(R3.partOf(body, 'enamel'), R3.partOf(steel), R3.partOf(dark, 'dark'), R3.partOf(goods, 'enamel'), glass); for (const m of g.children) m.castShadow = m.receiveShadow = true; g.add(glow, top); g.userData.lit = [glow, top]; return g; };
LOGIC.basin = { ...tap }; LOGIC.shower = { ...tap };
A.MODEL.basin = () => { const j = jet(.215, 0, .912, -.05), pool = at(new T.Mesh(new T.CircleGeometry(.185, 26).rotateX(-PI / 2).scale(1, 1, .84), wetM({ opacity: .6 })), 0, .715, .02); pool.visible = false; return all([R3.thingOf('basin'), j, pool], { jets: [j], pool, y0: .715, splash: .72, sz: -.05 }); }; A.SHAPE.basin = () => [box(.52, .2, .44, 0, .66, 0), box(.16, .66, .16, 0, 0, -.06)];
A.MODEL.shower = () => { const jets = []; for (let i = 0; i < 11; i++) { const n = i * 2.4, r = .055 * Math.sqrt(i / 11); jets.push(jet(1.9, Math.cos(n) * r, 2.02, -.2 + Math.sin(n) * r, .42)); jets.at(-1).rotation.set(Math.sin(n) * r * .9, 0, -Math.cos(n) * r * -.9); } return all([R3.thingOf('shower'), ...jets], { jets, splash: .13, sz: -.2 }); }; A.SHAPE.shower = () => [box(.86, .1, .86, 0, 0, 0), box(.14, 1, .12, 0, 1.05, -.38)];

/* ---------- the toilet: the handle goes down, water runs round the rim, turns, sinks away and slowly comes back ---------- */
const loos = new Set(), T1 = 9; on('spawn', e => { if (e.kind === 'wcseat') loos.add(e); }); on('remove', e => loos.delete(e));
export function wc() {
  const u = { uS: { value: 0 }, uA: { value: 0 }, uJ: { value: 0 } }, mat = (o, vert, frag) => { const m = new T.MeshStandardMaterial(o); m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;uniform float uS;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position;' + vert); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;uniform float uS,uA,uJ;').replace('#include <color_fragment>', '#include <color_fragment>\n' + frag); }; m.customProgramCacheKey = () => frag; return m; };
  const water = new T.Mesh(new T.RingGeometry(.0005, .128, 36, 9).rotateX(-PI / 2), mat({ color: '#7fa6a6', roughness: .06, transparent: true, opacity: .8 }, 'transformed.y-=uS*.075*exp(-dot(position.xz,position.xz)*420.);', 'float r=length(vW.xz)/.128,a=atan(vW.z,vW.x);float s1=sin(a*3.+uA+5./(r+.22)),s2=sin(a*7.+uA*1.6+9./(r+.3));float f=uS*(smoothstep(.1,.95,s1)*.7+smoothstep(.5,1.,s2)*.4)*(.3+.7*r);diffuseColor.rgb=mix(diffuseColor.rgb*(1.-uS*.55*exp(-r*r*9.)),vec3(.9,.95,.94),clamp(f,0.,1.));diffuseColor.a=mix(.78,.94,uS);'));
  const rim = new T.Mesh(new T.LatheGeometry([[.155, .392], [.143, .352], [.118, .305]].map(p => new T.Vector2(...p)), 40), mat({ color: '#dcebec', roughness: .08, transparent: true, side: T.DoubleSide, depthWrite: false }, '', 'float a=atan(vW.z,vW.x),k=sin(a*9.+vW.y*60.+uA*1.2)*.5+sin(a*23.+vW.y*90.+uA*2.1)*.5;diffuseColor.a=uJ*smoothstep(-.35,.7,k)*.75;'));
  for (const m of [water, rim]) { m.position.z = .06; m.scale.z = 1.22; } const h = new T.Group(); h.position.set(-.155, .7, -.158); h.add(R3.partOf([R3.cy(.014, .014, .03, '#9aa0a0', 0, 0, 0, { rx: PI / 2 }), R3.rb(.075, .014, .012, .005, '#9aa0a0', .03, 0, .016)])); const g = all([R3.thingOf('toilet'), water, rim, h]); g.position.y = -.38; return all([g], { u, water, rim, h });
}
export const flush = e => { if (G.time - (e.state.f ?? -99) < T1 - 2) { snd('click', e.p, .5, .8); return; } e.state.f = Math.round(G.time * 100) / 100; e.state.n++; touch(e); snd('latch', e.p, .5, 1.3); snd('flush', e.p, 1); emit('noise', e.p, .3, null); };
system({ name: 'utilities', order: 71, frame(dt) {
  const c = G.camera.position; for (const e of loos) { if (e.p.distanceToSquared(c) > 400) continue; const o = e.mesh.userData, t = G.time - (e.state.f ?? -99); if (!o.u) continue; const run = t < T1; if (!run && o.still) continue; o.still = !run;
    const swirl = run ? smooth(.25, .8, t) * (1 - smooth(3.1, 4.4, t)) : 0, lvl = run ? t < .9 ? 1 + .5 * smooth(.2, .9, t) : t < 3.2 ? 1.5 - 1.42 * smooth(1, 3.2, t) : .08 + .92 * smooth(3.6, 8.6, t) : 1; o.u.uS.value = swirl; o.u.uA.value += dt * (4 + swirl * 15); o.u.uJ.value = run ? smooth(.12, .4, t) * (1 - smooth(2.6, 4.2, t)) * .95 + (t > 3 ? .16 * (1 - smooth(6.5, 8.4, t)) : 0) : 0;
    o.water.position.y = .245 + .075 * lvl; const k = .4 + .6 * Math.min(1.15, lvl ** .6); o.water.scale.set(k, 1, k * 1.22); o.rim.visible = o.u.uJ.value > .01; o.h.rotation.z = run ? -1.0 * smooth(0, .12, t) * (1 - smooth(.7, 1, t)) : 0; }
} });

/* ---------- the alarm: a bell and a red lamp on the wall. Rings when something in the house breaks, a door is forced, or what lies here is taken; silent without current ---------- */
LOGIC.siren = {
  keep: ['on', 'dead'], loopIf: s => s.on && !s.dead, loopOn: ['firebell', 1, 1], can: s => !!s.on && !s.dead, icon: 'hand', kick(e) { const s = e.state; if (s.dead) return; if ((s.k = (s.k || 0) + 1) > 1) { s.dead = 1; s.on = 0; snd('crash_small', e.p, .7, 1.4); snd('zap', e.p, .6); } else snd('clang', e.p, .8, 1.3); keep(e); }, act(e) { this.kick(e); },
  fixed(e) { const s = e.state; if (!s.on) return; if (!mains(e)) { s.on = 0; return keep(e); } if (G.time > (e.next || 0)) { e.next = G.time + 1.4; emit('noise', e.p, 1); } if (G.time - s.on > 75) { s.on = 0; s.dead = 1; keep(e); } },
  frame(e) { const s = e.state, u = e.mesh.userData, m = mains(e) && !s.dead, k = s.on ? +((G.time * 2.2) % 1 < .5) : +(G.time % 3 < .12); u.l.visible = m && !!k; u.d.visible = !u.l.visible; const L = placeOf(e)?.b?.lamps.find(l => l.mode === 'siren'); if (L) L.k = m && s.on ? k : m ? k * .12 : 0; },
};
A.MODEL.siren = () => { const dome = R3.cy(.045, .05, .05, '#7a1a12', 0, .24, .05), l = at(new T.Mesh(new T.CylinderGeometry(.043, .048, .052, 14), glow('#ff3a22')), 0, .24, .05), d = R3.partOf([dome], 'enamel'), b = R3.partOf([R3.la([[.1, 0], [.098, .02], [.07, .045], [.01, .055], [0, .055]], '#8a2a1e', 0, 0, 0).rotateX(PI / 2).translate(0, .1, .045), R3.cy(.012, .012, .02, '#9aa0a0', 0, .1, .105, { rx: PI / 2 })]); return all([R3.partOf([R3.rb(.24, .3, .05, .012, '#6d6f6c', 0, .14, .024)], 'enamel'), b, d, l], { l, d }); }; A.SHAPE.siren = () => [box(.24, .3, .12, 0, 0, .06)];
export function ring(p) { for (const e of p.ents) if (!e.gone && e.state.t === 'siren' && !e.state.on && !e.state.dead && p.mains !== false) { e.state.on = Math.max(.01, G.time); keep(e); emit('alarm', p, e); return true; } return false; }
const theirs = id => { const p = live.get(id); if (p?.stage > 1 && p.b?.siren) ring(p); };
on('gaveway', (s, i, by) => { if (G.host) theirs(s.id); }); on('taken', (id, e) => { if (G.host && e.kind !== 'furn' && !/^place_(key|sock)/.test(e.kind)) theirs(id); }); on('forced', id => theirs(id));

/* ---------- a key with a number on it ---------- */
A.PROP.key = { mass: .1, shape: [{ w: .06, h: .02, d: .17 }], model: e => all([R3.partOf([R3.to(.022, .004, '#b59a55', 0, 0, -.052, { rx: PI / 2, seg: 16 }), R3.rb(.008, .005, .06, .002, '#b59a55', 0, 0, -.004), R3.rb(.018, .004, .008, .002, '#b59a55', .008, 0, .02), R3.rb(.014, .004, .006, .002, '#b59a55', .007, 0, .008)]), R3.partOf([R3.rb(.034, .012, .075, .006, '#7d2f22', 0, 0, .066, { n: 2 }).translate(0, 0, .0)], 'enamel'), ...(e.state.n ? [(m => { m.position.set(0, .0068, .07); m.rotation.x = -PI / 2; return m; })(A.label(String(e.state.n), .026, .03, { bg: '#e6dcc2', fg: '#2a2320' }))] : [])]) };
props();
