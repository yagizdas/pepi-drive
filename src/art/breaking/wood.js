// How things break: what is made of wood, card and stone. What the fields mean: index.js
// the sides of a box W x H x D: each what lies nearest to it, so that a side falls away whole with its corners cut slantwise
const sides = (S, lid = true) => { const d = [S.x / 2, S.y / 2, S.z / 2], out = []; for (const [i, s] of [[1, -1], [0, 1], [0, -1], [2, 1], [2, -1], [1, 1]]) { if (i === 1 && s > 0 && !lid) continue; out.push([0, 1, 2].flatMap(j => j === i ? [] : [1, -1].map(t => { const n = [0, 0, 0]; n[i] = -s / d[i]; n[j] = t / d[j]; const l = Math.hypot(...n); return [...n.map(v => v / l), 0]; }))); } return out; };
export default {
  cardbox: { cuts: S => sides(S), thick: .006, inner: true, core: ['paper', '#b48a58'] },
};
