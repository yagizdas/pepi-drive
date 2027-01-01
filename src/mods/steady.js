// What moves by itself, for the picture that is mixed out of many (../aa.js, TAA): the nearest cars take what is in them along, and on foot whatever is within reach of the eye (the two hands) moves with it.
import * as T from 'three';
import { G, get } from '../core.js';
const boxes = {}, box = c => boxes[c.H + '/' + c.L] ||= { mid: new T.Vector3(0, c.H / 2 + .13, 0), half: new T.Vector3(c.W / 2 + .2, c.H / 2 + .05, c.L / 2 + .25) };
// How a hand, or what it holds, has moved since the last picture, seen from the eye: from where it is now to where it was. Both hands on one thing are that thing
const mine = [0, 1].map(() => ({ id: '', was: new T.Matrix4(), now: new T.Matrix4(), back: new T.Matrix4(), at: new T.Vector3() })), V = new T.Matrix4();
function grips(p) {
  const own = G.hands?.own, W = G.hands?.pairs.get(p.id); if (!own?.[0] || !W) return null; V.copy(G.camera.matrixWorld).invert(); const held = get(p.held);
  return mine.map((h, i) => { const H = i ? W.l : W.r, thing = held?.mesh && H.mode === 'hold' ? held : null, id = thing ? 'e' + thing.id : 'hand', hand = own[i].bones[0].matrixWorld; h.was.copy(h.now); h.now.multiplyMatrices(V, thing ? thing.mesh.matrixWorld : hand); h.at.setFromMatrixPosition(hand).applyMatrix4(V); if (h.id === id) h.back.copy(h.now).invert().premultiply(h.was); else h.back.identity(); h.id = id; return h; });
}
G.steady = () => {
  if (G.view) return {}; const eye = G.camera.position, l = []; for (const e of G.ents.values()) { const c = e.def.parts && G.cars?.[e.state?.body]; if (!c || !e.mesh || e.gone) continue; const d = e.mesh.position.distanceToSquared(eye); if (d < 6400) l.push({ d, m: e.mesh.matrixWorld, ...box(c) }); }
  const p = G.me, foot = p && !p.seat && !G.chase && !p.dead; return { mine: foot ? grips(p) : null, cars: l.sort((a, b) => a.d - b.d), hand: foot ? .95 : 0 };
};
