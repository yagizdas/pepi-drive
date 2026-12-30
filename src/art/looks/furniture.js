// furniture: what is special about these things: { kind: { name, tint, over } }, see tools/forge/README.md
import * as T from 'three';
// a pleated shade with the lamp on: light inside and outside, amber folds between
const shade = m => { const R = .1165, r = .1935, cone = (d, n, a, w) => new T.CylinderGeometry(R + d, r + d, .216, n, 1, true, a, w), inside = cone(-.007, 32, 0, Math.PI * 2); inside.index.array.reverse(); inside.computeVertexNormals(); m.glowW.add(inside, '#ffe2a8', 0, .599, 0); for (let i = 0; i < 64; i++) (i % 2 ? m.glowA : m.glowW).add(cone(0, 1, i / 64 * Math.PI * 2, Math.PI / 32), '#e0a04c', 0, .599, 0); };

export default {
  suitcase: { name: ({ v }) => ['suitcase', 'suitcase_green'][v] }, stool: { name: ({ v }) => ['stool', 'stool_red', 'stool_round'][v] },
  tv: { over: ({ label }, { on }) => { if (on) label('tvon', .328, .256, -.058, .0205, .1768); } },
  floorlamp: { over: (m, { on }) => { if (on) shade(m); } },
};
