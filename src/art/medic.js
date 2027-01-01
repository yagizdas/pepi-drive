// The bed of the hospital (it also lies in the ambulance) and the serum machine, modelled in tools/forge/make/site_medic.py. What they do: medbed and dose in mods/cargo.js
import * as T from 'three'; import { kit, group, MAT, PI } from '../lib.js'; import { C, quad, text, sheetMesh, counter, drums, shade } from './robots.js'; import * as BAND from './depot/belt.js'; import { cast } from './moulds.js';
const S = 'medic/', WEAR = { steel: .17, bare: .2, plain: .2, plastic: .3 }, still = l => BAND.still(l.map(([n, x = 0, y = 0, z = 0]) => [S + n, x, y, z, { wear: WEAR }]));
const ball = (r, c, x, y, z, seg) => { const m = kit().ball(r, c, 0, 0, 0, 1, seg).mesh('glow', false); m.position.set(x, y, z); return m; };      // a lamp swells round its own middle

/* ---------- the bed. Origin on the floor below its middle, head end at +z. tight: in the ambulance the house of a wheel is under the low end, so one leg stands on that, and the bed cannot fall as far. A mat lies on the floor there (up) ---------- */
const FRAME = .33, HEAD = .9, LOW = -.915;
export function medbed(tight = false) {
  const up = tight ? .0125 : 0, head = still([['head', 0, up], ...(tight ? [['legshort', -.25, FRAME - .001, LOW]] : [])]), lie = still([['bed', 0, -FRAME, -HEAD]]), legs = still([['leg', .25], ...(tight ? [] : [['leg', -.25]])]), bed = group(lie, legs); bed.position.set(0, FRAME + up, HEAD); legs.position.set(0, 0, LOW - HEAD);
  // the line on the screen: flat pieces that look at whoever stands beside the bed. It grows from its middle
  const line = kit(), P = [[.098, 0], [.042, 0], [.024, .060], [.002, -.052], [-.014, .026], [-.026, 0], [-.098, 0]]; P.forEach(([z, y], i) => { if (!i) return; const [a, b] = P[i - 1]; line.add(new T.PlaneGeometry(Math.hypot(z - a, y - b) + .003, .0055).rotateZ(Math.atan2(y - b, a - z)).rotateY(PI / 2), '#7ff0a0', 0, (y + b) / 2, (z + a) / 2); });
  const beat = line.mesh('glow', false), lamp = ball(.0175, '#8df0a0', -.176, 1.43 + up, .162, 8), g = group(head, bed, beat, lamp); beat.position.set(-.162, 1.325 + up, .378);
  // worn out: the legs of the low end fold under it and it goes down
  const [pitch, roll, fold] = tight ? [.034, -.2, -.92] : [.149, .035, -1.35]; shade(g); lie.castShadow = true;
  g.userData = { beat, lamp, collapse: t => { bed.rotation.set(-t * pitch, 0, t * roll); legs.rotation.x = t * fold; } }; return g;
}

/* ---------- the serum machine: a cabinet of enamel, in its head the bottle turns behind a door of glass, and over that a lamp that says when somebody needs it. cargo.js puts the bottle in, at y 1.17 ---------- */
export function dose() {
  const box = still([['cabinet']]), w = cast(S + 'door', { wear: WEAR }), pane = new T.Mesh(w.glass, MAT.glass), door = group(BAND.skin(w.fab), pane), lamp = ball(.045, C.glow, 0, 1.70, .125, 11), price = counter(3, .112, ' '), num = drums(price, -.08, .9468, .2562), light = kit().add(new T.ShapeGeometry(new T.Shape([[-.19, 1.1], [.19, 1.1], ...Array.from({ length: 11 }, (_, i) => [Math.cos(i / 10 * PI) * .19, 1.345 + Math.sin(i / 10 * PI) * .19])].map(p => new T.Vector2(...p)))), p => p.y > 1.38 ? '#dff0dc' : '#a9c7b4', 0, 0, -.184).mesh('glow', false), g = group(box, door, lamp, light, num); num.rotation.x = -Math.atan(.385);
  g.add(sheetMesh([quad(text('SERUM', C.red, C.cream, 256, 96), .466, .166, 0, .615, .2935), quad(text('ONE EACH', C.cream, C.dark, 256, 64), .28, .07, 0, .462, .2935), quad(text('WAKES\nTHE DEAD', C.cream, C.red, 256, 96), .46, .172, 0, .70, -.2935, 0, PI)])); shade(g); box.castShadow = true;
  door.position.set(-.205, 1.085, .207); door.userData.ghost = true; pane.renderOrder = 2; door.traverse(m => { m.receiveShadow = false; });
  // cargo.js lifts a bell (from 1.055 by .5) while the serum comes out: here that opens the door
  g.userData = { lamp, price, bell: { position: { set y(v) { door.rotation.y = (1.055 - v) * 3.3; } }, rotation: {} } }; return g;
}
