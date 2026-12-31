// No standstill when something new comes into view. The graphics chip has to be told how to draw every new kind of surface, and a picture that waits for that comes 50 to 130 ms late.
// So what is new gets that done on the side: until it is ready it is left out of the picture (a few pictures, mostly far away), and what was only out of sight is prepared before anybody looks at it.
// G.newcomer(object): call it for what is hung under something that was in the scene already. What is added to G.scene itself is noticed alone.
import { G, system, on } from '../core.js';
import * as T from 'three';
import { asPicture } from '../look.js';
import { MAT } from '../lib.js'; import { downs } from '../art/nature.js';

// every kind of surface a car or a thing can be made of, once as a speck nobody sees: with that the first car of its kind does not stand there half dressed
const specks = () => { const g = new T.BufferGeometry(); for (const n of ['position', 'normal', 'color']) g.setAttribute(n, new T.BufferAttribute(new Float32Array(9).fill(n === 'color' ? 1 : 0), 3)); const l = Object.values(MAT).map(m => new T.Mesh(g, m)); l.push(new T.InstancedMesh(g, MAT.part, 1), new T.InstancedMesh(g, MAT.matte, 1), new T.Mesh(g, new T.MeshStandardMaterial({ vertexColors: true })), new T.Mesh(g, new T.MeshPhysicalMaterial({ vertexColors: true, clearcoat: 1 })) /* wet paint, see lacquer in cars.js */); const d = g.clone(); for (const [n, k] of [['aS', 3], ['aTn', 3], ['aTp', 4]]) d.setAttribute(n, new T.BufferAttribute(new Float32Array(k * 3), k)); for (const m of downs()) l.push(new T.Mesh(d, m)); /* what a felled pole or tree is made of */ for (const m of l) m.receiveShadow = true; return l; };
const PATIENCE = 4000, known = new WeakMap(), sent = new WeakSet(), used = new WeakSet(); let fresh = [], wait = [], pics = [], beat = 0, turn = 0;
const looks = o => (o.isInstancedMesh ? 1 : 0) + (o.instanceColor ? 2 : 0) + (o.isSkinnedMesh ? 4 : 0) + (o.geometry?.attributes.color?.itemSize === 4 ? 8 : 0) + (o.geometry?.morphAttributes.position ? 16 : 0) + (o.isPoints ? 32 : o.isLine ? 64 : o.isSprite ? 128 : 0);      // the same material needs another program for each of these
const isNew = o => { let n = false; for (const m of [].concat(o.material)) { if (!m) continue; let s = known.get(m); if (!s) known.set(m, s = new Set()); const k = looks(o); if (!s.has(k)) { s.add(k); n = true; } } return n; };
// Asking a finished program for its inputs still takes a few milliseconds the first time: one per picture.
const done = o => { for (const m of [].concat(o.material)) { const l = m && G.renderer.properties.get(m).programs; if (l) for (const p of l.values()) { if (used.has(p)) continue; if (turn || !p.isReady()) return false; const t = performance.now(); p.getUniforms(); used.add(p); if (performance.now() - t > .3) turn = 1; } } return true; };
G.newcomer = o => { if (beat) fresh.push(o); };
on('ready', () => { G.scene.addEventListener('childadded', e => G.newcomer(e.child)); });
system({ name: 'ready', order: 98.5, frame() {                               // before the mirrors (99), they draw the same scene
  if (G.view) return; if (++beat === 4) fresh = [G.scene, ...specks()]; if (beat < 4) return; turn = 0;      // the first pictures are made behind the loading screen, whatever they need
  if (fresh.length) {
    const all = [], l = []; for (const root of fresh) root.traverse(o => { if (o.material && (o.isMesh || o.isPoints || o.isLine || o.isSprite)) { all.push(o); if (isNew(o)) l.push(o); } }); fresh = [];
    if (l.length) asPicture(G.renderer, () => G.renderer.compile({ traverse: f => l.forEach(f), traverseVisible() {} }, G.camera, G.scene));
    const t = performance.now(); for (const o of all) { if (!o.layers.mask) continue; for (const m of [].concat(o.material)) { const p = m?.map; if (p?.image?.width > 200 && p.version && !sent.has(p)) { sent.add(p); pics.push(p); } } if (!done(o)) { wait.push({ o, t, mask: o.layers.mask }); o.layers.mask = 0; } }
  }
  if (wait.length) { const t = performance.now(); wait = wait.filter(w => { if (!done(w.o) && t - w.t < PATIENCE) return true; w.o.layers.mask = w.mask; return false; }); }
  if (pics.length) G.renderer.initTexture(pics.shift());                                            // big pictures go over one at a time
} });
