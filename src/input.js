// Keyboard, mouse and who is allowed to use the mouse right now.
import { G, on, emit } from './core.js';
const down = new Set(), hit = new Set(), up = new Set();
export const input = G.input = {
  dx: 0, dy: 0, wheel: 0, locked: false, owner: null, sens: 1, loose: false,
  held: c => down.has(c), pressed: c => hit.has(c), released: c => up.has(c),          // 'KeyE', 'Space', 'Mouse0' ...
  axis: (a, b) => (down.has(b) ? 1 : 0) - (down.has(a) ? 1 : 0) || input.stick?.(a, b) || 0, stick: null,      // stick: a controller, only while it is switched on (mods/pad.js)
  // A minigame borrows the mouse: the camera stops turning and dx/dy belong to the borrower until it lets go.
  capture(name) { if (input.owner && input.owner !== name) return false; input.owner = name; emit('capture', name); return true; },
  release(name) { if (input.owner === name) { input.owner = null; emit('capture', null); } },
  fake(code, on) { if (on) { if (!down.has(code)) hit.add(code); down.add(code); } else { down.delete(code); up.add(code); } },
  clear() { input.dx = input.dy = input.wheel = 0; hit.clear(); up.clear(); },
};
/* Chrome on Windows (and so the program in app/) now and then reports a jump of hundreds of pixels that no hand made: it puts the hidden pointer back to the middle and counts that as movement. Raw movement does not have that.
   Where raw is not to be had, and for every other hiccup: a jump far faster than the hand was just moving is held back for one event. If the next one goes on the same way it was real and both count, otherwise it is dropped. */
const RAW = /Windows/.test(navigator.userAgent); let odd = null, pace = 0, last = 0, fresh = 0;
input.take = async c => { if (RAW) try { return await c.requestPointerLock({ unadjustedMovement: true }); } catch (e) { if (e?.name !== 'NotSupportedError') throw e; } return c.requestPointerLock?.(); };
const add = (x, y) => { input.dx += x * input.sens; input.dy += y * input.sens; };
export function steady(x, y, t) {
  const l = Math.hypot(x, y), dt = Math.min(100, Math.max(4, t - last)), v = l / dt; last = t; if (fresh > 0) { fresh--; if (l > 60) return; }      // the way of the pointer to the middle, right after the mouse was taken
  if (odd) { const o = odd; odd = null; if (t - o.t < 80 && x * o.x + y * o.y > 0 && l > o.l * .2) { pace = Math.max(o.l / 16, v); add(o.x + x, o.y + y); return; } }
  if (l > 90 && v > 5 && v > pace * 5 + 2) { odd = { x, y, l, t }; return; } pace = pace * Math.exp(-dt / 60) + v * (1 - Math.exp(-dt / 60)); if (l) add(x, y);
}
/* Crouch is Ctrl and forward is W: together they close the tab (user, 30 December 2026). A page cannot forbid that, but the browser asks first when the page wants it to. Only while somebody plays with Ctrl down, so
   closing with the mouse, or from the menu, asks nothing; and never when the game loads itself anew. In full screen Chrome and Edge give the keys to the game altogether. The program (app/) has no such key. */
function keepOpen() {
  if (window.pepiApp) return; let ctrl = -1e9, play = -1e9, own = false; const see = e => { if (e.ctrlKey || e.metaKey) ctrl = e.type === 'keyup' && /^(Control|Meta)/.test(e.code) ? -1e9 : Infinity; else ctrl = -1e9; };
  addEventListener('keydown', see, true); addEventListener('keyup', see, true); addEventListener('blur', () => { if (ctrl === Infinity) ctrl = performance.now(); }); on('lock', l => { play = l ? Infinity : performance.now(); });
  window.navigation?.addEventListener('navigate', () => { own = true; setTimeout(() => { own = false; }, 1500); });
  addEventListener('beforeunload', e => { const t = performance.now() - 500; if (own || play < t || ctrl < t) return; e.preventDefault(); e.returnValue = true; ctrl = -1e9; for (const c of [...down]) input.fake(c, false); });      // the browser keeps the key-up to itself
  document.addEventListener('fullscreenchange', () => { const k = navigator.keyboard; if (document.fullscreenElement) k?.lock?.(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyE', 'KeyQ', 'KeyR', 'KeyT', 'KeyN', 'KeyF', 'KeyG', 'KeyH', 'Space']).catch(() => {}); else k?.unlock?.(); });
}
export function listen(canvas) {
  keepOpen();
  const typing = e => /^(INPUT|TEXTAREA)$/.test(e.target?.tagName || '');
  addEventListener('keydown', e => { if (typing(e)) return; if (input.locked && e.ctrlKey && !e.shiftKey) e.preventDefault(); if (['Tab', 'Space', 'AltLeft', 'F1'].includes(e.code)) e.preventDefault(); if (!e.repeat) input.fake(e.code, true); });      // the repeats of a held key too: one Tab let through moves the focus out of the page, and blur lets go of everything
  addEventListener('keyup', e => input.fake(e.code, false)); addEventListener('blur', () => { for (const c of [...down]) input.fake(c, false); });
  let clicked = -1e9; canvas.addEventListener('mousedown', e => { if (e.button === 1) e.preventDefault(); if (!input.locked) { if (!G.menu?.open) input.take(canvas).catch(() => emit('refused')); return; } clicked = performance.now(); input.fake('Mouse' + e.button, true); });
  addEventListener('mouseup', e => input.fake('Mouse' + e.button, false)); addEventListener('contextmenu', e => e.preventDefault());
  addEventListener('mousemove', e => { if (input.locked || input.loose) steady(e.movementX, e.movementY, e.timeStamp); }); addEventListener('wheel', e => { input.wheel += Math.sign(e.deltaY); }, { passive: true });
  // Some browsers let the mouse go because of a click, without Esc. Then it is taken back at once; after a real Esc the browser refuses that, and the menu opens.
  const free = () => { if (!input.locked) return; clicked = -1e9; document.exitPointerLock(); }; if (window.pepiApp) { window.pepiApp.onEsc(free); addEventListener('keydown', e => { if (e.code === 'Escape') free(); }); }      // the program (app/) leaves Esc to the game
  const now = l => { if (l !== input.locked) { input.locked = l; odd = null; pace = 0; fresh = l ? 2 : 0; if (!l) for (const c of [...down]) input.fake(c, false); emit('lock', l); } }, mine = () => document.pointerLockElement === canvas;
  document.addEventListener('pointerlockchange', () => { if (mine()) return now(true); if (!input.locked || performance.now() - clicked > 400 || !document.hasFocus()) return now(false); clicked = -1e9; try { input.take(canvas).then(() => setTimeout(() => now(mine()), 150), () => now(false)); } catch { now(false); } });
}
