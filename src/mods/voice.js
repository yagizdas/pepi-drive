// Talking to each other: you hear a friend from where they stand, up to RANGE metres. Off until somebody switches it on (Settings or the friends page), and the microphone is only open while there is a reason.
// Microphone -> 20 ms pieces -> Opus (WebCodecs) -> a line of its own beside the game's messages (net.js: `fast`), on which a lost piece stays lost and nothing ever waits.
// Guests are only joined to the host, so the host passes a voice on, and only to those who are near enough to hear it.
import * as T from 'three';
import { G, LAYER, layers, get, system } from '../core.js';
import { input } from '../input.js';
import { clamp, lerp, smooth } from '../lib.js';
const RATE = 48000, SIZE = 960, KEY = 'KeyY', RANGE = 45, HANG = 18, v = new T.Vector3();
const CODE = `class Mic extends AudioWorkletProcessor { constructor() { super(); this.b = new Float32Array(${SIZE}); this.n = 0; this.at = 0; this.last = 0; }
  process(I) { const x = I[0]?.[0]; if (!x) return true; const step = sampleRate / ${RATE}; while (this.at < x.length) { const i = Math.floor(this.at), a = i ? x[i - 1] : this.last; this.b[this.n++] = a + (x[i] - a) * (this.at - i); if (this.n === ${SIZE}) { this.port.postMessage(this.b, [this.b.buffer]); this.b = new Float32Array(${SIZE}); this.n = 0; } this.at += step; } this.at -= x.length; this.last = x[x.length - 1]; return true; } }
class Ear extends AudioWorkletProcessor { constructor() { super(); this.b = new Float32Array(${RATE}); this.r = 0; this.w = 0; this.on = false; this.last = 0; this.port.onmessage = e => { for (const s of e.data) this.b[this.w++ % ${RATE}] = s; if (this.w - this.r > ${RATE * .3}) this.r = this.w - ${RATE * .08}; }; }
  process(_, O) { const o = O[0][0], step = ${RATE} / sampleRate; if (!this.on && this.w - this.r >= ${RATE * .06}) this.on = true; for (let k = 0; k < o.length; k++) { if (this.on && this.w - this.r < 2) this.on = false; if (this.on) { const i = Math.floor(this.r), a = this.b[i % ${RATE}]; this.last = a + (this.b[(i + 1) % ${RATE}] - a) * (this.r - i); this.r += step; } else this.last *= .97; o[k] = this.last; } return true; } }
registerProcessor('pepi-mic', Mic); registerProcessor('pepi-ear', Ear);`;      // Ear: waits for 60 ms before it starts, so that uneven arrival is not heard; never lags more than 0.3 s behind
const ready = new WeakMap(), load = c => { if (!ready.has(c)) ready.set(c, c.audioWorklet.addModule('data:text/javascript,' + encodeURIComponent(CODE))); return ready.get(c); };      // not a blob: a page opened from the disk may not load those here
// mode: 0 off, 1 while the key is held, 2 whenever somebody speaks. state: '' | 'on' | 'blocked' | 'none' (no microphone) | 'old' (this browser cannot). level: 0..1, what the microphone hears
const S = G.voice = { mode: 0, state: '', level: 0, sending: false, key: KEY, set(m) { if (m !== S.mode) refused = false; S.mode = m; S.state = m ? S.state : ''; if (!m) shut(); }, retry() { refused = false; }, mics: [], want: null, pick(m) { S.want = want = m && { id: m.id, name: m.name }; try { want ? localStorage.setItem(MIC, JSON.stringify(want)) : localStorage.removeItem(MIC); } catch { /* private window */ } refused = false; if (mic) shut(); }, RANGE, ears: () => ears, walls: (...a) => walls(...a) };
let mic = null, opening = false, refused = false, seq = 0, floor = .004, hang = 0, clock = 0, early = [];
// Which microphone: `want` is the chosen one (null: whatever the computer uses). A browser gives them new ids now and then, so the name counts too. Names are only known once a microphone was allowed.
const MIC = 'pepi-drive.mic'; let want = null; try { const w = JSON.parse(localStorage.getItem(MIC)); if (typeof w?.id === 'string' && typeof w.name === 'string') S.want = want = { id: w.id, name: w.name }; } catch { /* none chosen */ }
const chosen = () => want && (S.mics.find(m => m.id === want.id) || S.mics.find(m => m.name === want.name));
async function look() { try { const l = await navigator.mediaDevices.enumerateDevices(); S.mics = l.filter(d => d.kind === 'audioinput' && d.label && !/^(default|communications|)$/.test(d.deviceId)).map(d => ({ id: d.deviceId, name: d.label.replace(/ \([0-9a-f]{4}:[0-9a-f]{4}\)$/, '') })); } catch { /* the list stays as it was */ } }
const right = () => { const c = chosen(); if (c && mic && mic.id !== c.id) shut(); };      // the wrong one is open: the next picture opens the chosen one
navigator.mediaDevices?.addEventListener?.('devicechange', async () => { await look(); if (S.state === 'none') refused = false; right(); }); look();      // plugged in or pulled out: the chosen one is taken again as soon as it is back
const wanted = () => S.mode > 0 && !refused && (G.net?.online || /^(settings|friends)$/.test(G.menu?.at || ''));      // on those two pages too, so that one can see whether it works

async function open() {
  if (mic || opening) return; const old = !navigator.mediaDevices?.getUserMedia || !window.AudioEncoder || !window.AudioWorkletNode; if (old) { S.state = 'old'; refused = true; return; } opening = true; let stream = null, c = null; const asked = want; if (want) await look(); const from = chosen();
  try {
    const how = { codec: 'opus', sampleRate: RATE, numberOfChannels: 1, bitrate: 24000 }; if (!(await AudioEncoder.isConfigSupported(how)).supported) throw Object.assign(new Error(), { name: 'old' });
    stream = await navigator.mediaDevices.getUserMedia({ audio: { ...(from ? { deviceId: { exact: from.id } } : {}), echoCancellation: true, noiseSuppression: true, autoGainControl: true } }); c = new AudioContext(); await load(c); if (!wanted() || asked !== want) throw Object.assign(new Error(), { name: 'late' }); c.resume?.();
    const n = new AudioWorkletNode(c, 'pepi-mic'), still = c.createGain(), coder = new AudioEncoder({ output: post, error() { shut(); } }); still.gain.value = 0; coder.configure(how); c.createMediaStreamSource(stream).connect(n).connect(still).connect(c.destination);      // a node that leads nowhere is not run
    n.port.onmessage = e => listen(e.data); stream.getTracks()[0].onended = () => { shut(); S.state = 'none'; refused = true; }; mic = { stream, c, coder, id: stream.getTracks()[0].getSettings().deviceId }; S.state = 'on'; look().then(right);
  } catch (e) { stream?.getTracks().forEach(t => t.stop()); c?.close(); if (e.name !== 'late') { refused = true; S.state = e.name === 'NotAllowedError' ? 'blocked' : e.name === 'old' ? 'old' : 'none'; } } finally { opening = false; }
}
function shut() { S.sending = false; S.level = 0; hang = 0; early = []; if (!mic) return; const m = mic; mic = null; if (S.state === 'on') S.state = ''; m.stream.getTracks().forEach(t => { t.onended = null; t.stop(); }); try { m.coder.close(); } catch { /* closed by an error */ } m.c.close(); }
const loud = x => { let s = 0; for (const a of x) s += a * a; return Math.sqrt(s / x.length); };
function listen(x) {                                                  // 50 times a second
  if (!mic) return; const l = loud(x); S.level = Math.max(clamp(l * 6), S.level * .85); floor = l < floor ? floor + (l - floor) * .2 : Math.min(.03, floor * 1.004); if (S.mode === 1) hang = input.held(KEY) ? 3 : hang - 1; else hang = l > Math.max(.009, floor * 3) ? HANG : hang - 1;
  const go = hang > 0 && !!G.net?.talks?.(); if (!go) { S.sending = false; early.push(x); if (early.length > 3) early.shift(); return; } if (!S.sending) { S.sending = true; for (const e of early) code(e); early = []; } code(x);      // the start of a word is quieter than what follows: it is sent after all
}
function code(x) { const m = mic; if (!m || m.coder.state !== 'configured' || m.coder.encodeQueueSize > 10) return; const d = new AudioData({ format: 'f32-planar', sampleRate: RATE, numberOfFrames: SIZE, numberOfChannels: 1, timestamp: clock, data: x }); clock += 20000; m.coder.encode(d); d.close(); }
function post(k) { if (k.byteLength > 380) return; const u = new Uint8Array(k.byteLength + 2); seq = (seq + 1) & 65535; u[0] = seq >> 8; u[1] = seq & 255; k.copyTo(u.subarray(2)); G.net?.talk?.(u); }

/* ---------- the others ---------- */
const ears = new Map();
function ear(slot) {
  let e = ears.get(slot); if (e) return e; if (!window.AudioDecoder || !window.AudioWorkletNode) return null; const out = G.sfx?.voice?.(); if (!out) return null; e = { out, node: null, seq: -1, at: 0, level: 0, got: 0, t: 0, dec: null, k: 0, found: -1, seen: 99, felt: -1e9 }; ears.set(slot, e);
  load(out.c).then(() => { if (ears.get(slot) !== e) return; e.node = new AudioWorkletNode(out.c, 'pepi-ear', { numberOfInputs: 0, outputChannelCount: [1] }); e.node.connect(out.input); }).catch(() => {}); return e;
}
function decoder(e) { const d = new AudioDecoder({ output(a) { const x = new Float32Array(a.numberOfFrames); try { a.copyTo(x, { planeIndex: 0, format: 'f32-planar' }); } catch { a.close(); return; } a.close(); e.got++; e.level = Math.max(e.level, clamp(loud(x) * 6)); e.node?.port.postMessage(x, [x.buffer]); }, error() { e.dec = null; } }); d.configure({ codec: 'opus', sampleRate: RATE, numberOfChannels: 1 }); return d; }
S.hear = (slot, b) => {                                               // b: two bytes of number, then Opus
  if (!Number.isInteger(slot) || slot < 0 || slot > 5 || b.length < 3 || !(G.sfx?.mix({}).voice > 0) || !G.players.has('p' + slot)) return; const e = ear(slot); if (!e) return; const n = b[0] << 8 | b[1], ahead = (n - e.seq) & 65535; if (e.seq >= 0 && performance.now() - e.at < 2000 && (ahead === 0 || ahead > 32767)) return; e.seq = n; e.at = performance.now();
  try { e.dec ||= decoder(e); if (e.dec.decodeQueueSize < 25) e.dec.decode(new EncodedAudioChunk({ type: 'key', timestamp: e.t += 20000, data: b.subarray(2) })); } catch { e.dec = null; }
};
function drop(slot, e) { ears.delete(slot); try { e.dec?.close(); } catch { /* closed by an error */ } e.node?.disconnect(); e.out.stop(); const p = G.players.get('p' + slot); if (p) p.voice = 0; }

/* ---------- what is between two heads ----------
   Cars: how closed the car is in which somebody sits (doors, windows, roof), yours and theirs. Nothing between people in the same car.
   Houses: a clear line, or a way round (an open door, a broken window), or no way at all. The way round is looked for with a fan of feelers from both heads, a few per picture. */
const FAN = 24, d1 = new T.Vector3(), p1 = new T.Vector3(), p2 = new T.Vector3(), head = new T.Vector3(), mine = new T.Vector3();
// a fist, not a hair: a line would slip through the gap between a closed door and its frame
const NOTURN = { x: 0, y: 0, z: 0, w: 1 }; let fist = null; const reach = (from, dir, l) => { const h = G.phys.castShape(from, NOTURN, dir, fist ||= new G.R.Ball(.09), 0, l, false, undefined, layers(0xffff, LAYER.GROUND)); return h ? h.time_of_impact ?? h.toi : l; };
const clear = (a, b) => { d1.subVectors(b, a); const l = d1.length(); return l < .3 || reach(a, d1.multiplyScalar(1 / l), l - .2) >= l - .2; };
function feel(a, b, k) { const t = k / FAN * Math.PI * 2, y = k % 6 === 5 ? .5 : 0, w = Math.sqrt(1 - y * y), dir = { x: Math.sin(t) * w, y, z: Math.cos(t) * w }, l = reach(a, dir, 9) - .2; if (l < .3) return false; p1.copy(a).addScaledVector(dir, l); if (clear(p1, b)) return true; p2.copy(a).addScaledVector(dir, l * .5); return clear(p2, b); }
function walls(e, a, b) {                                             // 0 nothing, .35 round the corner, 1 shut off
  const all = performance.now() - e.felt > 700 ? FAN * 2 : 4; e.felt = performance.now(); if (clear(a, b)) return e.way = 0; for (let i = 0; i < all; i++) { const k = e.k = (e.k + 1) % (FAN * 2); if (k < FAN ? feel(a, b, k) : feel(b, a, k - FAN)) e.found = k; else if (e.found === k) e.found = -1; if (e.found >= 0) e.seen = 0; else e.seen++; }
  return e.way = e.found >= 0 || e.seen < FAN * 2 ? .35 : 1;
}
const seatOf = p => { const e = p.seat && get(p.seat.to); return e ? e.def.seats?.(e)[p.seat.i] : null; }, carOf = p => { const e = p.seat && get(p.seat.to), s = e?.def.parts && seatOf(p); return s && !s.roof && !s.z ? e : null; };      // carOf: only whoever sits inside
// where the head is in this very picture. p.eye is where physics has it, up to a step older: at speed that is half a metre, and a voice beside you would jump about
function mouth(p, to) {
  if (p.dead) return to.copy(p.pos); const s = seatOf(p); if (s) { const e = get(p.seat.to); to.set(...s.at); if (s.see) { to.x += s.see[0]; to.y += s.see[1]; to.z += s.see[2]; } to.x += p.lean * .62; return e.mesh.localToWorld(to); }
  const r = p.crew?.root; return r && !p.limp ? to.copy(r.position).setY(r.position.y + 1.5 - (p.duck || 0)) : to.copy(p.eye);
}
const cars = new Map(), shutIn = p => { const e = carOf(p); if (!e) return 0; let c = cars.get(e.id); if (!c || G.time - c.t > .15 || G.time < c.t) cars.set(e.id, c = { t: G.time, k: G.sfx.shutOf(e) }); return c.k * (1 - smooth(.3, .7, Math.abs(p.lean))); };

/* ---------- a small microphone while yours is open ---------- */
const sign = document.createElement('div'); sign.id = 'mic'; sign.hidden = true; sign.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.500 11.500a6.500 6.500 0 0013 0M12 18v3"/></svg>';
const css = document.createElement('style'); css.textContent = '#mic{position:fixed;left:50%;bottom:92px;transform:translateX(-50%);width:36px;height:36px;display:grid;place-items:center;border-radius:50%;background:#1d1714b0;color:#f6e6c8;opacity:.4;pointer-events:none;z-index:5}#mic.on{opacity:1;color:#ff9a3c}#mic[hidden],body:not(.playing) #mic{display:none}'; document.head.append(css); document.body.append(sign);
system({ name: 'voice', order: 97, frame(dt) {
  if (wanted()) open(); else if (mic) shut(); const show = !!mic && G.net?.online && (S.mode === 2 || S.sending); if (sign.hidden === show) sign.hidden = !show; if (show) sign.classList.toggle('on', S.sending);
  const me = G.me, away = me.dead || G.view || G.chase; if (away || !ears.size) mine.copy(me.dead ? me.pos : me.eye); else mine.copy(G.camera.position); if (cars.size > 12) cars.clear();
  for (const [slot, e] of ears) {
    const p = G.players.get('p' + slot); if (!p || p === me || performance.now() - e.at > 30000) { drop(slot, e); continue; } e.level *= Math.exp(-dt * 9); p.voice = e.level; if (performance.now() - e.at > 600) continue;
    mouth(p, head); const far = head.distanceTo(mine), same = carOf(p) && carOf(p) === carOf(me), glass = same ? 0 : 1 - (1 - shutIn(me)) * (1 - shutIn(p)), wall = same || far > RANGE ? 0 : walls(e, head, mine), tau = 1 - Math.exp(-9 * dt); if (e.glass === undefined) { e.glass = glass; e.wall = wall; } e.glass += (glass - e.glass) * tau; e.wall += (wall - e.wall) * tau;
    v.copy(head); if (away) v.sub(mine).add(G.camera.position);      // seen from outside or from death: still heard from where your own head is
    e.out.aim(v, 1.5 * (1 - smooth(RANGE * .5, RANGE, far)) * lerp(1, .42, e.glass) * lerp(1, .28, e.wall), Math.min(lerp(19000, 650, e.glass ** .5), lerp(19000, 480, e.wall ** .5)));
  }
} });
