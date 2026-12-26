// node test/sound/names.mjs [outdir]   Every sound name the source plays or loops, and what the sound module makes of it. "unknown" must be empty.
import { here } from '../chrome.mjs'; import fs from 'fs'; import os from 'os'; import path from 'path'; import { spawnSync } from 'child_process';
const root = here('../../', import.meta.url), files = ['src', 'src/mods'].flatMap(d => fs.readdirSync(root + d).filter(f => f.endsWith('.js') && f !== 'sound.js').map(f => d + '/' + f)), N = {};
const args = (s, i) => { let d = 1, j = i; while (j < s.length && d) { if ('([{'.includes(s[j])) d++; if (')]}'.includes(s[j])) d--; j++; } return s.slice(i, j - 1); };
const first = a => { let d = 0; for (let i = 0; i < a.length; i++) { if ('([{'.includes(a[i])) d++; if (')]}'.includes(a[i])) d--; if (a[i] === ',' && !d) return a.slice(0, i); } return a; };
const put = (l, f, loop) => { ((N[(loop ? '~' : '') + l] ||= new Set())).add(path.basename(f, '.js')); };
for (const f of files) { const s = fs.readFileSync(root + f, 'utf8');
  // the helpers a file wraps around G.sfx carry their own names: find them, then read the first argument of every call
  const wraps = new Set(['play']), loops = new Set(['loop']); for (const m of s.matchAll(/(?:const |function |, )(\w+) ?=? ?\(([^()]*)\)[^;]{0,160}?G\.sfx\??\.(play|loop)/g)) (m[3] === 'loop' ? loops : wraps).add(m[1]);
  for (const [set, loop] of [[wraps, 0], [loops, 1]]) for (const w of set) for (const m of s.matchAll(new RegExp('\\b' + w + '(?:\\?\\.)?\\(', 'g'))) { const a = first(args(s, m.index + m[0].length)).replace(/=== ?'[^']*'/g, ''); for (const q of a.matchAll(/'([a-zA-Z][\w-]*)'/g)) put(q[1], f, loop); }
  for (const m of s.matchAll(/\b(sfx|snd|sound|loopOn|loop|cry|hum|noise) ?: ?\[? ?'([a-zA-Z][\w-]*)'/g)) put(m[2], f, /loop|hum/.test(m[1])); }
// names put together while the game runs
{ const w = fs.readFileSync(root + 'src/mods/world.js', 'utf8'), c = fs.readFileSync(root + 'src/mods/cargo.js', 'utf8'), v = fs.readFileSync(root + 'src/cardata.js', 'utf8'); for (const m of w.matchAll(/hum: '(\w+)'/g)) { delete N['~' + m[1]]; put('air-' + m[1], 'world.js', 1); } for (const n of ['wind', 'rain', 'duststorm', 'hail', 'snowhush']) put(n, 'world.js', 1);
  const map = (n, loop) => { const t = c.match(new RegExp('const ' + n + ' = \\{(.*?)\\};'))[1]; for (const m of t.matchAll(/(\w+): \[?'(\w+)'/g)) { delete N[m[1]]; delete N['~' + m[1]]; put(m[2], 'cargo.js', loop); } }; map('SOUND', 0); map('HUMS', 1);
  for (const k of ['door', 'hood', 'trunk', 'hatch', 'gate']) for (const s of ['_open', '_shut']) put(k + s, 'carwreck.js', 0); for (const k of ['two', 'four', 'eight', 'diesel', 'bio', 'rotary', 'mower', 'electric']) put('engine_' + k, 'vehicles.js', 1); delete N.car; delete N['air-']; delete N['~air-']; }
const list = Object.fromEntries(Object.entries(N).map(([k, v]) => [k, [...v].join(' ')])), tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'pepi-names-')), 'names.js');
fs.writeFileSync(tmp, `const L = ${JSON.stringify(list)}, S = P.G.sfx, tape = new Set(S.studio.taped.shots), tl = new Set(S.studio.taped.loops), out = { unknown: [], guessed: [], synth: [], n: 0 };
for (const [k, f] of Object.entries(L)) { const loop = k[0] === '~', n = loop ? k.slice(1) : k, e = S.find(n, loop); out.n++; const own = n.replace(/([a-z])([A-Z])/g, '$1_$2').toLowerCase(), t = tape.has(e.name) || (S.studio.LOOP[e.name]?.parts || []).some(p => tl.has(p)); if (!e.known) out.unknown.push(k + ' (' + f + ')'); else if (own !== e.name) out.guessed.push(k + ' > ' + e.name); if (!t) out.synth.push(k + ' > ' + e.name); }
return out;`);
const r = spawnSync('node', [root + 'test/shot.mjs', tmp, process.argv[2] || path.dirname(tmp)], { env: { ...process.env, MODS: 'sound' }, encoding: 'utf8' }); console.log(r.stdout + r.stderr); process.exit(r.status);
