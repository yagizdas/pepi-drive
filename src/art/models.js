// Realistic pieces of furniture and tools (Poly Haven, CC0), packed by tools/props.mjs. They fill themselves in a moment after they are first needed.
//   SIZE[name] => [w, h, d]     origin in the middle of the foot
//   put(group, name, matrices, room)     as many of them as there are matrices, in one mesh, moved into place for good. room: { open, base } the daylight of the building it stands in (art/buildings.js), or nothing outside. Returns a way to forget it
//   MOVES[name] => { part: { how: slide | door | lid | flap | off | spin, mid, size, hinge } }     pieces that move by themselves (mods/cabinets.js). mid: their middle, seen from the foot of the whole; hinge: seen from mid. 'name/part' is the model of one
//   DAY                         the piece of shader both use: only doors, windows and lamps light a room
import { G } from '../core.js';
import * as T from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import data from './models.json';

export const SIZE = Object.fromEntries(Object.entries(data).map(([k, d]) => [k, d.size])), MOVES = Object.fromEntries(Object.entries(data).filter(([, d]) => d.moves).map(([k, d]) => [k, d.moves])), DAY = `#include <lights_fragment_end>
      { float day=uBase; for(int i=0;i<8;i++){vec3 q=vPl-uOpen[i].xyz;day+=uOpen[i].w/(2.4+dot(q,q)*1.5);} day=min(day,1.); reflectedLight.indirectDiffuse*=day; reflectedLight.indirectSpecular*=day; reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(1.,.86,.68)*max(0.,uBase-.035)*.9; }`;
const bytes = s => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const t = atob(s), a = new Uint8Array(t.length); for (let i = 0; i < a.length; i++) a[i] = t.charCodeAt(i); return a; }, scaled = (l, k) => { const a = new Float32Array(l.length); for (let i = 0; i < a.length; i++) a[i] = l[i] * k; return a; }, cache = {};
async function picture(b64) { const b = await createImageBitmap(new Blob([bytes(b64)], { type: 'image/webp' }), { colorSpaceConversion: 'none' }), t = new T.Texture(b); t.flipY = false; t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; t.needsUpdate = true; return t; }
const pics = {};
async function part(p, q, own) {
  const raw = await new Response(new Blob([bytes(p.d)]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer(), n = p.n; let o = 0; const take = (A, k) => { const a = new A(raw.slice(o, o + k * A.BYTES_PER_ELEMENT)); o += k * A.BYTES_PER_ELEMENT; return a; }, U = take(Float32Array, n * 2), X = take(Uint16Array, p.i), P = scaled(take(Int16Array, n * 3), q), N = scaled(take(Int8Array, n * 3), 1 / 127);
  const g = new T.BufferGeometry(); for (const [k, a, s] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2]]) g.setAttribute(k, new T.BufferAttribute(a, s)); g.setIndex(new T.BufferAttribute(X, 1)); return { g, map: await (p.tex ? pics[own + (p.pic ?? '')] ||= picture(p.tex) : p.like !== undefined ? pics[own + p.like] ||= picture(Object.values({ '': data[own], ...data[own].moves }).flatMap(m => m.parts).find(o => o.pic === p.like).tex) : null), glass: p.glass };
}
export const load = name => cache[name] ||= (() => { const [full, piece] = name.split('/'), [own, face] = full.split('#'), d = piece ? data[own].moves[piece] : data[own]; return Promise.all(d.parts.map(p => part(face && p.pic === data[own].faces.pic ? { ...p, tex: data[own].faces.all[face - 1] } : p, d.q, face && p.pic === data[own].faces.pic ? full : own))); })();
// a picture frame with one of the pictures there are for it, always the same one in the same place
export const framed = (name, i) => { const n = data[name]?.faces?.all.length; if (!n) return name; const k = i % (n + (name.startsWith('fancy') ? 1 : 0)); return name.startsWith('fancy') ? k ? name + '#' + k : name : name + '#' + (k + 1); };
export function paint(p, room) {
  const m = new T.MeshStandardMaterial(p.glass ? { map: p.map, color: '#c9d6d0', transparent: true, opacity: .35, roughness: .15, depthWrite: false } : { map: p.map, color: p.map ? '#fff' : '#6b655c', roughness: .78, metalness: .05 }); if (!room) return m;
  m.onBeforeCompile = s => { s.uniforms.uOpen = room.open; s.uniforms.uBase = room.base; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPl;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvPl=position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uOpen[8];uniform float uBase;varying vec3 vPl;').replace('#include <lights_fragment_end>', DAY); }; m.customProgramCacheKey = () => 'modelIn'; return m;
}
// tell(mesh, which one of `at`, first corner, corners, its geometry): where each of them ended up, once it has loaded
export function put(group, name, at, room, tell) {
  let gone = false; const junk = []; load(name).then(l => { if (gone) return; for (const p of l) { const each = at.map(x => p.g.clone().applyMatrix4(x)), g = mergeGeometries(each), m = paint(p, room), o = new T.Mesh(g, m); o.castShadow = !p.glass; o.receiveShadow = true; o.matrixAutoUpdate = false; group.add(o); G.newcomer?.(o); junk.push(g, m); if (tell) { let n = 0; each.forEach((q, i) => { const c = q.attributes.position.count; tell(o, i, n, c, q); n += c; }); } } }).catch(e => console.error('[model]', name, e)); return () => { gone = true; for (const j of junk) j.dispose(); };
}
