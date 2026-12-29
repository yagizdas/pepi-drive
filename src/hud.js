// The middle of the screen: a dot, the name of what you look at, what each key would do to it, and a ring for things that take a moment.
import { G } from './core.js';
import { canGrab } from './player.js';
import { label, isHold } from './words.js';
const P = { belt: 'M8 3l9 18M4 12h5M15 12h5M9 9h6v6H9z', hand: 'M7 12V6a1.500 1.500 0 013 0v5V4a1.500 1.500 0 013 0v7V5a1.500 1.500 0 013 0v7V8a1.500 1.500 0 013 0v7a6 6 0 01-6 6h-2a6 6 0 01-5-3l-3-5a1.600 1.600 0 012.600-1.800z', seat: 'M7 3h5l1 10h5v3H8zM8 16v5M17 16v5', wrench: 'M20 7a5 5 0 01-7 5l-7 8-3-3 8-7a5 5 0 016-7l-3 3 1 3 3 1z', drop: 'M12 3c4 5 6 8 6 11a6 6 0 01-12 0c0-3 2-6 6-11z', spark: 'M13 2L5 14h6l-1 8 8-12h-6z', brush: 'M4 20c4 0 5-2 5-4l3 3c-1 2-4 3-8 1zM10 15L20 4l1 1-9 12z', coin: 'M12 3a9 9 0 100 18 9 9 0 000-18zM12 7v10M9 9h5M9 15h5', eat: 'M6 3v8a3 3 0 006 0V3M9 14v7M17 3c-2 3-2 6 0 9v9', box: 'M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10', turn: 'M4 12a8 8 0 1114 5M18 12v5h-5', open: 'M5 3h10v18H5zM15 5l5 2v12l-5 2M12 12h.1', fight: 'M4 20L16 8M14 3l7 7-3 3-7-7z', light: 'M9 18h6M10 21h4M12 3a6 6 0 00-3 11v2h6v-2a6 6 0 00-3-11z' };
export const icon = (n, s = 22) => `<svg viewBox="0 0 24 24" width="${s}" height="${s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="${P[n] || P.hand}"/></svg>`;
export const addIcon = (n, d) => { P[n] = d; };
const KEY = { Space: 'Space', ShiftLeft: 'Shift', ControlLeft: 'Ctrl' }; let last = '', keys = null;
navigator.keyboard?.getLayoutMap?.().then(m => { keys = m; last = ''; }).catch(() => {});                                       // the letter that is printed on this key, not on an American one
export const keyName = k => G.pad?.name(k) || KEY[k] || (/^Key/.test(k) && keys?.get(k) ? keys.get(k).toUpperCase() : k.replace('Key', ''));
const esc = t => t.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
export function makeHud(root) {
  const dot = root.querySelector('#dot'), hints = root.querySelector('#hints'), veil = root.querySelector('#veil'), ring = root.querySelector('#ring circle'); let fade = 0;
  const row = (key, text, hold, pic) => { const m = G.pad?.name(key) ? null : key === 'Mouse0' ? hold ? 'Hold click' : 'Click' : key === 'Mouse2' ? hold ? 'Hold right click' : 'Right click' : key === 'Mouse1' ? hold ? 'Hold middle click' : 'Middle click' : null; return `<span><i>${m ? `<kbd>${m}</kbd>` : `${hold && text ? 'Hold ' : ''}<kbd>${keyName(key)}</kbd>`}</i>${text ? `<b>${esc(text)}</b>` : icon(pic)}</span>`; };
  G.hud = { root, icon, addIcon, words: true, top: null,                  // words: false = pictures only. top: { name, line } of what is looked at, set by tell.js
    hint(list, bar = 0, grab = false) {
      const W = G.hud.words, rows = list.filter(a => a.icon !== null).map(a => row(a.key, W ? label(a) : '', isHold(a), a.icon)); if (W && grab && !G.me?.seat && !list.some(a => a.key === 'Mouse0')) rows.push(row('Mouse0', canGrab(G.me?.look?.e) ? 'Pick up' : 'Pull', !canGrab(G.me?.look?.e), 'hand'));
      const t = W && G.hud.top, s = (t ? `<div><strong>${esc(t.name)}</strong>${t.line ? `<em>${esc(t.line)}</em>` : ''}</div>` : '') + rows.join(''); dot.className = grab || list.length ? 'on' : ''; ring.style.strokeDashoffset = 100 - bar * 100; if (s === last) return; last = s; hints.innerHTML = s; hints.className = W ? 'words' : '';
    },
    flash(kind, k = .5) { veil.dataset.kind = kind; fade = Math.min(1, fade + k); }, tick(dt) { fade = Math.max(0, fade - dt * 1.3); veil.style.opacity = fade; } };
}
