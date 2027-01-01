// B on foot: a short list, every dance with its key. That key starts it; B once more closes the list and ends the dance. Any step, jump, blow or hurt ends it too.
// While the list is open its keys belong to it (report.js and fps.js ask G.dances.open).
// p.dance is the number of the dance (art/dances.js, from 1) and travels in the flags of net.js. Everybody dances to G.time, so the same dance is in step on every screen. While you dance you see yourself from outside.
import * as T from 'three';
import { G, LAYER, layers, system, on } from '../core.js';
import { input } from '../input.js'; import { DANCES } from '../art/dances.js';
import { clamp, damp, lerp, PI } from '../lib.js';

const N = DANCES.length, KEYS = ['Digit1', 'Digit2', 'Digit3', 'Digit4', 'Digit5', 'Digit6', 'Digit7', 'Digit8', 'Digit9', 'Digit0', 'KeyQ', 'KeyE'], STEP = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'Mouse0', 'Mouse2', 'KeyC', 'KeyF'], ENDS = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'Space', 'KeyC', 'ControlLeft', 'KeyE', 'KeyF', 'KeyG', 'KeyR', 'KeyX', 'KeyT', 'KeyH', 'Mouse0', 'Mouse2', 'Digit1', 'Digit2', 'Digit3', 'Digit4'];
let open = false, pick = 1, hp = 0, from = null, air = 0, way = 0, swing = 0, up = .1, far = 0, want = 2.5;
const may = p => p && !p.dead && !p.limp && !p.seat && !p.load && !G.view && !G.dev?.fly && !G.shoulder?.(p, null);
const put = p => [p.pos.x + G.origin.x, p.pos.z + G.origin.z];
function start(p, n) { if (!p.dance) { way = p.yaw + PI; swing = 0; up = .12; far = .4; want = 2.5; } p.dance = pick = n; hp = p.hp; from = put(p); air = 0; }
const stop = p => { p.dance = 0; };
G.dances = { start: n => start(G.me, n), stop: () => stop(G.me), list: DANCES, get open() { return open; } };
on('rebase', () => { from = null; });

system({ name: 'dance', order: 4.4, frame(dt) {
  const p = G.me; if (!p) return; const ok = may(p) && !G.menu?.open;
  if (open) {
    const pad = G.pad?.used, shut = () => { open = false; input.release('dance'); list(false); }; if (pad && input.wheel) { pick = (pick - 1 + Math.sign(input.wheel) + N) % N + 1; mark(); } const k = pad && input.pressed('Space') ? pick : KEYS.findIndex(c => input.pressed(c) || input.pressed(c.replace('Digit', 'Numpad'))) + 1;
    if (!ok) shut(); else if (k) { shut(); start(p, k); return; } else if (input.pressed('KeyB')) { shut(); stop(p); } else if (STEP.some(c => input.pressed(c)) || !pad && input.pressed('Space')) shut();
  } else if (ok && (p.grounded || p.dance) && input.pressed('KeyB') && input.capture('dance')) { open = true; list(true); return; }
  if (!p.dance) { G.dancing = false; return; } const at = put(p); if (!from || p.stand || p.deck) from = at;      // on a roof that drives the spot drives along
   air = p.grounded ? 0 : air + dt;
  if (!ok || p.hp < hp - .5 || air > .35 || Math.hypot(at[0] - from[0], at[1] - from[1]) > .7 || !open && (ENDS.some(k => input.pressed(k)) || input.owner || Math.hypot(input.axis('KeyS', 'KeyW'), input.axis('KeyA', 'KeyD')) > .4)) { stop(p); G.dancing = false; return; }
  hp = p.hp; if (!(G.dancing ||= G.dressed?.(p) ?? true)) return;      // in the first seconds of a game one's own body may still be in the making: until then from the eyes
  way -= input.dx * .0026; up = clamp(up + input.dy * .0022, -.15, 1.2); want = clamp(want + input.wheel * .35, 1.5, 7); if (input.dx) swing = 1; input.dx = input.dy = input.wheel = 0;
} });

// the camera: out of the back of the head and round to the face, unless the mouse says where
const at = new T.Vector3(), dir = new T.Vector3();
system({ name: 'dance.look', order: 10.6, frame(dt) {
  const p = G.me; if (!G.dancing || !p?.dance) { return; } if (swing < 1) { const k = Math.min(1, swing + dt / 1.5), e = x => x * x * (3 - 2 * x); way += (e(k) - e(swing)) * (PI - .45); swing = k; }
  const tall = p.crew?.eyes || 1; dir.set(Math.sin(way) * Math.cos(up), Math.sin(up), Math.cos(way) * Math.cos(up)); at.copy(p.pos); at.y += -.83 + tall * .72; const d = want * lerp(1, tall, .6), h = G.phys.castRay(new G.R.Ray(at, dir), d + .3, true, undefined, layers(0xffff, LAYER.GROUND), undefined, p.body); const lim = h ? Math.max(.5, h.timeOfImpact - .25) : d; far = lim < far ? lim : damp(far, lim, 4, dt);
  const C = G.camera.position.copy(at).addScaledVector(dir, far), y = G.height(C.x + G.origin.x, C.z + G.origin.z) + .25; if (C.y < y) C.y = y; G.camera.lookAt(at);
} });

/* ---------- the list: a number, a name ---------- */
const el = (tag, cls, ...kids) => { const n = document.createElement(tag); if (cls) n.className = cls; n.append(...kids); return n; }, kbd = t => el('kbd', '', t), key = kbd('B'), word = el('span', '', 'Close'), rows = DANCES.map((D, i) => el('li', '', kbd(KEYS[i].slice(-1)), D.name));
const box = el('div', '', el('b', '', 'Dance'), el('ol', '', ...rows), el('p', '', key, word)); box.id = 'dances'; document.body.append(box);
document.head.append(Object.assign(el('style'), { textContent: `#dances{position:fixed;left:26px;top:50%;transform:translateY(-50%);padding:10px 18px 10px 14px;border-radius:12px;background:#1d1714b8;pointer-events:none;z-index:5;font-size:19px;line-height:1}#dances:not(.on){display:none}#dances>b{display:block;font-size:24px;margin:0 0 7px}#dances ol{list-style:none;margin:0;padding:0}#dances :is(li,p){display:flex;align-items:center;gap:10px;height:25px}#dances p{margin:6px 0 0;opacity:.75}#dances .lit{color:#ffb45e}
#dances kbd{width:22px;border-radius:3px;background:#e9dcc0;color:#241d1a;font:inherit;font-size:17px;line-height:20px;text-align:center;text-shadow:none}#dances .lit kbd{background:#ffb45e}.dancing #dot,.dancing #hints,.dancing #held{opacity:0}@media(max-height:460px){#dances{zoom:.8}}` }));
function list(v) { if (v) { key.textContent = G.pad?.name?.('KeyB') || 'B'; word.textContent = G.me?.dance ? 'Stop' : 'Close'; mark(); } box.classList.toggle('on', v); }
function mark() { const n = G.pad?.used ? pick : G.me?.dance; rows.forEach((r, i) => r.classList.toggle('lit', i + 1 === n)); }
let marked = false; system({ name: 'dance.mark', order: 60, frame() { const v = !!G.dancing; if (v !== marked) { marked = v; document.body.classList.toggle('dancing', v); } } });
