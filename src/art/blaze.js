// Fire that licks: a handful of upright cards that always face the camera, drawn by noise that runs upwards. One draw call per fire.
//   blaze(n, spread) => mesh, about 1 m wide and 1.6 m high at scale 1.   mesh.userData.k = { value: strength 0..1.5 }     blazeTime.value = seconds
//   spill(rim, mid, ground) => a puddle on uneven ground: mirror-dark in the middle, soaked in at the rim
import * as T from 'three';
export const blazeTime = { value: 0 };
const VS = `attribute vec3 at; attribute vec4 how; uniform float uT, uK; varying vec2 vU; varying float vS;
void main(){ vU = uv; vS = how.z; vec4 o = modelMatrix * vec4(at.x * (.6 + .4 * uK), at.y, at.z * (.6 + .4 * uK), 1.); vec3 d = cameraPosition - o.xyz; d.y = 0.; d = normalize(d + vec3(1e-5)); vec3 r = vec3(d.z, 0., -d.x); float h = how.y * uK * (.86 + .14 * sin(uT * 5. + how.z * 9.));
  vec3 p = o.xyz + r * (uv.x - .5) * how.x * (.55 + .45 * uK) + vec3(0., uv.y * h, 0.) + d * how.w; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`;
const FS = `uniform float uT, uK; varying vec2 vU; varying float vS;
float h2(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); } float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
float fb(vec2 p){ return n2(p) * .55 + n2(p * 2.1 + 3.) * .28 + n2(p * 4.3 + 7.) * .17; }
void main(){ float y = vU.y, t = uT * 1.9 + vS * 13.; vec2 q = vec2(vU.x * 4.6 + vS * 5., y * 1.7 - t); float w = (fb(q * vec2(1., .8)) - .5) * (.25 + y * .75), x = (vU.x - .5 + w * .55) * 2.;
  float body = 1. - pow(abs(x), 1.5) * (1.2 + 3.4 * y), up = fb(q + vec2(0., -t * .4)); float f = body * (1.12 - y) - (1. - up) * (.42 + y * .85) + .2 * (1. - y); f *= smoothstep(-.02, .2, y + .1 * up - .05 * x * x); float a = smoothstep(.04, .34, f); if (a < .01) discard;
  vec3 c = mix(vec3(.62, .07, .01), vec3(1., .33, .035), smoothstep(.05, .38, f)); c = mix(c, vec3(1., .74, .26), smoothstep(.36, .74, f)); c = mix(c, vec3(1., .93, .66), smoothstep(.72, 1.05, f)); gl_FragColor = vec4(c * 1.2, a * .8); #include <colorspace_fragment>
}`.replace('; #include', ';\n#include');
let seed = 0;
export function blaze(n = 12, spread = .75) {
  const P = [], U = [], A = [], H = []; for (let i = 0; i < n; i++) { const a = i * 2.4, r = spread * Math.sqrt(i / n), s = (++seed * .618) % 1, w = 1.7 - .6 * i / n + .3 * s, h = 2.5 - 1.5 * i / n + .7 * s * (i % 2); for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]) { P.push(0, 0, 0); U.push(u, v); A.push(Math.cos(a) * r, 0, Math.sin(a) * r); H.push(w, h, s, .02 * i); } }
  const g = new T.BufferGeometry(); for (const [k, l, q] of [['position', P, 3], ['uv', U, 2], ['at', A, 3], ['how', H, 4]]) g.setAttribute(k, new T.Float32BufferAttribute(l, q)); const k = { value: 1 }, m = new T.Mesh(g, new T.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: { uT: blazeTime, uK: k }, transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.SrcAlphaFactor, blendDst: T.OneMinusSrcAlphaFactor })); m.frustumCulled = false; m.renderOrder = 4; m.userData.k = k; m.userData.ghost = true; m.raycast = () => {}; return m;
}
export function spill(rim, mid, ground) {
  const n = rim.length, P = [mid[0], ground(...mid), mid[1]], C = [0, 0, 0, 1], I = [], R = [.45, .8, .93, 1]; R.forEach((k, j) => rim.forEach(([x, z], i) => { const X = mid[0] + (x - mid[0]) * k, Z = mid[1] + (z - mid[1]) * k; P.push(X, ground(X, Z), Z); C.push(0, 0, 0, [1, .96, .55, 0][j]); const a = 1 + j * n + i, b = 1 + j * n + (i + 1) % n; if (!j) I.push(0, b, a); else I.push(a - n, b, a, a - n, b - n, b); }));
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('color', new T.Float32BufferAttribute(C.map((v, i) => i % 4 === 3 ? v : [.055, .045, .038][i % 4]), 4)); g.setIndex(I); g.computeVertexNormals(); const m = new T.Mesh(g, new T.MeshStandardMaterial({ vertexColors: true, roughness: .12, metalness: .25, transparent: true, opacity: .78, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -14 })); m.receiveShadow = true; return m;
}
