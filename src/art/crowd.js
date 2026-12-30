// The people who are not Pepi: modelled in Blender (tools/forge/person.py writes art/crowd/<name>.json), one skinned mesh with one picture each, two bones to a corner, and joints of their own.
//   PEOPLE [{ name, tone, shirt }]     read(i) => promise of what cast.js draws
import * as T from 'three';
import DATA from './crowd/index.js';
// The place in this list is what friends tell each other and what is kept as the choice: new ones go to the end.
export const ORDER = ['rosa', 'walt', 'dolores', 'otto', 'nils', 'june', 'cass', 'bo'].filter(n => DATA[n]), SEES = 1.56;
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
async function picture(b64, raw) { const b = await createImageBitmap(new Blob([bytes(b64)], { type: 'image/webp' }), { colorSpaceConversion: 'none' }), t = new T.Texture(b); t.flipY = false; if (!raw) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true; return t; }
export const PEOPLE = ORDER.map(n => ({ name: DATA[n].name, tone: new T.Color(DATA[n].tone), shirt: new T.Color(DATA[n].shirt), joint: DATA[n].joint }));
export async function read(i) {
  const d = DATA[ORDER[i]], raw = new Uint8Array(await new Response(new Blob([bytes(d.d)]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()), n = d.n; let o = 0;
  const col = () => { const a = new Int32Array(n); let v = 0; for (let k = 0; k < n; k++) { const z = raw[o + k] | raw[o + n + k] << 8; v += z >>> 1 ^ -(z & 1); a[k] = v; } o += n * 2; return a; }, C = Array.from({ length: 11 }, col);
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2), B = new Uint8Array(n * 4), W = new Uint8Array(n * 4), X = new Uint16Array(d.i); let top = 0;
  for (let k = 0; k < n; k++) { for (let c = 0; c < 3; c++) { P[k * 3 + c] = C[c][k] / 8000; N[k * 3 + c] = C[3 + c][k] / 127; } U[k * 2] = C[6][k] / 4095; U[k * 2 + 1] = C[7][k] / 4095; B[k * 4] = C[8][k]; B[k * 4 + 1] = C[9][k]; W[k * 4] = 255 - C[10][k]; W[k * 4 + 1] = C[10][k]; }
  for (let k = 0; k < d.i; k++) { const v = top - (raw[o + k] | raw[o + d.i + k] << 8); X[k] = v; if (v >= top) top = v + 1; }
  const [map, normalMap] = await Promise.all([picture(d.tex.c), picture(d.tex.n, true)]), skin = new T.MeshStandardMaterial({ map, normalMap, roughness: .82, metalness: 0 }); skin.normalScale.set(1, -1);
  return { P, N, C: new Float32Array(n * 3).fill(1), U, B, W, X, parts: [['skin', 0, d.i]], mats: { skin } };
}
