// The memory of test/fast.mjs, in a process of its own (the parser inside Node needs --expose-internals): what passed, on which functions, and what of that is different today.
//   { ask: [{ id, name, text }] } => { must: { id: why } }, whoever is not in it can stay away      { keep: { id, name, text, dir } } after it passed      { bye } => { kept }
import { createHash } from 'crypto'; import { existsSync, mkdirSync, readFileSync, readdirSync, realpathSync, rmSync, statSync, utimesSync, writeFileSync } from 'fs'; import { dirname, join, relative } from 'path'; import { fileURLToPath } from 'url';
import { files, finder, parse, reached } from './touch.mjs';
const here = dirname(fileURLToPath(import.meta.url)), root = join(here, '../..'), src = join(root, 'src'), store = join(realpathSync(join(root, 'node_modules')), '.cache/pepi-fast'), md = (...a) => { const h = createHash('md5'); for (const x of a) h.update(x); return h.digest('hex').slice(0, 16); };
mkdirSync(store, { recursive: true }); for (const f of readdirSync(store)) if (Date.now() - statSync(join(store, f)).mtimeMs > 14 * 864e5) rmSync(join(store, f));
const now = parse(src), keys = new Set(Object.keys(now).flatMap(f => [f + '|=' + now[f].all, ...now[f].fns.map(x => f + '|' + x.key)]));
// what is no function of the game but decides as well: this machinery, the libraries, models and lists. Not the recordings, they are empty here anyway
const rest = md(process.version, ...['page', 'child', 'player', 'lab', 'bundle', 'note', 'touch'].map(f => readFileSync(join(here, f + '.mjs'))), ...['test/net/lib.mjs', 'test/net/toy.js', 'package-lock.json'].map(f => readFileSync(join(root, f))), ...files(src).filter(f => !/\.js$|tapes\.json$|\.(jpg|png|md|py|DS_Store)$/.test(f)).flatMap(f => [relative(src, f), readFileSync(f)]));
const env = ['QUERY', 'SEEDS', 'KM', 'FROM', 'BODY', 'MODS', 'USE'].map(k => process.env[k] || '').join('|'), file = t => join(store, md(t.name, env) + '.json'), tops = JSON.stringify(Object.fromEntries(Object.entries(now).map(([f, x]) => [f, x.tops.map(t => [t.key, t.names, t.kind])]))), topsFile = 'lines-' + md(tops) + '.json';
const before = new Map(), since = f => { if (!before.has(f)) { const p = join(store, f); before.set(f, f === topsFile ? { all: [], fns: new Map() } : existsSync(p) ? reached(JSON.parse(readFileSync(p, 'utf8')), now) : null); } return before.get(f); };
function why(t) {
  if (!existsSync(file(t))) return 'new here, or did not pass last time'; const r = JSON.parse(readFileSync(file(t), 'utf8')); if (r.text !== md(t.text)) return 'the test itself is different'; if (r.rest !== rest) return 'libraries, models or the test machinery are different';
  for (const k of r.ran) if (!keys.has(k)) return k.split('|')[0]; const d = since(r.lines); if (!d) return 'no notes'; if (d.all.length) return d.all[0]; for (const k of r.ran) if (d.fns.has(k)) return `${k.split('|')[0]} (${d.fns.get(k)})`;
  for (const f of [file(t), join(store, r.lines)]) utimesSync(f, new Date(), new Date()); return null;
}
const finders = new Map(); let kept = 0;
function keep(t) {
  if (!existsSync(join(t.dir, 'whole'))) return; const ran = new Set(); for (const f of readdirSync(t.dir).filter(f => f.endsWith('.json'))) { const n = JSON.parse(readFileSync(join(t.dir, f), 'utf8')); if (!finders.has(n.bundle)) finders.set(n.bundle, finder(readFileSync(n.bundle, 'utf8'), JSON.parse(readFileSync(n.bundle + '.map', 'utf8')), src, now)); const find = finders.get(n.bundle); for (const o of n.ran) { const k = find(o); if (k) ran.add(k); } }
  if (!ran.size) return; if (!existsSync(join(store, topsFile))) writeFileSync(join(store, topsFile), tops); writeFileSync(file(t), JSON.stringify({ name: t.name, text: md(t.text), rest, lines: topsFile, ran: [...ran] })); kept++;
}
process.on('message', m => { try {
  if (m.ask) process.send({ must: Object.fromEntries(m.ask.map(t => [t.id, why(t)]).filter(x => x[1])) }); if (m.keep) keep(m.keep); if (m.bye) { if (process.env.LOUD) for (const f of finders.values()) if (f.miss.n) console.log(`${f.miss.n} functions not found in the source`, JSON.stringify(f.miss.of.slice(0, 12))); process.send({ kept }, () => process.exit(0)); }
} catch (e) { console.log('known.mjs:', e.stack); process.exit(1); } }); process.on('disconnect', () => process.exit(0));
