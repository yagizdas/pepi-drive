// What moves by itself, for the picture that is mixed out of many (../aa.js, TAA): the nearest cars take what is in them along, and on foot whatever is within reach of the eye (the two hands) moves with it.
import * as T from 'three';
import { G } from '../core.js';
const boxes = {}, box = c => boxes[c.H + '/' + c.L] ||= { mid: new T.Vector3(0, c.H / 2 + .13, 0), half: new T.Vector3(c.W / 2 + .2, c.H / 2 + .05, c.L / 2 + .25) };
G.steady = () => {
  if (G.view) return {}; const eye = G.camera.position, l = []; for (const e of G.ents.values()) { const c = e.def.parts && G.cars?.[e.state?.body]; if (!c || !e.mesh || e.gone) continue; const d = e.mesh.position.distanceToSquared(eye); if (d < 6400) l.push({ d, m: e.mesh.matrixWorld, ...box(c) }); }
  const p = G.me; return { cars: l.sort((a, b) => a.d - b.d), hand: p && !p.seat && !G.chase && !p.dead ? .95 : 0 };
};
