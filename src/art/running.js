// What a wheel is fixed to: brake, hub, arms or a stiff axle, springs, dampers, the rods of the steering. The pieces come from tools/forge/make/running.py (one picture for all),
// here they are cut to the measure of a car and joined to ONE mesh with a matrix for every piece that moves (a skinned mesh without bones): one draw call a car, no shadow of its own.
//   running(c, shell) => { mesh, set(slot, x, y, z, turn, lean, th, kind, round), clear(axle, off), draw() }      mods/vehicles.js calls set for every wheel and then draw, every frame somebody is near
//   RUN: what is under which car, for each axle [how it is hung, brake]. A car may bring its own as `run` in cardata.js; without either: see plan()
//        arms  two wishbones and a spring round its damper (with a shaft if that axle drives)    leaf  stiff axle on leaf springs    coil  stiff axle on coils, held by rods    fork  one wheel in front    hub  only the brake
//   SEAT: where a wheel is bolted on: [x of that face from its middle, how much room there is round the brake]. For wheels drawn by wheel() in cars.js: seatOf()
import * as T from 'three'; import { WHEELS } from '../cardata.js'; import * as Th from './things.js'; import * as Legs from './legs.js';

const PIECES = 'running', clamp = (v, a, b) => Math.min(b, Math.max(a, v)), lerp = (a, b, k) => a + (b - a) * k;
export const RUN = {
  pip: { F: ['arms', 'drum'], B: ['arms', 'drum'], col: '#8f3b2c' }, mallow: { F: ['arms', 'drum'], B: ['leaf', 'drum'], col: '#4c4a46' }, wattle: { F: ['arms', 'disc'], B: ['arms', 'drum'], col: '#5d7078' }, muckle: { F: ['leaf', 'drum'], B: ['leaf', 'drum'] }, pantry: { F: ['arms', 'disc'], B: ['leaf', 'drum'], col: '#4c4a46' },
  shiv: { F: ['arms', 'disc'], B: ['arms', 'disc'], col: '#d3a32c' }, tippet: { F: ['fork', 'drum'], B: ['leaf', 'drum'], col: '#6c6a62' }, choir: { F: ['leaf', 'drum'], B: ['leaf', 'drum'] }, grub: { F: ['coil', 'drum'], M: ['coil', 'drum'], B: ['coil', 'drum'], col: '#a8842c' }, nettle: { F: ['arms', 'disc'], B: ['coil', 'disc'], col: '#c23a26' },
  tusker: { F: ['coil', 'disc'], B: ['coil', 'disc'], col: '#c8742a' }, drover: { F: ['leaf', 'drum'], M: ['leaf', 'drum'], B: ['leaf', 'drum'] }, limo: { F: ['arms', 'drum'], B: ['leaf', 'drum'], col: '#4c4a46' }, weevil: { F: ['leaf', 'drum'], B: ['leaf', 'drum'] }, foreman: { F: ['hub', 'drum'], M: ['hub', 'drum'], B: ['hub', 'drum'] },
};
export const SEAT = { wheelCrumb: [.030, .094], wheelPlain: [.026, .160], wheelPillow: [.040, .160], wheelMudlark: [.022, .175], wheelLick: [.018, .182], wheelCarter: [-.044, .250], wheelGrubber: [.002, .212], wheelHalo: [.036, .208], wheelSpoke: [-.062, .180], wheelGravel: [.010, .176], wheelTrail: [.006, .182], wheelHaul: [.024, .254], wheelVelvet: [.026, .228], wheelGiant: [.032, .330] };
export const seatOf = ({ r = .32, w = .19, rim = .62, style = 'steel' } = {}) => [w / 2 * (style === 'wood' || style === 'wire' ? -.1 : .1), Math.max(.03, r * rim * .84 - .006)];
export const plan = c => c.run || RUN[c.id] || Object.fromEntries(c.axles.map(([n, , one]) => [n, c.trailer || c.axles.length > 2 ? ['leaf', 'drum'] : one === 0 ? ['fork', 'drum'] : c.era === 'old' ? [n === 'F' ? 'arms' : 'leaf', 'drum'] : ['arms', 'disc']]));
// the plain part of a long piece [from, to] and its whole length: only that is drawn out
const LONG = { arm: [-.052, -.262, .346], tie: [-.062, -.252, .300], shaft: [-.068, -.292, .364], tube: [-.055, -.295, .358] };

const X = new T.Vector3(), Y = new T.Vector3(), Z = new T.Vector3(), M = new T.Matrix4(), M2 = new T.Matrix4(), M3 = new T.Matrix4(), P = new T.Vector3(), Q = new T.Vector3(), v = new T.Vector3();
// a piece that begins at p and points to q. x: it was modelled towards -x (on the right side, s = -1, towards +x), L: its length then
const along = (out, p, q, s, L) => { X.subVectors(q, p); const l = X.length() || 1e-4; X.multiplyScalar(-s / l); Z.set(0, 0, 1).addScaledVector(X, -X.z).normalize(); Y.crossVectors(Z, X); return out.makeBasis(X.multiplyScalar(l / L), Y, Z).setPosition(p); };
const upright = (out, p, q, L, flip = 1) => { Y.subVectors(q, p); const l = Y.length() || 1e-4; Y.multiplyScalar(flip / l); X.crossVectors(Y, v.set(0, 0, 1)).normalize(); Z.crossVectors(X, Y); return out.makeBasis(X, Y.multiplyScalar(L ? l / L : 1), Z).setPosition(p); };

/* ---------- the metal of a car, felt with rays: how high the wheel house is, where its inner wall stands ---------- */
const ray = new T.Raycaster();
function touch(shell, from, dir, far) { ray.set(from, dir); ray.far = far; ray.near = 0; let d = 1e9; for (const m of shell) { m.geometry.boundingSphere || m.geometry.computeBoundingSphere(); const h = ray.intersectObject(m, false)[0]; if (h && h.distance < d) d = h.distance; } return d < far ? d : 0; }

// Every car has its own sums (where its balls and feet are), but the mesh is made once for every kind, and what the rays found is kept with it
const made = new Map();
function build(c, root) {
  const had = made.get(c.id), felt = had?.felt || []; let nth = 0; const feel = (l, a, d, far) => { if (!had) felt.push(touch(l, a, d, far)); return felt[nth++]; };
  const G = { P: [], N: [], U: [], C: [], B: [], W: [], I: [], J: [] }, bones = [], moves = [], how = plan(c), names = {}, col = new T.Color(), white = new T.Color('#fff'), tint = new T.Color(how.col || '#57534c');
  const shell = []; if (!had) { root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh && !o.isSkinnedMesh && o.geometry?.attributes.position && !o.material.transparent && !/^(glow|lamp|needle|steer|gear|key|hubs)/.test(o.name)) shell.push(o); }); }
  const up = (x, y, z, far, or) => feel(shell, P.set(x, y, z), v.set(0, 1, 0), far) || or;
  const bone = f => bones.push(f) - 1, still = bone(m => m.identity());
  /* one piece: k size, long: how long it is to be, at: where it lies in the frame of its bone (on the left side), s: -1 makes the right one of it, b2 and w(x, y, z): shared with a second bone */
  function add(name, b, { k = 1, long = 0, at = null, s = 1, tint: t = null, b2 = 0, w = null } = {}) {
    if (had) return; const g = Th.geo(PIECES, name), p = g.attributes.position.array, n = g.attributes.normal.array, u = g.attributes.uv.array, ix = g.index.array, o = G.P.length / 3, cnt = p.length / 3, K = typeof k === 'number' ? [k, k, k] : k, L = LONG[name]; let grow = 0, k0 = 1; col.copy(t || white);
    if (long && L) { const plain = L[0] - L[1]; grow = long / K[0] - L[2]; if (grow < -plain * .7) { k0 = (long / K[0]) / (L[2] - plain * .7); grow = -plain * .7; } }
    for (let i = 0; i < cnt; i++) {
      let x = p[i * 3], y = p[i * 3 + 1], z = p[i * 3 + 2]; if (grow) x -= grow * clamp((L[0] - x) / (L[0] - L[1]), 0, 1); x *= K[0] * k0; y *= K[1] * (L ? Math.sqrt(k0) : 1); z *= K[2] * (L ? Math.sqrt(k0) : 1); P.set(x, y, z); Q.set(n[i * 3], n[i * 3 + 1], n[i * 3 + 2]); if (at) { P.applyMatrix4(at); Q.transformDirection(at); }
      const a = w ? clamp(w(x, y, z), 0, 1) : 1; G.P.push(P.x * s, P.y, P.z); G.N.push(Q.x * s, Q.y, Q.z); G.U.push(u[i * 2], u[i * 2 + 1]); G.C.push(col.r, col.g, col.b); G.B.push(b, b2, 0, 0); G.W.push(a, 1 - a, 0, 0);
    }
    for (let i = 0; i < ix.length; i += 3) (/^(stud|cap)$/.test(name) ? G.J : G.I).push(ix[i] + o, ix[i + (s < 0 ? 2 : 1)] + o, ix[i + (s < 0 ? 1 : 2)] + o);
  }
  const put = (x, y, z, rx = 0, ry = 0, rz = 0) => new T.Matrix4().makeRotationFromEuler(new T.Euler(rx, ry, rz)).setPosition(x, y, z), vec = () => new T.Vector3();
  const R = c.wheelR, stock = WHEELS[c.wheel]?.round || { r: R, w: .2 }, seat0 = SEAT[c.wheel] || seatOf(stock), big = clamp(R / .34, .62, 1.75), frame = Math.min(.36, c.W * .22) + .036;
  for (const [n, z, one] of c.axles) {
    const [hang, brake] = how[n] || ['arms', 'drum'], steered = n === 'F' || c.steerBack && n === 'B', drives = (c.drive || '').includes(n) && !c.trailer, disc = brake === 'disc', off = { v: 0 }; names[n] = off;
    const pair = one === 0 ? [['wheel' + n, 1]] : [['wheel' + n + 'L', 1], ['wheel' + n + 'R', -1]], k = (seat0[1] - .009) / (disc ? .153 : .1405), kx = clamp(k, .72, 1.45), sts = [], hub = pair[0][1] * c.track / 2 + seat0[0];
    const dead = f => (m, S) => off.v ? m.makeScale(0, 0, 0) : f(m, S), ks = clamp(big, .72, 1.5);
    /* ---- brake and hub: they stay with the wheel, whatever carries it. A wheel with less room makes them smaller (st.k), a cheese pushes them inwards (st.seat) */
    for (const [slot, s] of pair) {
      const S = c.slots[slot].at, st = { slot, s, x: S[0], y: S[1], z: S[2], turn: 0, lean: 0, th: 0, seat0: seat0[0], seat: seat0[0], k: 1, on: 1, ball: vec(), foot: vec(), tie: vec(), mid: vec() }; sts.push(st); moves.push(st); const fork = hang === 'fork';
      st.body = new T.Matrix4(); const carrier = bone(m => m.copy(st.body)), bolts = bone(m => m.copy(st.body).multiply(M.makeRotationX(st.th)).multiply(M.makeScale(st.on ? .02 : 1, 1, 1)));
      const own = f => m => st.kit ? m.makeScale(0, 0, 0) : f(m), spin0 = bone(own(m => m.copy(st.body).multiply(M.makeRotationX(st.th)))), still0 = bone(own(m => m.copy(st.body)));      // kit: somebody has fitted other brakes (mods/brakes.js)
      add(disc ? 'rotor' : 'drum', spin0, { s, k: [kx, k, k] }); add(disc ? 'calliper' : 'plate', still0, { s, k: [kx, k, k], at: disc && !steered ? put(0, 0, 0, PI2) : null }); const many = R > .5 ? 10 : R > .37 ? 6 : R < .25 ? 4 : 5, rs = .056 * k; for (let i = 0; i < many; i++) { const a = i / many * Math.PI * 2; add('stud', bolts, { s, k: clamp(k, .8, 1.4), at: put(0, Math.cos(a) * rs, Math.sin(a) * rs) }); } add('cap', bolts, { s, k: clamp(k, .7, 1.7) });
      st.kx = kx; st.kr = k; st.up = .112 * k; st.low = .100 * k; st.back = .106 * kx; if (hang === 'arms' || steered && !fork && hang !== 'hub') add('knuckle', carrier, { s, k: [kx, k, k] });
    }
    const y = c.slots[pair[0][0]].at[1], half = c.track / 2, tyre = half - stock.w / 2, ref = sts[0];
    if (hang === 'arms') for (const st of sts) {
      const { s } = st, bx = half + seat0[0] - st.back, xi = Math.max(Math.min(frame, bx - .16), bx - .42), wall = bx - (feel(shell, P.set(bx, y + .02, z), v.set(-1, 0, 0), .35) || .35), low = new T.Vector3(s * xi, y - st.low + .005, z), upp = new T.Vector3(s * Math.max(xi, bx - (bx - xi) * .82), y + st.up - .012, z), l1 = bx - xi, l2 = bx - Math.abs(upp.x);
      const lowB = bone(dead(m => along(m, st.lowAt, low, s, l1))), upB = bone(dead(m => along(m, st.upAt, upp, s, l2))); st.lowAt = vec(); st.upAt = vec(); const wide = clamp(R * .75 / .34, .55, 1); add('arm', lowB, { s, long: l1, k: [1, 1, wide] }); add('arm', upB, { s, long: l2, k: [1, .85, wide * .8] });
      /* the spring stands on the lower arm, as close to the tyre as it may, and ends under the wheel house */
      const ck = clamp(Math.min((tyre - Math.max(wall, xi) - .02) / .11, R / .30), .60, 1.15), cx = tyre - .014 - .053 * ck, f = clamp((bx - cx) / l1, .08, .9), y0 = lerp(st.low * -1, -st.low, f) + y + .016, top = new T.Vector3(s * (cx - .012), y0 + .06 + up(cx - .012, y0 + .06, z, .75, R + .02), z), foot = st.foot;
      const len0 = top.y - y0; if (len0 > .5) top.y = y0 + .5; top.y -= .014; st.pre = () => { foot.copy(st.lowAt).lerp(low, f); foot.y += .016; }; const h = top.y - y0, d = clamp(h / .30, .5, 1.3);
      const coil = bone(dead(m => upright(m, foot, top, .264))), tub = bone(dead(m => upright(m, foot, top, 0))), rod = bone(dead(m => upright(m, top, foot, 0, -1))); add('coil', coil, { s, k: [ck, 1, ck], tint }); add('damper', tub, { s, k: [ck, d, ck] }); add('rod', rod, { s, k: [ck, d, ck] }); add('mount', still, { s, k: ck, at: put(Math.abs(top.x), top.y + .014, z) });
      if (steered || !drives) { const ry = -.026 * st.kr, rz = .118 * st.kr, rack = new T.Vector3(s * (xi - .02), y + ry, z + rz); const tie = bone(dead(m => along(m, st.tie, rack, s, l1 + .02))); add('tie', tie, { s, long: l1 + .02 }); st.arm = [ry, rz]; }
      if (drives) { const inn = new T.Vector3(s * .10, y, z), sh = bone(dead(m => along(m, st.mid, inn, s, hub - st.back - .02 - .10))); add('shaft', sh, { s, long: hub - st.back - .02 - .10, k: [1, clamp(k, .7, 1.2), clamp(k, .7, 1.2)] }); }
      if (wall > xi + .02) { const o = open(feel, shell, wall - .03, y, z, st.low + .05 + c.travel * .6, bx); if (o) add('hole', still, { s, k: [1, o[1] / .06, .125 * wide / .118], at: put(wall + .001, o[0], z) }); }
    }
    if (hang === 'arms' && drives) add('diff', still, { k: [.72 * ks, ks * .8, ks * .8], at: put(0, y, z, 0, n === 'F' ? Math.PI : 0) });
    if (hang === 'leaf' || hang === 'coil') {
      const beam = new T.Matrix4(), rest = put(0, y, z), A = bone(dead(m => m.copy(beam))), D = bone(dead(m => m.copy(rest))), [a, b] = sts, inn = half + seat0[0] - .086 * kx, kt = clamp(big, .72, 1.5); a.pre = () => { const p = a.mid, q = b.mid; beam.makeRotationZ(Math.atan2(p.y - q.y, p.x - q.x)).setPosition((p.x + q.x) / 2, (p.y + q.y) / 2, (p.z + q.z) / 2); };
      for (const s of [1, -1]) add('tube', A, { s, long: inn, k: [1, kt, kt], at: put(inn, 0, 0) }); if (drives) add('diff', A, { k: [ks, ks, ks], at: put(0, 0, 0, 0, n === 'F' || c.engine.at[2] < z ? Math.PI : 0) });
      if (hang === 'leaf') {
        const lx = tyre - .045 * kt - .012, lz = clamp(R * 1.28, .30, .66) / .5, ky = clamp(kt, .8, 1.35), eye = .169 * ky; for (const s of [1, -1]) {
          add('leaf', A, { s, k: [ky, ky, lz], at: put(lx, 0, 0), b2: D, w: (x, yy, q) => 1 - (q / (.5 * lz)) ** 2 }); for (const e of [1, -1]) { const t = up(lx, y + eye + .01, z + e * .505 * lz, .5, .13); add('hanger', still, { s, k: [ky, clamp(t / .118, .25, 3.2), ky], at: put(lx, y + eye, z + e * .505 * lz) }); }
          const dx = lx - .075 * ky, from = [dx, .02, -.05 * kt], t = Math.min(.42, up(dx, y + .08, z - .14, .6, .30) + .08), st = s > 0 ? a : b, foot = vec(), top = new T.Vector3(s * (dx - .02), y + t, z - .14), l = Math.max(.2, t - .02), d = clamp(l / .30, .55, 1.5); const pre = () => foot.set(s * from[0], from[1], from[2]).applyMatrix4(beam); st.pre2 = pre; const tub = bone(dead(m => upright(m, foot, top, 0))), rod = bone(dead(m => upright(m, top, foot, 0, -1))); add('damper', tub, { s, k: [ky, d, ky] }); add('rod', rod, { s, k: [ky, d, ky] });
        }
      } else for (const s of [1, -1]) {
        const ck = clamp(big, .8, 1.35), cx = tyre - .014 - .053 * ck, st = s > 0 ? a : b, foot = vec(), top = new T.Vector3(s * cx, y + .08 + Math.min(.5, up(cx, y + .08, z, .7, .24)) - .012, z), foot2 = vec(), top2 = new T.Vector3(s * (cx - .02), top.y, z - .13 * ck), link = vec(), end = new T.Vector3(s * (cx - .10), y + .02, z + (z > 0 ? -1 : 1) * clamp(R * 1.5, .4, .62)), h = top.y - y - .04 * kt;
        st.pre2 = () => { foot.set(s * cx, .034 * kt, 0).applyMatrix4(beam); foot2.set(s * (cx - .01), .0, -.07 * kt).applyMatrix4(beam); link.set(s * (cx - .05), -.03 * kt, 0).applyMatrix4(beam); }; const coil = bone(dead(m => upright(m, foot, top, .264))), tub = bone(dead(m => upright(m, foot2, top2, 0))), rod = bone(dead(m => upright(m, top2, foot2, 0, -1))), d = clamp(h / .30, .55, 1.5); add('coil', coil, { s, k: [ck, 1, ck], tint }); if (c.axles.length < 3) add('damper', tub, { s, k: [ck, d, ck] }), add('rod', rod, { s, k: [ck, d, ck] }), add('mount', still, { s, k: ck, at: put(cx, top.y + .012, z) });
        const l = link.set(s * (cx - .05), y - .03 * kt, z).distanceTo(end), ar = bone(dead(m => { X.subVectors(end, link); const n2 = X.length(); X.multiplyScalar(-1 / n2); Y.set(0, 1, 0).addScaledVector(X, -X.y).normalize(); Z.crossVectors(X, Y); return m.makeBasis(X.multiplyScalar(n2 / l), Y, Z).setPosition(link); })); add('tie', ar, { long: l, k: [1, 1.9 * ck, 1.9 * ck] });
      }
      if (steered) { const ry = -.026 * ref.kr, rz = .118 * ref.kr, l = 2 * (half + seat0[0] - .112 * kx); for (const st of sts) st.arm = [ry, rz]; add('tie', bone(dead(m => along(m, a.tie, b.tie, 1, l))), { long: l, k: [1, 1.25, 1.25] }); }
    }
    if (hang === 'fork') {
      const st = ref, w = stock.w, gap = () => Math.max(w, st.w || w) / 2 + .036, t = up(.10, y + R + .06, z - .05, .6, .12) + R + .06; for (const s of [1, -1]) {
        const foot = vec(), top = vec(), set = () => { const g = gap(); foot.set(s * g, 0, 0).applyMatrix4(M2.makeRotationY(st.turn)).add(v.set(st.x, st.y, st.z)); top.set(s * g, 0, 0).applyMatrix4(M2).add(v.set(0, y + t - .01, z - .07)); }; if (s > 0) st.pre = set; else st.pre2 = set;
        const h = Math.hypot(t, .07), coil = bone(dead(m => upright(m, foot, top, .264))), tub = bone(dead(m => upright(m, foot, top, 0))), rod = bone(dead(m => upright(m, top, foot, 0, -1))); add('coil', coil, { s, k: [.62, .5, .62], tint, at: put(0, .125, 0) }); add('damper', tub, { s, k: [.8, h / .30, .8] }); add('rod', rod, { s, k: [.8, h / .30, .8] });
      }
      add('mount', bone(m => m.makeRotationY(st.turn).setPosition(0, y + t, z - .07)), { k: [2.2, 1, 1] }); add('tube', bone(m => { const g = gap(); return m.makeRotationY(st.turn).multiply(M.makeScale(g / .10, 1, 1)).setPosition(st.x, st.y, st.z); }), { long: .20, k: [1, .34, .34], at: put(.10, 0, 0) });
    }
  }
  if (had) return { g: had.g, bare: had.bare, bones, moves, names };
  const g = new T.BufferGeometry(), f = (a, n) => new T.BufferAttribute(new Float32Array(a), n); g.setAttribute('position', f(G.P, 3)); g.setAttribute('normal', f(G.N, 3)); g.setAttribute('uv', f(G.U, 2)); g.setAttribute('color', f(G.C, 3)); g.setAttribute('skinIndex', new T.BufferAttribute(new Uint8Array(G.B), 4)); g.setAttribute('skinWeight', new T.BufferAttribute(new Uint8Array(G.W.map(q => Math.round(q * 255))), 4, true)); const ind = l => new T.BufferAttribute(new Uint16Array(l), 1); g.setIndex(ind(G.I)); g.userData.shared = true;
  g.boundingSphere = new T.Sphere(new T.Vector3(0, R + .2, 0), c.L * .62 + .5); g.boundingBox = new T.Box3(new T.Vector3(-c.W, -1, -c.L / 2), new T.Vector3(c.W, 2, c.L / 2)); const bare = new T.BufferGeometry(); Object.assign(bare.attributes, g.attributes); bare.setIndex(ind([...G.I, ...G.J])); bare.userData.shared = true; bare.boundingSphere = g.boundingSphere; bare.boundingBox = g.boundingBox;      // the studs and the cap of the hub: only drawn while a wheel is off
  made.set(c.id, { g, bare, felt }); return { g, bare, bones, moves, names };
}
const PI2 = Math.PI;
// how high and how low the inner wall of a wheel house reaches round a height: the opening for the arms goes no further. => [middle, half its height]
function open(feel, shell, x, y, z, reach, from) { let a = null, b = null; for (let i = -6; i <= 6; i++) { const h = y + reach * i / 6, d = feel(shell, P.set(from, h, z), v.set(-1, 0, 0), from - x); if (d && a === null) a = h; if (d) b = h; } return a === null || b - a < .06 ? null : [(a + b) / 2, (b - a) / 2 - .006]; }

let skin = null; const nil = () => {};
export class Rig extends T.Skeleton { constructor(n) { const b = new T.Bone(); super(Array.from({ length: n }, () => b)); this.computeBoneTexture(); } update() {} }      // its matrices are written straight into the picture, in the metres of the car
export function running(c, shell) {
  if (Legs.has(c.id)) return Legs.legs(c);                             // a car on stilts brings its own
  const { g, bare, bones, moves, names } = build(c, shell); if (!skin) { skin = Th.skin(PIECES).clone(); skin.vertexColors = true; skin.userData = {}; }
  const m = new T.SkinnedMesh(g, skin), rig = new Rig(bones.length); m.bindMode = T.DetachedBindMode; m.bind(rig, new T.Matrix4()); m.name = 'hubs'; m.receiveShadow = true; m.castShadow = false; m.raycast = nil; m.boundingSphere = g.boundingSphere; m.boundingBox = g.boundingBox; const by = Object.fromEntries(moves.map(s => [s.slot, s])), last = new Float64Array(moves.length * 9); let fresh = true;
  const out = { mesh: m, rig, tris: g.index.count / 3, clear(axle, off) { if (names[axle] && names[axle].v !== +off) { names[axle].v = +off; fresh = true; } },
    kit(axle, on) { for (const s of moves) if (s.slot[5] === axle && !!s.kit !== on) { s.kit = on; fresh = true; } }, at: slot => by[slot],
    set(slot, x, y, z, turn, lean, th, kind, round) { const s = by[slot]; if (!s) return; s.x = x; s.y = y; s.z = z; s.turn = turn; s.lean = lean; s.th = th; s.on = kind ? 1 : 0; s.w = round?.w || 0; const q = kind ? SEAT[kind] || (WHEELS[kind] ? SEAT[kind] = seatOf(round) : [-round.w / 2, round.r]) : null; s.seat = q ? q[0] : s.seat0; s.k = q ? Math.min(1, (q[1] - .009) / (s.kr * .150)) : 1; },
    draw() {
      let moved = fresh, i = 0; for (const s of moves) for (const q of [s.x, s.y, s.z, s.turn, s.lean, s.th, s.on, s.seat, s.k]) { if (Math.abs(last[i] - q) > 2e-4) { moved = true; last[i] = q; } i++; } if (!moved) return false; fresh = false; m.geometry = moves.some(s => !s.on) ? bare : g;
      for (const s of moves) { const e = s.s; s.body.makeRotationY(s.turn); if (s.lean) s.body.multiply(M.makeRotationZ(s.lean)); s.body.setPosition(s.x, s.y, s.z).multiply(M.makeTranslation(e * s.seat, 0, 0)).multiply(M.makeScale(lerp(1, s.k, .5), s.k, s.k)); const b = -e * s.back; s.mid.set(b, 0, 0).applyMatrix4(s.body); s.lowAt?.set(b, -s.low, 0).applyMatrix4(s.body); s.upAt?.set(b, s.up, 0).applyMatrix4(s.body); if (s.arm) s.tie.set(b * 1.057, s.arm[0], s.arm[1]).applyMatrix4(s.body); }
      for (const s of moves) s.pre?.(); for (const s of moves) s.pre2?.(); bones.forEach((f, j) => { f(M3).toArray(rig.boneMatrices, j * 16); }); rig.boneTexture.needsUpdate = true; return true;
    } };
  out.draw(); return out;
}
