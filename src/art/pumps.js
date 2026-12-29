// The pumps: one at a filling station (hand crank, small glass), a row of slim ones at a depot, each with its liquid, its name and its price. All face +z, the nozzle hangs on the left side (-x).
import * as T from 'three';
import * as R3 from './real.js';
import { PI, TAU, clamp } from '../lib.js';
import { text, pic, quad, sheetMesh, FL } from './robots.js';
const { rb, cy, to } = R3, CR = '#e2d7bb', D = '#24221f', ST = '#9aa0a0', DRUM = new T.CylinderGeometry(.045, .045, .08, 20, 1, true).rotateZ(PI / 2);
let dg = null; const digits = () => dg ||= (() => { const c = document.createElement('canvas'); c.width = 320; c.height = 40; const g = c.getContext('2d'); g.fillStyle = '#e6dec8'; g.fillRect(0, 0, 320, 40); g.fillStyle = '#1c1a18'; g.font = '700 30px "Arial Narrow",sans-serif'; g.textAlign = 'center'; for (let i = 0; i < 10; i++) { g.save(); g.translate(16 + i * 32, 20); g.rotate(PI / 2); g.fillText(i, 0, 11); g.restore(); } const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = T.RepeatWrapping; t.anisotropy = 4; return new T.MeshStandardMaterial({ map: t, roughness: .6 }); })();
// the drums of one counter, and how they stand at n: the last one turns all the time, the others when it comes round
const drums = (s = 1) => [0, 1, 2, 3].map(i => { const m = new T.Mesh(DRUM, digits()); m.position.set((-.135 + i * .09) * s, 1.37, .178); m.scale.setScalar(s); return m; });
export const count = (d, n) => d.forEach((m, i) => { const v = n / 10 ** (3 - i); m.rotation.x = -(i === 3 ? v : Math.floor(v) + clamp((v % 1 - .9) * 10)) * TAU / 10; });
// body, trims, round head and the hose in its loop. w = width
function body(c, w) {
  const h = w / 2, dark = new T.Color(c).multiplyScalar(.82), face = z => [rb(w - .16, .3, .02, .012, D, 0, 1.36, z), rb(w - .14, .5, .014, .01, dark, 0, .72, z), ...(w > .55 || z < 0 ? [.52, .56, .6].map(y => rb(w / 2, .012, .01, .004, D, 0, y, z + Math.sign(z) * .008)) : [])], x = v => v - .3 + (h < .3 ? .3 - h : 0) * 1.1;
  const tube = new T.TubeGeometry(new T.CatmullRomCurve3([[-.03, 1.2, .06], [h < .3 ? -.13 : -.2, .95, .16], [h < .3 ? -.14 : -.22, .4, .2], [-.1, .14, .2], [-.06, .45, .22], [-.06, .84, .2]].map(p => new T.Vector3(x(p[0]), p[1], p[2]))), 30, .017, 8).toNonIndexed(); tube.setAttribute('color', new T.BufferAttribute(new Float32Array(tube.attributes.position.count * 3).fill(.025), 3));
  return [R3.partOf([rb(w, 1.5, .4, .05, c, 0, .83, 0, { n: 4 }), rb(w + .04, .1, .46, .03, '#4a4844', 0, .05, 0), rb(w + .02, .05, .42, .02, CR, 0, 1.12, 0), rb(w - .04, .06, .38, .025, CR, 0, 1.6, 0), ...face(.196), ...face(-.196), cy(.17, .17, .1, CR, 0, 1.86, 0, { rx: PI / 2, seg: 28 }), rb(.12, .1, .1, .02, CR, 0, 1.66, 0), rb(.05, .26, .14, .015, D, -h - .018, 1.04, .1)], 'enamel'),
    R3.partOf([to(.17, .012, ST, 0, 1.86, .05), to(.17, .012, ST, 0, 1.86, -.05), rb(w - .14, .02, .012, .005, ST, 0, 1.52, .206), rb(w - .14, .02, .012, .005, ST, 0, 1.2, .206)]), R3.partOf([tube], 'matte')];
}
const pane = o => new T.MeshStandardMaterial({ color: '#bfd6da', roughness: .06, transparent: true, opacity: o, depthWrite: false }), stand = (o, x, y, z) => { o.position.set(x, y, z); return o; };
export function post(s) {
  const cr = stand(R3.partOf([cy(.022, .022, .06, ST, .03, 0, 0, { rz: PI / 2 }), rb(.02, .15, .03, .008, ST, .06, .06, 0), cy(.016, .016, .07, '#8d2a1e', .1, .13, 0, { rz: PI / 2 })]), .3, 1.04, 0), d = drums();
  const liq = stand(new T.Mesh(new T.CylinderGeometry(.03, .03, 1, 14), new T.MeshStandardMaterial({ roughness: .15, transparent: true, opacity: .92 })), .16, .8, .2), glass = stand(new T.Mesh(new T.CylinderGeometry(.036, .036, .3, 16), pane(.25)), .16, .8, .2);
  const g = new T.Group(); g.add(...body(s.c || '#a84a30', .6), cr, liq, glass, ...d); Object.assign(g.userData, { liq, y0: .66, h: .28, crank: cr, digits: d }); return g;
}
// a row at a depot. list = [{ k, label, price }]
export const STEP = .78, SLIM = .5;
const PAINT = { petrol: '#84382a', diesel: '#414f3e', bio: '#94793a', oilThin: '#6a5238', oilThick: '#3c3a37', water: '#47616c', coolant: '#3c5c57', acid: '#6f6d45' };
export const spotOf = (n, i) => (i - (n - 1) / 2) * STEP;
// stub: one was taken away beside the last one: its foot, four bolts and a pipe with a cap on it
export function row(list, stub) {
  const g = new T.Group(), signs = [], cols = [], runs = []; list.forEach((f, i) => {
    const x = spotOf(list.length, i), one = new T.Group(); one.position.x = x; const d = drums(.8); count(d, (i * 3701 + 1234) % 9999);
    const liq = stand(new T.Mesh(new T.CylinderGeometry(.04, .04, 1, 16).translate(0, .5, 0), new T.MeshStandardMaterial({ color: FL[f.k], roughness: .25, emissive: FL[f.k], emissiveIntensity: .1 })), .1, .5, .2);
    one.add(...body(PAINT[f.k] || '#6d6a5c', SLIM), R3.partOf([cy(.056, .056, .03, ST, .1, .49, .2), cy(.056, .056, .03, ST, .1, .88, .2), rb(.13, .012, .02, .004, ST, .1, .69, .24)]), liq, stand(new T.Mesh(new T.CylinderGeometry(.048, .048, .36, 18), pane(.25)), .1, .685, .2), ...d); g.add(one); cols.push(liq); runs.push({ d, n: (i * 3701 + 1234) % 9999 });
    signs.push(quad(text(f.label, CR, D, 256, 80), .4, .125, x, 1.025, .207), quad(pic('coin', CR, D), .08, .08, x - .11, .78, .208), quad(text(String(f.price), CR, D, 96, 96), .08, .08, x - .11, .69, .208), quad(text(f.label, CR, D, 256, 80), .27, .085, x, 1.86, .0525), quad(text(f.label, CR, D, 256, 80), .27, .085, x, 1.86, -.0525, 0, PI));
  }); if (stub) { const x = spotOf(list.length, list.length), l = [rb(SLIM, .02, .4, .008, '#3f3c37', x, .01, 0), cy(.035, .035, .16, '#6a5a48', x - .08, .09, .02), cy(.045, .045, .03, '#7a4a34', x - .08, .18, .02)]; for (const a of [-1, 1]) for (const b of [-1, 1]) l.push(cy(.013, .013, .05, ST, x + a * .19, .03, b * .15)); g.add(R3.partOf(l)); }
  g.add(sheetMesh(signs)); g.userData = { cols, full: .36, run(i, dt) { const r = runs[i]; if (r) count(r.d, r.n = (r.n + dt * 9) % 10000); } }; return g;
}
