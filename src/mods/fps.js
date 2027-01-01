// 0 (or *) shows how many pictures a second are really drawn, small in the top left corner. Remembered in this browser.
import { G, system } from '../core.js';
const KEY = 'pepi-fps', box = Object.assign(document.createElement('div'), { id: 'fps', hidden: true }); document.body.append(box);
document.head.append(Object.assign(document.createElement('style'), { textContent: '#fps{position:fixed;left:12px;top:8px;z-index:50;font:700 15px/1.1 "DIN Condensed","Arial Narrow",sans-serif;color:#f6e6c8;text-shadow:0 0 2px #000,0 1px 2px #000;pointer-events:none;font-variant-numeric:tabular-nums}#fps[hidden]{display:none}' }));
let n = 0, from = 0; const show = on => { box.hidden = !on; box.textContent = 'FPS'; n = 0; from = performance.now(); };
try { if (localStorage.getItem(KEY)) show(true); } catch { /* private window */ }
addEventListener('keydown', e => { if (e.repeat || e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA)$/.test(e.target?.tagName || '') || !(e.code === 'Digit0' || e.code === 'Numpad0' || e.key === '*') || G.dances?.open) return; show(box.hidden); try { box.hidden ? localStorage.removeItem(KEY) : localStorage.setItem(KEY, '1'); } catch { /* private window */ } });
system({ name: 'fps', order: 98, frame() { if (box.hidden) return; n++; const t = performance.now(), d = t - from; if (d < 500) return; box.textContent = `${Math.round(n * 1000 / d)} FPS`; n = 0; from = t; } });
