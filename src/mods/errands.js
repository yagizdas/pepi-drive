// Where cargo is dropped off when it is not a depot: a yellow plate with a lamp on a post, at some buildings and under some bridges. Also the signs where a side road leaves, and the little list of what is on board and where it goes.
// Which places take cargo follows from the seed; the host only puts the plates and signs there while somebody is near.
import * as T from 'three';
import { G, define, spawn, remove, system, on, emit, get, LAYER } from '../core.js';
import { kit, group, hash } from '../lib.js';
import { PLACES, about } from '../words.js';

const bridges = (a, b) => { const l = [], seen = new Set(); for (let z = a - 60; z < b + 60; z += 60) { const f = G.road?.feature?.(z); if (f?.t === 'bridge' && !seen.has(f)) { seen.add(f); if (f.z >= a && f.z < b && f.z > 2500 && f.D > 1.8 && hash(Math.round(f.z), G.seed, 402) < .65) l.push(f); } } return l; };
const takes = p => p.post ? true : p.kind === 'building' && (p.on ? p.drop : hash(p.seed, 401) < (G.save?.road === 4 ? .85 : .4) && p.z > 2500), home = p => Math.round(p.home ?? p.z);
// every address between a and b: { k: 'p', id, z, name, side, turn }
function drops(a, b) {
  const l = []; for (const p of G.places?.plan(a, b) || []) if (takes(p)) l.push({ k: 'p', id: p.id, z: home(p), name: PLACES[p.type], side: p.on ? p.on.side : p.side, ...(p.on ? { turn: Math.round(p.on.z0) } : {}) });
  for (const f of bridges(a, b)) l.push({ k: 'p', id: 'under' + Math.round(f.z), z: Math.round(f.z), name: PLACES.bridge, side: hash(Math.round(f.z), 7) < .5 ? 1 : -1 }); return l.sort((a, b) => a.z - b.z);
}
G.errands = { drops, bridges };

/* ---------- the plate and its post ---------- */
const board = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return new T.MeshStandardMaterial({ map: t, roughness: .8, emissive: '#fff', emissiveMap: t, emissiveIntensity: .16 }); }, F = '"DIN Condensed","Arial Narrow",Arial,sans-serif';
let sign = null; const dropSign = () => sign ||= board(384, 128, x => { x.fillStyle = '#d6a72c'; x.fillRect(0, 0, 384, 128); x.strokeStyle = x.fillStyle = '#241f1b'; x.lineWidth = 8; x.strokeRect(9, 9, 366, 110); x.font = `900 78px ${F}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('DROP-OFF', 192, 70, 330); });
define('dropspot', { fixed: true, layer: LAYER.GROUND, tags: ['nograb'], state: { id: '' }, shape: [{ t: 'cyl', r: 1.5, h: .5, at: [0, -.18, 0], friction: 1 }],
  model() {
    const k = kit().cyl(1.5, 1.62, .1, '#4a4640', 0, .02, 0, 0, 0, 0, 28).cyl(1.56, 1.6, .5, '#3c3833', 0, -.27, 0, 0, 0, 0, 28).torus(1.38, .05, '#d6a72c', 0, .07, 0, Math.PI / 2, 0, 0, 32).box(.9, .02, .16, '#d6a72c', 0, .075, 0, 0, Math.PI / 4).box(.9, .02, .16, '#d6a72c', 0, .076, 0, 0, -Math.PI / 4).mesh('metal'); return group(k); } });
define('droppost', { fixed: true, bolts: () => 6e4, heft: () => 26, layer: LAYER.GROUND, tags: ['nograb'], state: { id: '' }, shape: [{ t: 'box', w: .12, h: 2.6, d: .12, at: [0, 1.3, 0] }, { t: 'box', w: 1.3, h: .46, d: .06, at: [0, 2.2, .03] }],      // its sign: a car knocks it over
  model() {
    const k = kit().cyl(.05, .06, 2.9, '#6d6a62', 0, 1.15, 0).box(1.3, .46, .05, '#241f1b', 0, 2.2, .03).cyl(.1, .13, .1, '#241f1b', 0, 2.62, 0).mesh('metal'), lamp = new T.Mesh(new T.SphereGeometry(.12, 14, 10), new T.MeshBasicMaterial({ color: '#ffb84a' })); lamp.position.set(0, 2.76, 0); lamp.userData.ghost = true;
    const g = group(k, lamp); for (const s of [1, -1]) { const m = new T.Mesh(new T.PlaneGeometry(1.22, .4), dropSign()); m.position.set(0, 2.2, .03 + s * .03); if (s < 0) m.rotation.y = Math.PI; g.add(m); } g.userData.lamp = lamp; return g; } });
const DARK = new T.Color('#5a3d16'), LIT = new T.Color('#ffd27a'), coin = v => [25, 10, 5, 1].flatMap(c => { const n = Math.floor(v / c); v -= n * c; return Array(n).fill(c); });
function pay(e, g) {
  const n = G.cargo.fare(g), l = coin(n), at = e.p.clone(); l.length > 8 && l.splice(7, 99, n - l.slice(0, 7).reduce((a, b) => a + b, 0)); G.cargo.puff(g.p, 16, { c: ['#d6a72c', '#cbb48c'], size: .07, speed: 1.5, up: 1.2, wide: .4 }); emit('delivered', g, n, at); if (g.state.box) g = G.crates.unpack(g); remove(g); G.sfx.play('good', at, .7);
  l.forEach((v, i) => { const a = i * 2.4; spawn('token', { pos: [at.x + Math.cos(a) * .3, at.y + .7 + i * .06, at.z + Math.sin(a) * .3], vel: [Math.cos(a) * .8, 2, Math.sin(a) * .8], state: { v } }); });
}
/* ---------- the sign in front of a side road ---------- */
const faces = new Map(), face = (lines, left) => { const key = lines.join('|') + left; if (!faces.has(key)) faces.set(key, board(640, 384, x => { x.fillStyle = '#2f4a3c'; x.fillRect(0, 0, 640, 384); x.strokeStyle = x.fillStyle = '#eadfc2'; x.lineWidth = 9; x.strokeRect(14, 14, 612, 356); x.save(); if (left) { x.translate(640, 0); x.scale(-1, 1); } x.beginPath(); x.moveTo(596, 192); x.lineTo(512, 108); x.lineTo(512, 164); x.lineTo(446, 164); x.lineTo(446, 220); x.lineTo(512, 220); x.lineTo(512, 276); x.fill(); x.restore(); x.textBaseline = 'middle'; x.textAlign = 'left'; const n = lines.length, h = n > 2 ? 92 : 112, px = n > 2 ? 78 : 92; lines.forEach((t, i) => { x.font = `900 ${px}px ${F}`; x.fillText(t.toUpperCase(), left ? 214 : 44, 196 + (i - (n - 1) / 2) * h, 384); }); })); return faces.get(key); };
define('forksign', { fixed: true, bolts: () => 1.6e5, heft: () => 90, layer: LAYER.GROUND, tags: ['nograb'], state: { l: [], left: 0 }, shape: [{ t: 'box', w: .14, h: 2, d: .14, at: [-1, 1, 0] }, { t: 'box', w: .14, h: 2, d: .14, at: [1, 1, 0] }, { t: 'box', w: 3, h: 1.8, d: .1, at: [0, 2.6, 0] }],
  model(e) { const k = kit().cyl(.06, .07, 3.4, '#6d6a62', -1, 1.7, .06).cyl(.06, .07, 3.4, '#6d6a62', 1, 1.7, .06).box(3.06, 1.86, .05, '#241f1b', 0, 2.6, .01).mesh('metal'), m = new T.Mesh(new T.PlaneGeometry(3, 1.8), face(e.state.l, e.state.left)); m.position.set(0, 2.6, -.03); m.rotation.y = Math.PI; return group(k, m); } });
// nobody says where the others go: a leaning post and a board with an arrow, no words
define('forkpost', { fixed: true, bolts: () => 6e4, heft: () => 24, layer: LAYER.GROUND, tags: ['nograb'], state: { l: [], left: 0 }, shape: [{ t: 'box', w: .16, h: 2, d: .16, at: [0, 1, 0] }],
  model(e) { const s = e.state.left ? 1 : -1, k = kit().box(.13, 2.1, .13, '#6b5a45', 0, 1.02, 0, .05, 0, .07), y = 1.72; k.box(1.15, .3, .045, '#8c7658', s * .22, y, -.09, 0, 0, s * -.05); for (const r of [1, -1]) k.box(.34, .08, .02, '#2c241c', s * .56, y - .02 + r * .055, -.12, 0, 0, s * r * -.7); k.box(.62, .07, .02, '#2c241c', s * .2, y, -.12, 0, 0, s * -.05); return group(k.mesh('matte')); } });

/* ---------- putting them there ---------- */
const top = (x, z) => { let y = G.height(x, z); for (let i = 0; i < 6; i++) y = Math.max(y, G.height(x + Math.cos(i) * 1.3, z + Math.sin(i) * 1.3) - .04); return Math.min(y, G.height(x, z) + .35); };      // on a slope the plate stands on its higher side, nothing of it is buried
const up = new Map(), yawQ = a => [0, Math.sin(a / 2), 0, Math.cos(a / 2)];
function plan(a, b) {
  const W = (G.roadW || 8) / 2, out = [], put = (key, z, x, y, yaw, kind, state, at = z) => out.push({ key, z, f: () => spawn(kind, { pos: [x - G.origin.x, y ?? G.height(x, at), at - G.origin.z], rot: yawQ(yaw), state }) }), drop = (key, z, x, y, yaw, id) => { put(key, z, x, y, yaw, 'dropspot', { id }); put(key + 'p', z, x - Math.sin(yaw) * 1.75, y ?? G.height(x, z), yaw, 'droppost', { id }, z - Math.cos(yaw) * 1.75); };
  for (const p of G.places?.plan(a, b) || []) if (takes(p) && p.road !== undefined) { const X = p.on ? z => G.road.trailX(p.on, z) : G.roadX, s = (hash(p.seed, 403) < .5 ? 1 : -1) * (p.post ? 5 : 8), z = p.road + s, h = Math.atan2(X(z + 5) - X(z - 5), 10), o = p.side * ((p.on ? 2.7 : W) + 2.7); const x1 = X(z) + Math.cos(h) * o, z1 = z - Math.sin(h) * o; drop('d' + p.id, z1, x1, top(x1, z1), h + (p.side > 0 ? -1 : 1) * Math.PI / 2, p.id); }
  for (const f of bridges(a, b)) { const s = hash(Math.round(f.z), 7) < .5 ? 1 : -1, x = G.roadX(f.z) + s * 7.5; drop('u' + Math.round(f.z), f.z, x, undefined, -s * Math.PI / 2, 'under' + Math.round(f.z)); }
  for (const t of G.road?.trails?.(a, b + 60) || []) { const z = t.z0 - 32; if (z < a || z >= b) continue; const l = G.places.plan(t.z0, t.z1).filter(p => p.on === t && (p.kind === 'depot' || p.drop)).map(p => p.kind === 'depot' ? 'Depot ' + p.n : PLACES[p.type]); const h = Math.atan2(G.roadX(z + 5) - G.roadX(z - 5), 10), o = t.side * (W + 2.6); put('f' + t.c, z - Math.sin(h) * o, G.roadX(z) + Math.cos(h) * o, undefined, h, l.length ? 'forksign' : 'forkpost', { l: l.slice(0, 3), left: t.side > 0 ? 1 : 0 }); }
  return out;
}
const made = z => !G.edge?.past || G.edge.past(z + 10) <= 0;
let next = 0, first = true;
function tend() {
  if (first) { first = false; for (const e of [...G.ents.values()]) if (['dropspot', 'droppost', 'forksign', 'forkpost'].includes(e.kind)) remove(e); }      // from a saved game: they are put up again
  const zs = [...G.players.values()].map(p => p.pos.z + G.origin.z), want = new Map(); if (!zs.length) return; for (const z of zs) for (const o of plan(z - 260, z + 620)) want.set(o.key, o);
  for (const [k, o] of want) if (!up.has(k) && made(o.z)) { const e = o.f(); e.mesh.userData.absZ = o.z; up.set(k, e); } for (const [k, e] of up) if (e.gone) up.delete(k); else if (!want.has(k) && zs.every(z => Math.abs(e.p.z + G.origin.z - z) > 700)) { remove(e); up.delete(k); }
  for (const e of up.values()) if (e.kind === 'dropspot') for (const g of G.ents.values()) { if (!g.def.goods || g.state.addr?.id !== e.state.id || g.holder || g.mount || g.hang || !g.body || Math.hypot(g.p.x - e.p.x, g.p.z - e.p.z) > 1.75 || Math.abs(g.p.y - e.p.y) > 1.6) continue; const v = g.body.linvel(); if (Math.hypot(v.x, v.y, v.z) < .4) { pay(e, g); break; } }
}
/* ---------- what is on board and where to: the nearest three, top left ---------- */
const box = document.createElement('div'); box.id = 'errands'; box.hidden = true; document.body.append(box); document.head.append(Object.assign(document.createElement('style'), { textContent: `
#errands{position:fixed;left:26px;top:20px;display:grid;gap:3px 16px;grid-template-columns:auto auto auto;padding:8px 14px;border-radius:12px;background:#1d1714b8;color:#e9dcc0;font-size:16px;line-height:20px;pointer-events:none;transition:opacity .2s}#errands[hidden]{display:none}body:not(.playing) #errands{opacity:0}#errands b{font-weight:800}#errands i{font-style:normal;text-align:right;font-variant-numeric:tabular-nums}#errands .near{color:#ffb84a}` }));
let html = ''; const esc = t => String(t).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
function list() {
  const p = G.me, car = p?.seat && get(p.seat.to), l = []; if (p && !p.dead && !G.view && G.hud?.words !== false && G.gauges !== false) for (const g of G.ents.values()) if (g.def.goods && g.state.addr && !g.state.offer && (g.id === p.held || car && G.cargo.boardOf(g) === car)) l.push(g); const z = p ? p.pos.z + G.origin.z : 0, by = new Map();
  for (const g of l) { const a = g.state.addr, k = a.id, o = by.get(k) || by.set(k, { a, n: [] }).get(k); o.n.push(about(g).name); } const rows = [...by.values()].sort((a, b) => Math.abs(a.a.z - z) - Math.abs(b.a.z - z)).slice(0, 3).map(({ a, n }) => { const to = a.turn && z < a.turn ? a.turn : a.z, d = to - z, near = d > -60 && d < 900, m = Math.abs(d); return `<b${near ? ' class="near"' : ''}>${esc(n[0])}${n.length > 1 ? ' +' + (n.length - 1) : ''}</b><span${near ? ' class="near"' : ''}>${esc(a.name)}${near ? a.side > 0 ? ', left' : ', right' : ''}</span><i>${m < 60 ? 'here' : m < 1000 ? Math.round(m / 50) * 50 + ' m' : (m / 1000).toFixed(1) + ' km'}${d < -60 ? ' back' : ''}</i>`; }).join('');
  if (rows !== html) { html = rows; box.innerHTML = rows; box.hidden = !rows; }
}
system({ name: 'errands', order: 41, frame() {
  if (G.time < next && next - G.time < 1) return; next = G.time + .4; if (G.host) tend(); list();
  const mine = new Set(); for (const g of G.ents.values()) if (g.def.goods && g.state.addr?.k === 'p' && !g.state.offer) mine.add(g.state.addr.id); for (const e of G.ents.values()) if (e.kind === 'droppost' && e.mesh.userData.lamp) e.mesh.userData.lamp.material.color.copy(mine.has(e.state.id) ? LIT : DARK);
} });
on('reset', () => { up.clear(); });
