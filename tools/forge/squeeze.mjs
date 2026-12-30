// node tools/forge/squeeze.mjs [folder] [name ...]    Makes finished things smaller: triangles in an order that packs well (nothing is lost), pictures saved a little harder. Every file once ("sq" says so); a new bake starts over.   Q=c,m,n the qualities
import { readdirSync, readFileSync, writeFileSync } from 'fs'; import { inflateRawSync, deflateRawSync } from 'zlib'; import puppeteer from 'puppeteer-core'; import { CHROME, here } from '../../test/chrome.mjs';
const [dir = here('../../src/art/things', import.meta.url), ...only] = process.argv.slice(2), [qc, qm, qn] = (process.env.Q || '55,45,50').split(',').map(v => v / 100), un = v => v >>> 1 ^ -(v & 1), zz = d => (d << 1 ^ d >> 31) & 0xffff;
function order(p) {                                                     // the same corners and triangles, walked from neighbour to neighbour. Layout as forge.py writes it and things.js reads it
  const raw = inflateRawSync(Buffer.from(p.d, 'base64')), n = p.n, m = p.i, A = []; let o = 0; for (let k = 0; k < 8; k++) { const two = k < 5, a = new Int32Array(n); let v = 0; for (let i = 0; i < n; i++) a[i] = v += un(two ? raw[o + i] | raw[o + n + i] << 8 : raw[o + i]); A.push(a); o += two ? n * 2 : n; }
  if (raw.length !== o + m * 2) throw new Error('unknown layout'); const I = new Int32Array(m); let top = 0; for (let i = 0; i < m; i++) { const v = I[i] = top - (raw[o + i] | raw[o + m + i] << 8); if (v >= top) top = v + 1; }
  const T = m / 3, key = (a, b) => a < b ? a * 65536 + b : b * 65536 + a, by = new Map(); for (let t = 0; t < T; t++) for (let e = 0; e < 3; e++) { const k = key(I[t * 3 + e], I[t * 3 + (e + 1) % 3]); if (!by.has(k)) by.set(k, []); by.get(k).push(t); }
  const done = new Uint8Array(T), open = [], map = new Int32Array(n).fill(-1), corners = [], J = []; let from = 0;
  for (let left = T; left; left--) { let t = -1, r = 0; while (open.length) { const k = open.pop(), c = by.get(k).find(t => !done[t]); if (c === undefined) continue; t = c; while (key(I[t * 3 + r], I[t * 3 + (r + 1) % 3]) !== k) r++; break; } if (t < 0) { while (done[from]) from++; t = from; } done[t] = 1; const v = [0, 1, 2].map(e => I[t * 3 + (r + e) % 3]); for (const x of v) { if (map[x] < 0) { map[x] = corners.length; corners.push(x); } J.push(map[x]); } open.push(key(v[2], v[0]), key(v[1], v[2])); }
  const out = [], bytes = (d, two) => { out.push(Buffer.from(d.map(v => v & 255))); if (two) out.push(Buffer.from(d.map(v => v >> 8))); }; A.forEach((a, k) => bytes(corners.map((x, i) => zz(a[x] - (i ? a[corners[i - 1]] : 0))), k < 5)); top = 0; bytes(J.map(v => { const d = top - v; if (v >= top) top = v + 1; return d; }), true);
  p.n = corners.length; const d = deflateRawSync(Buffer.concat(out), { level: 9 }).toString('base64'); if (p.n === n && d.length < p.d.length) p.d = d;
}
const b = await puppeteer.launch({ executablePath: CHROME, headless: true }), page = await b.newPage(); let was = 0, is = 0, count = 0;
try {
  for (const f of readdirSync(dir).filter(f => f.endsWith('.json') && (!only.length || only.includes(f.slice(0, -5))))) {
    const s = readFileSync(`${dir}/${f}`, 'utf8'), j = JSON.parse(s); if (j.sq) continue; for (const p of j.parts) order(p);
    const tex = await page.evaluate(async (tex, q) => { const out = {}; for (const k in tex) { const i = await createImageBitmap(await (await fetch('data:image/webp;base64,' + tex[k])).blob(), { colorSpaceConversion: 'none' }), c = new OffscreenCanvas(i.width, i.height); c.getContext('2d').drawImage(i, 0, 0); const a = new Uint8Array(await (await c.convertToBlob({ type: 'image/webp', quality: q[k] })).arrayBuffer()); let t = ''; for (const v of a) t += String.fromCharCode(v); out[k] = btoa(t); } return out; }, j.tex, { c: qc, m: qm, n: qn });
    for (const k in tex) if (tex[k].length < j.tex[k].length) j.tex[k] = tex[k]; j.sq = 1; const t = JSON.stringify(j); writeFileSync(`${dir}/${f}`, t); was += s.length; is += t.length; count++;
  }
} finally { await b.close(); }
console.log(`${count} things: ${(was / 1e6).toFixed(2)} MB to ${(is / 1e6).toFixed(2)} MB`);
