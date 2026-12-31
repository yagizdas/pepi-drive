// Which tests can a change reach? While a test runs, every player notes which functions of the game were called. It passed with those texts; as long as none of them (and none of the
// tables they read) says something else, the same dice and the same clock give the same trip again, so it does not have to run. In doubt everything runs.
//   parse(src)         { file: { fns: [[start, end, key]], tops: [{ key, names, words, kind }] } } of today's source, comments and spaces do not count
//   reached(old, now)  what a set of old top lines means for today: { all: 'why' } or { words: Map(file => Set) }
// Needs the parser inside Node: started with --expose-internals.
import { createRequire } from 'module'; import { createHash } from 'crypto'; import { readFileSync, readdirSync } from 'fs'; import { join, relative } from 'path';
const hash = s => createHash('md5').update(s).digest('base64').slice(0, 11);
export const files = (d, e = /./) => readdirSync(d, { withFileTypes: true }).flatMap(f => f.isDirectory() ? files(join(d, f.name), e) : e.test(f.name) ? [join(d, f.name)] : []).sort();
let acorn; const FN = new Set(['FunctionDeclaration', 'FunctionExpression', 'ArrowFunctionExpression']);
export function one(text) {
  acorn ||= createRequire(import.meta.url)('internal/deps/acorn/acorn/dist/acorn'); const tokens = [], tree = acorn.parse(text, { ecmaVersion: 'latest', sourceType: 'module', onToken: tokens }), fns = [], tops = [];
  const walk = (n, up, into) => { if (!n || typeof n.type !== 'string') return; let to = into; if (FN.has(n.type)) { const f = { s: n.start, e: n.end, at: (up?.type === 'Property' && (up.method || up.kind !== 'init') || up?.type === 'MethodDefinition') ? up.start : n.before ?? n.start, in: [] }; into.push(f); to = f.in; } for (const k in n) { const v = n[k]; if (k === 'type' || !v || typeof v !== 'object') continue; if (Array.isArray(v)) for (const x of v) walk(x, n, to); else walk(v, n, to); } };
  // the words of a piece of source without the functions inside it
  const from = p => { let a = 0, b = tokens.length; while (a < b) { const m = a + b >> 1; if (tokens[m].start < p) a = m + 1; else b = m; } return a; };
  const own = (s, e, holes) => { const out = [], words = new Set(); let h = 0; for (let i = from(s); i < tokens.length && tokens[i].start < e; i++) { const t = tokens[i]; while (h < holes.length && holes[h].e <= t.start) h++; if (h < holes.length && t.start >= holes[h].s) { if (t.start === holes[h].s) out.push('ƒ'); continue; } const w = text.slice(t.start, t.end); out.push(w); if (/^[\w$]+$/.test(w)) words.add(w); } return { t: out.join(' '), words }; };
  const names = p => !p ? [] : p.type === 'Identifier' ? [p.name] : p.type === 'ObjectPattern' ? p.properties.flatMap(x => names(x.value || x.argument)) : p.type === 'ArrayPattern' ? p.elements.flatMap(names) : p.type === 'AssignmentPattern' ? names(p.left) : p.type === 'RestElement' ? names(p.argument) : [];
  const many = new Map(), nth = k => { const n = (many.get(k) || 0) + 1; many.set(k, n); return n > 1 ? k + n : k; };      // the same line twice: two different ones
  const name = (l, up) => l.forEach((f, i) => { const o = own(f.s, f.e, f.in); f.key = hash(up + '/' + i + ' ' + o.t); f.words = o.words; fns.push(f); name(f.in, f.key); });      // a function is its own text and the place it stands in
  const add = (n, list, kind) => { const holes = []; walk(n, null, holes); const o = own(n.start, n.end, holes), key = nth(hash(kind + list + ' ' + o.t)); tops.push({ key, names: list, words: o.words, kind }); name(holes, key); };
  for (const s of tree.body) { const d = s.type === 'ExportNamedDeclaration' && s.declaration ? s.declaration : s; if (d !== s) d.before = s.start;
    if (d.type === 'VariableDeclaration') for (const x of d.declarations) add(x, names(x.id), d.kind); else if (d.type === 'FunctionDeclaration' || d.type === 'ClassDeclaration') add(d, [d.id.name], 'fn');
    else if (d.type === 'ImportDeclaration') for (const x of d.specifiers.length ? d.specifiers : [null]) { tops.push({ key: nth(hash('import' + (x ? text.slice(x.start, x.end) : '') + d.source.value)), names: x ? [x.local.name] : [], words: new Set(), kind: x ? 'import' : 'do', from: d.source.value, as: x && (x.imported?.name || '*') }); }
    else if (d.type === 'ExpressionStatement' && d.expression.type === 'AssignmentExpression' && d.expression.left.type === 'MemberExpression' && !d.expression.left.computed) add(d, [d.expression.left.property.name], 'set');      // G.photos = { ... }: whoever says .photos
    else if (d.type === 'ExportNamedDeclaration' || d.type === 'ExportAllDeclaration') add(d, (d.specifiers || []).map(x => x.exported.name), 'export');
    else add(d, [], d.type === 'ExpressionStatement' && d.expression.callee?.name === 'define' ? 'define' : 'do'); }
  return { fns, tops, all: hash(tokens.map(t => text.slice(t.start, t.end)).join(' ')) };
}
export function parse(src) { const o = {}; for (const f of files(src, /\.js$/)) { const t = readFileSync(f, 'utf8'), p = one(t); p.lines = [0]; for (const m of t.matchAll(/\r\n|[\n\r\u2028\u2029]/g)) p.lines.push(m.index + m[0].length);      // esbuild takes a lone \r for a new line too
  o[relative(src, f)] = p; } return o; }

// offsets in the bundle => key of the function in the source, by the map esbuild makes
const B64 = new Int8Array(128); [...'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'].forEach((c, i) => { B64[c.charCodeAt(0)] = i; });
export function finder(code, map, src, parsed) {
  const starts = [0]; let at = 0; while ((at = code.indexOf('\n', at) + 1)) starts.push(at);
  const pos = [], where = []; { const m = map.mappings; let line = 0, col = 0, s = 0, l = 0, c = 0, i = 0; const num = () => { let v = 0, sh = 0, d; do { d = B64[m.charCodeAt(i++)]; v |= (d & 31) << sh; sh += 5; } while (d & 32); return v & 1 ? -(v >> 1) : v >> 1; }; while (i < m.length) { const ch = m.charCodeAt(i); if (ch === 59) { line++; col = 0; i++; continue; } if (ch === 44) { i++; continue; } col += num(); if (i < m.length && m.charCodeAt(i) !== 44 && m.charCodeAt(i) !== 59) { s += num(); l += num(); c += num(); if (i < m.length && m.charCodeAt(i) !== 44 && m.charCodeAt(i) !== 59) num(); pos.push(starts[line] + col); where.push([s, l, c]); } } }
  const names = map.sources.map(s => { const i = s.lastIndexOf('/src/'); return s.includes('node_modules') ? null : s.startsWith('src/') ? s.slice(4) : i < 0 ? null : s.slice(i + 5); }), known = new Map(), miss = { n: 0, of: [] };
  const by = {}; for (const f in parsed) { const m = by[f] = new Map(); for (const x of parsed[f].fns) for (const p of new Set([x.at, x.s])) if (!m.has(p) || m.get(p).e < x.e) m.set(p, x); }
  const find = off => { if (known.has(off)) return known.get(off); let a = 0, b = pos.length; while (a < b) { const m = a + b >> 1; if (pos[m] <= off) a = m + 1; else b = m; } let r = null; const w = where[a - 1]; if (w && names[w[0]] && parsed[names[w[0]]]) { const f = names[w[0]], p = parsed[f].lines[w[1]] + w[2] + (off - pos[a - 1]); const x = by[f].get(p); if (x) r = f + '|' + x.key; else if (!/^\(\) => [\w$]+,?\n/.test(code.slice(off, off + 80))) {      /* (lines esbuild adds itself, for import * as) */ miss.n++; miss.of.push([f, w[1] + 1, w[2], code.slice(off, off + 50)]); r = f + '|=' + parsed[f].all; } } known.set(off, r); return r; }; find.miss = miss; return find;
}
// What is different in the lines outside of functions, and which words carry it on
export function reached(old, now) {
  const words = new Map(), all = [], put = (f, w) => { if (!words.has(f)) words.set(f, new Set()); if (words.get(f).has(w)) return; words.get(f).add(w); todo.push([f, w]); }, todo = [], base = p => p.split('/').pop();
  for (const f of new Set([...Object.keys(old), ...Object.keys(now)])) { const a = old[f] || [], b = now[f]?.tops || [], ka = new Set(a.map(x => x[0])), kb = new Set(b.map(x => x.key)), gone = a.filter(x => !kb.has(x[0])).map(([, names, kind]) => ({ names, kind, was: true })), come = b.filter(x => !ka.has(x.key)); const lost = new Set(gone.flatMap(x => x.names));
    for (const x of [...gone, ...come]) { if (x.kind === 'define' && !x.was && !gone.some(g => g.kind === 'define')) continue;      // a new kind of thing: nobody has it until somebody asks for it
      if (!x.names.length) { all.push(`${f}: a line outside of functions`); continue; } if (!x.was && !lost.size && x.kind !== 'set') continue;          // a new name: only new lines can say it
      for (const n of x.names) put(x.kind === 'set' ? '*' : f, n); } }
  while (todo.length) { const [f, w] = todo.pop(); for (const g in now) for (const t of now[g].tops) { if (f !== '*' && g !== f) { if (t.kind === 'import' && (t.as === w || t.as === '*') && base(t.from) === base(f)) for (const n of t.names) put(g, t.as === '*' ? w : n); continue; } if (!t.words.has(w) || t.names.includes(w) && f !== '*') continue; if (!t.names.length) all.push(`${g}: ${w} is used outside of functions`); else for (const n of t.names) put(t.kind === 'set' ? '*' : g, n); } }
  const fns = new Map(); for (const g in now) for (const x of now[g].fns) for (const [f, ws] of words) if (f === g || f === '*') for (const w of ws) if (x.words.has(w)) { fns.set(g + '|' + x.key, w); break; }
  return { all, fns, words };
}
