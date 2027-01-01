// What works in the yard of a depot and belongs to it: the platform with the goods for sale, the round plate, the belt to the hatch, the rubber strips, the scanner hoop. Modelled in tools/forge/make/site_depotmach.py
import * as T from 'three'; import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'; import { kit, MAT, group, damp, clamp, PI, TAU } from '../../lib.js'; import { cast } from '../moulds.js'; import { coat } from '../fabric.js';
import { C, quad, text, sheetMesh, BELT, PLATE, BACK } from '../robots.js';
const hb = -PI / 2, S = 'depotmach/', WEAR = { steel: .55, bare: .5, wood: .6, plastic: .5, sheet: .5 }, _m = new T.Matrix4(), _e = new T.Euler(); let fab = null;
// They stand under a roof or in a room: what lies on them is dust of their own, not the snow or sand of the land outside (the doors' material would take that).
// Moulds that never move against each other, as one mesh: [[name, x, y, z, { rx, ry, rz, and what cast() knows }], ...]. The other machines of the depot use it too
export const skin = g => { const m = new T.Mesh(g, fab ||= Object.assign(coat({ dust: { value: new T.Color('#5d5040') }, thing: true }), { shadowSide: T.DoubleSide })); m.castShadow = m.receiveShadow = true; return m; };
export const still = list => skin(mergeGeometries(list.map(([n, x = 0, y = 0, z = 0, o = {}]) => cast(n, { wear: WEAR, ...o }).fab.applyMatrix4(_m.makeRotationFromEuler(_e.set(o.rx || 0, o.ry || 0, o.rz || 0)).setPosition(x, y, z)))));

/* ---------- what goes round: ribs on the rubber, rollers under it, a wheel on the end of a drum. All in one mesh whose corners are moved, and only while it runs ---------- */
const LX = 2.28, R = .102, CY = .40, LOOP = 4 * LX + TAU * R, N = 24, SPEED = 1.15;      // as in site_depotmach.py: the drums stand at -LX and LX
// u metres along the belt, h over it: where that is and how it is turned, into P and Q at i
function round(u, h, nu, nv, P, Q, i) {
  u = (u % LOOP + LOOP) % LOOP; let x, y, a = 0; const top = 2 * LX, half = PI * R; if (u < top) { x = u - LX; y = CY + R + h; } else if (u < top + half) { a = (u - top) / R; x = LX + Math.sin(a) * (R + h); y = CY + Math.cos(a) * (R + h); } else if (u < 2 * top + half) { a = PI; x = LX - (u - top - half); y = CY - R - h; } else { a = PI + (u - 2 * top - half) / R; x = -LX + Math.sin(a) * (R + h); y = CY + Math.cos(a) * (R + h); }
  const c = Math.cos(a), s = Math.sin(a); P[i] = x; P[i + 1] = y; Q[i] = nu * c + nv * s; Q[i + 1] = nv * c - nu * s;
}
function runner() {
  const turns = [['wheel', -LX, CY, -.589, R], ...[-1.1, 0, 1.1].map(x => ['roller', x, CY - R - .054, 0, -.034])];      // what, its middle, the radius it rolls with
  const l = Array.from({ length: N }, (_, i) => cast(S + (i % 4 ? 'cleat' : 'cleat2'), { wear: .5 }).fab).concat(turns.map(([n]) => cast(S + n, { wear: WEAR }).fab), cast(S + 'band').fab), g = mergeGeometries(l), P = g.attributes.position, Q = g.attributes.normal, p0 = P.array.slice(), n0 = Q.array.slice(), many = l.map(k => k.attributes.position.count * 3);
  const set = s => {
    let i = 0; for (let k = 0; k < N; k++) for (const e = i + many[k], at = k / N * LOOP + s; i < e; i += 3) round(at + p0[i], p0[i + 1], n0[i], n0[i + 1], P.array, Q.array, i);
    turns.forEach(([, x, y, z, r], k) => { const a = -s / r, c = Math.cos(a), d = Math.sin(a); for (const e = i + many[N + k]; i < e; i += 3) { P.array[i] = x + p0[i] * c - p0[i + 1] * d; P.array[i + 1] = y + p0[i] * d + p0[i + 1] * c; P.array[i + 2] = z + p0[i + 2]; Q.array[i] = n0[i] * c - n0[i + 1] * d; Q.array[i + 1] = n0[i] * d + n0[i + 1] * c; } }); P.needsUpdate = Q.needsUpdate = true;
  }; P.setUsage(T.DynamicDrawUsage); Q.setUsage(T.DynamicDrawUsage); set(0); g.boundingSphere = new T.Sphere(new T.Vector3(0, CY, 0), 2.6); g.boundingBox = new T.Box3(new T.Vector3(-2.5, .2, -.7), new T.Vector3(2.5, .6, .7)); for (const k of ['aM', 'aG']) g.deleteAttribute(k); const m = new T.Mesh(g, MAT.rubber); m.receiveShadow = true; m.userData = { set, at: 0, v: 0 }; return m;
}

export function draw(g, { n, seed }) {
  const L = kit(), sg = [], X = BACK, hz = BELT.z, mid = (BELT.x0 + BELT.x1) / 2;
  g.add(still([[S + 'frame', mid, 0, hz], [S + 'pallet', 5.1, 0, -3.85], [S + 'stand', PLATE[0], 0, PLATE[2]], [S + 'board', X, 2.40, hz, { ry: hb }]]));
  L.box(.06, .1, 1.7, C.glow, X - .08, 2.25, hz); g.add(L.mesh('glow', false));
  sg.push(quad(text('DELIVERED', C.dark, C.yellow, 256, 64), 1.9, .42, X - .112, 2.65, hz, 0, hb), quad(text('CARGO FOR SALE', '#4e3920', C.cream, 384, 56), 1.44, .205, 3.431, .180, -3.85, 0, hb), quad(text('DELIVERIES', C.dark, C.yellow, 256, 96), .68, .25, PLATE[0] - .909, .202, PLATE[2], 0, hb)); g.add(sheetMesh(sg));
  const hk = still([[S + 'hoop']]), beam = kit().box(.04, 3.2, .05, '#7ff0d0', -2.05, 1.9, 0).box(.04, 3.2, .05, '#7ff0d0', 2.05, 1.9, 0).box(4, .04, .05, '#7ff0d0', 0, 3.6, 0).mesh('glow', false), sheetL = new T.Mesh(new T.PlaneGeometry(4.1, 3.4), new T.MeshBasicMaterial({ color: '#58e0bd', transparent: true, opacity: .13, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending })); sheetL.position.y = 1.85; sheetL.userData.ghost = true; const hoop = group(hk, beam, sheetL); g.add(hoop);
  const belt = runner(); belt.position.set(mid, 0, hz); g.add(belt); const rag = cast(S + 'strip', { wear: .5 }).fab, strips = Array.from({ length: 7 }, (_, i) => { const s = skin(rag); s.castShadow = false; s.position.set(X - .07 - i % 2 * .018, 1.98, hz - .78 + i * .26); g.add(s); return s; });
  const plate = still([[S + 'disc']]); plate.position.set(...PLATE); g.add(plate);
  return { hoop, beam, sheetL, belt, strips, plate };
}
// every frame. u: what draw() gave back, s: state of the depot (belt: 0 stands, 1 runs, 2 runs and something is going through the strips)
export function run(u, s, dt, time) {
  const b = u.belt.userData; if (s.belt || b.v) { b.v = clamp(b.v + dt * (s.belt ? 4 : -1.15), 0, SPEED); b.at = (b.at + b.v * dt) % (LOOP * 1000); b.set(b.at); }      // up to speed in a third of a second, runs out for one
  const pushed = s.belt === 2; u.strips.forEach((q, i) => { q.rotation.z = damp(q.rotation.z, pushed ? .95 + Math.sin(i * 2 + time * 9) * .12 : Math.sin(time * 1.3 + i) * .04, 9, dt); });
}
