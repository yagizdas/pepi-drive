// For tools/bakeplace.mjs only: every loop in src/art says which round it is in (globalThis.LOOP.s, the outer loops first). So a throw or a piece in the third round is the third one's, also if the second round made nothing.
//   for (const x of LIST)  >  for (const x of LOOP.each(LIST))        for (let i = 0; TEST; i++)  >  for (let i = 0, __l1 = LOOP.enter(); LOOP.next(__l1) && ((TEST) || LOOP.leave(__l1)); i++)
import { readFileSync } from 'fs';
const HEAD = 'globalThis.LOOP ||= (() => { const s = []; return { s, *each(l) { const d = s.length; let i = 0; try { for (const x of l) { s.length = d; s.push(i++); yield x; } } finally { s.length = d; } }, enter() { s.push(-1); return s.length - 1; }, next(d) { s.length = d + 1; s[d]++; return true; }, leave(d) { s.length = d; return false; } }; })(); ';
// the same text with everything that is not code blanked out
export function bones(t) {
  const o = [...Array(t.length)].map((_, i) => t[i]), deep = []; let i = 0, last = '', word = ''; const blank = (a, b) => { for (let k = a; k < b; k++) if (o[k] !== '\n') o[k] = ' '; };
  const text = () => { const a = i; while (i < t.length && t[i] !== '`') { if (t[i] === '\\') i++; else if (t[i] === '$' && t[i + 1] === '{') { blank(a, i); i += 2; deep.push(0); return; } i++; } blank(a, i); i++; last = '`'; };
  while (i < t.length) { const c = t[i];
    if (c === '/' && t[i + 1] === '/') { const a = i; while (i < t.length && t[i] !== '\n') i++; blank(a, i); continue; } if (c === '/' && t[i + 1] === '*') { const a = i; i = t.indexOf('*/', i) + 2; blank(a, i); continue; }
    if (c === "'" || c === '"') { const a = i++; while (t[i] !== c) i += t[i] === '\\' ? 2 : 1; blank(a + 1, i++); last = c; word = ''; continue; } if (c === '`') { i++; text(); word = ''; continue; }
    if (c === '/' && (!last || '(,=:[!&|?{};+-*%<>~^'.includes(last) || ['return', 'typeof', 'case', 'of', 'in'].includes(word))) { const a = i++; let set = false; while (t[i] !== '/' || set) { if (t[i] === '\\') i++; else if (t[i] === '[') set = true; else if (t[i] === ']') set = false; i++; } i++; while (/[a-z]/.test(t[i])) i++; blank(a, i); last = ')'; word = ''; continue; }
    if (deep.length) { if (c === '{') deep[deep.length - 1]++; if (c === '}' && deep[deep.length - 1]-- === 0) { deep.pop(); i++; text(); continue; } }
    if (/[\w$]/.test(c)) word = i && /[\w$]/.test(t[i - 1]) ? word + c : c; else if (!/\s/.test(c)) word = ''; if (!/\s/.test(c)) last = c; i++; }
  return o.join('');
}
let no = 0; export const told = { loops: 0, left: 0 };
export function counted(t) {
  const m = bones(t), put = []; for (const f of m.matchAll(/\bfor \(/g)) { const a = f.index + f[0].length, semi = []; let i = a, d = 0, of = -1; for (; i < m.length; i++) { const c = m[i]; if ('([{'.includes(c)) d++; else if (')]}'.includes(c)) { if (!d) break; d--; } else if (!d && c === ';') semi.push(i); else if (!d && of < 0 && m.startsWith(' of ', i)) of = i + 4; }
    if (semi.length === 2) { const init = m.slice(a, semi[0]), test = m.slice(semi[0] + 1, semi[1]).trim(), L = '__l' + ++no; if (!/^let /.test(init) && init.trim()) { told.left++; continue; } put.push([semi[0], `${init.trim() ? ',' : 'let'} ${L} = LOOP.enter()`]); put.push([semi[0] + 1, ` LOOP.next(${L})${test ? ' && ((' : ''}`]); if (test) put.push([semi[1], `) || LOOP.leave(${L}))`]); told.loops++; }
    else if (of > 0) { put.push([of, 'LOOP.each(']); put.push([i, ')']); told.loops++; } else told.left++; }
  put.sort((a, b) => a[0] - b[0]); let o = '', at = 0; for (const [i, s] of put) { o += t.slice(at, i) + s; at = i; } return HEAD + o + t.slice(at);
}
export const loops = { name: 'loops', setup(b) { b.onLoad({ filter: /[\\/]src[\\/]art[\\/].*\.js$/ }, a => ({ contents: counted(readFileSync(a.path, 'utf8')), loader: 'js' })); } };
