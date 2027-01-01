// The gorilla: one silverback the size of a van. Solid muscle from cross-sections (corpse.js), real fur on top: the skin is repeated in thin shells and only the hairs are left standing.
// makeApe() -> { root, pose(o, dt) }.  o: { mode, t seconds in this mode, sp metres per second, look [yaw, pitch] }. Everything hangs on four points: two fists, two feet.
import * as T from 'three';
import { kit, PI, TAU, clamp, lerp, damp, smooth, fbm, vnoise, hash } from '../lib.js';
import { loft, stick, bell } from './corpse.js';
import { dress } from '../look.js';

export const SIZE = 1.5; const SHELLS = 11, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), out = new T.Color(), C = {}, col = h => C[h] ||= new T.Color(h), mix = (a, b, k) => out.copy(col(a)).lerp(col(b), clamp(k));
const blot = (p, f, s) => fbm(p.x * f + p.z * f * .7 + 30, p.y * f - p.z * f * .4 + 30, s, 3), FUR = '#2a221d', TAN = '#6a5138', SILVER = '#a89c8a', SKIN = '#40352f', PINK = '#6b2c2a';
const fur = p => mix(FUR, TAN, smooth(.42, .74, blot(p, 3.2, 5)) * .6), skin = p => mix(SKIN, '#6a5a50', smooth(.4, .7, blot(p, 12, 3)));
const back = p => { fur(p); return out.lerp(col(SILVER), smooth(1.12, 1.42, p.y + Math.abs(p.z + .12) * -.28) * smooth(.42, .12, p.z) * (.62 + blot(p, 8, 2) * .5)); };

const furMat = (() => {
  const m = new T.MeshStandardMaterial({ vertexColors: true, roughness: .96, metalness: 0 });
  m.onBeforeCompile = s => {
    s.vertexShader = 'attribute float aS,aF;varying float vS,vF;varying vec3 vB;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvS=aS;vF=aF;vB=position;transformed+=objectNormal*aS*aF+vec3(0.,-.62,-.18)*aS*aS*aF;');
    s.fragmentShader = 'varying float vS,vF;varying vec3 vB;\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      if(vS>0.&&vF<.006)discard;vec3 q=vB*84.,ce=floor(q);float h=fract(sin(dot(ce,vec3(12.9898,78.233,37.719)))*43758.5453),d=length(fract(q)-.5),clump=fract(sin(dot(floor(vB*17.),vec3(39.3,11.1,83.2)))*24634.6);
      if(vS>0.&&(h*.75+clump*.35<vS||d>.86*(1.-vS*.72)))discard;diffuseColor.rgb*=vF<.006?1.:mix(.38,1.3,vS)*(.72+.5*h);`);
  }; m.customProgramCacheKey = () => 'apefur'; return m;
})();
const hard = dress(new T.MeshStandardMaterial({ vertexColors: true, roughness: .7, metalness: .55 }), 'metal'), wet = new T.MeshStandardMaterial({ vertexColors: true, roughness: .18 }), bone = new T.MeshStandardMaterial({ vertexColors: true, roughness: .5 });
// g with colours -> the same with hairs of length len(p)
function hairy(g, len) {
  const P = g.attributes.position, n = P.count, I = g.index ? [...g.index.array] : Array.from({ length: n }, (_, i) => i), L = new Float32Array(n); for (let i = 0; i < n; i++) L[i] = len(v.fromBufferAttribute(P, i)); const o = new T.BufferGeometry(), grow = I.filter((_, i) => { const t = i - i % 3; return L[I[t]] + L[I[t + 1]] + L[I[t + 2]] > .02; });
  for (const [k, w] of [['position', 3], ['normal', 3], ['color', 3]]) { const a = g.attributes[k].array, b = new Float32Array(n * w * SHELLS); for (let s = 0; s < SHELLS; s++) b.set(a.subarray(0, n * w), s * n * w); o.setAttribute(k, new T.BufferAttribute(b, w)); }
  const aS = new Float32Array(n * SHELLS), aF = new Float32Array(n * SHELLS), J = [...I]; for (let s = 0; s < SHELLS; s++) for (let i = 0; i < n; i++) { aS[s * n + i] = s / (SHELLS - 1) * .98; aF[s * n + i] = L[i]; } for (let s = 1; s < SHELLS; s++) for (const i of grow) J.push(i + s * n);
  o.setAttribute('aS', new T.BufferAttribute(aS, 1)); o.setAttribute('aF', new T.BufferAttribute(aF, 1)); o.setIndex(J); return o;
}
let FUZZY = null;
const furry = (fn, len) => { const k = kit(); fn(k); const g0 = k.geo(), bare = (g0.index || g0.attributes.position).count, m = new T.Mesh(hairy(g0, typeof len === 'number' ? () => len : len), furMat); m.userData.bare = bare; FUZZY?.push(m); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; return m; };
const plain = (fn, mat) => { const k = kit(); fn(k); const m = k.mesh(mat); m.frustumCulled = false; return m; };
const meat = (k, s) => (A, t) => (vnoise(Math.cos(A) * 1.6 + 9, t * 5 + Math.sin(A) * 1.6, s) - .5) * k;

/* where the limbs start, and how long they are, on all fours, before SIZE */
const HIP = [0, .96, -.46], NECK = [0, 1.50, .60], SHO = [.40, 1.36, .40], THI = [.22, .90, -.46], UA = .66, FA = .66, TH = .50, SH = .50, WRIST = .13, ANK = .10;
const rel = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];

/* a heavy skull with a crest, a shelf of a brow and a muzzle */
function skull(p) {
  const { x, y, z } = p, ax = Math.abs(x), f = smooth(-.05, .5, z); let r = 0;
  r += .42 * bell(x, .42) * smooth(.15, .85, y) * smooth(.75, -.25, z); r += .20 * bell(y - .36, .11) * smooth(.95, .55, ax) * f; r -= .24 * bell(ax - .36, .17) * bell(y - .13, .12) * f; r -= .10 * bell(y - .62, .16) * f;
  r += .40 * bell(y + .42, .34) * bell(x, .62) * f; r += .10 * bell(ax - .20, .11) * bell(y + .10, .10) * f; r -= .17 * bell(ax - .17, .055) * bell(y + .16, .05) * f; r -= .05 * bell(x, .05) * bell(y + .30, .12) * f; r -= .10 * smooth(.62, .95, ax);
  p.multiplyScalar(1 + r); p.x *= .168 * (1 - .10 * smooth(0, -1, y)); p.y *= .205; p.z *= .200; return p;
}
const FUZZ = p => .055 * clamp(smooth(.06, -.05, p.z) + smooth(.115, .17, p.y) * smooth(.16, .06, p.z));
function half(yes) { const g = new T.SphereGeometry(1, 64, 48), p = g.attributes.position, I = g.index.array, J = [], u = []; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); u.push(v.clone()); skull(v); p.setXYZ(i, v.x, v.y, v.z); } for (let i = 0; i < I.length; i += 3) { const [a, b, c] = [u[I[i]], u[I[i + 1]], u[I[i + 2]]]; if (yes((a.y + b.y + c.y) / 3, (a.z + b.z + c.z) / 3)) J.push(I[i], I[i + 1], I[i + 2]); } g.setIndex(J); g.computeVertexNormals(); return g; }
const cut = z => z > 0 ? -.50 : -.50 + z * -.9, headCol = p => { const f = smooth(.02, .10, p.z); fur(p); const k = smooth(.0, .06, p.z) * smooth(.17, .12, p.y); if (k > 0) { const a = out.clone(); skin(p); out.lerp(a, 1 - k); } const ax = Math.abs(p.x); out.lerp(col('#0a0706'), f * clamp(bell(ax - .060, .026) * bell(p.y - .025, .020) * .9 + bell(ax - .032, .013) * bell(p.y + .036, .012) * 1.2)); return out; };

export function makeApe() {
  const coat = FUZZY = [];
  const root = new T.Group(), body = new T.Group(), torso = new T.Group(), head = new T.Group(), jaw = new T.Group(); root.add(body); body.scale.setScalar(SIZE); body.add(torso); torso.add(head); head.add(jaw); const TP = p => rel(p, HIP); head.position.set(...TP(NECK));
  // trunk: a barrel that gets wider towards the shoulders
  torso.add(furry(k => {
    const g = stick([[0, .98, -.66, .17], [0, 1.00, -.50, .30], [0, 1.00, -.22, .37], [0, 1.08, .10, .43], [0, 1.22, .36, .44], [0, 1.38, .54, .34], [0, 1.48, .66, .20]], { n: 34, seg: 6, push: meat(.05, 3) }); g.scale(1.14, 1, 1); k.add(g, back, ...rel([0, 0, 0], HIP)); for (const s of [-1, 1]) k.add(stick([[s * .16, 1.44, .56, .16], [s * .34, 1.44, .44, .20], [s * .43, 1.32, .40, .20]], { n: 20, seg: 5 }), back, ...rel([0, 0, 0], HIP));
  }, p => { const y = p.y + HIP[1], z = p.z + HIP[2]; return (.085 - .035 * smooth(1.2, 1.5, y) * smooth(.3, -.1, z)) * (1 - .8 * smooth(1.1, .86, y) * smooth(-.1, .2, z)); }));
  torso.add(plain(k => { for (const s of [-1, 1]) k.add(new T.SphereGeometry(1, 22, 14), skin, ...rel([s * .165, .985, .33], HIP), -.55, s * .25, 0, [.20, .085, .19]); }, bone));       // the chest it beats
  // head
  head.add(furry(k => { k.add(stick([[0, -.16, -.18, .25], [0, -.04, -.06, .20], [0, .05, .06, .15]], { n: 24, seg: 4 }), fur); k.add(half((y, z) => y > cut(z)), headCol, 0, .06, .16); }, p => p.z < .06 && p.y < .02 ? .075 : FUZZ(v.set(p.x, p.y - .06, p.z - .16))));
  head.add(plain(k => { for (const s of [-1, 1]) { k.ball(.0225, '#7a4412', s * .060, .087, .300, 1, 14); k.ball(.0115, '#070403', s * .061, .088, .3165, 1, 10); } }, wet));
  head.add(plain(k => { for (const s of [-1, 1]) { k.torus(.021, .008, skin, s * .158, .075, .150, 0, PI / 2 - s * .45, 0, 12); k.ball(.018, SKIN, s * .155, .075, .150, [.4, 1, 1], 10); } k.ball(.092, '#1a0808', 0, -.045, .285, [1.0, .62, 1.05], 18); for (let i = -4; i < 5; i++) { const a = i * .17, f = Math.abs(i) === 3; k.add(new T.ConeGeometry(f ? .0135 : .0095, f ? .064 : .022, 7), '#cfc09a', Math.sin(a) * .088, f ? -.069 : -.047, .272 + Math.cos(a) * .098, PI, 0, 0); } }, bone));
  jaw.position.set(0, -.025, .14); const J = [0, .06 + .025, .16 - .14];
  jaw.add(furry(k => k.add(half((y, z) => y <= cut(z) && z > -.62), p => { skin(p); return out.lerp(col(FUR), smooth(.06, -.02, p.z)); }, ...J), p => .05 * smooth(.09, .0, p.z)));
  jaw.add(plain(k => { k.ball(.075, PINK, 0, -.032, .125, [.9, .28, 1.15], 16); for (let i = -4; i < 5; i++) { const a = i * .17, f = Math.abs(i) === 3; k.add(new T.ConeGeometry(f ? .0125 : .009, f ? .052 : .020, 7), '#c4b48c', Math.sin(a) * .080, f ? -.012 : -.026, .128 + Math.cos(a) * .092, 0, 0, 0); } }, bone));
  // what is left of whoever tried to keep it: an iron collar and a torn chain
  const coll = plain(k => { k.add(new T.TorusGeometry(.262, .026, 8, 40), '#7d6f63', ...rel([0, 1.42, .60], HIP), .50, 0, 0, [1.12, 1, 1]); k.box(.10, .10, .06, '#6b5d50', ...rel([0, 1.20, .73], HIP), .5); for (let i = 0; i < 7; i++) k.torus(.036, .0105, '#75685c', ...rel([.012 * (i % 3 - 1), 1.12 - i * .056, .765 + i * .004], HIP), 0, i % 2 * PI / 2, 0, 12); }, hard); torso.add(coll);

  const limb = (len1, len2, a, b, c) => { const up = new T.Group(), lo = new T.Group(), end = new T.Group(); up.add(a); lo.add(b); end.add(c); body.add(up, lo, end); return { up, lo, end, len1, len2 }; };
  const arm = s => limb(UA, FA,
    furry(k => k.add(loft([[0, .10, 0, .17, .17], [s * .02, -.04, 0, .205, .21], [s * .02, -.24, .02, .165, .185], [0, -.46, 0, .125, .14], [0, -.70, 0, .130, .135]], { n: 24, m: 5, push: (p, A) => { const h = meat(.04, 5)(A, p.y); p.x += Math.sin(A) * h; p.z += Math.cos(A) * h; } }), fur), .08),
    furry(k => k.add(loft([[0, .06, 0, .130, .135], [0, -.10, .0, .150, .155], [0, -.30, 0, .128, .135], [0, -.52, 0, .088, .095], [0, -.66, 0, .078, .082]], { n: 24, m: 5 }), p => { fur(p); return out; }), p => lerp(.115, .03, smooth(-.25, -.62, p.y))),
    plain(k => { k.add(loft([[0, .06, 0, .078, .080], [0, -.02, .01, .098, .085], [0, -.10, .015, .108, .080], [0, -.125, .015, .085, .065]], { n: 20, m: 4 }), skin); for (let i = 0; i < 4; i++) { const x = (i - 1.5) * .052, l = i === 0 || i === 3 ? .9 : 1; k.add(stick([[x, -.075, .06, .032], [x, -.115, .092 * l, .034], [x, -.108, .02, .031], [x, -.07, -.012, .024]], { n: 10, seg: 4 }), skin); } k.add(stick([[-s * .09, -.03, .03, .030], [-s * .105, -.075, .075, .029], [-s * .07, -.10, .10, .022]], { n: 10, seg: 3 }), skin); }, bone));
  const leg = s => limb(TH, SH,
    furry(k => k.add(loft([[0, .12, 0, .17, .19], [s * .02, -.05, 0, .195, .225], [0, -.28, .01, .155, .18], [0, -.52, 0, .115, .13]], { n: 22, m: 5 }), fur), .085),
    furry(k => k.add(loft([[0, .05, 0, .118, .13], [0, -.12, -.015, .122, .135], [0, -.34, 0, .085, .09], [0, -.50, 0, .072, .078]], { n: 20, m: 5 }), fur), p => lerp(.09, .02, smooth(-.2, -.5, p.y))),
    plain(k => { k.add(stick([[0, .02, -.03, .075], [0, -.045, .02, .072], [0, -.062, .13, .058], [0, -.066, .19, .042]], { n: 16, seg: 4 }), skin); for (let i = 0; i < 4; i++) k.add(stick([[(i - 1.4) * .038, -.066, .17, .026], [(i - 1.4) * .044, -.070, .235, .025], [(i - 1.4) * .045, -.082, .268, .018]], { n: 8, seg: 3 }), skin); k.add(stick([[-s * .05, -.06, .07, .034], [-s * .115, -.072, .125, .031], [-s * .135, -.082, .175, .022]], { n: 9, seg: 3 }), skin); }, bone));
  const A = { l: arm(1), r: arm(-1) }, Lg = { l: leg(1), r: leg(-1) };

  /* two bones between a joint and a point; the elbow goes towards pole */
  const d = V(), pole = V(), mid = V(), x = V(), y = V(), z = V(), m4 = new T.Matrix4(), from = V(), DOWN = V(0, -1, 0);
  const aim = (g, a, b, fwd) => { y.copy(a).sub(b).normalize(); z.copy(fwd).addScaledVector(y, -fwd.dot(y)); if (z.lengthSq() < 1e-4) z.set(0, 0, 1).addScaledVector(y, -y.z); z.normalize(); x.crossVectors(y, z); g.quaternion.setFromRotationMatrix(m4.makeBasis(x, y, z)); g.position.copy(a); };
  const reach = (L, a, to, px, py, pz, fwd) => {
    d.copy(to).sub(a); let l = d.length(); const max = (L.len1 + L.len2) * .995; if (l > max) { d.multiplyScalar(max / l); to.copy(a).add(d); l = max; } const k = clamp((L.len1 * L.len1 - L.len2 * L.len2 + l * l) / (2 * l), -L.len1, L.len1), h = Math.sqrt(Math.max(0, L.len1 * L.len1 - k * k)); d.divideScalar(l); pole.set(px, py, pz).addScaledVector(d, -(px * d.x + py * d.y + pz * d.z)).normalize(); mid.copy(a).addScaledVector(d, k).addScaledVector(pole, h); aim(L.up, a, mid, fwd); aim(L.lo, mid, to, fwd); L.end.position.copy(to);
  };
  /* the state every pose moves towards */
  const K = { hipY: .96, hipZ: -.46, pitch: 0, roll: 0, yaw: 0, headX: 0, headY: 0, jaw: .02, lie: 0, hl: V(.44, WRIST, .56), hr: V(-.44, WRIST, .56), fl: V(.27, ANK, -.40), fr: V(-.27, ANK, -.40), curl: 0 }, N = { hl: V(), hr: V(), fl: V(), fr: V() }; let ph = 0, breath = 0;
  const FWD = V(0, 0, 1), PUT = { hl: 1, hr: -1 };
  function pose({ mode = 'idle', t = 0, sp = 0, look = null, hurt = 0 }, dt) {
    breath += dt * (mode === 'charge' ? 7 : 2.1); ph += sp * dt * (sp > 3.5 ? 1.75 : 2.6) / SIZE; const go = clamp(sp / 1.2), run = smooth(3, 6.5, sp); let hipY = .96 + Math.sin(breath) * .006, hipZ = -.46, pitch = -.02, roll = 0, hx = 0, hy = 0, jw = .03 + Math.max(0, Math.sin(breath)) * .02, lie = 0, quick = 12, py = 0; const { hl, hr, fl, fr } = N; hl.set(.45, WRIST, .56); hr.set(-.45, WRIST, .56); fl.set(.27, ANK, -.40); fr.set(-.27, ANK, -.40);
    if (go > .02) {                                                    // a heavy rolling walk, then a gallop: fists together, feet together
      const w = (P, off, len, lift) => { const a = ph * 2 + off; P.z += Math.cos(a) * len * go; P.y += Math.max(0, -Math.sin(a)) * lift * go; }; w(hl, lerp(0, .25, run), lerp(.24, .52, run), lerp(.10, .26, run)); w(hr, lerp(PI, -.25, run), lerp(.24, .52, run), lerp(.10, .26, run)); w(fl, lerp(PI * .95, PI + .3, run), lerp(.20, .46, run), lerp(.08, .20, run)); w(fr, lerp(-.05, PI - .2, run), lerp(.20, .46, run), lerp(.08, .20, run)); hipY += Math.sin(ph * 2 + 1.2) * .07 * run * go; pitch += Math.sin(ph * 2) * .15 * run + .04 * go; roll += Math.sin(ph * 2) * .05 * (1 - run) * go; hx -= Math.sin(ph * 2) * .10 * run; quick = 26;
    }
    if (mode === 'sit' || mode === 'eat') { hipY = .40; hipZ = -.46; pitch = -.98; hx = .72; fl.set(.34, ANK, .20); fr.set(-.34, ANK, .20); hl.set(.36, .52, .12); hr.set(-.36, .50, .12); quick = 6; if (mode === 'eat') { const k = .5 + .5 * Math.sin(t * 3.1); hr.lerp(v.set(-.06, 1.24, .30), smooth(.2, .8, k)); jw = .10 + .10 * Math.abs(Math.sin(t * 7)); } else hy = Math.sin(t * .6) * .35; }
    if (mode === 'watch') { hipY = 1.02; pitch = -.30 + Math.sin(t * 1.3) * .03; hx = .20; quick = 7; }
    if (mode === 'beat') { const u = smooth(0, .35, t) * smooth(2.7, 2.35, t); hipY = lerp(.96, 1.00, u); pitch = -1.02 * u; hx = .62 * u - .25 * u; jw = .5 * u; const b = Math.sin(t * 21); hl.lerp(v.set(.20 + .22 * (b > 0 ? 1 : 0), 1.36 + .1 * (b > 0 ? 1 : 0), .16 + .26 * (b > 0 ? 1 : 0)), u); hr.lerp(v.set(-.20 - .22 * (b < 0 ? 1 : 0), 1.36 + .1 * (b < 0 ? 1 : 0), .16 + .26 * (b < 0 ? 1 : 0)), u); quick = t < .4 || t > 2.3 ? 9 : 34; }
    if (mode === 'roar') { const u = smooth(0, .25, t) * smooth(1.7, 1.35, t); pitch = -.34 * u; hx = -.12 * u + Math.sin(t * 38) * .02 * u; jw = .62 * u; hipY -= .06 * u; py = -.05 * u; }
    if (mode === 'charge') { hx -= .05; jw = .28 + .12 * Math.sin(t * 5); }
    if (mode === 'crouch') { const u = smooth(0, .4, t); hipY = lerp(.96, .60, u); pitch = lerp(0, .10, u); hl.z -= .10 * u; hr.z -= .10 * u; quick = 14; }
    if (mode === 'leap') { hipY = .96; pitch = -.55; hl.set(.42, 1.55, 1.05); hr.set(-.42, 1.55, 1.05); fl.set(.30, .35, -.95); fr.set(-.30, .35, -.95); jw = .5; quick = 13; }
    if (mode === 'ride') { const c = t % 1.15, up = smooth(0, .42, c) * smooth(.62, .56, c); hipY = .62; pitch = -.45 * up + .06; hl.set(lerp(.40, .22, up), lerp(WRIST, 1.72, up), lerp(.62, .42, up)); hr.set(-hl.x, hl.y, hl.z); fl.set(.36, ANK, -.30); fr.set(-.36, ANK, -.30); jw = .15 + .4 * up; hx = .1; quick = c > .5 && c < .75 ? 42 : 13; }
    if (mode === 'rip') { const c = clamp(t / .9), up = smooth(.35, 1, c); hipY = .60; pitch = .12 - .55 * up; hl.set(lerp(.55, .30, up), lerp(-.35, 1.7, up), lerp(.62, .5, up)); hr.set(-hl.x + .3 * (1 - up), hl.y, hl.z); jw = .3; quick = 15; }
    if (mode === 'lift') { const u = smooth(0, .75, t); hipY = lerp(.72, 1.00, u); pitch = -.98 * u; hx = .55 * u; hl.set(.30, lerp(.25, 2.12, u), lerp(.95, .05, u)); hr.set(-.30, hl.y, hl.z); jw = .25 * u; quick = 12; }
    if (mode === 'throw') { const u = smooth(0, .16, t); pitch = lerp(-1.08, .12, u); hl.set(.30, lerp(2.12, .75, u), lerp(-.05, 1.20, u)); hr.set(-.30, hl.y, hl.z); jw = .5; quick = 34; }
    if (mode === 'swipe') { const u = smooth(0, .28, t), w = smooth(.30, .44, t); pitch = -.35 * u + .2 * w; roll = .16 * u - .30 * w; hr.lerp(v.set(-.95, 1.05, .15), u).lerp(v.set(.55, .62, 1.05), w); jw = .4; quick = t > .28 ? 34 : 13; }
    if (mode === 'stagger') { pitch = -.12 + Math.sin(t * 4) * .03; roll = Math.sin(t * 3.2) * .07; hx = .4; jw = .3; hipY = .86; }
    if (mode === 'dead') { lie = smooth(0, .8, t); hipY = lerp(.9, .52, lie); pitch = .05; hx = .5 * lie; jw = .22; hl.lerp(v.set(.55, .60, .95), lie); hr.lerp(v.set(-.25, .30, 1.0), lie); fl.lerp(v.set(.42, .55, -.95), lie); fr.lerp(v.set(-.1, .25, -1.05), lie); quick = 7; }
    if (hurt > 0) { hx += .3 * hurt; roll += .08 * hurt; } if (look && !lie) { hy += clamp(look[0], -1, 1); hx += clamp(look[1], -.6, .6); }
    const q = 1 - Math.exp(-quick * dt); for (const [k, to] of [['hipY', hipY], ['hipZ', hipZ], ['pitch', pitch], ['roll', roll], ['headX', hx], ['headY', hy], ['jaw', jw], ['lie', lie]]) K[k] += (to - K[k]) * q; for (const k of ['hl', 'hr', 'fl', 'fr']) K[k].lerp(N[k], q);
    torso.position.set(0, K.hipY + py, K.hipZ); torso.rotation.set(K.pitch, 0, K.roll); head.rotation.set(K.headX - K.pitch * .15, K.headY, 0, 'YXZ'); jaw.rotation.x = K.jaw; torso.updateMatrix(); body.rotation.z = K.lie * 1.30; body.position.y = K.lie * .30 * SIZE;
    for (const s of [1, -1]) {
      const a = s > 0 ? A.l : A.r, h = s > 0 ? K.hl : K.hr, l = s > 0 ? Lg.l : Lg.r, f = s > 0 ? K.fl : K.fr; from.set(s * SHO[0], ...rel(SHO, HIP).slice(1)).applyMatrix4(torso.matrix); const up = h.y > from.y - .15; reach(a, from.clone(), v.copy(h), s * .75, up ? .1 : -.05, up ? -.2 : -.75, FWD); a.end.rotation.set(up ? -1.1 : 0, 0, 0);
      from.set(s * THI[0], ...rel(THI, HIP).slice(1)).applyMatrix4(torso.matrix); reach(l, from.clone(), v.copy(f), s * .45, .1, 1, FWD); l.end.rotation.set(f.y > .2 ? .7 : 0, s * .22, 0);
    }
  }
  FUZZY = null; root.userData.far = far => { if (root.userData.was === far) return; root.userData.was = far; for (const m of coat) m.geometry.setDrawRange(0, far ? m.userData.bare : Infinity); };        // far away the hairs are not worth drawing
  root.userData.hands = [A.l.end, A.r.end]; root.userData.head = head; pose({}, 1); return { root, body, head, pose };
}
