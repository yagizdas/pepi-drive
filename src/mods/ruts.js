// Ground that gives way: snow, and a little less mud, sand and ash. Feet, wheels and what lies about press into it and leave prints and ruts that stay, for everybody who is there.
// Three pieces, and none of them is touched (nor drawn) where the ground is hard:
//   a map of what is pressed (t_press, 2048 x 2048 points over 85 m round the camera, 4 cm each): it wraps, so when the camera moves on only the new edge is cleared and drawn again out of the list of marks
//   a quilt: the loose layer itself, 18 m of fine net round the camera that lies on the hard ground at its true height and dips where the map is pressed, so wheels and feet stand IN it. It wears the ground's own material (art/ground.js)
//   further out the ground's picture alone shows the ruts, up to 40 m
// How deep a land is: `soft` in LANDS (art/ground.js); how high and where: G.softAt (world.js). Skids on asphalt are another thing (skids.js): this one never marks a road that is bare.
import * as T from 'three';
import { G, system, on } from '../core.js';
import { clamp } from '../lib.js';
import { M } from '../art/nature.js'; import { landU, PRESS } from '../art/ground.js';

const { floor, hypot, abs, min, max, round } = Math, W = PRESS, N = 2048, B = 32, BW = W / B, REACH = W / 2 - BW, CAP = 14000, NET = 120, STEP = .15, FIELD = 48, FS = .5, mod = (a, n) => ((a % n) + n) % n;
let rt, scene, cam, ink, quilt, soil, field, ready = 0, was = null, centre = [0, 0]; const owner = new Int32Array(B * B * 2).fill(1e9), marks = new Float32Array(CAP * 8); let head = 0; const cells = new Map(), key = (i, j) => i * 1048576 + j, fresh = [], here = { h: 0, u: 0, k: 0, a: 0, b: 0, soft: 0 }, last = new Map(), trodden = new Set();

/* ---------- marks: x0, z0, x1, z1 in absolute metres, half width, how deep 0..1, kind (0 tyre, 1 shoe, 2 something round), turn of the pattern ---------- */
function mark(x0, z0, x1, z1, w, deep, kind, at = 0) {
  const id = head++, i = id % CAP; marks.set([x0, z0, x1, z1, w, deep, kind, at], i * 8); fresh.push(id); const r = w * 1.9 + .05; for (let a = floor((min(x0, x1) - r) / BW); a <= floor((max(x0, x1) + r) / BW); a++) for (let b = floor((min(z0, z1) - r) / BW); b <= floor((max(z0, z1) + r) / BW); b++) { const k = key(a, b); let l = cells.get(k); if (!l) cells.set(k, l = []); l.push(id); }
  if (kind < 2) { trodden.add(key(floor(x1 / .4), floor(z1 / .4))); if (trodden.size > 60000) trodden.clear(); }
}
// is the loose layer there still whole? What drives through it has it harder (vehicles.js)
G.fresh = (x, z) => ready && here.soft > .03 && !trodden.has(key(floor(x / .4), floor(z / .4)));

function put(ids) {                                                    // draws marks into the map. One that lies over the edge of the picture is drawn on both sides
  const a = ink.geometry.attributes.aSeg.array, b = ink.geometry.attributes.aHow.array, most = ink.geometry.attributes.aSeg.count; let n = 0;
  for (const id of ids) { if (id < head - CAP) continue; const q = (id % CAP) * 8, x = mod(marks[q], W), z = mod(marks[q + 1], W), dx = marks[q + 2] - marks[q], dz = marks[q + 3] - marks[q + 1], r = marks[q + 4] * 1.9 + .05 + max(abs(dx), abs(dz));
    for (const ox of x < r ? [0, W] : x > W - r ? [0, -W] : [0]) for (const oz of z < r ? [0, W] : z > W - r ? [0, -W] : [0]) { if (n >= most) break; a[n * 4] = x + ox; a[n * 4 + 1] = z + oz; a[n * 4 + 2] = x + ox + dx; a[n * 4 + 3] = z + oz + dz; for (let k = 0; k < 4; k++) b[n * 4 + k] = marks[q + 4 + k]; n++; } }
  if (!n) return; for (const k of ['aSeg', 'aHow']) { const t = ink.geometry.attributes[k]; t.clearUpdateRanges(); t.addUpdateRange(0, n * 4); t.needsUpdate = true; } ink.geometry.instanceCount = n; G.renderer.render(scene, cam);
}
function draw() {
  const r = G.renderer, ci = floor(centre[0] / BW), cj = floor(centre[1] / BW), todo = []; for (let j = -B / 2; j < B / 2; j++) for (let i = -B / 2; i < B / 2; i++) { const a = ci + i, b = cj + j, s = (mod(b, B) * B + mod(a, B)) * 2; if (owner[s] !== a || owner[s + 1] !== b) { owner[s] = a; owner[s + 1] = b; todo.push([a, b]); } }
  if (!todo.length && !fresh.length) return; const t0 = r.getRenderTarget(), auto = r.autoClear, al = r.getClearAlpha(), cc = tint; r.getClearColor(cc); const xr = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.autoClear = false; r.setClearColor(0, 0); rt.scissorTest = false; rt.viewport.set(0, 0, N, N);
  if (todo.length > B * B * .7) { rt.scissor.set(0, 0, N, N); r.setRenderTarget(rt); r.clear(true, false, false); const all = new Set(); for (const [a, b] of todo) for (const id of cells.get(key(a, b)) || []) all.add(id); put(all); }
  else for (const [a, b] of todo) { rt.scissorTest = true; rt.scissor.set(mod(a, B) * N / B, mod(b, B) * N / B, N / B, N / B); r.setRenderTarget(rt); r.clear(true, false, false); const k = key(a, b); let l = cells.get(k); if (l) { if (l[0] < head - CAP) { l = l.filter(id => id >= head - CAP); if (l.length) cells.set(k, l); else cells.delete(k); } put(l); } }
  if (fresh.length) { rt.scissorTest = false; r.setRenderTarget(rt); const x = centre[0], z = centre[1]; put(fresh.filter(id => { const q = (id % CAP) * 8; return abs(marks[q] - x) < W / 2 && abs(marks[q + 1] - z) < W / 2; })); fresh.length = 0; }
  r.setRenderTarget(t0); r.setClearColor(cc, al); r.autoClear = auto; r.shadowMap.autoUpdate = xr;
}
const tint = new T.Color();

/* ---------- the hard ground below, every half metre: height, metres from the road, which land, how deep. Filled as the camera moves, and slowly gone over again, because ground can change ---------- */
const own2 = new Int32Array(FIELD * FIELD * 2).fill(1e9); let sweep = 0;
function survey(all) {
  const ci = round(centre[0] / FS), cj = round(centre[1] / FS); let n = all ? 1e9 : 260, open = 0; const one = (i, j) => { const s = mod(j, FIELD) * FIELD + mod(i, FIELD); G.softAt(i * FS, j * FS, here2); soil.set([here2.h, here2.u, here2.k, here2.soft], s * 4); own2[s * 2] = i; own2[s * 2 + 1] = j; field.needsUpdate = true; };
  for (let j = -FIELD / 2; j < FIELD / 2; j++) for (let i = -FIELD / 2; i < FIELD / 2; i++) { const a = ci + i, b = cj + j, s = (mod(b, FIELD) * FIELD + mod(a, FIELD)) * 2; if (own2[s] === a && own2[s + 1] === b) continue; if (n-- > 0) one(a, b); else open++; }
  if (!open) for (let q = 0; q < 24; q++, sweep++) one(ci - FIELD / 2 + sweep % FIELD, cj - FIELD / 2 + floor(sweep / FIELD) % FIELD); return !open;
}
// the land has turned under whoever stands here (mods/round.js): the marks stay under their feet. The map wraps, and WRAP is a whole number of its pieces, so nothing has to be drawn again
on('rebase', (dx, dz, k) => { if (!k?.me) return; const n = round(dx / BW), c = [...cells]; cells.clear(); for (const [a, l] of c) cells.set(a + n * 1048576, l); for (let i = 0; i < min(head, CAP); i++) { marks[i * 8] += dx; marks[i * 8 + 2] += dx; } for (let i = 0; i < owner.length; i += 2) if (owner[i] < 1e8) owner[i] += n; for (const t of last.values()) t.x += dx; trodden.clear(); });
const here2 = { h: 0, u: 0, k: 0, a: 0, b: 0, soft: 0 };

function makeQuilt() {
  const n = NET + 1, P = new Float32Array(n * n * 3), I = new Uint16Array(NET * NET * 6), C = new Float32Array(n * n * 3).fill(.5), R4 = new Float32Array(n * n * 4), G2 = new Float32Array(n * n * 2), Nn = new Float32Array(n * n * 3); let o = 0;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = j * n + i; P[k * 3] = (i - NET / 2) * STEP; P[k * 3 + 2] = (j - NET / 2) * STEP; Nn[k * 3 + 1] = 1; G2[k * 2] = 1e5; if (i < NET && j < NET) { const q = (i + j) & 1; I.set(q ? [k, k + n, k + 1, k + 1, k + n, k + n + 1] : [k, k + n, k + n + 1, k, k + n + 1, k + 1], o); o += 6; } }      // aGen.x 1e5: that is how the shader knows it
  const g = new T.BufferGeometry(), at = (m, a, s) => g.setAttribute(m, new T.BufferAttribute(a, s)); at('position', P, 3); at('normal', Nn, 3); at('color', C, 3); at('aRoad', R4, 4); at('aDet', R4, 4); at('aLine', R4, 4); at('aGen', G2, 2); g.setIndex(new T.BufferAttribute(I, 1)); const m = new T.Mesh(g, M.ground); m.frustumCulled = false; m.receiveShadow = true; m.visible = false; m.userData.ghost = true; m.name = 'quilt'; m.renderOrder = -1; return m;
}
system({ name: 'ruts', order: 97,                                       // after everything has moved, before the picture
  init() {
    rt = new T.WebGLRenderTarget(N, N, { depthBuffer: false, format: T.RGFormat, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, minFilter: T.LinearFilter, magFilter: T.LinearFilter }); landU.t_press.value = rt.texture; soil = new Float32Array(FIELD * FIELD * 4); field = new T.DataTexture(soil, FIELD, FIELD, T.RGBAFormat, T.FloatType); field.needsUpdate = true; landU.t_soil.value = field;
    const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); for (const k of ['aSeg', 'aHow']) { const a = new T.InstancedBufferAttribute(new Float32Array(3000 * 4), 4); a.setUsage(T.DynamicDrawUsage); g.setAttribute(k, a); } g.instanceCount = 0;
    ink = new T.Mesh(g, new T.ShaderMaterial({ depthTest: false, depthWrite: false, transparent: true, blending: T.CustomBlending, blendEquation: T.MaxEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor,
      vertexShader: `attribute vec4 aSeg,aHow;varying vec2 q;varying vec3 h;varying float L;void main(){vec2 d=aSeg.zw-aSeg.xy;L=length(d);d=L>.001?d/L:vec2(0.,1.);float w=aHow.x*1.9+.05;h=aHow.yzw;q=vec2(position.x*w,position.y>0.?L+w:-w);vec2 p=aSeg.xy+d*q.y+vec2(d.y,-d.x)*q.x;h.z=aHow.w+q.y;q/=aHow.x;L/=aHow.x;gl_Position=vec4(p/${W.toFixed(6)}*2.-1.,0.,1.);}`,
      // red: pressed, green: what was pushed up beside it
      fragmentShader: `varying vec2 q;varying vec3 h;varying float L;void main(){float y=q.y-clamp(q.y,0.,L),t=length(vec2(q.x,y)),p,b=0.;
        if(h.y<.5){t=max(abs(q.x),abs(y)*.6);p=1.-smoothstep(.82,1.04,t);float tr=abs(fract(h.z*7.+abs(q.x)*.55)-.5)*2.;p*=.80+.20*smoothstep(.25,.5,tr)*step(abs(q.x),.86);b=smoothstep(.95,1.15,t)*smoothstep(1.85,1.25,t);}
        else if(h.y<1.5){float s=clamp(q.y/max(L,.01),-.3,1.3),w=mix(.72,1.,smoothstep(.25,.7,s));t=length(vec2(q.x/w,y));p=1.-smoothstep(.75,1.05,t);p*=.86+.14*step(.4,fract(q.y*2.3))*step(.02,abs(s-.38)-.05);b=smoothstep(.95,1.1,t)*smoothstep(1.6,1.15,t)*.7;}
        else{p=1.-smoothstep(.7,1.1,t);b=smoothstep(1.,1.2,t)*smoothstep(1.7,1.2,t)*.6;}
        gl_FragColor=vec4(p*h.x,b*h.x,0.,1.);}` })); ink.frustumCulled = false; scene = new T.Scene(); scene.add(ink); cam = new T.Camera();
    quilt = makeQuilt(); G.scene.add(quilt); G.ruts = { rt, quilt, count: () => head, clear() { head = 0; cells.clear(); trodden.clear(); last.clear(); owner.fill(1e9); } }; draw();
  },
  frame(dt) {
    if (!G.softAt || !G.me) return; const c = G.camera.position; centre[0] = c.x + G.origin.x; centre[1] = c.z + G.origin.z; G.softAt(centre[0], centre[1], here, true);      // true: only what lies here at all, however near the road
    const go = here.soft > .012 && !G.view && c.y - here.h < 30 && !(G.edge?.past(centre[1]) > -70); if (!go) { ready = 0; quilt.visible = false; landU.uPress.value.z = 0; return; }
    if (was && hypot(centre[0] - was[0], centre[1] - was[1]) > 12) ready = 0; was = [...centre]; const full = survey(!ready); ready = 1; tread(dt); draw();
    const O = G.origin, sx = round(centre[0] / STEP) * STEP, sz = round(centre[1] / STEP) * STEP; quilt.position.set(sx - O.x, 0, sz - O.z); quilt.visible = full || quilt.visible; landU.uPress.value.set(c.x, c.z, REACH - .5, here.soft); landU.uSoilAt.value.set(mod(O.x, FIELD * FS), mod(O.z, FIELD * FS), here.a, here.b);
  } });

// who treads where
let restT = 0; const box = new T.Box3(), size = new T.Vector3(), a = new T.Vector3();
function tread(dt) {
  const O = G.origin, c = G.camera.position, R2 = 34 * 34;
  for (const e of G.ents.values()) {
    if (e.mount || e.gone || e.p.distanceToSquared(c) > R2) continue; const go = (k, p, w, on) => { const x = p.x + O.x, z = p.z + O.z; let t = last.get(k); if (!t) last.set(k, t = { x, z, v: 0 }); t.seen = G.time; const l = hypot(x - t.x, z - t.z); if (!on || l > 4) { t.x = x; t.z = z; return; } if (l < .16) return; mark(t.x, t.z, x, z, w / 2, 1, 0, t.v % 64); t.v += l; t.x = x; t.z = z; };
    if (e.kind === 'motorbike') { const r = e.r; if (r?.at) { go(e.id + 'r', r.at, .13, G.host ? r.ground > 0 : true); a.set(0, 0, 1.38).applyQuaternion(e.q || e.mesh.quaternion).add(r.at); go(e.id + 'f', a, .12, G.host ? r.ground > 0 && !e.state.down : true); } continue; }
    const r = e.rt; if (r?.wheels) for (const n in r.wheels) { const w = r.wheels[n], q = r.slots[n]?.def.round; if (q && w.p) go(e.id + n, w.p, min(.7, q.w * 1.05), w.on); }
  }
  for (const p of G.players.values()) {
    if (p.seat || p.dead || p.limp || p.pos.distanceToSquared(c) > R2) continue; const x = p.pos.x + O.x, z = p.pos.z + O.z, k = 'p' + p.id; let t = last.get(k); if (!t) last.set(k, t = { x, z, n: 0 }); t.seen = G.time; const l = hypot(x - t.x, z - t.z), up = p.pos.y - G.height(x, z) > 1.35; if (l > 3 || up) { t.x = x; t.z = z; continue; } if (l < .66) continue;
    const dx = (x - t.x) / l, dz = (z - t.z) / l, s = t.n++ % 2 ? .11 : -.11, fx = x + dz * s, fz = z - dx * s; mark(fx - dx * .09, fz - dz * .09, fx + dx * .11, fz + dz * .11, .058, .95, 1); t.x = x; t.z = z;
  }
  // what lies about lies in its own hollow, or it would be buried
  if ((restT -= dt) < 0) { restT = .35; let n = 0; for (const e of G.ents.values()) { if (e.mount || e.holder || !e.body || e.rt?.wheels || e.kind === 'motorbike' || e.p.distanceToSquared(c) > 144) continue; const x = e.p.x + O.x, z = e.p.z + O.z, t = last.get('i' + e.id); if (t) t.seen = G.time; if (t && hypot(x - t.x, z - t.z) < .12 || !e.body.isSleeping() && e.body.linvel && hypot(e.body.linvel().x, e.body.linvel().z) > .2) continue; if (e.p.y - G.height(x, z) > 1.2) continue; box.setFromObject(e.mesh).getSize(size); mark(x, z, x + .001, z, clamp(max(size.x, size.z) * .5, .07, .8), 1, 2); last.set('i' + e.id, { x, z, seen: G.time }); if (++n > 3) break; } }
  if (last.size > 300) for (const [k, t] of last) if (G.time - t.seen > 20) last.delete(k);
}
