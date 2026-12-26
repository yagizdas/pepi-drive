// The bones of the last machine: they stand over the road before it and behind it, and grow out of both ends. The first are only stubs at the edges of the road, then half arches, then whole ones, higher and higher until they join its body; behind it the same the other way round.
//   bones()        what stands where: [{ d: metres from the middle of the machine, side: -1 before it, 1 behind it, n: 0 the tip..1 the body, part: how much of the arch there is }]
//   bone(b, m)     one of them        spines(m, list)  the back they hang on, drawn anew for every picture
//   closed(m)      far in front, once it wakes: both ends rise into the sky and close into a ring. userData.run(grow 0..1, light 0..1)
import * as T from 'three';
import { smooth, lerp, clamp, hash, PI, TAU } from '../lib.js';
import { rope, limb, form, corona, ridge, se, now, share } from './sleeper.js';

const { sin, cos, abs, pow, max, min } = Math, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), val = v => ({ value: v });
const PART = [.085, .15, .235, .33, .44, 1, 1, 1, 1, 1, 1], N = PART.length, LONG = 218; export const FRONT = -30, BACK = 86;
export const high = n => lerp(10, 38, pow(n, 1.15)), wide = n => lerp(19.6, 25, n), stout = n => lerp(.62, 1.85, n);
export const bones = () => [-1, 1].flatMap(side => PART.map((part, i) => { const n = i / (N - 1); return { side, n, part, i, d: side < 0 ? FRONT - LONG * (1 - (.68 * n + .32 * n * n)) : BACK + LONG * 1.15 * (1 - (.68 * n + .32 * n * n)) }; }));
const arch = (n, a) => [se(cos(a), .8) * wide(n), pow(max(0, sin(a)), .8) * high(n) - (sin(a) < 0 ? 1.6 : 0), sin(a) * high(n) * -.10];
export function bone(b, m) {
  const g = new T.Group(), th = stout(b.n), lean = (hash(b.i, 3) - .5) * .06, half = s => { const end = b.part * PI; return limb(Array.from({ length: 9 }, (_, i) => { const a = lerp(-.05 * PI, end, i / 8), p = arch(b.n, a); return [p[0] * s, p[1], p[2] + s * cos(a) * high(b.n) * lean]; }), u => th * (1.25 - .75 * u) * pow(max(0, 1 - u), .5) + .07 * ridge(u * 13, .6), 40, 10); };
  if (b.part < 1) for (const s of [-1, 1]) g.add(new T.Mesh(half(s), m));
  else g.add(new T.Mesh(limb(Array.from({ length: 13 }, (_, i) => { const a = lerp(-.05, 1.05, i / 12) * PI, p = arch(b.n, a); return [p[0], p[1], p[2] + cos(a) * high(b.n) * lean]; }), u => th * (.62 + .55 * sin(u * PI) + .55 * Math.exp(-(((u - .5) / .05) ** 2))) + .1 * ridge(u * 26), 90, 12), m));
  g.traverse(o => { if (o.isMesh) o.frustumCulled = false; }); return g;
}
/* one back for each end: from the first whole arch to the body, where it parts, because the seat rises through there */
const PER = 6; export function spines(m) {
  const whole = PART.filter(p => p === 1).length, n = whole, r = rope(n * PER, 12, m), fork = [-1, 1].map(() => rope(3 * PER, 10, m)), line = k => Array.from({ length: k + 1 }, () => V()), P = line(n), L = line(n * PER), Fp = [line(3), line(3)], Fl = [line(3 * PER), line(3 * PER)], g = new T.Group(); g.add(r.m, ...fork.map(f => f.m));
  const knit = (P, L) => { const e = P.length - 1; for (let i = 0; i < L.length; i++) { const k = min(e - 1, Math.floor(i / PER)), f = i / PER - k, a = P[max(0, k - 1)], b = P[k], c = P[k + 1], d = P[min(e, k + 2)]; for (const x of ['x', 'y', 'z']) L[i][x] = .5 * (2 * b[x] + (c[x] - a[x]) * f + (2 * a[x] - 5 * b[x] + 4 * c[x] - d[x]) * f * f + (3 * b[x] - a[x] - 3 * c[x] + d[x]) * f * f * f); } return L; };
  /* tops: where the whole arches have their highest point, from the tip to the body. into(s, k): two points on the body for the left and the right strand */
  return { g, draw(tops, into) { P[0].copy(tops[0]).addScaledVector(V().subVectors(tops[1], tops[0]), -.55); P[0].y -= 1.2; tops.forEach((p, i) => P[i + 1].copy(p));
    r.draw(knit(P, L), (i, a) => { const u = i / (n * PER), k = .5 + .5 * cos(i / PER * 2 * TAU), th = lerp(.35, 1.75, pow(u, .8)) * min(1, u * 5); return th * (.62 + .36 * k + (a < PI ? 1.25 * k * sin(a) ** 9 : 0)); });
    [-1, 1].forEach((s, j) => { const F = Fp[j]; F[0].copy(tops[n - 1]); F[1].copy(into(s, 0)); F[2].copy(into(s, 1)); F[3].copy(into(s, 2)); fork[j].draw(knit(F, Fl[j]), i => 1.2 + .3 * cos(i * PI / 2)); }); } };
}

/* ---------- the ring ---------- */
export const RING = { at: [0, 140, 350], R: 152 };
export function closed(L) {
  const g = new T.Group(), { at: [X, Y, Z], R } = RING, w = u => lerp(8.5, 5.2, u), uGrow = val(0), mat = new T.ShaderMaterial({ side: T.DoubleSide, fog: false, toneMapped: false, uniforms: { ...share(), uGrow, uLight: val(0) },
    vertexShader: 'attribute vec3 mid;attribute float along;uniform float uGrow;varying vec3 vN,vW;varying float vA;void main(){vA=along;float k=smoothstep(0.,.10,uGrow*1.12-along);vec3 q=mid+(position-mid)*k;vN=mat3(modelMatrix)*normal;vec4 w=modelMatrix*vec4(q,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader: 'uniform float uGrow,uLight;varying vec3 vN,vW;varying float vA;void main(){if(vA>uGrow*1.12)discard;vec3 N=normalize(vN),E=normalize(cameraPosition-vW);float f=1.-abs(dot(N,E));vec3 c=vec3(.0011,.0012,.0015)+vec3(1.,.86,.66)*pow(f,7.)*.5*uLight;gl_FragColor=vec4(sqrt(c),1.);}' });
  for (const s of [-1, 1]) { const nu = 520, nv = 20, mid = new Float32Array((nu + 1) * nv * 3), along = new Float32Array((nu + 1) * nv), geo = form(nu, nv, (u, v) => { const a = -PI / 2 + s * u * PI * 1.004, b = v * TAU, k = u * 37 + .11 * sin(u * 61 + s), out = cos(b), r = w(u) * (.74 + .26 * ridge(k, .8)) + (out > .5 ? pow(out, 10) * pow(ridge(k + .06, .5), 2) * w(u) * (.40 + .16 * sin(u * 23 + s * 2)) : 0), q = R + r * out; return [X + cos(a) * q, Y + sin(a) * q, Z + sin(b) * r * .8]; });
    for (let i = 0; i <= nu; i++) for (let j = 0; j < nv; j++) { const o = i * nv + j, a = -PI / 2 + s * i / nu * PI * 1.004; mid.set([X + cos(a) * R, Y + sin(a) * R, Z], o * 3); along[o] = i / nu; } geo.setAttribute('mid', new T.BufferAttribute(mid, 3)); geo.setAttribute('along', new T.BufferAttribute(along, 1)); g.add(new T.Mesh(geo, mat)); }
  const light = corona({ ring: [X, Y, Z, R + 1, R - 7], glow: 1, bead: [0, 1], free: true }); g.add(light); g.traverse(o => { o.frustumCulled = false; o.raycast = () => {}; });
  let early = 3; g.userData.run = (grow, lit) => { const warm = early-- > 0; g.visible = grow > .002 || warm; uGrow.value = grow; mat.uniforms.uLight.value = lit; light.visible = lit > .002 || warm; light.userData.set(lit); }; return g;      // early: drawn as nothing at first, so that the picture does not stop when it rises
}
