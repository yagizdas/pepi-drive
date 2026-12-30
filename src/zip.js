// Several files in one: zip([[name, Blob | string | Uint8Array], ...]) => Blob. Packed by the browser itself.
const T = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ c >>> 1 : c >>> 1; t[n] = c; } return t; })(), crc = b => { let c = ~0; for (let i = 0; i < b.length; i++) c = T[(c ^ b[i]) & 255] ^ c >>> 8; return ~c >>> 0; };
export async function zip(files) {
  const enc = new TextEncoder(), out = [], dir = [], d = new Date(), time = d.getHours() << 11 | d.getMinutes() << 5 | d.getSeconds() >> 1, date = d.getFullYear() - 1980 << 9 | d.getMonth() + 1 << 5 | d.getDate(); let at = 0;
  for (const [name, x] of files) {
    if (!x) continue; const raw = typeof x === 'string' ? enc.encode(x) : x instanceof Uint8Array ? x : new Uint8Array(await x.arrayBuffer()), n = enc.encode(name), ready = /\.(jpg|zip)$/.test(name), b = ready ? raw : new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer());
    const h = new DataView(new ArrayBuffer(26)); h.setUint16(0, 20, true); h.setUint16(2, 0x800, true); h.setUint16(4, ready ? 0 : 8, true); h.setUint16(6, time, true); h.setUint16(8, date, true); h.setUint32(10, crc(raw), true); h.setUint32(14, b.length, true); h.setUint32(18, raw.length, true); h.setUint16(22, n.length, true); const head = new Uint8Array(h.buffer);
    out.push(Uint8Array.of(80, 75, 3, 4), head, n, b); const tail = new DataView(new ArrayBuffer(14)); tail.setUint32(10, at, true); dir.push(Uint8Array.of(80, 75, 1, 2, 20, 0), head, new Uint8Array(tail.buffer), n); at += 30 + n.length + b.length;
  }
  const size = dir.reduce((s, x) => s + x.length, 0), e = new DataView(new ArrayBuffer(18)), k = dir.length / 4; e.setUint16(4, k, true); e.setUint16(6, k, true); e.setUint32(8, size, true); e.setUint32(12, at, true); return new Blob([...out, ...dir, Uint8Array.of(80, 75, 5, 6), new Uint8Array(e.buffer)], { type: 'application/zip' });
}
