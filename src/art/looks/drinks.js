// drinks: what is special about these things: { kind: { name, tint, over } }, see tools/forge/README.md
import * as T from 'three';
const { PI, sin, cos, hypot } = Math, TAU = PI * 2, opened = f => f < .99;

// three kinds of food in one tin: the paper label, and what lies on top of the sauce
const tin = (label, sauce, top) => ({ name: ({ f }) => opened(f) ? 'tin_open' : 'tin', tint: ({ f }) => opened(f) ? sauce : null, over(m, { f }) { m.wrap(label, .0535, .088, 4.6); if (opened(f)) top(m); } });
const beans = ({ wet }) => { for (let i = 0; i < 24; i++) { const r = .042 * Math.sqrt((i + .5) / 24), a = i * 2.4; wet.ball(.0068, i % 3 ? '#7d3013' : '#91431d', r * cos(a), .0435 + (i * 7 % 5) * .0006, r * sin(a), [1.45, .8, .95], 8); } };
const fish = ({ wet }) => { for (const [x, z, l] of [[-.024, .004, .031], [-.008, -.002, .040], [.009, .003, .038], [.025, 0, .029]]) { wet.ball(l, '#8398a0', x, .042, z, [.24, .17, 1], 12); wet.ball(l, '#c3cccb', x, .0445, z, [.10, .13, .9], 8); } };
const mystery = ({ wet, china }) => { for (const [x, z, r] of [[-.022, .012, .014], [.018, -.016, .016], [-.010, -.022, .011]]) wet.ball(r, '#77597c', x, .041, z, [1.1, .5, 1], 10); china.ball(.0115, '#ece4d2', .014, .043, .016, 1, 14); wet.ball(.0062, '#4f7a4a', .0155, .0495, .0215, [1, .75, 1], 10); wet.ball(.0032, '#141210', .0162, .0532, .0240, [1, .6, 1], 8); };

// a gherkin: bent, warty, blunt at both ends
const gherkin = n => { const g = new T.SphereGeometry(1, 14, 18), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), r = hypot(x, z), a = Math.atan2(z, x), k = r ? Math.pow(r, .55) / r * (.0145 + .0011 * sin(a * 5 + n) * sin(y * 13 + n * 2)) : 0; p.setXYZ(i, x * k + .006 * (1 - y * y), y * .049, z * k); } g.computeVertexNormals(); return g; };
const skin = n => p => sin(p.x * 420 + n) * sin(p.y * 260 + n) * sin(p.z * 390) > .22 ? '#76862f' : n % 2 ? '#5f7a2c' : '#4c6a26';

// the tongue in the lid of a can: shut, or pushed in once somebody has drunk from it. Always there, for a thing in the hand only gets new pieces if it had some before
const hole = y => ({ metal, matte }, { f }) => { (opened(f) ? matte : metal).add(new T.CircleGeometry(.0062, 16), opened(f) ? '#0d0c0b' : '#b9bbb9', 0, y, -.0125, -PI / 2, 0, 0, [1, 1.3, 1]); };

export default {
  tinbeans: tin('beans', '#8f3413', beans), tinfish: tin('fish', '#9a8a52', fish), tinmystery: tin('mystery', '#7a5a7e', mystery),
  noodlecup: { name: ({ f }) => opened(f) ? 'noodlecup_open' : 'noodlecup' },
  sodacan: { over: hole(.0588) }, paniccan: { over: hole(.0778) },
  picklejar: { over({ wet }, { f }) { const n = Math.ceil(f * 7 - .01); for (let i = 0; i < n; i++) { const a = i * TAU / 6, r = i > 5 ? 0 : .0405; wet.add(gherkin(i), skin(i), r * cos(a), -.034 + i % 3 * .004, r * sin(a), .07 * sin(i * 2), -a + PI, .06 * cos(i * 3)); } } },
  jam: { over({ wet }, { f }) { const y = -.049 + .072 * f; wet.lathe([[0, -.050], [.041, -.050], [.0465, -.045], [.0475, Math.min(y, -.040)], [.0475, y + .003], [.045, y], [.030, y - .0015 * (1 - f)], [0, y - .003]], '#6e0d1c'); if (f < .9) for (let i = 0; i < 4; i++) wet.ball(.007, '#7c1526', .0455 * cos(i * 1.7 + 1), y + .007 + i % 2 * .004, .0455 * sin(i * 1.7 + 1), [.7, 1, .7], 8); } },
  teaglass: { over({ wet }, { f }) { const W = [[-.0445, .0212], [-.032, .0250], [-.022, .0252], [-.006, .0214], [.006, .0194], [.020, .0204], [.038, .0246]], y = -.040 + .076 * f, at = y => { let i = 1; while (i < W.length - 1 && W[i][0] < y) i++; const [a, r] = W[i - 1], [b, q] = W[i]; return r + (q - r) * (y - a) / (b - a); }; wet.lathe([[0, -.0455], [.0185, -.0455], ...W.filter(w => w[0] < y - .001).map(([h, r]) => [r, h]), [at(y), y], [0, y]], q => q.y > y - .004 ? '#8f4a0e' : q.y > y - .016 ? '#6b2c06' : '#4a1a04'); } },
  // awake and pink, or used up and grey
  serum: { name: ({ on }) => on ? 'serum_used' : 'serum', over({ matte, glowP }, { on }) { const J = on ? matte : glowP; J.ball(.037, on ? '#8b8580' : '#c01c3c', 0, 0, .025, 1, 16); J.ball(.0265, on ? '#8b8580' : '#e0305a', 0, 0, -.042, 1, 14); } },
};
