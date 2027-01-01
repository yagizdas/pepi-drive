// Always in sight: how the body is doing (bottom right, a picture and a bar each). "Gauges" in the settings hides it. How far the machine is: watch.js.
// Health, food, water and sleep run down; pee and poop fill up. A short word of advice appears only when something is about to hurt.
import { G, system } from '../core.js';
import { clamp } from '../lib.js';
import { icon, addIcon } from '../hud.js';
addIcon('Health', 'M12 20.500C5 15.500 3 12 3 8.600A4.600 4.600 0 0112 6.700 4.600 4.600 0 0121 8.600C21 12 19 15.500 12 20.500z'); addIcon('Food', 'M7 3v7M4 3v5a3 3 0 006 0V3M7 11v10M18 21V3c-3 1.500-4 5-4 10h4'); addIcon('Water', 'M7.500 9h9v10a2 2 0 01-2 2h-5a2 2 0 01-2-2zM9.500 9V6.500h5V9M10 3h4v3.500h-4zM7.500 14h9'); addIcon('Sleep', 'M20 14.500A8.500 8.500 0 119.500 4a7 7 0 0010.500 10.500zM15 4h5l-5 5h5'); addIcon('Pee', 'M9 3c3.200 4 5 6.700 5 9.200a5 5 0 01-10 0C4 9.700 5.800 7 9 3zM18 13c1.500 2 2.300 3.200 2.300 4.400a2.300 2.300 0 01-4.600 0c0-1.200.800-2.400 2.300-4.400z'); addIcon('Poop', 'M12 3c.500 2 3.800 2.200 3.800 4.800 0 .800-.300 1.400-.800 1.900 2 .200 3.200 1.500 3.200 3.100 0 .700-.200 1.300-.600 1.800 2 .200 3.400 1.400 3.400 3.100 0 2-1.600 3.300-4 3.300H7c-2.400 0-4-1.300-4-3.300 0-1.700 1.400-2.900 3.400-3.100-.400-.500-.600-1.100-.600-1.800 0-1.700 1.400-3 3.600-3.100C11.500 9 12.500 6.500 12 3z');

const el = (tag, cls, ...c) => { const n = document.createElement(tag); if (cls) n.className = cls; n.append(...c); return n; }, box = el('div'); box.id = 'gauges';
//        name, value 0..1, filling up is bad?, advice when it is nearly too late, from where on it is a worry and an emergency
const ROWS = [['Health', p => p.hp / 100, 0, 'Rest, eat and drink', .35, .15], ['Food', p => p.needs.food / 100, 0, 'Eat something', .25, .08], ['Water', p => p.needs.water / 100, 0, 'Drink something', .25, .08], ['Sleep', p => p.needs.rest / 100, 0, 'Find a bed or sofa', .22, .08], ['Pee', p => p.needs.pee / 100, 1, 'Hold X', .72, .9], ['Poop', p => p.needs.poop / 100, 1, 'Crouch, hold X', .75, .9]]
  .map(([name, get, full, help, warn, bad]) => { const bar = el('i'), tip = el('em'), pic = el('span'), row = el('div', full ? 'full' : '', pic, el('u', '', bar)); pic.innerHTML = icon(name, 24); row.title = name; row.setAttribute('role', 'img'); row.setAttribute('aria-label', name); return { name, get, full, help, warn, bad, bar, tip, row, now: '' }; });
const body = el('div', 'body', el('div', 'tips', ...ROWS.map(r => r.tip)), el('div', 'row', ...ROWS.map(r => r.row))); box.append(body); document.body.append(box);
document.head.append(Object.assign(el('style'), { textContent: `
#gauges{position:fixed;inset:0;pointer-events:none;transition:opacity .2s}body:not(.playing) #gauges{opacity:0}#gauges u{display:block;position:relative;text-decoration:none;height:8px;border-radius:4px;background:#f6e6c82e}#gauges i{display:block;height:100%;border-radius:4px;background:#f6e6c8;transition:width .3s}
#gauges .body{position:absolute;right:26px;bottom:22px;padding:9px 14px 11px;border-radius:12px;background:#1d1714b8}#gauges .row{display:flex;gap:13px}#gauges .row div{width:32px;display:grid;justify-items:center;gap:5px}#gauges .row span{height:24px;color:#f6e6c8}#gauges .row svg{display:block}#gauges .row u{width:100%;height:6px}
#gauges .tips{display:grid;justify-items:end;gap:2px;font-size:15px;line-height:20px}#gauges .tips:has(em:not(:empty)){margin-bottom:8px}#gauges em{font-style:normal;font-weight:700;color:#ff9d7c}#gauges em:empty{display:none}
#gauges .full i{background:#e8c25a}#gauges .full:last-child i{background:#c08a5a}#gauges .row .warn span{color:#ffb45e}#gauges .warn i{background:#ff9a3c!important}#gauges .row .bad span{color:#ff7a5c;animation:gauge .9s ease-in-out infinite alternate}#gauges .bad i{background:#ff5a3c!important}@keyframes gauge{to{transform:scale(1.16)}}
@media(prefers-reduced-motion:reduce){#gauges *{transition:none;animation:none!important}}` }));

const text = (n, t) => { if (n.textContent !== t) n.textContent = t; }, cls = (n, c) => { if (n.className !== c) n.className = c; }; let high = 0; const lift = h => { if (h !== high) document.documentElement.style.setProperty('--gauges', (high = h) + 'px'); };     // the card about what you hold stands on top of the bars
let next = 0;
G.gauges = true;
system({ name: 'gauges', order: 6, frame() {
  const p = G.me, show = G.gauges && p?.needs && !G.view; box.style.display = show ? '' : 'none'; if (!show) return lift(0); const t = performance.now() / 1000; if (t < next) return; next = t + .2;
  body.style.visibility = p.dead ? 'hidden' : ''; for (const r of ROWS) { const v = clamp(r.get(p)), k = r.full ? (v > r.bad ? 2 : v > r.warn ? 1 : 0) : v < r.bad ? 2 : v < r.warn ? 1 : 0; r.bar.style.width = (v * 100).toFixed(1) + '%'; cls(r.row, (r.full ? 'full' : '') + ['', ' warn', ' bad'][k]); text(r.tip, k === 2 ? r.help : ''); } lift(p.dead ? 0 : body.offsetHeight + 8);
} });
