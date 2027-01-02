// Playing together. One browser (the host) runs the world; up to five guests send where they stand, what they press and what they ask for,
// and get back what changed near any player, 20 times a second. Guests see everything about 0.1 s late, which hides the gaps between packets.
// Meeting: PeerJS' public broker passes sealed envelopes between two random ids, then the browsers talk directly (WebRTC). If they cannot,
// a public MQTT relay carries encrypted packets. Nobody types a name, so there is none to leak.
import { toApp, stayHere } from '../toapp.js';
import * as T from 'three';
import { G, STEP, LAYER, REBASE, system, spawn, remove, mount, unmount, place, get, on, emit, ray, rebase, tick, WRAP } from '../core.js';
import * as P from '../player.js';
import { input } from '../input.js';
import { clamp, damp } from '../lib.js';
import { makePerson, seatRoot, SEATED, PERCH, SLOTS } from '../art/people.js';
import { CAST, okWho } from '../art/cast.js';

const PROTO = 43, SEATS = 6, BROKER = 'wss://0.peerjs.com/peerjs', PRE = 'pepi-drive-', RELAYS = ['wss://broker.hivemq.com:8884/mqtt'], DIRECT = 5000;
const ICE = [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun1.l.google.com:19302'] }, { urls: 'stun:stun.cloudflare.com:3478' }];
const LETTERS = 'ABCDEFGHJKLMNPRSTUVYZ', CHUNK = 15000, MAXBIG = 3e6, noop = () => {}, now = () => performance.now(), enc = new TextEncoder(), dec = new TextDecoder();
const rand = n => crypto.getRandomValues(new Uint32Array(n)), newCode = () => [...rand(5)].map(n => LETTERS[n % LETTERS.length]).join(''), newToken = () => [...rand(5)].map(n => n.toString(36)).join('').slice(0, 26);
export const cleanCode = s => String(s ?? '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 5);
const N = Number.isFinite, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), session = { get: k => { try { return sessionStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { v == null ? sessionStorage.removeItem(k) : sessionStorage.setItem(k, v); } catch {} } };

/* ================= the wire ================= */
// What happened to the connections, for looking into trouble afterwards: developer mode copies it. No addresses, no codes.
export const diary = []; const jot = s => { diary.push(new Date().toTimeString().slice(0, 8) + ' ' + s); if (diary.length > 120) diary.shift(); };
const beats = new Set(); let beatOn = false;                          // a clock that keeps going in a hidden tab
function every(f) {
  beats.add(f); if (!beatOn) { beatOn = true; const run = () => { for (const g of [...beats]) g(); }, slow = () => setInterval(run, 1000 / 30); try { const w = new Worker(URL.createObjectURL(new Blob([`setInterval(()=>postMessage(0),${1000 / 30})`], { type: 'text/javascript' }))); w.onmessage = run; w.onerror = slow; } catch { slow(); } } return () => beats.delete(f);
}
const bucket = (rate, burst) => { let n = burst, t = now(); return (cost = 1) => { const u = now(); n = Math.min(burst, n + (u - t) / 1000 * rate); t = u; if (n < cost) return false; n -= cost; return true; }; };

/* One conversation. Text is JSON; binary starts with a kind: 0 a piece of long text, 1 a snapshot, 2 a guest's body. `big` is the guest's side: only the host may send much. */
function makeLink(raw, big) {
  const L = { onmsg: null, onbin: null, onfast: null, onclose: null, open: true, heard: now(), sent: 0, got: 0 }; let nid = 0, part = null; const push = d => { raw.send(d); L.sent += typeof d === 'string' ? d.length : d.byteLength; return true; };
  L.text = s => { if (!L.open) return false; try { if (s.length < CHUNK / 3) return push(s); const b = enc.encode(s), n = Math.ceil(b.length / CHUNK); if (n > 250) return false; nid = (nid + 1) & 255; for (let i = 0; i < n; i++) { const c = b.subarray(i * CHUNK, (i + 1) * CHUNK), f = new Uint8Array(c.length + 4); f[1] = nid; f[2] = i; f[3] = n; f.set(c, 4); push(f.buffer); } return true; } catch { return false; } };
  L.send = o => L.text(JSON.stringify(o)); L.bin = u8 => { if (!L.open) return false; try { return push(u8.slice().buffer); } catch { return false; } };
  L.take = d => {
    if (!L.open) return; L.heard = now(); let s = null;
    if (typeof d === 'string') { L.got += d.length; if (d.length > (big ? CHUNK : 4000)) return; s = d; }
    else if (d instanceof ArrayBuffer && d.byteLength && d.byteLength <= (big ? 65536 : 128)) {
      const f = new Uint8Array(d); L.got += f.length; if (f[0]) return L.onbin?.(f); if (!big || f.length < 5) return; const [, id, i, n] = f; if (i === 0) part = { id, n, next: 0, size: 0, a: [] };
      if (!part || part.id !== id || part.n !== n || part.next !== i || (part.size += f.length) > MAXBIG) { part = null; return; }
      part.a.push(f.subarray(4)); if (++part.next < n) return; const all = new Uint8Array(part.a.reduce((x, y) => x + y.length, 0)); let o = 0; for (const c of part.a) { all.set(c, o); o += c.length; } part = null; s = dec.decode(all);
    } else return;
    let m; try { m = JSON.parse(s); } catch { return; } if (m && typeof m === 'object' && typeof m.t === 'string') L.onmsg?.(m);
  };
  L.fast = u8 => L.open && !!raw.fast?.(u8); L.lane = () => L.open && !!raw.lane?.(); L.takeFast = d => { if (L.open && d instanceof ArrayBuffer && d.byteLength > 2 && d.byteLength < 400) L.onfast?.(new Uint8Array(d)); };      // voices: may get lost, never wait
  L.buffered = () => raw.bufferedAmount || 0; L.gone = () => { if (!L.open) return; L.open = false; L.onclose?.(); }; L.close = () => { if (!L.open) return; L.open = false; setTimeout(() => { try { raw.shut(); } catch {} }, 250); }; return L;
}

const b64 = b => btoa(String.fromCharCode(...new Uint8Array(b))), un64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
/* The code itself never leaves the browser: the broker sees an id stretched from it and the connection data in the usual form. What must be trusted is locked with a key stretched from the code. */
async function secrets(code) {
  const raw = await crypto.subtle.importKey('raw', enc.encode(code), 'PBKDF2', false, ['deriveBits']), bits = new Uint8Array(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode('pepi drive room ' + PROTO), iterations: 150000 }, raw, 512));
  const key = await crypto.subtle.importKey('raw', bits.slice(32), 'AES-GCM', false, ['encrypt', 'decrypt']), id = PRE + [...bits.slice(0, 12)].map(b => b.toString(16).padStart(2, '0')).join('');
  return { id, async seal(o) { const iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, enc.encode(JSON.stringify(o)))), a = new Uint8Array(12 + c.length); a.set(iv); a.set(c, 12); let s = ''; for (const b of a) s += String.fromCharCode(b); return btoa(s); },
    async unseal(s) { try { if (typeof s !== 'string' || s.length > 40000) return null; const a = un64(s), o = JSON.parse(dec.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: a.subarray(0, 12) }, key, a.subarray(12)))); return o && typeof o === 'object' ? o : null; } catch { return null; } } };
}
function broker(id, { ready, msg, fail, stay }) {
  const token = newToken(); let ws, prev = null, closed = false, wait = 800, was = false, beat = now(), first = true, born = 0, busy = 0, seen = now(), out = [];
  // After a change of network a socket can look open for minutes and be dead: nobody finds the room any more. The server answers no question that would show it (and hangs up on whoever writes to itself), so whoever stays (the host)
  // dials again: when a friend is lost, the network is back, the computer slept, or after three quiet minutes. The same id and token take the old place over; the old socket listens until the new one is open.
  const renew = () => { if (closed || !stay || ws?.readyState !== 1 || now() - born < 4000) return; try { prev?.close(); } catch {} prev = ws; dial(); };
  const stop = every(() => { const t = now(), slept = t - seen > 15000; seen = t; if (ws?.readyState === 1 && t - beat > 5000) { beat = t; ws.send('{"type":"HEARTBEAT"}'); } if (slept || t - born > 180000 && t - busy > 20000) renew(); }), give = w => { closed = true; quit(); fail?.(w); };
  const quit = () => { stop(); try { prev?.close(); } catch {} };
  const dial = () => {
    if (closed) return; let settled = false; born = now(); try { ws = new WebSocket(`${BROKER}?key=peerjs&id=${id}&token=${token}&version=1.5.4`); } catch { return give('broker'); } const me = ws, slow = setTimeout(() => { if (!settled) me.close(); }, 9000);
    ws.onmessage = e => {
      if (me !== ws && me !== prev || typeof e.data !== 'string' || e.data.length > 60000) return; let m; try { m = JSON.parse(e.data); } catch { return; } if (!m || typeof m !== 'object') return;
      if (m.type === 'OPEN') { settled = true; clearTimeout(slow); was = true; if (me === ws) { born = now(); try { prev?.close(); } catch {} prev = null; for (const x of out) me.send(x); out = []; } ready?.(); } else if (m.type === 'ID-TAKEN') { settled = true; if (!was) give('taken'); } else if (m.type === 'ERROR' || m.type === 'INVALID-KEY') { if (!was) give('broker'); }
      else if (['OFFER', 'ANSWER', 'CANDIDATE', 'EXPIRE'].includes(m.type)) { busy = now(); msg(m.type, typeof m.src === 'string' ? m.src.slice(0, 80) : '', m.payload && typeof m.payload === 'object' ? m.payload : {}); }
    };
    ws.onclose = () => { clearTimeout(slow); if (closed || me !== ws) return; if (!was && !first) return give('broker'); first = false; if (now() - born > 10000) wait = 800; setTimeout(dial, wait); wait = Math.min(15000, wait * 1.8); };      // hung up at once: do not storm the server
  }; dial();
  return { send: (type, dst, payload) => { const x = JSON.stringify({ type, dst, payload }); busy = now(); if (ws?.readyState === 1) ws.send(x); else if (out.length < 60) out.push(x); }, renew, close() { closed = true; quit(); try { ws.close(); } catch {} } };
}

/* ---------- the detour: a public MQTT server that sees only locked packets (a fresh ECDH key per connection) ---------- */
const newPair = async () => { const k = await crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, false, ['deriveKey']); return { k, pub: b64(await crypto.subtle.exportKey('raw', k.publicKey)) }; };
const shared = async (pair, pub) => { if (typeof pub !== 'string' || pub.length > 120) throw 0; return crypto.subtle.deriveKey({ name: 'ECDH', public: await crypto.subtle.importKey('raw', un64(pub), { name: 'ECDH', namedCurve: 'P-256' }, false, []) }, pair.k.privateKey, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']); };
const okTopic = t => typeof t === 'string' && /^[a-z0-9]{16,40}$/.test(t);
function mqtt(url, topic, { up, msg, down }) {
  const str = s => { const b = enc.encode(s); return [b.length >> 8, b.length & 255, ...b]; }; let ws, buf = new Uint8Array(0), dead = false, ping = 0;
  const pack = (h, head, body = new Uint8Array(0)) => { let n = head.length + body.length; const l = []; do { let d = n & 127; n >>= 7; if (n) d |= 128; l.push(d); } while (n); const o = new Uint8Array(1 + l.length + head.length + body.length); o.set([h, ...l, ...head]); o.set(body, 1 + l.length + head.length); return o; };
  const end = () => { if (dead) return; dead = true; clearInterval(ping); try { ws.close(); } catch {} down?.(); };
  try { ws = new WebSocket(url, 'mqtt'); } catch { setTimeout(end, 0); return { send: noop, shut: noop, waiting: () => 0 }; }
  ws.binaryType = 'arraybuffer'; ws.onerror = ws.onclose = end; ws.onopen = () => ws.send(pack(0x10, [...str('MQTT'), 4, 2, 0, 40, ...str('pd' + newToken().slice(0, 18))]));
  ws.onmessage = e => {
    if (dead || !(e.data instanceof ArrayBuffer)) return; const d = new Uint8Array(e.data), j = new Uint8Array(buf.length + d.length); j.set(buf); j.set(d, buf.length); buf = j; if (buf.length > MAXBIG) return end();
    for (;;) {
      let n = 0, i = 1, m = 1, c; do { if (i >= buf.length) return; c = buf[i++]; n += (c & 127) * m; m *= 128; } while (c & 128 && i < 5); if (buf.length < i + n) return; const kind = buf[0] >> 4, f = buf.subarray(i, i + n); buf = buf.slice(i + n);
      if (kind === 2) { if (f[1] !== 0) return end(); ws.send(pack(0x82, [0, 1, ...str(topic), 0])); ping = setInterval(() => ws.readyState === 1 && ws.send(new Uint8Array([0xc0, 0])), 20000); } else if (kind === 9) up(); else if (kind === 3) { const t = (f[0] << 8) | f[1]; msg(f.slice(2 + t)); }
    }
  };
  return { send(t, b) { if (ws.readyState === 1) ws.send(pack(0x30, str(t), b)); }, shut() { down = null; end(); }, waiting: () => ws.bufferedAmount };
}
function relay(topic, key, host, { link, fail, big, lock, pair }) {   // the guest knocks, the host answers on the same line. The guest comes without the key: it asks for the host's half of it first, locked with the code
  const me = host ? 'h' : 'c', you = host ? 'c' : 'h', aad = w => enc.encode(w), lines = []; let L = null, used = null, over = false, out = 0, want = 1, tx = Promise.resolve(), rx = Promise.resolve(), knock = 0, begged = 0, gave = 0, kept = 0;
  const sent = new Map(), early = new Map();                            // the public server promises nothing: what was sent stays here for a while, what came too early waits for the missing piece
  const quiet = () => { over = true; clearTimeout(slow); clearInterval(knock); stop(); lines.forEach(drop); }, end = () => { if (over) return; quiet(); if (L) L.gone(); else fail?.('p2p'); }, slow = setTimeout(() => { if (!L) end(); }, host ? 25000 : 12000);
  // kinds: 0 knock, 1 come in, 2 text, 3 binary, 4 goodbye, 5 send again from number n on
  const say = (q, type, body = new Uint8Array(0), ask = 0) => { const n = type === 5 ? ask : type > 1 ? ++out : 0; tx = tx.then(async () => { const p = new Uint8Array(5 + body.length), iv = crypto.getRandomValues(new Uint8Array(12)); p[0] = type; new DataView(p.buffer).setUint32(1, n); p.set(body, 5); const c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData: aad(me) }, await key, p)), o = new Uint8Array(12 + c.length); o.set(iv); o.set(c, 12);
    if (n && type !== 5) { sent.set(n, o); kept += o.length; for (const [k, v] of sent) { if (sent.size <= 1500 && kept <= 6e6) break; sent.delete(k); kept -= v.length; } } q.m.send(`pd/${topic}/${you}`, o); }).catch(noop); };
  const beg = q => { begged = now(); say(q, 5, undefined, want); }, again = (q, n) => { if (n > out || now() - gave < 150) return; gave = now(); if (sent.size && n < sent.keys().next().value) return end(); for (const [k, o] of sent) if (k >= n) q.m.send(`pd/${topic}/${you}`, o); };
  const HI = 'PEPI', hi = (q, o) => lock.seal({ ...o, rt: topic }).then(x => q.m.send(`pd/${topic}/${you}`, enc.encode(HI + x))).catch(noop), call = q => key ? say(q, 0) : hi(q, { ask: 1 });
  const hello = async (q, s) => { const o = await lock.unseal(s); if (over || o?.rt !== topic) return; if (host) { if (o.ask) hi(q, { rk: (await pair).pub }); } else if (o.rk && !key) { key = pair.then(p => shared(p, o.rk)); key.catch(noop); say(q, 0); } };
  const open = q => { used = q; q.at = now(); clearTimeout(slow); clearInterval(knock); lines.forEach(x => { if (x !== q) drop(x); }); L = makeLink({ send: d => say(q, typeof d === 'string' ? 2 : 3, typeof d === 'string' ? enc.encode(d) : new Uint8Array(d)), get bufferedAmount() { return q.m.waiting(); }, shut: () => { say(q, 4); over = true; stop(); tx.then(() => setTimeout(() => drop(q), 200)); } }, big); L.relayed = true; link(L); };
  const hear = (q, d) => { if (d.length < 1000 && dec.decode(d.subarray(0, 4)) === HI) return hello(q, dec.decode(d.subarray(4))); if (d.length < 33 || d.length > CHUNK * 4) return; rx = rx.then(async () => {
    let p; try { p = new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: d.subarray(0, 12), additionalData: aad(you) }, await key, d.subarray(12))); } catch { return; } if (over) return; const type = p[0], n = new DataView(p.buffer).getUint32(1); q.at = now();
    if (type === 0 && host) { if (!used) { say(q, 1); open(q); } else if (used === q && want === 1) say(q, 1); return; } if (type === 1 && !host) { if (!used) open(q); return; }
    if (!L || used !== q || type < 2) return; if (type === 5) return again(q, n); if (n < want) return; early.set(n, p); if (early.size > 1500) return end(); if (n > want && now() - begged > 250) beg(q);
    while (!over && (p = early.get(want))) { early.delete(want++); if (p[0] === 4) return end(); L.take(p[0] === 2 ? dec.decode(p.subarray(5)) : p.slice(5).buffer); } }).catch(noop); };
  let left = RELAYS.length; const drop = q => { const t = q.tries; q.tries = null; t?.forEach(m => m.shut()); };
  // Chrome's first connection to this server often hangs for good while the next one is there in half a second (seen 2026-12-30): so do not wait for one alone, take whichever is first
  const dial = (q, u) => { if (over) return; q.on = false; q.at = now(); const tries = q.tries = [], go = () => { if (over || q.on || q.tries !== tries) return; const m = q.m = mqtt(u, `pd/${topic}/${me}`, { up() { if (over || q.on || q.tries !== tries) return m.shut(); q.m = m; q.on = true; q.at = now(); q.tries = [m]; tries.forEach(x => { if (x !== m) x.shut(); }); if (used === q) beg(q); else if (!host && !used) call(q); }, msg: d => { if (q.on && q.m === m) hear(q, d); },
    down() { if (over || !q.tries?.includes(m)) return; q.tries.splice(q.tries.indexOf(m), 1); if (q.tries.length) return; if (used === q) { jot('relay line cut, dialling again'); setTimeout(() => { if (q.m === m) dial(q, u); }, 400); return; } left--; if (!left) end(); } }); tries.push(m); }; go(); for (const ms of [1200, 2500, 4500, 7000]) setTimeout(go, ms); };
  const stop = every(() => { const q = used, t = now(); if (over || !q) return; if (t - q.at > (q.on ? 4500 : 9000)) { jot('relay silent, dialling again'); drop(q); dial(q, q.u); } else if (early.size && q.on && t - begged > 300) beg(q); });      // both sides say something every two seconds. The server takes up to 3 s to let somebody in, so a new line gets more time
  for (const u of RELAYS) { const q = { u, m: null, on: false, at: 0 }; lines.push(q); dial(q, u); }
  if (!host) knock = setInterval(() => { if (!used) for (const q of lines) if (q.on) call(q); }, 700); return { cancel: quiet };
}

/* ---------- the direct line ---------- */
// Only the offer can carry something locked past the server. So the host shows afterwards that it knows the code: its first word on the direct line names, locked, the certificate it uses. Anybody else in between would have another one.
const prints = s => [...String(s).matchAll(/^a=fingerprint:(.+)$/gim)].map(m => m[1].trim().toLowerCase());
function rtc(signal, lock, { link, fail, big, hurry, back }) {               // hurry: the direct line did not work a moment ago, so do not wait for it long. back: somebody coming back; no answer = call again soon
  const pair = newPair(), pc = new RTCPeerConnection({ iceServers: ICE }), Q = {}; let topic = '', key = null, spare = null, waits = 0, L = null, queue = [], over = false, down = 0, lane = null, met = false, cert = [], ices = 0;
  const end = () => { if (over) return; over = true; clearTimeout(slow); if (L) L.gone(); else fail?.('p2p'); try { pc.close(); } catch {} };
  const detour = () => { if (L || over || spare) return; clearTimeout(slow); if (!(big ? met : key)) { if (++waits > (hurry ? 20 : back ? 1 : 28)) return end(); slow = setTimeout(detour, hurry ? 200 : 500); return; } if (!big) { spare = relay(topic, key, true, { link: l => { if (L || over) return l.close(); L = l; over = true; try { pc.close(); } catch {} link(l); }, fail: end, big, lock, pair }); return; } over = true; try { pc.close(); } catch {} spare = relay(topic, null, false, { link, fail, big, lock, pair }); };
  let slow = setTimeout(detour, hurry ? 900 : big ? DIRECT : DIRECT - 1500);
  const use = dc => { const early = []; dc.binaryType = 'arraybuffer'; const go = () => { if (over || L) return; clearTimeout(slow); spare?.cancel(); L = makeLink({ send: d => dc.send(d), lane: () => lane?.readyState === 'open', fast(d) { if (lane?.readyState !== 'open' || lane.bufferedAmount > 6000) return false; try { lane.send(d); return true; } catch { return false; } }, get bufferedAmount() { return dc.bufferedAmount; }, shut: () => { over = true; try { pc.close(); } catch {} } }, big); link(L); };
    dc.onopen = async () => { if (big) return; try { dc.send(await lock.seal({ cert: cert[0], rt: topic })); } catch { return end(); } go(); };
    dc.onmessage = e => { if (L) return L.take(e.data); if (!big || early.push(e.data) > 1) return; lock.unseal(e.data).then(o => { if (over || L) return; if (o?.rt !== topic || !cert.length || !cert.every(c => c === o.cert)) { jot('somebody without the code answered'); return end(); } go(); early.slice(1).forEach(d => L?.take(d)); }); }; dc.onclose = end; };
  const beside = dc => { lane = dc; dc.binaryType = 'arraybuffer'; dc.onmessage = e => L?.takeFast(e.data); };
  pc.ondatachannel = e => { if (!L && e.channel.label === 'game') use(e.channel); else if (!lane && e.channel.label === 'voice') beside(e.channel); else e.channel.close(); }; pc.onicecandidate = e => { if (e.candidate?.candidate) signal('CANDIDATE', { c: e.candidate.toJSON() }); };
  pc.onconnectionstatechange = () => { const s = pc.connectionState; clearTimeout(down); if (s === 'failed') L ? end() : detour(); else if (s === 'disconnected') down = setTimeout(end, 2500); };
  const flush = async () => { const q = queue; queue = null; for (const c of q || []) try { await pc.addIceCandidate(c); } catch {} }, desc = (s, type) => typeof s === 'string' && s.length < 20000 ? { type, sdp: s } : null;
  Q.offer = async () => { use(pc.createDataChannel('game', { ordered: true })); beside(pc.createDataChannel('voice', { ordered: false, maxRetransmits: 0 })); topic = newToken(); const o = await pc.createOffer(), rk = (await pair).pub; await pc.setLocalDescription(o); signal('OFFER', { rk, rt: topic, sdp: o.sdp, ...(hurry ? { hurry: 1 } : {}) }); };
  Q.answer = async p => { const d = desc(p.sdp, 'offer'); if (!d) return end(); try { if (okTopic(p.rt)) { topic = p.rt; key = pair.then(q => shared(q, p.rk)); key.catch(noop); if (p.hurry && !L && !over) { clearTimeout(slow); slow = setTimeout(detour, 50); } } await pc.setRemoteDescription(d); await flush(); const a = await pc.createAnswer(); await pc.setLocalDescription(a); cert = prints(a.sdp); signal('ANSWER', { sdp: a.sdp }); } catch { end(); } };
  Q.accept = async p => { const d = desc(p.sdp, 'answer'); if (d && !met) try { met = true; cert = prints(p.sdp); await pc.setRemoteDescription(d); await flush(); } catch { end(); } };
  Q.ice = c => { if (++ices > 80 || !c || typeof c.candidate !== 'string' || c.candidate.length > 1000) return; const x = { candidate: c.candidate, sdpMid: c.sdpMid ?? null, sdpMLineIndex: c.sdpMLineIndex ?? null, usernameFragment: c.usernameFragment ?? undefined }; if (queue) { if (queue.length < 40) queue.push(x); } else pc.addIceCandidate(x).catch(noop); };
  Q.end = () => { spare?.cancel(); end(); }; Q.live = () => !!L; return Q;
}
// The public server only passes on what PeerJS itself would send and hangs up otherwise (stricter since 2026-12-30: no extra fields). What an app wants to add belongs into `metadata`, and only an offer has that. So it does see addresses, as with every PeerJS page.
// The host reads only the locked copy in there. Answer and candidates come open: a wrong answer is noticed on the direct line (`cert`), a wrong candidate leads nowhere.
const usual = (type, o, cid) => type === 'CANDIDATE' ? { candidate: o.c } : { sdp: { type: type.toLowerCase(), sdp: o.sdp }, ...(type === 'OFFER' ? { label: cid, reliable: true, serialization: 'json' } : {}) };
const mailer = (key, b, cid) => { let line = Promise.resolve(); return dst => (type, o) => { line = line.then(async () => b().send(type, dst, { ...usual(type, o, cid), connectionId: cid, type: 'data', ...(type === 'OFFER' ? { metadata: { x: await key.seal(o) } } : {}) })).catch(noop); }; };
function rtcHost(code, h) {
  const peers = new Map(), may = bucket(3, 14); let b = null, shut = false, line = Promise.resolve();
  secrets(code).then(key => { if (shut) return; b = broker(key.id, { stay: true, ready: h.ready, fail: h.fail, msg(type, src, p) {
    if (!src || typeof p.connectionId !== 'string' || p.connectionId.length > 60 || type === 'OFFER' && !may()) return; const k = src + '/' + p.connectionId;
    line = line.then(async () => { const Q = peers.get(k); if (type === 'CANDIDATE') return Q?.ice(p.candidate); const o = type === 'OFFER' && !Q && await key.unseal(p.metadata?.x); if (!o) return;
      { if (peers.size >= 16) return; const R = rtc(mailer(key, () => b, p.connectionId)(src), key, { big: false, link: l => { h.link(l); const f = l.onclose; l.onclose = () => { peers.delete(k); f?.(); }; }, fail: () => peers.delete(k) }); peers.set(k, R); R.answer(o); setTimeout(() => { if (!R.live()) { peers.delete(k); R.end(); } }, 21000); } }).catch(noop);
  } }); }).catch(() => h.fail('broker')); return { close() { shut = true; b?.close(); }, check() { b?.renew(); } };
}
function rtcJoin(code, h) {
  const cid = 'dc_' + newToken().slice(0, 12); let Q = null, b = null, done = false; const fail = w => { if (done) return; done = true; b?.close(); Q?.end(); h.fail(w); };
  secrets(code).then(key => { if (done) return; b = broker(PRE + 'p-' + newToken().slice(0, 16), { fail, ready() { if (Q || done) return; Q = rtc(mailer(key, () => b, cid)(key.id), key, { big: true, hurry: h.hurry, back: h.back, fail, link: l => { done = true; setTimeout(() => b.close(), 3000); h.link(l); } }); Q.offer().catch(() => fail('p2p')); },
    msg(type, src, p) { if (type === 'EXPIRE' && !Q?.live()) return fail('nocode'); if (src !== key.id || p.connectionId !== cid) return; if (type === 'ANSWER') Q?.accept({ sdp: p.sdp?.sdp }); else if (type === 'CANDIDATE') Q?.ice(p.candidate); } }); }).catch(() => fail('broker'));
  return { cancel() { done = true; b?.close(); Q?.end(); } };
}

/* ---------- tests only: pages of one browser ---------- */
const bus = () => __TEST__ && /[?&]bus\b/.test(location.search);
function busHost(code, h) {
  const c = new BroadcastChannel('pd-' + code), M = new Map(); setTimeout(h.ready, 5);
  c.onmessage = e => { const { from, to, k, d } = e.data; if (to !== 'host') return; let q = M.get(from); if (k === 'hi') { q = makeLink({ send: x => c.postMessage({ from: 'host', to: from, k: 'd', d: x }), lane: () => true, fast: x => { c.postMessage({ from: 'host', to: from, k: 'f', d: x.slice().buffer }); return true; }, shut: () => c.postMessage({ from: 'host', to: from, k: 'x' }) }, false); M.set(from, q); c.postMessage({ from: 'host', to: from, k: 'ok' }); h.link(q); } else if (k === 'd') q?.take(d); else if (k === 'f') q?.takeFast(d); else if (k === 'x') q?.gone(); };
  return { close: () => setTimeout(() => c.close(), 400) };
}
function busJoin(code, h) {
  const c = new BroadcastChannel('pd-' + code), id = newToken(); let L; const t = setTimeout(() => { c.close(); h.fail('nocode'); }, 900);
  c.onmessage = e => { const { from, to, k, d } = e.data; if (to !== id || from !== 'host') return; if (k === 'ok') { clearTimeout(t); L = makeLink({ send: x => c.postMessage({ from: id, to: 'host', k: 'd', d: x }), lane: () => true, fast: x => { c.postMessage({ from: id, to: 'host', k: 'f', d: x.slice().buffer }); return true; }, shut: () => { c.postMessage({ from: id, to: 'host', k: 'x' }); c.close(); } }, true); h.link(L); } else if (k === 'd') L?.take(d); else if (k === 'f') L?.takeFast(d); else if (k === 'x') L?.gone(); };
  c.postMessage({ from: id, to: 'host', k: 'hi' }); return { cancel() { clearTimeout(t); c.close(); } };
}

/* ================= saying little ================= */
const bad = k => k === '__proto__' || k === 'constructor' || k === 'prototype', plain = v => !!v && typeof v === 'object' && !Array.isArray(v);
const num = v => !N(v) ? 0 : Number.isInteger(v) ? v : Number(v.toFixed(Math.abs(v) > 100 ? 2 : 4));
function copy(v, deep = 0) { if (typeof v === 'number') return num(v); if (v === null || typeof v === 'boolean' || typeof v === 'string') return v; if (deep > 9 || typeof v !== 'object') return null; if (Array.isArray(v) || ArrayBuffer.isView(v)) return Array.from(v, x => copy(x, deep + 1)); const o = {}; for (const k of Object.keys(v)) if (v[k] !== undefined && typeof v[k] !== 'function' && !bad(k)) o[k] = copy(v[k], deep + 1); return o; }
// A change is [0, value] put this here | [1, { key: change }, [gone keys]] | [2, [index, value, ...]] a few cells of a long list
export function diff(a, b) {
  if (a === b) return; if (plain(a) && plain(b)) { const o = {}, gone = []; let any = 0; for (const k in b) { const d = k in a ? diff(a[k], b[k]) : [0, b[k]]; if (d) { o[k] = d; any = 1; } } for (const k in a) if (!(k in b)) gone.push(k); return any || gone.length ? gone.length ? [1, o, gone] : [1, o] : undefined; }
  if (Array.isArray(a) && Array.isArray(b)) { if (a.length === b.length) { const c = []; for (let i = 0; i < b.length; i++) if (a[i] !== b[i] && diff(a[i], b[i])) c.push(i, b[i]); if (!c.length) return; if (c.length < b.length) return [2, c]; } return [0, b]; } return [0, b];
}
export function patch(was, d) {                                       // changes objects in place: other modules may be holding them
  if (!Array.isArray(d)) return was; if (d[0] === 0) return d[1]; if (d[0] === 1 && plain(d[1])) { const o = plain(was) ? was : {}; for (const k of Object.keys(d[1])) if (!bad(k)) o[k] = patch(o[k], d[1][k]); if (Array.isArray(d[2])) for (const k of d[2]) delete o[k]; return o; }
  if (d[0] === 2 && Array.isArray(was) && Array.isArray(d[1])) for (let i = 0; i + 1 < d[1].length; i += 2) if (d[1][i] >= 0 && d[1][i] < was.length) was[d[1][i]] = d[1][i + 1]; return was;
}
let W = new Uint8Array(8192), w = 0;
const uv = n => { n >>>= 0; if (w > W.length - 16) { const b = new Uint8Array(W.length * 2); b.set(W); W = b; } while (n > 127) { W[w++] = n & 127 | 128; n >>>= 7; } W[w++] = n; }, sv = n => uv(n << 1 ^ n >> 31);
const reader = b => { let i = 1; const u = () => { let n = 0, s = 0, c; do { if (i >= b.length || s > 28) throw 0; c = b[i++]; n |= (c & 127) << s; s += 7; } while (c & 128); return n >>> 0; }; return { u, s: () => { const n = u(); return n >>> 1 ^ -(n & 1); } }; };
const putInts = (was, is, n, extra = 0) => { let m = extra; for (let i = 0; i < n; i++) if (was[i] !== is[i]) m |= 1 << i; uv(m); for (let i = 0; i < n; i++) if (m >> i & 1) { sv(is[i] - was[i]); was[i] = is[i]; } }, getInts = (r, a, n) => { const m = r.u(); for (let i = 0; i < n; i++) if (m >> i & 1) a[i] += r.s(); return m; };

const PQ = 512, RQ = 4096, AQ = 1024, SLOW = 128, EVERY = 3, SNAP = EVERY * STEP;   // 2 mm, 0.03 degrees, 0.001 rad
const I = { x: 0, y: 1, z: 2, yaw: 3, pitch: 4, lean: 5, duck: 6, flags: 7, on: 8, seat: 9, seatI: 10, held: 11, hp: 12, keys: 13, tug: 14 }, PN = 18, F = { air: 1, run: 2, seat: 4, threw: 8, dead: 16, limp: 32, watch: 1024 }, STEPS = 6;      // the four flags from STEPS on: which dance (dance.js)
const CODES = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'Space', 'ShiftLeft', 'ControlLeft', 'KeyC', 'KeyQ', 'KeyZ', 'KeyE', 'KeyN', 'KeyB', 'KeyX', 'KeyR', 'Mouse0', 'Mouse2', 'KeyG', 'KeyH', 'KeyT'], BIT = Object.fromEntries(CODES.map((c, i) => [c, 1 << i]));
const _t = new Int32Array(7), _p = V(), _v = V(), _w = V(), _u = V(), _q = new T.Quaternion(), _r = new T.Quaternion(), _e = new T.Euler(0, 0, 0, 'YXZ'), _b = new T.Box3();
function measure(e, was, out = _t) { const p = e.p, q = e.q, s = q.x * was[3] + q.y * was[4] + q.z * was[5] + q.w * was[6] < 0 ? -RQ : RQ; out[0] = Math.round((p.x + G.origin.x) * PQ); out[1] = Math.round(p.y * PQ); out[2] = Math.round((p.z + G.origin.z) * PQ); out[3] = Math.round(q.x * s); out[4] = Math.round(q.y * s); out[5] = Math.round(q.z * s); out[6] = Math.round(q.w * s); return out; }

/* ================= bodies of the others, the same on every side ================= */
export const S = G.net = { cast: Array(SEATS).fill(null), online: false, code: '', slot: 0, ping: 0, pings: [], link: null, note: '', relayed: false, stats: { snaps: 0, bin: 0, text: 0, big: 0 } };
let me = null, said = false;                                          // said: what is emitted right now came over the wire
const guests = new Map(), alone = () => !guests.size, live = () => G.host ? guests.size > 0 : !!me?.up, slotOf = p => +p.id.slice(1) || 0, playerOf = s => G.players.get('p' + s);
const toWorld = (e, l, out) => e ? out.copy(l).applyQuaternion(e.q).add(e.p) : out.set(l.x - G.origin.x, l.y, l.z - G.origin.z), toLocal = (e, p, out) => e ? out.copy(p).sub(e.p).applyQuaternion(_r.copy(e.q).invert()) : out.set(p.x + G.origin.x, p.y, p.z + G.origin.z);
const rideOf = p => p.seat || p.on && !get(p.on)?.body ? 0 : p.on || 0;
function underfoot(p) {                                               // standing on something that moves? then everything is told from there
  if (p.seat) { p.on = 0; return; } const h = ray(p.pos, { x: 0, y: -1, z: 0 }, 1.6, LAYER.CAR | LAYER.GROUND), e = h?.e; if (e && !e.def.fixed && !e.mount) { if (h.d < 1.1 || p.on === e.id) p.on = e.id; p.offRide = 0; } else if (p.on && ((p.offRide = (p.offRide || 0) + 1) > 40 || p.grounded)) p.on = 0;
}
function follow(p, on, x, y, z, k) {
  const r = p.trail ||= { on: 0, loc: toLocal(null, p.pos, V()), was: V() }; if (r.on !== on) { r.on = on; toLocal(get(on), p.pos, r.loc); r.was.copy(r.loc); } else r.was.copy(r.loc);
  _p.set(x, y, z); if (r.loc.distanceToSquared(_p) > 150) { r.loc.copy(_p); r.was.copy(_p); } else r.loc.lerp(_p, k); const e = get(on); toWorld(e, r.loc, p.pos); p.vel.subVectors(r.loc, r.was).divideScalar(STEP); if (e) { p.vel.applyQuaternion(e.q); const l = e.body?.linvel(); if (l) p.vel.add(_v.set(l.x, l.y, l.z)); }
}
function eyes(p) {                                                    // player.js does this for the one player in front of the screen
  p.camq ||= new T.Quaternion(); _e.set(-p.pitch, p.yaw + Math.PI, 0); p.camq.setFromEuler(_e); const e = p.seat && get(p.seat.to), s = e?.def.seats?.(e)[p.seat.i];
  if (s) { _v.set(...s.at); if (s.see) { _v.x += s.see[0]; _v.y += s.see[1]; _v.z += s.see[2]; } _v.x += p.lean * .62; _v.y += Math.abs(p.lean) * .06; p.eye.copy(_v).applyQuaternion(e.q).add(e.p); _q.copy(e.q); if (s.flip) _q.multiply(OVER); e.def.tame?.(_q); p.camq.premultiply(_q); p.pos.copy(p.eye); } else { p.eye.copy(p.pos); p.eye.y += .72 - (p.duck || 0); } p.dir.set(0, 0, -1).applyQuaternion(p.camq); p.body?.setNextKinematicTranslation(p.pos);
}
function walked(p) {                                                  // footsteps of the others, for ears and for mobs
  if (p.seat || !p.grounded || !p.trail) return; const d = p.trail.loc.distanceTo(p.trail.was); if (d > 1) return; p.stride = (p.stride || 0) + d; const run = d / STEP > 4.6; if (p.stride > (run ? 2.1 : 1.5)) { p.stride = 0; emit('step', p, run); }
}
const fresh = (p, s) => { p.keys = 0; p.pad = null; p.duck = 0; p.on = 0; return p; };
function dismiss(p) { if (!p) return; said = true; try { if (p.seat) P.stand(p); if (p.held) P.drop(p); } finally { said = false; } emit('leave', p); G.players.delete(p.id); p.crew?.root.removeFromParent(); p.crew = null; if (p.body) { p.body.player = null; G.phys.removeRigidBody(p.body); p.body = p.col = null; } }

/* ---------- who drives, who holds which key: works alone, for the host and for a guest ---------- */
const local = () => { if (input.owner) return 0; let m = 0; for (const c of CODES) if (input.held(c)) m |= BIT[c]; return m; }, keysOf = p => p === G.me ? local() : p.keys || 0;
G.holds = (p, code) => !!p && (keysOf(p) & BIT[code]) !== 0;
/* null when seat 0 is empty, else { player, steer: -1..1 (+ is left, like +x), gas, brake: 0..1, hand, boost, lean, holds(code) }. One object per car, refilled on every call. */
G.driver = car => {
  const p = P.seated(car, 0); if (!p) return null; const k = keysOf(p), d = car.drv ||= { player: null, steer: 0, gas: 0, brake: 0, hand: 0, boost: 0, lean: 0, holds: c => G.holds(d.player, c) }; d.player = p;
  d.steer = (k & BIT.KeyA ? 1 : 0) - (k & BIT.KeyD ? 1 : 0); d.gas = k & BIT.KeyW ? 1 : 0; d.brake = k & BIT.KeyS ? 1 : 0; d.hand = k & BIT.Space ? 1 : 0; d.boost = k & BIT.ShiftLeft ? 1 : 0; d.lean = p.lean;
  const a = p !== G.me ? p.pad : input.owner ? null : G.pad?.car; if (a) { d.steer ||= a.s; d.gas ||= a.g; d.brake ||= a.b; } return d;      // a controller (pad.js) only fills in where no key is held
};

/* ================= events that travel ================= */
// letters: e thing, a anything, p position, d direction, n number, s word. `up`: a guest may start it, after this check (g is the guest, a the opened words)
const box = (e, p) => { _b.setFromObject(e.mesh); return _b.isEmpty() ? e.p.distanceTo(p) : _b.distanceToPoint(p); }, speed = e => { const l = e.body?.linvel(); return l ? Math.hypot(l.x, l.y, l.z) : 0; };
export const root = e => { for (let i = 0; e?.mount && i < 9; i++) e = get(e.mount.to); return e; };
const reach = (p, e, far = 3.6) => { if (e.holder === p.id) return true; if (e.holder) return false; const r = root(e); return !!r && (r.id === p.seat?.to || r.id === p.on || box(e, p.eye) < far + Math.min(4, speed(r) * .25)); }, close = (p, v, far) => v && v.distanceTo(p.eye) < far;
const EV = {
  crash: { w: 'enpa' }, money: { w: 'np' }, fault: { w: 'ean' }, milestone: { w: 'n', once: 1 },
  splash: { w: 'psn', rate: [12, 20], up: (g, a) => close(g.p, a[0], 9) && /^[a-zA-Z]{1,16}$/.test(a[1] || '') && (a[2] = clamp(a[2] || 0, 0, 3), true) },
  swing: { w: 'a' }, strike: { w: 'an' },      // strike: a fist (1 left, -1 right) or a foot (0)
  noise: { w: 'pna', rate: [10, 15], up: (g, a) => close(g.p, a[0], 10) && (a[1] = clamp(a[1] || 0), a[2] = g.p, true) },
  hit: { w: 'andaa', rate: [5, 6], up: (g, a) => { const [t, n, d] = a, held = get(g.p.held); if (!t || t === g.p || !(n > 0) || !(t.def ? reach(g.p, t, 4.2) : t.eye && t.eye.distanceTo(g.p.eye) < 4.2)) return false; a[1] = Math.min(n, 120); if (!d || d.lengthSq() < .01) a[2] = g.p.dir.clone(); else d.clampLength(0, 1); a[3] = g.p; a[4] = held || null; return true; } },
  hurt: { w: 'ans', rate: [4, 6], up: (g, a) => a[0] === g.p && a[1] > 0 && (a[1] = Math.min(a[1], 100), a[2] === 'fall') },
  repair: { w: 'ean', rate: [2, 4], up: (g, a) => a[0] && reach(g.p, a[0], 4.2) && typeof a[1] === 'string' && plain(a[0].state.faults) && Object.hasOwn(a[0].state.faults, a[1]) && (a[2] = clamp(a[2] || 0), true) },
  '~': { w: 'spnn', rate: [14, 24], up: (g, a) => /^[\w -]{1,24}$/.test(a[0] || '') && close(g.p, a[1], 12) && (a[2] = clamp(a[2] ?? 1, 0, 1.2), a[3] = clamp(a[3] ?? 1, .3, 3), true) },
};
const r2 = v => Math.round(v * 100) / 100, shut = (v, k) => v == null ? null : k === 'p' ? (N(v.x) ? [r2(v.x + G.origin.x), r2(v.y), r2(v.z + G.origin.z)] : null) : k === 'd' ? (N(v.x) ? [r2(v.x), r2(v.y), r2(v.z)] : null) : typeof v === 'object' ? (v.def ? { e: v.id } : v.eye ? { p: v.id } : null) : typeof v === 'number' ? num(v) : typeof v === 'string' ? v.slice(0, 48) : v === true || null;
const vec = v => Array.isArray(v) && v.length === 3 && v.every(N), open = (v, k) => k === 'p' ? (vec(v) ? V(v[0] - G.origin.x, v[1], v[2] - G.origin.z) : null) : k === 'd' ? (vec(v) ? V(...v) : null) : v && typeof v === 'object' ? (Number.isInteger(v.e) ? get(v.e) || null : typeof v.p === 'string' ? G.players.get(v.p) || null : null) : k === 'n' ? (N(v) ? v : 0) : k === 's' ? (typeof v === 'string' ? v : '') : v ?? null;
const pack = (name, a) => [name, ...a.slice(0, 7).map((v, i) => shut(v, EV[name].w[i] || 'a'))], unpack = m => m.slice(1, 8).map((v, i) => open(v, EV[m[0]].w[i] || 'a'));
let ev = [], echo = null, later = [], lastLocal = {};                 // echo: the one event a guest already saw itself
/* Another module can add its own: G.net.share('wave', 'ap') sends emit('wave', player, position) from the host to everybody. up(guest, args) lets guests start it: guest.p is the player, change args in place, true lets it through. */
S.share = (name, words = '', { up, rate = [6, 10], once } = {}) => { if (!EV[name] || EV[name].mine) { if (!EV[name]) listen(name); EV[name] = { w: words, up, rate, once, mine: 1 }; } };
/* Photos (photos.js) are longer than an ordinary message and are asked for by whoever has not got them. post({ t: 'pic', … }, to): a guest writes to the host, the host to one slot, or to everybody but `but`. onpic(m, slot it came from) gets them. A guest may send 4000 characters at a time */
S.post = (m, to, but) => { if (!live()) return; if (!G.host) return void me.link.send(m); for (const g of guests.values()) if (g.in && (to === undefined ? g.slot !== but : g.slot === to)) g.link.send(m); };
function listen(name) {
  on(name, (...a) => {
    if (name !== '~' && EV[name].once) { if (!said) lastLocal[name] = now(); } if (!live()) return;
    if (G.host) { const but = echo && echo.name === name ? echo.slot : -1; if (but >= 0) echo = null; if (ev.length < 40) ev.push([but, pack(name, a)]); } else if (!said && EV[name].up && (name !== 'hurt' || a[0] === G.me)) me.link.send({ t: 'ev', a: pack(name, a), o: G.origin.z });
  });
} for (const n in EV) listen(n);
// Sounds are played by whoever knows about them. The same sound at the same place within a moment is one sound.
const heardHere = [], heardThere = [], twin = (list, name, p) => { const t = now(); while (list.length && t - list[0].t > 260) list.shift(); return list.some(s => s.name === name && Math.hypot(s.x - p.x - G.origin.x, s.y - p.y, s.z - p.z - G.origin.z) < 3); }, keep = (list, name, p) => { list.push({ name, x: p.x + G.origin.x, y: p.y, z: p.z + G.origin.z, t: now() }); };
let playRaw = null;
function hookSounds() {
  const s = G.sfx, play = s?.play; if (!play || play.net) return; playRaw = (...a) => play.apply(s, a);
  s.play = (name, pos, vol, pitch) => { if (live() && !/^re_/.test(name) /* loading a gun: everybody plays that along with what they see (reloads.js) */ && pos && N(pos.x) && N(pos.z) && (vol ?? 1) > .03) { if (twin(heardThere, name, pos)) return; keep(heardHere, name, pos); if (!said && [...G.players.values()].some(p => p !== G.me && p.pos.distanceToSquared(pos) < 8100)) emit('~', name, pos, vol ?? 1, pitch ?? 1); } return play.call(s, name, pos, vol, pitch); }; s.play.net = 1;
}
on('~', (name, pos, vol, pitch) => { if (!said || !pos || twin(heardHere, name, pos)) return; keep(heardThere, name, pos); playRaw?.(name, pos, vol, pitch); });

/* ================= the host ================= */
const NEAR = 150, FAR = 420, gone = [], moved = new Set(); let net = null, n = 0, count = 0, sweep = 0, glob = null; const base = Array.from({ length: SEATS }, () => new Int32Array(PN));
const VERSION = () => { let h = PROTO; for (const c of Object.keys(G.defs).sort().join()) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; };
const sight = e => e.def.far || (e.def.parts || e.def.fixed || e.def.mass >= 150 ? FAR : NEAR);
const sky = () => { const o = {}; for (const [k, v] of Object.entries(G.weather || {})) if (typeof v === 'number' || typeof v === 'string' || typeof v === 'boolean') o[k] = num2(v); else if (v?.isVector3) o[k] = [r2(v.x), r2(v.y), r2(v.z)]; return o; }, num2 = v => typeof v === 'number' ? r2(v) : v;
const globals = () => copy({ bank: G.bank ?? null, save: G.save ?? {}, day: G.day ?? null, sky: sky(), o: [G.origin.x, G.origin.z] });
on('remove', e => { if (G.host && guests.size && e.n?.in) gone.push(e.id); }); on('mount', e => { if (G.host && guests.size && e.n?.in) moved.add(e); }); on('unmount', e => { if (G.host && guests.size && e.n?.in) moved.add(e); });
on('rebase', (dx, dz, k) => { if (k?.me && me?.hand) me.hand.ox += dx; for (const g of guests.values()) if (g.p && !k?.has(g.p)) { g.p.put.x -= dx; g.p.put.z -= dz; } });
on('throw', p => { if (p) p.threw = true; }); on('stand', p => { p.put?.copy(p.pos); });

function openRoom() {
  if (!G.host || S.online) return; S.online = true; let tries = 0; const old = cleanCode(session.get('pepi-room')); if (old.length === 5) S.code = old;
  const go = () => { S.code ||= newCode(); S.ready = false; paint(); net = (bus() ? busHost : rtcHost)(S.code, { link: greet, ready() { S.ready = true; S.note = ''; session.set('pepi-room', S.code); paint(); }, fail(why) { if (!S.online) return; if (why === 'taken' && tries++ < 5) { if (tries > 2 || !old) S.code = ''; return setTimeout(go, old ? 1500 : 50); } S.online = false; S.note = 'lost'; S.code = ''; paint(); } }); }; go();
}
function closeRoom() { if (!G.host || !S.online) return; for (const g of [...guests.values()]) { g.link.send({ t: 'bye' }); g.link.close(); part(g); } net?.close(); net = null; S.online = false; S.code = ''; session.set('pepi-room', null); paint(); }
const banned = new Set(), roster = () => G.roster ||= {};             // what the crew had when they left, by their secret token; save.js keeps it
function greet(l) {
  l.may = bucket(80, 200); l.steps = bucket(70, 400); l.bad = 0; l.relayed && (S.relayed = true); const wait = setTimeout(() => { if (!l.guest) l.close(); }, 9000), no = why => { l.send({ t: 'no', why }); l.close(); };
  l.onclose = () => { clearTimeout(wait); if (l.guest) part(l.guest); };
  l.onbin = b => { if (l.steps()) { if (l.guest?.in && b[0] === 2) body(l.guest, b); } else { l.close(); if (l.guest) part(l.guest); } };                // steps build on each other: too many is a reason to hang up, never to skip one
  const talk = bucket(60, 90); l.onfast = b => { if (l.guest?.in && talk()) { if (pass(l.guest.slot, b)) G.voice?.hear(l.guest.slot, b); } };
  l.onmsg = m => {
    if (!l.may()) { if (++l.bad > 900) { l.close(); if (l.guest) part(l.guest); } return; } if (l.guest) return heard(l.guest, m); if (m.t !== 'hi') return; if (m.v !== VERSION()) { jot('turned away: another version'); return no('version'); } const tok = typeof m.tok === 'string' && /^[a-z0-9]{12,30}$/.test(m.tok) ? m.tok : null; if (!tok || banned.has(tok)) return no('version');
    const old = [...guests.values()].find(g => g.tok === tok); if (old) { old.link.send({ t: 'no', why: 'dup' }); old.link.close(); part(old); } const free = Array.from({ length: SEATS - 1 }, (_, i) => i + 1).filter(s => !guests.has(s)); if (!free.length) return no('full'); const was = roster()[tok]?.slot, slot = free.includes(was) ? was : free.find(s => !Object.values(roster()).some(r => r.slot === s)) || free[0];
    const g = l.guest = { link: l, tok, slot, id: 'p' + slot, p: null, in: false, full: false, ints: new Int32Array(11), tp: 0, asks: bucket(60, 120), rates: {}, ping: 0, seen: now() }; guests.set(slot, g); clearTimeout(wait); jot(`friend ${slot} here, ${l.relayed ? 'relay' : 'direct'}`);
    S.cast[slot] = okWho(m.who) ? m.who : null; l.send({ t: 'hi', slot, seed: G.seed, time: G.time, g: globals(), at: at(G.me.pos) }); told(); paint();
  };
}
/* Voices (voice.js). The host passes them on to whoever stands near enough, with the number of the speaker in front. */
function pass(slot, b) { const from = G.players.get('p' + slot), far = (G.voice?.RANGE || 45) + 3; if (!from) return false; let f = null; for (const g of guests.values()) if (g.in && g.slot !== slot && g.p && g.p.eye.distanceTo(from.eye) < far) { if (!f) { f = new Uint8Array(b.length + 1); f[0] = slot; f.set(b, 1); } g.link.fast(f); } return G.me.eye.distanceTo(from.eye) < far; }
S.talk = b => { if (G.host) pass(0, b); else me?.link?.fast(b); };
S.talks = () => G.host ? [...guests.values()].some(g => g.in && g.link.lane()) : !!me?.link?.lane();
const at = p => [r2(p.x + G.origin.x), r2(p.y), r2(p.z + G.origin.z)];
const sat = new Map();                                                // who sat where a moment ago: after a cut line they come back to the same seat
const note = g => { if (g.p?.seat) sat.set(g.tok, { to: g.p.seat.to, i: g.p.seat.i, t: now() }); else if (g.p) sat.delete(g.tok); if (g.p) roster()[g.tok] = { slot: g.slot, at: at(g.p.pos), hp: Math.round(g.p.hp), dead: g.p.dead ? 1 : 0, needs: copy(g.p.needs) }; };
// which of the characters somebody plays: everyone tells the host, the host tells everyone
const told = () => { for (const g of guests.values()) g.link.send({ t: 'cast', c: S.cast }); };
G.whoOf = p => { const s = p.slot ?? slotOf(p), w = p === G.me ? G.who : S.cast[s]; return okWho(w) ? w : (s * 2 + 6) % CAST.length; };
S.iam = w => { if (!okWho(w)) return; G.who = w; S.cast[S.slot] = w; if (S.online) { if (G.host) told(); else if (me?.link?.open) me.link.send({ t: 'who', w }); } paint(); };
S.here = () => S.online ? Array.from({ length: SEATS }, (_, i) => i).filter(i => i === S.slot || (G.host ? guests.has(i) : !!playerOf(i))) : [S.slot];
// how long the way to the host and back takes, in milliseconds. The host measures everybody and tells the guests; 0 = not known yet, null = this one is the host
S.pingOf = i => !i ? null : Math.round((G.host ? guests.get(i)?.ping : i === S.slot ? S.ping : S.pings[i]) || 0);
S.crew = () => S.here().map(i => { const w = i === S.slot ? G.who : S.cast[i]; return { slot: i, me: i === S.slot, name: okWho(w) ? CAST[w].name : 'Friend', color: SLOTS[i], ping: S.pingOf(i) }; });
S.sayPing = p => p === null ? 'Host' : p ? p + ' ms' : '…'; S.badPing = p => p > 250 ? 'bad' : p > 120 ? 'slow' : '';
S.who = () => { for (const g of guests.values()) note(g); return roster(); };
function enter(g) {
  if (g.in) { note(g); dismiss(g.p); } if (![...guests.values()].some(o => o.in)) { ev = []; gone.length = 0; moved.clear(); for (const e of G.ents.values()) if (e.n) e.n.still = false; } g.in = true; g.full = true; g.ints.fill(0); g.tp = 0; const p = g.p = fresh(P.makePlayer(g.id)), old = roster()[g.tok]; p.put = V(); p.slot = g.slot;
  if (old) { if (N(old.hp) && old.hp > 0) p.hp = clamp(old.hp, 1, 100); if (plain(old.needs)) for (const k in p.needs) if (N(old.needs[k])) p.needs[k] = clamp(old.needs[k], 0, 100); }
  const lies = G.death?.body(p); if (lies && !old?.dead) remove(lies); else if (lies) { p.dead = true; p.hp = 0; p.col.setEnabled(false); p.pos.copy(lies.p); eyes(p); g.away = true; p.put.copy(p.pos); g.link.send({ t: 'tp', n: ++g.tp, at: at(p.pos) }); emit('join', p); return paint(); }      // still waiting for a friend with a needle
  const h = G.me, car = h.seat && get(h.seat.to), back = old && vec(old.at) ? V(old.at[0] - G.origin.x, old.at[1], old.at[2] - G.origin.z) : null, seat = car ? car.def.seats(car).findIndex((s, i) => i && !P.seated(car, i)) : -1;
  const was = sat.get(g.tok), same = was && now() - was.t < 120000 && get(was.to); sat.delete(g.tok);
  if (same && same.def.seats?.(same)[was.i] && !P.seated(same, was.i) && same.p.distanceTo(h.pos) < 300) { p.pos.copy(same.p); P.sit(p, same, was.i); } else if (seat > 0 && speed(car) > 2) { p.pos.copy(h.pos); P.sit(p, car, seat); } else { if (back && back.distanceTo(h.pos) < 300) p.pos.copy(back); else { const a = (car ? 1.1 : .9) * g.slot + 1; p.pos.set(h.pos.x + Math.sin(a) * (car ? 2.6 : 1.3), h.pos.y + .3, h.pos.z + Math.cos(a) * (car ? 2.6 : 1.3)); } p.pos.y = Math.max(p.pos.y, G.height(p.pos.x + G.origin.x, p.pos.z + G.origin.z) + .95); }
  eyes(p); push(g); emit('join', p); paint();
}
const push = g => { const p = g.p; g.p.put.copy(p.pos); g.p.trail = null; g.link.send({ t: 'tp', n: ++g.tp, at: at(p.pos) }); };        // the host moved this player: they have to agree before their steps count again
function part(g) { if (guests.get(g.slot) !== g) return; jot(`friend ${g.slot} gone, last heard ${Math.round(now() - g.link.heard)} ms ago`); net?.check?.(); guests.delete(g.slot); S.cast[g.slot] = null; told(); if (g.p) { note(g); const all = Object.keys(roster()); if (all.length > 12) delete roster()[all[0]]; dismiss(g.p); } g.in = false; if (alone()) { ev = []; gone.length = 0; moved.clear(); } paint(); }
S.kick = slot => { const g = guests.get(slot); if (g) { banned.add(g.tok); g.link.send({ t: 'no', why: 'kicked' }); g.link.close(); part(g); } };

// 11 numbers: x y z yaw pitch lean duck flags on keys teleport
function body(g, b) {
  const a = Int32Array.from(g.ints); try { getInts(reader(b), a, 11); } catch { return; } g.ints = a; const p = g.p, sit = !!(a[7] & F.seat); g.seen = now(); if (sit === !!p.seat) { p.yaw = (a[3] / AQ) % (Math.PI * 2); p.pitch = clamp(a[4] / AQ, -1.5, 1.5); if (p.seat) p.yaw = clamp(p.yaw, -2.8, 2.8); }
  p.lean = p.seat ? clamp(a[5] / 64, -1, 1) : 0; p.duck = clamp(a[6] / 64, 0, .6); p.crouch = p.duck > .2; p.grounded = !(a[7] & F.air); p.keys = a[9]; p.aim = !!(p.keys & BIT.Mouse2);
}
function guide(g) {                                                   // every step: move this guest's body to where they say they are
  const p = g.p, a = g.ints; p.dance = a[7] >> STEPS & 15; p.watch = !!(a[7] & F.watch); if (p.dead || p.limp) { p.put.copy(p.pos); p.keys = 0; p.pad = null; g.away = true; p.body.setNextKinematicTranslation(p.pos); return; } if (g.away) { g.away = false; if (!p.seat) push(g); }      // a ragdoll leads the way, not the guest
  if (p.seat && !get(p.seat.to)) { p.seat = null; p.col.setEnabled(true); push(g); } if (!p.seat && p.put.distanceToSquared(p.pos) > .09) push(g);
  if (!p.seat && !(a[7] & F.seat) && a[10] === g.tp) {
    let on = a[8]; const e = on && get(on); if (!e || e.mount || !e.body) on = 0; const x = a[0] / PQ, y = a[1] / PQ, z = a[2] / PQ; toWorld(on ? e : null, _u.set(x, y, z), _w); if (Math.abs(_w.x - p.pos.x) > WRAP / 2) { p.pos.x += Math.sign(_w.x - p.pos.x) * WRAP; p.trail = null; } /* a guest on foot has come round (round.js) */ const off = _w.distanceTo(p.pos);
    if (on && _u.length() > 16) push(g); else if (!on && off > 14 + (p.on && get(p.on) ? speed(get(p.on)) * .4 : 0)) push(g); else { p.on = on; follow(p, on, x, y, z, .4); walked(p); }
  } if (p.col.isEnabled() === !!(p.seat || p.on)) p.col.setEnabled(!p.seat && !p.on); eyes(p); p.put.copy(p.pos);
}
const tidyArg = (v, box = { n: 80 }, deep = 0) => { if (--box.n < 0 || deep > 5) return null; if (typeof v === 'number') return N(v) ? v : 0; if (typeof v === 'string') return v.slice(0, 80); if (typeof v === 'boolean') return v; if (Array.isArray(v)) return v.slice(0, 40).map(x => tidyArg(x, box, deep + 1)); if (!plain(v)) return v === undefined ? undefined : null; const o = {}; for (const k of Object.keys(v).slice(0, 24)) if (!bad(k)) o[k.slice(0, 32)] = tidyArg(v[k], box, deep + 1); return o; };
const slide = (v, dx, dz, p) => { if ((dx || dz) && v && typeof v === 'object') { if (N(v.x) && N(v.y) && N(v.z)) { if (Math.abs(v.z - p.z) > 512) v.z += dz; if (Math.abs(v.x - p.x) > 512) v.x += dx; } else for (const k in v) slide(v[k], dx, dz, p); } return v; };       // said just before the world slid
function ask(g, m) {
  const p = g.p; if (!g.asks()) return; if (m.id === 'respawn') return void G.respawn?.(p); if (p.dead || p.limp) { const e = m.id === 'self' && p.dead && Number.isInteger(m.e) && get(m.e); if (e?.kind === 'body' && e.state.of === p.id) e.def.act(e, 'self', p); return; } if (m.id === 'letgo') return P.letGo(p); if (m.id === 'stand') { if (p.seat) P.stand(p); return; } if (m.id === 'drop' || m.id === 'throw') { P.drop(p, m.id === 'throw' ? 14 : 0); return; }
  const e = Number.isInteger(m.e) && get(m.e); if (!e || typeof m.id !== 'string' || !/^[\w:. -]{1,40}$/.test(m.id) || !reach(p, e)) return;
  if (m.id === 'tug') { const at = vec(m.arg) && V(m.arg[0] - G.origin.x, m.arg[1], m.arg[2] - G.origin.z); if (at && at.distanceTo(p.eye) < 3.5 && box(e, at) < .6) { P.letGo(p); P.tug(p, e, at); } return; }
  if (m.id === 'grab') { if (P.canGrab(e)) P.grab(p, e); return; } if (m.id === 'sit') { const s = e.def.seats?.(e); if (s && Number.isInteger(m.arg) && s[m.arg] && !P.seated(e, m.arg)) P.sit(p, e, m.arg); return; }
  const dz = N(m.o) ? m.o - G.origin.z : 0, dx = N(m.ox) ? m.ox - G.origin.x : 0, k = m.k, arg = slide(tidyArg(m.arg), dx, dz, p.pos); p.look = P.findLook(p); if (plain(k) && Number.isInteger(k.e)) { const f = get(k.e), at = vec(k.p) ? open(k.p, 'p') : null; if (f && at && at.distanceTo(p.eye) < 5) { if (p.look?.e !== f) p.look = { e: f, d: at.distanceTo(p.eye), p: at, n: vec(k.n) ? V(...k.n).clampLength(0, 1) : null, mesh: null, uv: null }; p.look.zone = typeof k.z === 'string' ? k.z.slice(0, 32) : undefined; if (Array.isArray(k.uv) && k.uv.every(N)) p.look.uv = new T.Vector2(clamp(k.uv[0]), clamp(k.uv[1])); } }
  try { e.def.act?.(e, m.id, p, arg); } catch (err) { console.error('[ask]', m.id, err); }
}
function heard(g, m) {
  if (m.t === 'who') { if (okWho(m.w) && g.asks()) { S.cast[g.slot] = m.w; told(); paint(); } return; }
  if (m.t === 'ready') return enter(g); if (m.t === 'q') { if (N(m.n)) { const r = now() - m.n; if (r >= 0 && r < 20000) g.ping = g.ping ? g.ping * .6 + r * .4 : r; } return; } if (m.t === 'p') return void g.link.send({ t: 'q', n: N(m.n) ? m.n : 0 }); if (m.t === 'bye') { g.link.close(); return part(g); } if (!g.in) return;
  if (m.t === 'pic') return S.onpic?.(m, g.slot, g.id); if (m.t === 'bug') return S.onbug?.(m, g.slot);
  if (m.t === 'pad') g.p.pad = N(m.s) && N(m.g) && N(m.b) ? { s: clamp(m.s, -1, 1), g: clamp(m.g), b: clamp(m.b) } : null; else if (m.t === 'ask') ask(g, m); else if (m.t === 'grip') { const p = g.p; if (N(m.d)) p.grip.dist = clamp(m.d, .5, 2.2); if (Array.isArray(m.q) && m.q.length === 4 && m.q.every(N) && Math.hypot(...m.q) > .1) p.grip.q.set(...m.q).normalize(); }
  else if (m.t === 'ev' && Array.isArray(m.a) && typeof m.a[0] === 'string' && Object.hasOwn(EV, m.a[0])) { const name = m.a[0], d = EV[name]; if (!d.up || !(g.rates[name] ||= bucket(...d.rate))()) return; const a = unpack(m.a); if (d.up(g, a) !== true) return; echo = { name, slot: g.slot }; if (name === '~') { said = true; try { emit(name, ...a); } finally { said = false; } } else emit(name, ...a); echo = null; }
}

const birth = e => { const d = diff(copy(e.def.state || {}), e.n.st), m = e.mount; return [e.id, e.kind, d || 0, m ? [m.to, m.slot, m.pos.map(num), m.rot.map(num)] : 0, ...e.n.a]; };
const wire = p => { const a = base.next ||= new Int32Array(PN), on = rideOf(p); if (p.seat) a[0] = a[1] = a[2] = 0; else { toLocal(get(on), p.pos, _p); a[0] = Math.round(_p.x * PQ); a[1] = Math.round(_p.y * PQ); a[2] = Math.round(_p.z * PQ); } a[3] = Math.round(p.yaw * AQ); a[4] = Math.round(p.pitch * AQ); a[5] = Math.round(p.lean * 64); a[6] = Math.round((p.duck || 0) * 64); a[7] = (p.grounded || p.seat ? 0 : F.air) | (p.seat ? F.seat : 0) | (p.threw ? F.threw : 0) | (p.dead ? F.dead : 0) | (p.limp ? F.limp : 0) | (p.watch ? F.watch : 0) | (p.dance || 0) << STEPS; a[8] = on; a[9] = p.seat?.to || 0; a[10] = p.seat?.i || 0; a[11] = p.held || 0; a[12] = Math.ceil(p.hp); a[13] = keysOf(p); const g = p.tug; a[14] = g && !g.e.gone ? g.e.id : 0; for (let i = 0; i < 3; i++) a[15 + i] = a[14] ? Math.round(g.at[i] * 100) : 0; return a; };
function snapshot() {
  n++; const T0 = Math.round(G.time / STEP), out = { t: 'w' }, born = [], left = [], mnt = [], pat = [], act = [], crowd = [...G.players.values()]; underfoot(G.me);
  // 1. what matters: near anybody, together with everything fixed to it
  for (const e of G.ents.values()) { if (e.mount) continue; const s = e.n ||= { a: new Int32Array(7), in: false, st: null, t: -99, slow: false, still: false, look: true }; if (!s.look && (e.id + n) % 8) continue; s.look = false; let d = Infinity; for (const p of crowd) d = Math.min(d, p.pos.distanceToSquared(e.p)); const r = sight(e) + (s.in ? 40 : 0), want = d < r * r; s.slow = d > 4900; if (want !== s.in) { s.in = want; s.flip = n; } }
  for (const e of G.ents.values()) {
    const s = e.n ||= { a: new Int32Array(7), in: false, st: null, t: -99 }; if (e.mount) { const r = root(e), want = !!r?.n?.in; if (want !== s.in) { s.in = want; s.flip = n; } }
    if (s.flip === n) { s.flip = 0; if (s.in) { s.st = copy(e.state); s.t = n; e.dirty = false; s.a.set(measure(e, s.a)); s.still = false; born.push(birth(e)); moved.delete(e); } else left.push(e.id); continue; } if (!s.in) continue;
    // 2. state: at most 7 times a second for each thing, and a slow round for those who forgot touch()
    if ((e.dirty || (e.id + n) % 160 === 0) && n - s.t >= 3) { const c = copy(e.state), d = diff(s.st, c); e.dirty = false; if (d) { s.st = c; s.t = n; pat.push([e.id, d]); } }
    // 3. places, as whole numbers and only the ones that changed
    if (e.mount || s.slow && (n + e.id) & 1) continue; const asleep = !e.body || e.body.isSleeping(); if (asleep && s.still && (e.body || (e.id + n) % 10)) continue; const a = measure(e, s.a), b = s.a; let far = 0; for (let i = 0; i < 7; i++) far = Math.max(far, Math.abs(a[i] - b[i])); s.still = asleep; if (far > 1) act.push(e);
  }
  for (const e of moved) if (e.n.in && !e.gone) { const m = e.mount; mnt.push(m ? [e.id, m.to, m.slot, m.pos.map(num), m.rot.map(num)] : [e.id, 0]); } moved.clear(); left.push(...gone); gone.length = 0;
  act.sort((a, b) => a.id - b.id); w = 0; W[w++] = 1; uv(T0); uv(n); uv(act.length); let last = 0; for (const e of act) { uv(e.id - last); last = e.id; putInts(e.n.a, measure(e, e.n.a), 7, e.n.slow ? SLOW : 0); }
  uv(crowd.length); for (const p of crowd) { const s = slotOf(p); uv(s); putInts(base[s], wire(p), PN); p.threw = false; }
  if (left.length) out.r = left; if (born.length) out.s = born; if (mnt.length) out.m = mnt; if (pat.length) out.p = pat; const told = glob?.o; if (n % 20 === 0 || !glob) { const g = globals(), d = glob ? diff(glob, g) : [0, g]; glob = g; if (d) out.g = d; } if (told && (told[0] !== G.origin.x || told[1] !== G.origin.z)) { glob.o = [G.origin.x, G.origin.z]; out.o = glob.o; }
  const bin = W.subarray(0, w), quiet = Object.keys(out).length === 1, all = ev; ev = []; let common = null; S.stats.snaps++; S.stats.bin += w;
  for (const g of guests.values()) {
    if (!g.in) continue; if (g.link.buffered() > 400000) { g.full = true; continue; }
    if (g.full) { g.full = false; const s = []; for (const e of G.ents.values()) if (e.n?.in) s.push(birth(e)); g.link.send({ t: 'full', T: T0, n, s, pl: crowd.map(p => [slotOf(p), ...base[slotOf(p)]]), g: glob }); g.needs = null; continue; }
    const mine = all.filter(x => x[0] !== g.slot).map(x => x[1]); let s = null; if (mine.length === all.length) { if (!common && (!quiet || mine.length)) { common = JSON.stringify(mine.length ? { ...out, ev: mine } : out); S.stats.text += common.length; S.stats.big = Math.max(S.stats.big, common.length); } s = common; } else if (!quiet || mine.length) s = JSON.stringify(mine.length ? { ...out, ev: mine } : out); if (s) g.link.text(s); g.link.bin(bin);
    if ((n + g.slot) % 10 === 0) { const c = {}; let any = !g.needs; for (const k in g.p.needs) { c[k] = Math.round(g.p.needs[k] * 2) / 2; if (g.needs && g.needs[k] !== c[k]) any = true; } if (any) { g.link.send({ t: 'me', needs: c }); g.needs = c; } }
  }
}

/* ================= a guest ================= */
class Track {                                                         // the last half second of a moving thing, to be played back a little late
  constructor() { this.s = new Float64Array(96); this.n = 0; this.soft = true; }
  at(i) { return (i % 12) * 8; } get newest() { return this.n ? this.s[this.at(this.n - 1)] : -1; }
  put(t, x, y, z, a, b, c, d) { const o = this.at(this.n++), s = this.s; s[o] = t; s[o + 1] = x; s[o + 2] = y; s[o + 3] = z; const k = 1 / (Math.hypot(a, b, c, d) || 1); s[o + 4] = a * k; s[o + 5] = b * k; s[o + 6] = c * k; s[o + 7] = d * k; }
  add(t, a, gap) { if (this.n && !this.soft && t - this.newest > gap * 1.6) { const o = this.at(this.n - 1), s = this.s; this.put(t - gap, s[o + 1], s[o + 2], s[o + 3], s[o + 4], s[o + 5], s[o + 6], s[o + 7]); } this.soft = false; this.put(t, a[0] / PQ, a[1] / PQ, a[2] / PQ, a[3], a[4], a[5], a[6]); }
  from(t, e) { this.n = 0; this.soft = true; this.put(t, e.p.x + G.origin.x, e.p.y, e.p.z + G.origin.z, e.q.x, e.q.y, e.q.z, e.q.w); }
  get rest() { if (this.n < 2) return false; const a = this.at(this.n - 1), b = this.at(this.n - 2), s = this.s; for (let i = 1; i < 8; i++) if (s[a + i] !== s[b + i]) return false; return true; }
  read(t, p, q) {                                                     // cubic between two known places, a short guess past the last one
    const s = this.s, lo = Math.max(0, this.n - 11); let i = this.n - 1; while (i > lo && s[this.at(i)] > t) i--; const b = this.at(i), last = i === this.n - 1;
    if (s[b] > t || this.n < 2 || last && i === 0) { p.set(s[b + 1], s[b + 2], s[b + 3]); q.set(s[b + 4], s[b + 5], s[b + 6], s[b + 7]); return; }
    if (last) { const a = this.at(i - 1), k = 1 + Math.min(.1, t - s[b]) / Math.max(.02, s[b] - s[a]), far = Math.hypot(s[b + 1] - s[a + 1], s[b + 3] - s[a + 3]) > 12; p.set(s[b + 1], s[b + 2], s[b + 3]); q.set(s[b + 4], s[b + 5], s[b + 6], s[b + 7]); if (!far) { for (const [j, c] of XYZ) p[c] = s[a + j] + (s[b + j] - s[a + j]) * k; } return; }
    const c = this.at(i + 1), h = s[c] - s[b], u = clamp((t - s[b]) / Math.max(1e-4, h)), jump = Math.hypot(s[c + 1] - s[b + 1], s[c + 2] - s[b + 2], s[c + 3] - s[b + 3]) > 12; if (jump) { const o = u < .5 ? b : c; p.set(s[o + 1], s[o + 2], s[o + 3]); q.set(s[o + 4], s[o + 5], s[o + 6], s[o + 7]); return; }
    const near = (k, o) => Math.hypot(s[k + 1] - s[o + 1], s[k + 3] - s[o + 3]) < 12 ? k : -1, a = i > lo ? near(this.at(i - 1), b) : -1, d = i + 2 < this.n ? near(this.at(i + 2), c) : -1 /* not across a jump: the curve would swing out */, u2 = u * u, u3 = u2 * u; for (const [j, k] of XYZ) { const v = (s[c + j] - s[b + j]) / h, m0 = a >= 0 && s[b] - s[a] < .12 ? (s[c + j] - s[a + j]) / (s[c] - s[a]) : v, m1 = d >= 0 && s[d] - s[c] < .12 ? (s[d + j] - s[b + j]) / (s[d] - s[b]) : v; p[k] = (2 * u3 - 3 * u2 + 1) * s[b + j] + (u3 - 2 * u2 + u) * h * m0 + (3 * u2 - 2 * u3) * s[c + j] + (u3 - u2) * h * m1; }
    q.set(s[b + 4], s[b + 5], s[b + 6], s[b + 7]); q.slerp(_r.set(s[c + 4], s[c + 5], s[c + 6], s[c + 7]), u);
  }
}
const XYZ = [[1, 'x'], [2, 'y'], [3, 'z']], moving = new Set(), stray = new Set(), fail = why => { S.note = why; paint(); };
on('spawn', e => { if (!G.host && !said) stray.add(e); });            // only the host may bring things into the world
const track = e => (e.n ||= { a: new Int32Array(7), tr: null, slow: false }).tr ||= new Track();
const wake = e => { moving.add(e); }, settle = (e, a) => { _p.set(a[0] / PQ - G.origin.x, a[1] / PQ, a[2] / PQ - G.origin.z); _q.set(a[3], a[4], a[5], a[6]); if (_q.lengthSq() < 1) _q.identity(); _q.normalize(); place(e, _p, _q); };
const okInts = (r, from, len) => r.length === from + len && r.slice(from).every(Number.isInteger), okMount = m => Array.isArray(m) && Number.isInteger(m[0]) && typeof m[1] === 'string' && vec(m[2]) && Array.isArray(m[3]) && m[3].length === 4 && m[3].every(N);
const fix = (e, m) => { const to = get(m[0]); if (!to || to === e || root(to) === e) return; if (e.holder) letGo(e); moving.delete(e); if (e.mount) e.mount = null; mount(e, to, m[1], m[2], m[3]); }, loosen = e => { if (!e.mount) return; unmount(e); track(e).from(G.time, e); wake(e); }, letGo = e => { const p = G.players.get(e.holder); if (p?.held === e.id) P.drop(p); e.holder = null; };
function born(list, all) {
  const want = [], ids = all && new Set();
  for (const r of list) { if (!Array.isArray(r) || !Number.isInteger(r[0]) || !Object.hasOwn(G.defs, r[1]) || !okInts(r, 4, 7)) continue; ids?.add(r[0]); const [id, kind, d, m] = r, def = G.defs[kind], a = r.slice(4), st = d ? patch(structuredClone(def.state || {}), d) : structuredClone(def.state || {}); let e = get(id); if (e && e.kind !== kind) { remove(e); e = null; }
    if (e) { stray.delete(e); for (const k in e.state) if (!(k in st)) delete e.state[k]; Object.assign(e.state, st); e.dirty = true; } else { const l = Math.hypot(a[3], a[4], a[5], a[6]) || 1; try { e = spawn(kind, { id, state: st, pos: [a[0] / PQ - G.origin.x, a[1] / PQ, a[2] / PQ - G.origin.z], rot: l > 1 ? [a[3] / l, a[4] / l, a[5] / l, a[6] / l] : [0, 0, 0, 1] }); } catch (x) { console.error('[born]', kind, x); continue; } }
    e.n = { a: Int32Array.from(a), tr: null, slow: false }; want.push([e, okMount(m) ? m : null, a]); }
  if (all) for (const e of [...G.ents.values()]) if (!ids.has(e.id) && !e.gone) remove(e);
  for (const [e, m, a] of want) { if (m) { if (!e.mount || e.mount.to !== m[0] || e.mount.slot !== m[1]) fix(e, m); } else { if (e.mount) unmount(e); settle(e, a); moving.delete(e); } }
}
function world(d) { const g = me.glob = patch(me.glob, d); if (!plain(g)) return; if (N(g.bank)) G.bank = g.bank; if (plain(g.save)) { if (plain(G.save) && G.save !== g.save) { for (const k in G.save) if (!(k in g.save)) delete G.save[k]; Object.assign(G.save, g.save); } else G.save = g.save; } if (N(g.day)) G.day = g.day; }
function skyNow(dt) { const s = me?.glob?.sky, o = G.weather; if (!plain(s) || !o) return; for (const k of Object.keys(s)) { const v = s[k]; if (bad(k)) continue; if (typeof v === 'number') o[k] = typeof o[k] === 'number' && Math.abs(o[k] - v) < 40 ? damp(o[k], v, 2.5, dt) : v; else if (vec(v) && o[k]?.isVector3) o[k].lerp(_v.set(...v), 1 - Math.exp(-2.5 * dt)); else if (typeof v === 'string' || typeof v === 'boolean') o[k] = v; } }
const slideTo = o => { if (Array.isArray(o) && N(o[0]) && N(o[1]) && (o[0] !== G.origin.x || o[1] !== G.origin.z)) rebase(o[0] - G.origin.x, o[1] - G.origin.z); };
function crew(s, a) {                                                  // one player as the host sees them
  if (!(s >= 0 && s < SEATS)) return; const mine = s === S.slot; let p = playerOf(s); if (!p) { if (mine) return; p = fresh(P.makePlayer('p' + s)); p.slot = s; p.tr = new Track(); p.pos.set(a[0] / PQ - G.origin.x, a[1] / PQ, a[2] / PQ - G.origin.z); } p.here = me.n;
  const e = a[I.seat] && get(a[I.seat]), h = a[I.held] && get(a[I.held]); if (p.hpWas !== a[I.hp]) p.hp = p.hpWas = a[I.hp]; if (!mine) { p.keys = a[I.keys]; p.dance = a[I.flags] >> STEPS & 15; p.watch = !!(a[I.flags] & F.watch); }
  const f = a[I.flags], lim = !!(f & F.limp); if (f & F.dead) { if (!p.dead) { p.limp = null; P.die(p, ''); } } else if (p.dead) P.revive(p, null, a[I.hp]); if (lim !== !!p.limp) { p.limp = lim ? { t: 0 } : null; p.col.setEnabled(!lim && !p.dead); emit(lim ? 'limp' : 'getup', p); }
  const te = a[I.tug] && get(a[I.tug]); if (p.tug && p.tug.e !== te) P.letGo(p); if (te && !te.gone) { if (!p.tug) { p.tug = { e: te, root: root(te), at: [0, 0, 0], d: 1.3, f: 0, p: [0, 0, 0] }; emit('tugged', p, te); } for (let i = 0; i < 3; i++) p.tug.at[i] = a[I.tug + 1 + i] / 100; }
  if (p.held && p.held !== a[I.held]) { const o = get(p.held); P.drop(p, a[I.flags] & F.threw ? 14 : 0); if (o && !o.gone && !o.mount) { track(o).from(G.time, o); wake(o); } }
  if (p.seat && (!e || p.seat.to !== e.id || p.seat.i !== a[I.seatI])) P.stand(p); if (e && !p.seat && e.def.seats?.(e)[a[I.seatI]]) { for (const o of G.players.values()) if (o !== p && o.seat?.to === e.id && o.seat.i === a[I.seatI]) P.stand(o); P.sit(p, e, a[I.seatI]); p.trail = null; }
  if (h && !p.held && !h.mount) { h.holder = null; if (!P.grab(p, h)) { p.held = h.id; h.holder = p.id; } if (mine) { me.grip = gripKey(p); me.hand = null; } }
}
function snap(b) {
  const r = reader(b), T0 = r.u(), k = r.u(), t = T0 * STEP; if (k !== me.n + 1) { me.lost = true; return; } me.n = k; me.T = t; clock(t); let id = 0; const c = r.u(); if (c > 5000) throw 0;
  for (let i = 0; i < c; i++) { id += r.u(); const e = get(id), s = e?.n; if (!s) { getInts(r, _t, 7); continue; } const m = getInts(r, s.a, 7); s.slow = !!(m & SLOW); s.at = k; if (e.mount) continue; const tr = track(e); if (!tr.n) tr.from(t - (s.slow ? 2 : 1) * SNAP, e); tr.add(t, s.a, s.slow ? SNAP * 2 : SNAP); wake(e); }
  for (const e of moving) { const s = e.n; if (s.at === k || !s.tr || s.slow && (k + e.id) & 1) continue; if (!s.tr.rest) s.tr.add(t, s.a, SNAP); }                            // no news means it stands still
  const pc = r.u(); if (pc > SEATS) throw 0; for (let i = 0; i < pc; i++) { const s = r.u(); if (s >= SEATS) throw 0; getInts(r, base[s], PN); crew(s, base[s]); const p = playerOf(s); if (p && s !== S.slot && p.tr) { const a = base[s]; const from = a[I.on] * 2 + (a[I.seat] ? 1 : 0); if (p.trFrom !== from) { p.trFrom = from; p.trOn = a[I.on]; p.tr.n = 0; } p.tr.put(t, a[0] / PQ, a[1] / PQ, a[2] / PQ, 0, 0, 0, 1); p.tr.look ||= []; p.tr.look.push([t, a[3] / AQ, a[4] / AQ, a[5] / 64, a[6] / 64, a[7]]); if (p.tr.look.length > 8) p.tr.look.shift(); } }
  for (const p of [...G.players.values()]) if (p !== G.me && p.here !== k) dismiss(p);
}
function clock(t) {                                                   // G.time of a guest runs a little behind the host's: far enough that the next packet is usually there
  const err = t - G.time - me.delay; me.jit = me.jit * .97 + Math.abs(err - (me.err || 0)) * .03; me.err = (me.err ?? err) * .9 + err * .1; me.delay = damp(me.delay, clamp(.085 + me.jit * 3, .1, .3), .5, SNAP); if (Math.abs(err) > .6) { G.time = t - me.delay; me.err = 0; } else if (Math.abs(err) > .12 && Math.abs(me.err) > .08) G.time += clamp(me.err * .3, -.03, .03); else G.time += clamp(me.err * .12, -.006, .006);          // after a hiccup of the page catch up within a second, not in five
}
const gripKey = p => p.grip.dist.toFixed(2) + p.grip.q.toArray().map(v => v.toFixed(2));
function hear(m) {
  const L = me.link; if (m.t === 'p') return void L.send({ t: 'q', n: m.n }); if (m.t === 'q') { if (N(m.n)) { const r = now() - m.n; if (r >= 0 && r < 20000) S.ping = S.ping ? S.ping * .6 + r * .4 : r; } return; } if (m.t === 'bye') return quit('host'); if (m.t === 'drop') { me.shut = true; return; } if (m.t === 'pings') { if (Array.isArray(m.c)) { for (let i = 0; i < SEATS; i++) S.pings[i] = N(m.c[i]) ? clamp(m.c[i], 0, 20000) : 0; showPings(); } return; } if (m.t === 'cast') { if (Array.isArray(m.c)) { for (let i = 0; i < SEATS; i++) S.cast[i] = okWho(m.c[i]) ? m.c[i] : null; paint(); } return; } if (m.t === 'no') return quit(['version', 'full', 'dup', 'kicked'].includes(m.why) ? m.why : 'host');
  if (m.t === 'hi') { if (!(m.slot > 0 && m.slot < SEATS) || !N(m.seed) || !N(m.time) || !plain(m.g) || !vec(m.at)) return quit('version'); if (me.booted) { if (m.seed !== G.seed || m.slot !== S.slot || G.death?.over) return location.reload(); L.send({ t: 'ready' }); } me.up = true; me.lostAt = 0; me.tries = 0; me.shut = false; S.note = ''; me.hi?.(m); me.hi = null; paint(); return; } if (!me.booted) return;
  said = true; try {
    if (m.t === 'full') { slideTo(m.g?.o); me.n = m.n; me.lost = false; moving.clear(); for (const p of [...G.players.values()]) { if (p.held) P.drop(p); if (p.seat && !m.s.some(r => r[0] === p.seat.to)) P.stand(p); } born(m.s, true); for (const b of base) b.fill(0); for (const r of m.pl) if (Number.isInteger(r[0]) && r[0] >= 0 && r[0] < SEATS && okInts(r, 1, PN)) { base[r[0]].set(r.slice(1)); crew(r[0], base[r[0]]); } G.time = m.T * STEP - me.delay; me.err = 0; world([0, m.g]); me.full = true; S.stats.full = (S.stats.full || 0) + 1; document.body.classList.remove('joining'); paint(); }
    else if (m.t === 'tp') { if (vec(m.at) && Number.isInteger(m.n)) { me.tp = m.n; G.me.pos.set(m.at[0] - G.origin.x, m.at[1], m.at[2] - G.origin.z); G.me.vel.set(0, 0, 0); G.me.body.setTranslation(G.me.pos, false); } }
    else if (m.t === 'pic') S.onpic?.(m, 0); else if (m.t === 'bug') S.onbug?.(m, 0);
    else if (m.t === 'me') { if (plain(m.needs)) for (const k in G.me.needs) if (N(m.needs[k])) G.me.needs[k] = m.needs[k]; }
    else if (m.t === 'w' && me.full) {
      if (m.o) slideTo(m.o); for (const id of m.r || []) { const e = get(id); if (e) { if (e.holder) letGo(e); remove(e); } } if (m.s) born(m.s); for (const r of m.m || []) { const e = get(r[0]); if (!e) continue; if (r[1] && okMount(r.slice(1))) fix(e, r.slice(1)); else loosen(e); }
      for (const [id, d] of m.p || []) { const e = get(id); if (e && Array.isArray(d) && d[0] === 1) { patch(e.state, d); e.dirty = true; emit('state', e); } } if (m.g) world(m.g); if (Array.isArray(m.ev)) for (const x of m.ev.slice(0, 60)) if (Array.isArray(x) && Object.hasOwn(EV, x[0])) later.push([G.time + me.delay, x[0], unpack(x)]);
    }
  } catch (x) { console.error('[net]', m.t, x); } finally { said = false; }
}
function pose(e) {                                                    // where a thing is at G.time
  const s = e.n; if (e.gone || e.mount || !s?.tr) { moving.delete(e); return; }
  if (e.holder === G.me.id && G.me.held === e.id && e.body) { hold(e); return; }
  if (e.def.own) { moving.delete(e); return; } s.tr.read(G.time + STEP, _p, _q); _p.x -= G.origin.x; _p.z -= G.origin.z; if (e.body && !e.def.fixed) { e.body.setNextKinematicTranslation(_p); e.body.setNextKinematicRotation(_q); } else place(e, _p, _q); if (s.tr.rest && G.time > s.tr.newest + .05) moving.delete(e);
}
function hold(e) {                                                    // what I carry answers my own hand at once, the host's truth only corrects it
  const p = G.me, m = e.def.mass, h = me.hand ||= { p: e.p.clone(), q: e.q.clone(), eye: p.eye.clone(), ox: G.origin.x, oz: G.origin.z }; h.p.x += h.ox - G.origin.x; h.p.z += h.oz - G.origin.z; h.eye.x += h.ox - G.origin.x; h.eye.z += h.oz - G.origin.z; h.ox = G.origin.x; h.oz = G.origin.z;
  _u.subVectors(p.eye, h.eye); if (_u.lengthSq() < 9) h.p.add(_u); h.eye.copy(p.eye); const hit = ray(p.eye, p.dir, p.grip.dist + .2, LAYER.GROUND | LAYER.CAR, e), d = hit ? Math.max(.45, Math.min(p.grip.dist, hit.d - .12)) : p.grip.dist; _w.copy(p.eye).addScaledVector(p.dir, d); if (e.def.grip) _w.add(_v.set(...e.def.grip).applyQuaternion(p.camq));
  const tr = e.n.tr; if (tr?.n) { truth(p, tr); const gap = _p.distanceTo(_w); if (gap > 1.1) _w.lerp(_p, clamp((gap - 1.1) * 1.5, 0, .8)); }
  h.p.lerp(_w, 1 - Math.exp(-16 / (1 + m / 22) * STEP)); h.q.slerp(_q.copy(p.camq).multiply(p.grip.q), 1 - Math.exp(-13 / (1 + m / 18) * STEP)); _u.copy(h.p); const c = get(p.seat?.to || p.on); if (c?.n?.tr?.n && moving.has(c)) { c.n.tr.read(G.time + STEP, _cp, _cq); _cp.x -= G.origin.x; _cp.z -= G.origin.z; _cp.sub(c.p); if (_cp.lengthSq() < 4) _u.add(_cp); }      /* the car is a step further when this gets there */ e.body.setNextKinematicTranslation(_u); e.body.setNextKinematicRotation(h.q);
} const _r2 = new T.Quaternion(), _cp = V(), _cq = new T.Quaternion();
// Where the host has it, seen from where I am now. What the host says is a moment old: in a car at 60 km/h that is metres behind, and the thing in the hand was torn back by them again and again. So it is measured against the car, or against me, as they were at that same moment
function truth(p, tr) {
  tr.read(tr.newest, _p, _r2); const c = get(p.seat?.to || p.on), a = base[S.slot]; if (c?.n?.tr?.n) { c.n.tr.read(tr.newest, _cp, _cq); _p.sub(_cp).applyQuaternion(_cq.invert()).applyQuaternion(c.q).add(c.p); return; }
  if (!c && !a[I.on] && !a[I.seat] && (a[I.x] || a[I.z])) { _p.x += p.pos.x - a[I.x] / PQ; _p.y += p.pos.y - a[I.y] / PQ; _p.z += p.pos.z - a[I.z] / PQ; return; } _p.x -= G.origin.x; _p.z -= G.origin.z;
}
function hauled(p) {                                                  // where the pulling hand is, and how it holds its owner back
  const g = p.tug, r = g.root = root(g.e); if (g.e.gone || !r || r.gone) { p.tug = null; return; } _u.set(...g.at).applyQuaternion(r.q).add(r.p); g.p[0] = _u.x; g.p[1] = _u.y; g.p[2] = _u.z; if (p !== G.me || p.seat) return; if (!g.on) { g.on = 1; g.d = Math.max(.5, p.eye.distanceTo(_u)); } _w.copy(p.eye).addScaledVector(p.dir, g.d).sub(_u); const d = Math.hypot(_w.x, _w.z); if (d > .25) { const k = Math.min(6, (d - .25) * 9) * STEP * 8 / d; p.vel.x -= _w.x * k; p.vel.z -= _w.z * k; }
}
function puppet(p) {                                                  // another player, on a guest's screen
  const tr = p.tr, k = tr?.look; if (!k?.length) return; if (p.dead || p.limp) { const e = G.death?.body(p); if (e) p.pos.copy(e.p); p.eye.copy(p.pos); p.trail = null; if (p.col?.isEnabled()) p.col.setEnabled(false); p.body?.setNextKinematicTranslation(p.pos); return; } let i = k.length - 1; while (i > 0 && k[i][0] > G.time) i--; const a = k[i], b = k[i + 1] || a, u = b === a ? 0 : clamp((G.time - a[0]) / (b[0] - a[0])), dy = Math.abs(b[1] - a[1]) > 3 ? 0 : b[1] - a[1]; p.yaw = a[1] + dy * u; p.pitch = a[2] + (b[2] - a[2]) * u; p.lean = a[3] + (b[3] - a[3]) * u; p.duck = a[4] + (b[4] - a[4]) * u; p.crouch = p.duck > .2; p.grounded = !(a[5] & F.air);
  if (!p.seat && !(a[5] & F.seat)) { p.on = p.trOn; tr.read(G.time, _u, _r2); follow(p, p.on, _u.x, _u.y, _u.z, .6); walked(p); } if (p.col && p.col.isEnabled() === !!(p.seat || p.on)) p.col.setEnabled(!p.seat && !p.on); eyes(p);
}
const mine = new Int32Array(11), next = new Int32Array(11);
function tell() {                                                     // my body, 30 times a second
  const p = G.me, L = me.link; if (!L?.open || !me.full) return; underfoot(p); const on = rideOf(p); if (p.seat) next[0] = next[1] = next[2] = 0; else { toLocal(get(on), p.pos, _p); next[0] = Math.round(_p.x * PQ); next[1] = Math.round(_p.y * PQ); next[2] = Math.round(_p.z * PQ); }
  { const a = input.owner ? null : G.pad?.car, k = a ? { t: 'pad', s: Math.round(a.s * 64) / 64, g: Math.round(a.g * 16) / 16, b: Math.round(a.b * 16) / 16 } : null, is = k ? `${k.s} ${k.g} ${k.b}` : ''; if (is !== me.pad) { me.pad = is; L.send(k || { t: 'pad' }); } }      // only whoever drives with a controller ever sends this
  next[3] = Math.round(p.yaw * AQ); next[4] = Math.round(p.pitch * AQ); next[5] = Math.round(p.lean * 64); next[6] = Math.round((p.duck || 0) * 64); next[7] = (p.grounded || p.seat ? 0 : F.air) | (p.seat ? F.seat : 0) | (p.watch ? F.watch : 0) | (p.dance || 0) << STEPS; next[8] = on; next[9] = local(); next[10] = me.tp; if (next.every((v, i) => v === mine[i])) return; w = 0; W[w++] = 2; putInts(mine, next, 11); L.bin(W.subarray(0, w));
  if (p.held) { const g = gripKey(p); if (g !== me.grip) { me.grip = g; L.send({ t: 'grip', d: p.grip.dist, q: p.grip.q.toArray().map(num) }); } }
}
on('ask', a => { if (G.host || !me?.link?.open || !me.full) return; tell(); const k = G.me.look, o = { t: 'ask', ...a, o: G.origin.z, ox: G.origin.x }; if (k?.e && k.p) { o.k = { e: k.e.id, z: k.zone, p: shut(k.p, 'p') }; if (k.n) o.k.n = shut(k.n, 'd'); if (k.uv) o.k.uv = [num(k.uv.x), num(k.uv.y)]; } try { me.link.send(o); } catch {} });

function connect(code) {                                              // resolves with the host's greeting, or null
  return new Promise(done => {
    me = { code, link: null, up: false, booted: false, full: false, n: 0, tp: 0, delay: .1, jit: 0, err: null, glob: {}, grip: '', pad: '', hand: null, tries: 0, lostAt: 0, hi: done }; S.code = code; S.online = true; let tok = null; try { tok = localStorage.getItem('pepi-token'); } catch {} if (bus()) tok = session.get('pepi-token'); if (!/^[a-z0-9]{12,30}$/.test(tok || '')) { tok = newToken(); try { bus() ? session.set('pepi-token', tok) : localStorage.setItem('pepi-token', tok); } catch {} }
    // the host's page was closed (shut): a reload is quick, do not wait long. Otherwise their network may need a while
    const again = why => { if (me.over) return; if (!me.booted) { me.over = true; S.note = why; S.online = false; done(null); return; } jot('no line: ' + why); if (!me.lostAt) { me.lostAt = now(); fail('retry'); } if (now() - me.lostAt > (me.shut ? 28000 : 90000) || why === 'version' || why === 'nocode' && ++me.tries > (me.shut ? 6 : 30)) return quit('host'); setTimeout(call, why === 'nocode' ? 2500 : 700); };
    const call = () => { if (me.over) return; me.dial = (bus() ? busJoin : rtcJoin)(code, { hurry: me.booted && S.relayed, back: me.booted, fail: again, link(l) { if (me.over) return l.close(); jot('line to the host, ' + (l.relayed ? 'relay' : 'direct')); me.link = S.link = l; S.relayed = !!l.relayed; mine.fill(0); me.pad = ''; me.full = false; me.n = 0; l.onclose = () => { if (me.link === l) { me.link = null; me.up = false; again('drop'); } }; l.onmsg = hear; l.onfast = b => { if (me.full) G.voice?.hear(b[0], b.subarray(1)); }; l.onbin = b => { if (b[0] !== 1 || !me.full) return; said = true; try { snap(b); } catch (x) { if (x) console.error('[snap]', x); if (++me.bad > 40) quit('version'); } finally { said = false; } if (me.lost) { me.lost = false; me.full = false; l.send({ t: 'ready' }); } }; me.bad = 0; l.send({ t: 'hi', v: VERSION(), tok, who: G.who }); } }); }; call();
  });
}
function quit(why) { if (!me || me.over) return; me.over = true; jot('gave up: ' + why); S.note = why; me.link?.send({ t: 'bye' }); me.link?.close(); me.dial?.cancel?.(); if (!me.booted) { S.online = false; me.hi?.(null); me.hi = null; return; } paint(); setTimeout(() => { history.replaceState(null, '', location.pathname + location.search); location.reload(); }, why === 'leave' ? 0 : 2600); }
S.diary = diary; S.open = openRoom; S.close = closeRoom; S.leave = () => { if (G.host) closeRoom(); else quit('leave'); }; S.guests = guests; S.join = code => { code = cleanCode(code); if (code.length === 5) { stayHere(code); location.hash = code; location.reload(); } };
S.link2 = () => location.href.split('#')[0] + '#' + S.code; __TEST__ && (S.test = { me: () => me, moving, VERSION, diff, patch, copy });

/* ================= steps ================= */
system({ name: 'net', order: -1000,
  async init() {                                                      // a code in the address means: wait for that world before building one
    G.save ||= {}; const code = cleanCode(location.hash.slice(1)); document.body.append(ui); if (code.length !== 5) return paint(); await toApp(code); document.body.classList.add('joining'); paint(); const hi = await connect(code);
    if (!hi) { me = null; S.code = ''; document.body.classList.remove('joining'); history.replaceState(null, '', location.pathname + location.search); return paint(); }
    G.host = false; S.slot = hi.slot; G.seed = hi.seed; G.time = hi.time; G.loaded = false; if (vec(hi.at)) { me.spot = hi.at; } if (Array.isArray(hi.g.o) && hi.g.o.every(N)) { G.origin.x = hi.g.o[0]; G.origin.z = hi.g.o[1]; } said = true; world([0, hi.g]); said = false;
  },
  fixed() {
    if (G.host) { for (const g of guests.values()) if (g.in) guide(g); return; } if (!me) return; if (stray.size) { said = true; for (const e of stray) if (!e.gone) remove(e); said = false; stray.clear(); }
    if (G.me && G.me.held === null) me.hand = null; else if (G.me?.held) { const e = get(G.me.held); if (e && !moving.has(e)) { track(e); moving.add(e); } } for (const e of moving) pose(e); for (const p of G.players.values()) { if (p !== G.me) puppet(p); if (p.tug) hauled(p); }
    if (later.length && later[0][0] <= G.time) { said = true; try { while (later.length && later[0][0] <= G.time) { const [, name, a] = later.shift(); if (EV[name].once && now() - (lastLocal[name] || -1e9) < 2500) continue; const h = name === 'hurt' && a[0]; if (h && h.dead) continue; emit(name, ...a); if (h) h.hp = h.hpWas ?? h.hp; } } finally { said = false; } }
  },
  frame(dt, a) { if (me?.full) skyNow(dt); for (const p of G.players.values()) if (p !== G.me || G.chase || G.mirror) show(p, dt, a); else if (p.crew) p.crew.root.visible = false; } });
system({ name: 'net-name', order: 10.5, init() { const p = G.me; G.players.delete(p.id); p.id = 'p' + S.slot; p.slot = S.slot; G.players.set(p.id, p); if (me?.spot) { p.pos.set(me.spot[0] - G.origin.x + 1, me.spot[1] + .3, me.spot[2] - G.origin.z); p.body.setTranslation(p.pos, false); } } });
system({ name: 'net-out', order: 1000, after() { count++; if (G.host) { if (guests.size && count % EVERY === 0) snapshot(); } else if (me && count % 2 === 0) tell(); } });
on('ready', () => { hookSounds(); if (me && !G.host) { me.booted = true; me.link?.send({ t: 'ready' }); } else if (session.get('pepi-room') && G.host && !cleanCode(location.hash.slice(1))) openRoom(); });

let pinged = 0, spare = 0, spareAt = 0;
every(() => {
  const t = now(); if (!S.online) return; if (G.paused && live()) G.paused = false;
  if (document.hidden && live()) { spare = Math.min(.25, spare + (t - spareAt) / 1000); while (spare >= STEP) { tick(); spare -= STEP; for (const e of G.ents.values()) if (e.def.seats && !e.mount) { e.mesh.position.copy(e.p); e.mesh.quaternion.copy(e.q); } } if (G.host && Math.abs(G.me.pos.z) > REBASE) rebase(0, Math.sign(G.me.pos.z) * REBASE); } else spare = 0; spareAt = t;            // friends keep driving while this tab is in the background
  if (t - pinged < 2000) return; pinged = t; if (G.host) { for (const g of [...guests.values()]) if (t - g.link.heard > (g.link.relayed ? 19000 : 9000)) { g.link.close(); part(g); } else g.link.send({ t: 'p', n: t }); const c = Array.from({ length: SEATS }, (_, i) => S.pingOf(i) || 0); for (const g of guests.values()) if (g.in) g.link.send({ t: 'pings', c }); showPings(); } else if (me?.link) { if (t - me.link.heard > (me.link.relayed ? 18000 : 8000) && me.booted) { const l = me.link; l.close(); l.onclose?.(); } else me.link.send({ t: 'p', n: t }); }
});
addEventListener('online', () => net?.check?.());
addEventListener('pagehide', () => { if (G.host) for (const g of guests.values()) g.link.send({ t: 'drop' }); else me?.link?.send({ t: 'bye' }); });

/* ================= seeing the others ================= */
const ghost = V(), rel = V(), turnQ = new T.Quaternion(), OVER = new T.Quaternion(0, 0, 1, 0), mat = new T.Matrix4(), hands = [null, null], hv = [V(), V()];
on('strike', (p, k) => { if (p?.crew && !(said && p === G.me)) p.crew.strike(k || 'kick'); }); on('swing', p => { if (p?.crew) p.crew.swing = 0; });
function show(p, dt, a) {
  const who = G.whoOf(p); if (p.crew && p.crew.who !== who) { p.crew.root.removeFromParent(); p.crew = null; } const c = p.crew ||= makePerson(who), root = c.root; root.visible = !p.dead && !p.limp; if (p.dead || p.limp) return; if (root.parent !== G.scene) { G.scene.add(root); c.face = p.yaw; } const car = p.seat && get(p.seat.to), s = car?.def.seats?.(car)[p.seat.i], o = c.o ||= { vx: 0, vz: 0, crouch: 0, air: false, seat: false, drive: false, steer: 0, lean: 0, yaw: 0, pitch: 0, hands };
  if (s) { car.mesh.updateWorldMatrix(true, false); root.position.set(...seatRoot(s.at, SEATED, who)); if (!s.roof) { const D = G.cars?.[car.state.body]; if (D && D.roof !== false) root.position.y -= clamp(.42 - D.H + s.at[1], 0, .13); } o.ride = !!s.ride; if (s.ride) root.position.y += s.ride; root.position.applyMatrix4(car.mesh.matrixWorld); root.scale.setScalar(SEATED); car.mesh.getWorldQuaternion(root.quaternion); o.vx = o.vz = 0; o.crouch = 0; o.air = false; o.seat = true; o.drive = p.seat.i === 0; o.steer = o.drive ? damp(o.steer, (G.holds(p, 'KeyA') ? 1 : 0) - (G.holds(p, 'KeyD') ? 1 : 0) || (p === G.me ? G.pad?.car : p.pad)?.s || 0, 6, dt) : 0; o.lean = p.lean; o.yaw = clamp(p.yaw, -1.5, 1.5); o.floor = !!s.roof; o.feet = s.rest === undefined ? undefined : (c.eyes * SEATED - .03 - PERCH - s.rest) / SEATED; if (s.flip) { root.position.set(...seatRoot([s.at[0], -s.at[1], s.at[2]], SEATED, who)); root.position.x *= -1; root.position.y *= -1; root.position.applyMatrix4(car.mesh.matrixWorld); root.quaternion.multiply(OVER); } if (s.round) { let t = Math.atan2(Math.sin(p.yaw - c.face), Math.cos(p.yaw - c.face)); if (Math.abs(t) > .5) c.face += (t - Math.sign(t) * .5) * (1 - Math.exp(-9 * dt)); t = Math.atan2(Math.sin(p.yaw - c.face), Math.cos(p.yaw - c.face)); root.quaternion.multiply(turnQ.setFromAxisAngle(T.Object3D.DEFAULT_UP, c.face)); o.yaw = t; } if (s.turn !== undefined) { root.quaternion.multiply(turnQ.setFromEuler(_e.set(0, s.turn, 0))); const t = p.yaw - s.turn; o.yaw = clamp(Math.atan2(Math.sin(t), Math.cos(t)), -1.5, 1.5); o.floor = false; } if (s.z === 'trunk') { root.quaternion.multiply(turnQ.set(0, 1, 0, 0)); const t = p.yaw - Math.PI; o.yaw = clamp(Math.atan2(Math.sin(t), Math.cos(t)), -1.5, 1.5); } if (s.lie) { root.position.set(s.at[0] - Math.sin(p.yaw) * 1.25, s.at[1] - .14, s.at[2] - Math.cos(p.yaw) * 1.25).applyMatrix4(car.mesh.matrixWorld); root.quaternion.multiply(turnQ.setFromEuler(_e.set(Math.PI / 2, p.yaw, 0))); o.seat = o.floor = false; o.yaw = 0; } }
  else {
    const r = p.trail, on = r?.on ? get(r.on) : null; if (r) { ghost.lerpVectors(r.was, r.loc, a); if (on) on.mesh.localToWorld(ghost); else { ghost.x -= G.origin.x; ghost.z -= G.origin.z; } } else ghost.copy(p.pos); G.nearest(ghost); root.position.set(ghost.x, ghost.y - .83, ghost.z); root.scale.setScalar(1); o.feet = undefined; if (r) rel.subVectors(r.loc, r.was).divideScalar(STEP); else rel.set(0, 0, 0); if (on) rel.applyQuaternion(on.q);
    const sp = Math.hypot(rel.x, rel.z); let off = Math.atan2(Math.sin(p.yaw - c.face), Math.cos(p.yaw - c.face)); if (sp > .4) c.face += off * (1 - Math.exp(-10 * dt)); else if (Math.abs(off) > .7) c.face += (off - Math.sign(off) * .7) * (1 - Math.exp(-12 * dt)); off = Math.atan2(Math.sin(p.yaw - c.face), Math.cos(p.yaw - c.face));
    root.quaternion.setFromAxisAngle(T.Object3D.DEFAULT_UP, c.face); const sn = Math.sin(c.face), cs = Math.cos(c.face); o.vx = damp(o.vx, rel.x * cs - rel.z * sn, 14, dt); o.vz = damp(o.vz, rel.x * sn + rel.z * cs, 14, dt); o.seat = o.drive = o.floor = o.ride = false; o.lean = 0; o.yaw = off; o.crouch = (p.duck || 0) / .55; o.air = !p.grounded;
  }
  o.pitch = p.pitch + (p.voice > .02 ? Math.sin(G.time * 13) * Math.min(1, p.voice) * .05 : 0) /* who is talking nods a little */; o.talk = p === G.me ? G.voice?.sending ? G.voice.level : 0 : p.voice || 0; const h = p.held && get(p.held); hands[0] = hands[1] = null; if (h) { root.updateMatrixWorld(); mat.copy(root.matrixWorld).invert(); ghost.copy(h.mesh.position).applyMatrix4(mat); const two = h.def.mass > 6 || h.def.twohand, wide = two ? .16 : 0; hands[1] = hv[1].copy(ghost); hands[1].x -= wide; if (two) { hands[0] = hv[0].copy(ghost); hands[0].x += wide; } } else if (p.tug?.p && !p.tug.root.gone) { root.updateMatrixWorld(); mat.copy(root.matrixWorld).invert(); p.tug.root.mesh.localToWorld(ghost.set(...p.tug.at)).applyMatrix4(mat); hands[1] = hv[1].copy(ghost); hands[0] = hv[0].copy(ghost); hands[1].x -= .08; hands[0].x += .08; }
  if (p.load) { hands[1] = hv[1].set(-.2, c.eyes * .62, .3); hands[0] = null; }                              // one arm over the legs of whoever lies on the shoulder
  const H = p.handPose; if (H && !p.load) { let ready = false; for (let i = 0; i < 2; i++) { const k = i ? H.r : H.l; if (k.mode !== 'hold' && k.mode !== 'tug' && k.mode !== 'push') continue; if (!ready) { root.updateMatrixWorld(); mat.copy(root.matrixWorld).invert(); ready = true; } hands[i] = hv[i].copy(k.p).applyMatrix4(mat); } }      // handview.js knows the exact grip
  o.dance = p.dance || 0; o.watch = !!p.watch; o.time = G.time; c.pose(o, dt);
}

/* ================= the door: alone, open a room, or a code. No words. ================= */
const el = (tag, o = {}, ...kids) => { const n = Object.assign(document.createElement(tag), o); n.append(...kids); return n; }, art = d => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '0 0 24 24'); const p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); p.setAttribute('d', d); s.append(p); return s; };
const btn = (label, d, onclick) => { const b = el('button', { type: 'button', onclick }, art(d)); b.setAttribute('aria-label', label); b.title = label; return b; };
const ICON = { go: 'M7 4l13 8-13 8z', room: 'M8 11a3.500 3.500 0 100-7 3.500 3.500 0 000 7M2 20c0-4 2.500-6 6-6s6 2 6 6M18 8v8M14 12h8', copy: 'M9 9h11v11H9zM5 15H4V4h11v1', ok: 'M5 13l5 5L20 6', out: 'M10 4H4v16h6M14 8l5 4-5 4M19 12H9', fresh: 'M4 20L9 4M20 20L15 4M12 5v2M12 11v3M12 18v2', plug: 'M9 3v5M15 3v5M6 8h12v3a6 6 0 01-12 0zM12 17v4', knock: 'M5 12h13M13 6l6 6-6 6' };
document.head.append(el('style', { textContent: `
#room{position:fixed;right:6vw;bottom:9vh;display:flex;flex-direction:column;align-items:flex-end;gap:14px;transition:opacity .35s}.playing #room{opacity:0;pointer-events:none}#room .row{display:flex;align-items:center;gap:8px}
#room button,#room b,#room input{height:54px;border:0;border-radius:11px;font:700 27px/1 "DIN Condensed","Bahnschrift","Arial Narrow",sans-serif;letter-spacing:.04em;background:#f6e6c8;color:#2a201b;box-shadow:0 5px 0 #a98f66,0 9px 14px #0006}
#room button{width:54px;display:grid;place-items:center;cursor:pointer;padding:0;transition:transform .08s,box-shadow .08s,background .15s}#room button:hover{background:#fff3d9}#room button:active{transform:translateY(4px);box-shadow:0 1px 0 #a98f66,0 2px 4px #0006}#room button:disabled{opacity:.35;cursor:default}#room button:focus-visible,#room input:focus-visible{outline:3px solid #ff9a3c;outline-offset:3px}
#room svg{width:28px;height:28px;fill:none;stroke:currentColor;stroke-width:2.200;stroke-linecap:round;stroke-linejoin:round}#room .go{width:124px;background:#ff9a3c;box-shadow:0 5px 0 #a9541a,0 9px 14px #0006}#room .go:hover{background:#ffae5e}#room .go:active{box-shadow:0 1px 0 #a9541a,0 2px 4px #0006}#room .go svg{fill:currentColor;stroke-width:1.500}
#room b{width:46px;display:grid;place-items:center;user-select:text}#room .code.wait b{animation:tap 1.1s infinite}#room .code b:nth-child(2){animation-delay:.1s}#room .code b:nth-child(3){animation-delay:.2s}#room .code b:nth-child(4){animation-delay:.3s}#room .code b:nth-child(5){animation-delay:.4s}
#room input{width:168px;padding:0 0 0 .32em;letter-spacing:.32em;text-transform:uppercase;background:#2a201bcc;color:#f6e6c8;box-shadow:inset 0 3px 0 #0007}#room input::placeholder{color:#f6e6c855}#room .no{animation:shake .4s}#room .crew{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:16px;font-weight:700}#room .crew span{display:flex;align-items:center;gap:8px}#room .crew .off{opacity:.45}#room .crew em{font-style:normal;font-weight:600;opacity:.75;font-variant-numeric:tabular-nums}#room .crew .slow,#menu .pings .slow{color:#ffb469;opacity:1}#room .crew .bad,#menu .pings .bad{color:#ff8a6a;opacity:1}#room .crew i{width:20px;height:20px;border-radius:50% 50% 5px 5px;background:var(--c);box-shadow:0 0 0 2px #0005}#room .crew .off i{background:none;box-shadow:inset 0 0 0 2px #f6e6c855}
#plug{position:fixed;left:50%;top:7vh;width:58px;height:58px;margin-left:-29px;display:none;place-items:center;border-radius:50%;background:#a3150c;color:#f6e6c8;animation:tap 1.1s infinite}#plug.on{display:grid}#plug svg{width:32px;height:32px;fill:none;stroke:currentColor;stroke-width:2.200;stroke-linecap:round;stroke-linejoin:round}
@keyframes tap{0%,60%,100%{transform:none}30%{transform:translateY(5px)}}@keyframes shake{20%,60%{transform:translateX(-9px)}40%,80%{transform:translateX(9px)}}@media(prefers-reduced-motion:reduce){#room *,#plug{animation:none!important}}@media(max-width:720px){#room{bottom:auto;top:6vh}}` }));
const canvas = () => document.querySelector('canvas'), ui = el('div', { id: 'room' }), plug = el('div', { id: 'plug' }, art(ICON.plug)); plug.setAttribute('role', 'status'); let typed = '';
const caps = (code, wait) => el('div', { className: 'row code' + (wait ? ' wait' : '') }, ...code.padEnd(5, '·').split('').map(c => el('b', { textContent: c })));
async function copyLink(b) { const s = S.link2(); try { await navigator.clipboard.writeText(s); } catch { const t = el('textarea', { value: s }); document.body.append(t); t.select(); try { document.execCommand('copy'); } catch {} t.remove(); } b.replaceChildren(art(ICON.ok)); setTimeout(() => b.replaceChildren(art(ICON.copy)), 1400); }
function paint() {
  if (!ui.isConnected) return; if (!plug.isConnected) document.body.append(plug); plug.className = !G.host && (S.note === 'retry' || S.note === 'host' || S.note === 'kicked') ? 'on' : ''; plug.setAttribute('aria-label', plug.className ? 'connection lost' : ''); const joining = document.body.classList.contains('joining'), rows = [];
  const go = btn(G.keep?.found ? 'continue' : 'drive', ICON.go, () => { canvas().focus?.(); input.take(canvas()).catch(noop); }); go.className = 'go';
  if (joining) { ui.replaceChildren(caps(S.code, true)); return; }
  if (S.online) { const people = el('div', { className: 'crew' }); for (let i = 0; i < SEATS; i++) { const on = S.here().includes(i), w = i === S.slot ? G.who : S.cast[i], d = el('span', { className: on ? '' : 'off' }, el('i'), on ? okWho(w) ? CAST[w].name : 'Friend' : 'Free', ...(on ? [el('em')] : [])); d.style.setProperty('--c', SLOTS[i]); people.append(d); } const c = btn('copy link', ICON.copy, () => copyLink(c)); rows.push(people, el('div', { className: 'row' }, caps(S.code, G.host && !S.ready), c), el('div', { className: 'row' }, btn(G.host ? 'close the room' : 'leave', ICON.out, S.leave), go)); }
  else {
    const i = el('input', { maxLength: 5, placeholder: '·····', value: typed, autocomplete: 'off', spellcheck: false, oninput: () => { typed = i.value = cleanCode(i.value); knock.disabled = typed.length < 5; }, onkeydown: e => { if (e.key === 'Enter' && typed.length === 5) S.join(typed); } }); i.setAttribute('aria-label', 'room code'); if (['nocode', 'version', 'full', 'p2p', 'broker', 'kicked', 'lost'].includes(S.note)) i.className = 'no';
    const knock = btn('join', ICON.knock, () => S.join(typed)); knock.disabled = typed.length < 5; const row = el('div', { className: 'row' }, btn('open a room', ICON.room, openRoom), i, knock), last = el('div', { className: 'row' }); if (G.keep?.found) { const f = btn('new road (hold)', ICON.fresh); let t = 0; const stop = () => { clearTimeout(t); f.style.background = ''; f.style.transition = ''; }; f.onpointerdown = () => { f.style.transition = 'background .9s'; f.style.background = '#ff5a3c'; t = setTimeout(() => G.keep.forget(), 900); }; f.onpointerup = f.onpointerleave = stop; last.append(f); } last.append(go); rows.push(row, last);
  } ui.replaceChildren(...rows); showPings();
}
function showPings() { [...ui.querySelectorAll('.crew span')].forEach((d, i) => { const e = d.querySelector('em'), p = e && S.pingOf(i); if (e) { e.textContent = S.sayPing(p); e.className = S.badPing(p); } }); }
addEventListener('hashchange', () => { const c = cleanCode(location.hash.slice(1)); if (c.length === 5 && c !== S.code) location.reload(); }); on('join', () => paint()); on('leave', () => setTimeout(paint)); on('player', () => setTimeout(paint)); on('kept', () => paint());
