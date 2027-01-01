// No standstill when something new comes into view. The graphics chip has to be told how to draw every new kind of surface, and a picture that waits for that comes 50 to 130 ms late.
// So what is new gets that done on the side: until it is ready it is left out of the picture (a few pictures, mostly far away), and what was only out of sight is prepared before anybody looks at it.
// G.newcomer(object): call it for what is hung under something that was in the scene already. What is added to G.scene itself is noticed alone.
// Whatever slips through all the same (pieces that come a moment later, a material swapped in a crash) never holds up a picture: see guard().
// G.soon(object, camera, scene, then): everything the object needs to be drawn in that scene (other lights, other programs) is made on the side, then then() is called.
// G.quiet(): milliseconds since the last new program was finished or used for the first time, 0 while one is being made. Right after the start they still come one by one, with quick pictures in between.
// G.exact(f): draws in f wait for every surface. For a picture that is taken once and kept.
import { G, system, on } from '../core.js';
import * as T from 'three';
import { asPicture } from '../look.js';
import { MAT } from '../lib.js'; import { downs } from '../art/nature.js'; import { wardrobe } from '../art/wardrobe.js';

// every kind of surface a car or a thing can be made of, once as a speck nobody sees: with that the first car of its kind does not stand there half dressed
const specks = () => { const g = new T.BufferGeometry(); for (const n of ['position', 'normal', 'color']) g.setAttribute(n, new T.BufferAttribute(new Float32Array(9).fill(n === 'color' ? 1 : 0), 3)); const l = Object.values(MAT).map(m => new T.Mesh(g, m)); l.push(new T.InstancedMesh(g, MAT.part, 1), new T.InstancedMesh(g, MAT.matte, 1), new T.Mesh(g, new T.MeshStandardMaterial({ vertexColors: true })), new T.Mesh(g, new T.MeshPhysicalMaterial({ vertexColors: true, clearcoat: 1 })) /* wet paint, see lacquer in cars.js */); const d = g.clone(); for (const [n, k] of [['aS', 3], ['aTn', 3], ['aTp', 4]]) d.setAttribute(n, new T.BufferAttribute(new Float32Array(k * 3), k)); for (const m of downs()) l.push(new T.Mesh(d, m)); /* what a felled pole or tree is made of */ for (const m of l) m.receiveShadow = true; return l; };
const PATIENCE = 4000, known = new WeakMap(), sent = new WeakSet(), used = new WeakSet(); let fresh = [], wait = [], pics = [], beat = 0, turn = 0;
const looks = o => (o.isInstancedMesh ? 1 : 0) + (o.instanceColor ? 2 : 0) + (o.isSkinnedMesh ? 4 : 0) + (o.geometry?.attributes.color?.itemSize === 4 ? 8 : 0) + (o.geometry?.morphAttributes.position ? 16 : 0) + (o.isPoints ? 32 : o.isLine ? 64 : o.isSprite ? 128 : 0);      // the same material needs another program for each of these
const isNew = o => { let n = false; for (const m of [].concat(o.material)) { if (!m) continue; let s = known.get(m); if (!s) known.set(m, s = new Set()); const k = looks(o); if (!s.has(k)) { s.add(k); n = true; } } return n; };
// Asking a finished program for its inputs still takes a few milliseconds the first time: one per picture.
let busy = 0; const making = new Set(), stir = () => { busy = performance.now(); }; G.quiet = () => { for (const p of making) if (p.isReady() || performance.now() - p.since > LONGEST) { making.delete(p); stir(); } return making.size || later.length || fresh.length || wait.length || pics.length || beat < 5 ? 0 : performance.now() - busy; };
const done = o => { for (const m of [].concat(o.material)) { const l = m && G.renderer.properties.get(m).programs; if (l) for (const p of l.values()) { if (used.has(p)) continue; if (turn || !p.isReady()) return false; const t = performance.now(); p.getUniforms(); used.add(p); stir(); if (performance.now() - t > .3) turn = 1; } } return true; };
G.newcomer = o => { fresh.push(o); };
/* On Windows one new program takes one to three seconds, and three.js waits for it at a single place, before anything of the thing is drawn: getUniforms(). There it is told to come back later. Until then the thing gets a plain coat that is ready, or is left out.
   Programs are also kept for good: three.js throws one away with the last thing that used it, and the next car had to wait for the same one again. Not those of ShaderMaterial, they never fit twice (mirrors.js keeps one alive instead). */
const LATER = {}, LONGEST = 20000; let soft = false, exact = 0; G.exact = f => { exact++; try { return f(); } finally { exact--; } };
// compileAsync() of three.js looks at the program a material used last. The big picture uses the same materials with other lights, so it says ready much too early: here the programs themselves are asked.
let later = []; G.soon = (o, camera, scene, then) => { const l = []; for (const m of G.renderer.compile(o, camera, scene) || []) { const p = G.renderer.properties.get(m).currentProgram; if (p) l.push(p); } later.push({ l, then, t: performance.now() }); };
function guard() {
  const R = G.renderer, L = R?.info?.programs, draw = R?.renderBufferDirect; if (!L || !draw) return; if (!__TEST__) R.debug.checkShaderErrors = false;      // asking for the messages of a program waits three more times
  const hold = p => { const get = p.getUniforms, t0 = performance.now(); if (!p.type?.includes('Shader')) p.usedTimes++; p.getUniforms = function () { if (soft && !used.has(p)) { if (turn || !p.isReady() && performance.now() - t0 < LONGEST) throw LATER; const t = performance.now(); get.call(p); if (performance.now() - t > .3) turn = 1; } used.add(p); stir(); p.getUniforms = get; return get.call(p); }; };
  const push = L.push; L.push = function (p) { stir(); p.since = busy; making.add(p); hold(p); return push.call(this, p); }; L.forEach(hold);
  const plain = (m, o, g) => m.isMeshStandardMaterial && !m.transparent && !o.isInstancedMesh && !g.isInstancedBufferGeometry && g.attributes.color?.itemSize === 3 ? o.isSkinnedMesh ? MAT.skin : MAT.matte : null;
  R.renderBufferDirect = function (c, s, g, m, o, part) {
    soft = !exact && (G.lobby?.on && (!s || s === G.view?.scene) ? shown > 20 : beat > 1 && (!s || s === G.scene)); try { return draw.call(this, c, s, g, m, o, part); } catch (e) { if (e !== LATER) throw e; } finally { soft = false; }
    const p = s && plain(m, o, g); if (!p || p === m) return; soft = true; try { draw.call(this, c, s, g, p, o, part); } catch (e) { if (e !== LATER) throw e; } finally { soft = false; }
  };
}
on('ready', () => { guard(); G.scene.addEventListener('childadded', e => G.newcomer(e.child)); });
/* The start. Drawn for the first time, a world asks for its programs one after the other and waits for each: twenty seconds. Asked for all at once they are made side by side, while the main menu is there to look at.
   With them comes a wardrobe, scaled down to nothing: whatever is in it has been drawn once before anybody drives. G.rehearse(object) puts something else into it. */
const show = new T.Group(), seen = new WeakSet(), all = (scene, camera) => { const go = () => G.renderer.compile(scene, camera); if (!asPicture(G.renderer, go)) go(); }; let warm = 0, shown = 0; show.scale.setScalar(0); show.name = 'wardrobe';
G.rehearse = o => { o.traverse(k => { k.frustumCulled = false; if (k.isLight) k.visible = false; }); show.add(o); G.newcomer(o); };
function dress() {
  for (const o of [...specks(), ...wardrobe()]) G.rehearse(o); for (const k of ['wcseat', 'glassbottle', 'paperplane', 'book']) try { if (G.defs[k] && G.peek) G.rehearse(G.peek.build(k)); } catch { /* then it is made ready when it is there */ }
  G.scene.add(show); all(G.scene, G.camera);
  for (const k of ['wrench', 'jerrycan', 'serum']) try { if (G.defs[k] && G.peek) G.pockets?.picture({ kind: 'first ' + k, def: G.defs[k], state: {}, mesh: G.peek.build(k) }); } catch { /* then the first one in a pocket takes a moment */ }      // the little pictures have lights of their own, so programs of their own
}
system({ name: 'ready', order: 98.5, frame() {                               // before the mirrors (99), they draw the same scene
  if (later.length) { const t = performance.now(), l = later; later = []; for (const w of l) if (t - w.t < LONGEST && !w.l.every(p => p.isReady())) later.push(w); else w.then(); }
  if (!G.renderer?.compile) return; if (G.view && !seen.has(G.view.scene)) { seen.add(G.view.scene); all(G.view.scene, G.view.camera); }
  if (G.view) shown++; else shown = 0;      // the menu waits for nothing either, once its first pictures are there: the character by the road took the driver seconds on a first start
  if (warm < 9 && (++warm === 9 || !G.view)) { warm = 9; dress(); }                            // the menu first, then the world behind it
  turn = 0; if (G.view) return; if (beat === 400) show.removeFromParent(); if (++beat === 4) fresh.push(G.scene); if (beat < 4) return;      // the first pictures are made behind the loading screen, whatever they need
  if (fresh.length) {
    const all = [], l = []; for (const root of fresh) root.traverse(o => { if (o.material && (o.isMesh || o.isPoints || o.isLine || o.isSprite)) { all.push(o); if (isNew(o)) l.push(o); } }); fresh = [];
    if (l.length) asPicture(G.renderer, () => G.renderer.compile({ traverse: f => l.forEach(f), traverseVisible() {} }, G.camera, G.scene));
    const t = performance.now(); for (const o of all) { if (!o.layers.mask) continue; for (const m of [].concat(o.material)) { const p = m?.map; if (p?.image?.width > 200 && p.version && !sent.has(p)) { sent.add(p); pics.push(p); } } if (!done(o)) { wait.push({ o, t, mask: o.layers.mask }); o.layers.mask = 0; } }
  }
  if (wait.length) { const t = performance.now(); wait = wait.filter(w => { if (!done(w.o) && t - w.t < PATIENCE) return true; w.o.layers.mask = w.mask; return false; }); }
  if (pics.length) G.renderer.initTexture(pics.shift());                                            // big pictures go over one at a time
} });
