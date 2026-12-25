// The machines talk in beeps. This is what the beeps mean: one bubble over whoever speaks, one at a time, nearest first. Texts: SPEECH in ../words.js.
// Things that happen come from the host in `state.t` = [counter, key, ...numbers] (`tells` in cargo.js). What a machine wants all the time (barrier, trader) everybody reads off its state.
import * as T from 'three';
import { G, system } from '../core.js';
import { SPEECH, about } from '../words.js';

const box = document.createElement('div'), who = document.createElement('small'), on = document.createElement('span'), rest = document.createElement('span'), p = document.createElement('p'); box.id = 'talk'; box.hidden = true; rest.style.visibility = 'hidden'; p.append(on, rest); box.append(who, p); document.body.append(box);
const KEY = 'pepi.heard', LESSON = 3, EAR = 24, v = new T.Vector3(), calm = matchMedia('(prefers-reduced-motion:reduce)'); let heard = {}, now = null, queue = [], seen = new WeakMap(), look = 0, wants = null, w = 0, h = 0;
if (!__TEST__) try { heard = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { /* private window */ }
const learnt = k => { heard[k] = (heard[k] || 0) + 1; if (!__TEST__) try { localStorage.setItem(KEY, JSON.stringify(heard)); } catch { /* private window */ } };
const line = (key, a) => { const s = SPEECH[key]; if (!s) return null; const once = Array.isArray(s), t = once ? s[0] : s; return once && heard[key] >= LESSON ? null : { key, once, text: typeof t === 'function' ? t(...a) : t }; };      // an explanation is given three times, then the machine is tired of it; news always
const standing = e => { const s = e.state; return e.kind === 'bot_halt' ? s.open || s.broke ? null : ['want_' + s.want] : e.kind === 'bot_trader' ? [s.mine ? 'deal' : 'trade'] : null; };
function start(e, l, keep) { now = { e, ...l, keep, t: 0, n: 0, long: 2.2 + l.text.length * .055 }; if (l.once) learnt(l.key); who.textContent = about(e)?.name || ''; on.textContent = ''; rest.textContent = l.text; box.hidden = false; w = box.offsetWidth; h = box.offsetHeight; }
system({ name: 'speak', order: 96, frame(dt) {
  const me = G.me, cam = G.camera; if (!me || me.dead || G.view || G.hud?.words === false || !document.body.classList.contains('playing')) { box.hidden = true; if (now && !now.keep) now = null; return; }
  if ((look -= dt) < 0) { look = .15; let best = null, bd = 1e9; wants = null; for (const e of G.ents.values()) { if (!e.def.bot || e.gone) continue; const d = e.p.distanceTo(cam.position), t = e.state.t; if (!seen.has(e)) seen.set(e, G.time - e.born > 2 ? t?.[0] ?? 0 : 0); if (t && t[0] !== seen.get(e)) { seen.set(e, t[0]); if (d < EAR) { const l = line(t[1], t.slice(2)); if (l) { queue.push({ e, l, t: G.time }); if (queue.length > 2) queue.shift(); } } } const s = d < 13 && d < bd && standing(e); if (s) { const l = line(s[0], []); if (l) { best = { e, l }; bd = d; } } } wants = best; }
  if (now && (now.e.gone || now.keep && (wants?.e !== now.e || wants.l.key !== now.key) || !now.keep && now.t > now.long || now.e.p.distanceTo(cam.position) > EAR + 6)) { now = null; box.hidden = true; }
  while (queue.length && (queue[0].e.gone || G.time - queue[0].t > 9)) queue.shift(); if (queue.length && (!now || now.keep || now.t > 1.2 + now.text.length * .03)) { const n = queue.shift(); start(n.e, n.l, false); } else if (!now && wants) start(wants.e, wants.l, true); if (!now) return;
  now.t += dt; const n = calm.matches ? 999 : Math.floor(now.t * 48); if (n !== now.n && now.n < now.text.length) { now.n = n; on.textContent = now.text.slice(0, n); rest.textContent = now.text.slice(n); }
  // over the head that speaks; somebody out of sight speaks from the edge of the screen
  v.copy(now.e.ear || now.e.p); v.y += now.e.ear ? .35 : 1.6; v.project(cam); const back = v.z > 1, x = back ? v.x > 0 ? 0 : innerWidth : (v.x + 1) / 2 * innerWidth, y = back ? innerHeight * .4 : (1 - v.y) / 2 * innerHeight, X = Math.max(w / 2 + 20, Math.min(innerWidth - w / 2 - 20, x)), Y = Math.max(h + 74, Math.min(innerHeight * .62, y)), out = back || Math.abs(x - X) > w / 2 || Math.abs(y - Y) > 40;
  box.hidden = false; box.classList.toggle('far', out); box.style.setProperty('--tail', Math.max(16, Math.min(w - 16, x - X + w / 2)).toFixed(0) + 'px'); box.style.transform = `translate(${(X - w / 2).toFixed(1)}px,${(Y - h - 12).toFixed(1)}px)`;
} });
G.speech = () => now && { who: now.e.kind, key: now.key, text: now.text };
