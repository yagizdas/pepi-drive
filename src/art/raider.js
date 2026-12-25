// Somebody in a gas mask behind a wheel: the pilfer's body (corpse.js) folded into a seat. The feet stand on the origin, like people.js.
import * as T from 'three';
import { kit } from '../lib.js';
import { pilfer } from './corpse.js';
import { dress } from '../look.js';
const B = { HIPS: 0, CHEST: 1, HEAD: 2, JAW: 3, ARML: 4, HANDL: 5, ARMR: 6, HANDR: 7, LEGL: 8, FOOTL: 9, LEGR: 10, FOOTR: 11, EXTRA: 12, ALT: 13 }, mat = dress(new T.MeshStandardMaterial({ vertexColors: true, roughness: .92 }), 'matte');
const PIV = { 4: [.16, 1.47, 0], 5: [.345, 1.10, -.02], 8: [.08, .98, 0], 9: [.13, .54, .05] }, TURN = { 4: [-.72, 0, -.10], 5: [-1.0, 0, -.55], 8: [-1.42, 0, .10], 9: [1.30, 0, 0] }, M = b => { const s = b === 6 || b === 7 || b === 10 || b === 11 ? -1 : 1, k = s < 0 ? b - 2 : b, p = PIV[k], r = TURN[k]; if (!p) return new T.Matrix4(); return new T.Matrix4().makeTranslation(p[0] * s, p[1], p[2]).multiply(new T.Matrix4().makeRotationFromEuler(new T.Euler(r[0], r[1] * s, r[2] * s))).multiply(new T.Matrix4().makeTranslation(-p[0] * s, -p[1], -p[2])); };
let geo = null;
function build() {
  const list = [], part = (bone, fn) => { if (bone === B.EXTRA || bone === B.ALT) return; const k = kit(); fn(k); if (k.empty()) return; const g = k.geo(), m = M(bone); if (bone === 5 || bone === 7 || bone === 9 || bone === 11) m.premultiply(M(bone - 1)); g.applyMatrix4(m); for (const n of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(n)) g.deleteAttribute(n); list.push(g); };
  pilfer(part, () => {}, B); const all = kit(); for (const g of list) all.raw(g); return all.geo();
}
export const EYE = 1.78, FOOT = .43;
export function makeRaider() { geo ||= build(); const m = new T.Mesh(geo, mat), g = new T.Group(); m.castShadow = true; m.scale.setScalar(.8); g.add(m); return g; }
