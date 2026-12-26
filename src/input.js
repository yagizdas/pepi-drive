// Keyboard, mouse and who is allowed to use the mouse right now.
import { G, on, emit } from './core.js';
const down = new Set(), hit = new Set(), up = new Set();
export const input = G.input = {
  dx: 0, dy: 0, wheel: 0, locked: false, owner: null, sens: 1, loose: false,
  held: c => down.has(c), pressed: c => hit.has(c), released: c => up.has(c),          // 'KeyE', 'Space', 'Mouse0' ...
  axis: (a, b) => (down.has(b) ? 1 : 0) - (down.has(a) ? 1 : 0),
  // A minigame borrows the mouse: the camera stops turning and dx/dy belong to the borrower until it lets go.
  capture(name) { if (input.owner && input.owner !== name) return false; input.owner = name; emit('capture', name); return true; },
  release(name) { if (input.owner === name) { input.owner = null; emit('capture', null); } },
  fake(code, on) { if (on) { if (!down.has(code)) hit.add(code); down.add(code); } else { down.delete(code); up.add(code); } },
  clear() { input.dx = input.dy = input.wheel = 0; hit.clear(); up.clear(); },
};
export function listen(canvas) {
  const typing = e => /^(INPUT|TEXTAREA)$/.test(e.target?.tagName || '');
  addEventListener('keydown', e => { if (typing(e) || e.repeat) return; if (['Tab', 'Space', 'AltLeft', 'F1'].includes(e.code)) e.preventDefault(); input.fake(e.code, true); });
  addEventListener('keyup', e => input.fake(e.code, false)); addEventListener('blur', () => { for (const c of [...down]) input.fake(c, false); });
  let clicked = -1e9; canvas.addEventListener('mousedown', e => { if (e.button === 1) e.preventDefault(); if (!input.locked) { canvas.requestPointerLock?.()?.catch?.(() => emit('refused')); return; } clicked = performance.now(); input.fake('Mouse' + e.button, true); });
  addEventListener('mouseup', e => input.fake('Mouse' + e.button, false)); addEventListener('contextmenu', e => e.preventDefault());
  addEventListener('mousemove', e => { if (input.locked || input.loose) { input.dx += e.movementX * input.sens; input.dy += e.movementY * input.sens; } }); addEventListener('wheel', e => { input.wheel += Math.sign(e.deltaY); }, { passive: true });
  // Some browsers let the mouse go because of a click, without Esc. Then it is taken back at once; after a real Esc the browser refuses that, and the menu opens.
  const free = () => { if (!input.locked) return; clicked = -1e9; document.exitPointerLock(); }; if (window.pepiApp) { window.pepiApp.onEsc(free); addEventListener('keydown', e => { if (e.code === 'Escape') free(); }); }      // the program (app/) leaves Esc to the game
  const now = l => { if (l !== input.locked) { input.locked = l; if (!l) for (const c of [...down]) input.fake(c, false); emit('lock', l); } }, mine = () => document.pointerLockElement === canvas;
  document.addEventListener('pointerlockchange', () => { if (mine()) return now(true); if (!input.locked || performance.now() - clicked > 400 || !document.hasFocus()) return now(false); clicked = -1e9; try { Promise.resolve(canvas.requestPointerLock()).then(() => setTimeout(() => now(mine()), 150), () => now(false)); } catch { now(false); } });
}
