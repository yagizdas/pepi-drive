// Bottom left, only for whoever drives: which gear is in, out of how many, and who chooses it. "Gauges" in the settings hides it like the others.
import { G, system, get } from '../core.js';
const el = (tag, ...c) => { const n = document.createElement(tag); n.append(...c); return n; }, big = el('strong'), row = el('p'), how = el('small'), box = el('div', big, el('div', row, how)); box.id = 'gear'; box.hidden = true; box.setAttribute('role', 'img'); document.body.append(box);
document.head.append(Object.assign(el('style'), { textContent: `
#gear{position:fixed;left:26px;bottom:26px;display:flex;align-items:center;gap:13px;padding:8px 15px 9px 13px;border-radius:12px;background:#1d1714b8;pointer-events:none;transition:opacity .2s}#gear[hidden]{display:none}body:not(.playing) #gear{opacity:0}
#gear strong{min-width:30px;text-align:center;font-size:40px;line-height:1;font-weight:900;font-variant-numeric:tabular-nums;color:#ffc07a}#gear.shift strong{animation:gear .22s ease-out}@keyframes gear{from{transform:translateY(-9px);opacity:.3}}
#gear p{margin:0;display:flex;gap:9px;font-size:15px;line-height:20px;font-weight:800;color:#f6e6c899}#gear p b{color:#f6e6c8;box-shadow:0 2px 0 #ff9a3c}#gear small{display:block;font-size:14px;line-height:18px;color:#f6e6c8b8}
@media(prefers-reduced-motion:reduce){#gear.shift strong{animation:none}}` }));
let was = '', last = null, high = 0; const name = n => n < 0 ? 'R' : n ? String(n) : 'N';
system({ name: 'shifter', order: 6.5, frame() {
  const p = G.me, car = p?.seat?.i === 0 && !p.dead && !G.view && G.gauges !== false && get(p.seat.to), s = car?.def?.parts && car.state, on = !!s; if (box.hidden === on) box.hidden = !on; const h = on ? 76 : 0; if (h !== high) document.documentElement.style.setProperty('--gear', (high = h) + 'px'); if (!on) { was = ''; last = null; return; }
  const gb = car.rt.slots.gearbox?.def.gearbox, key = gb ? `${s.gear}/${gb.ratios.length}/${s.auto}` : 'none'; if (key === was) return; was = key; big.textContent = gb ? name(s.gear) : '–'; row.replaceChildren(...(gb ? Array.from({ length: gb.ratios.length + 2 }, (_, i) => el(i - 1 === s.gear ? 'b' : 'span', name(i - 1))) : [])); how.textContent = !gb ? 'No gearbox' : s.auto ? 'Automatic' : 'Manual'; box.setAttribute('aria-label', gb ? `Gear ${name(s.gear)}` : 'No gearbox');
  if (last !== null && last !== s.gear) { box.classList.remove('shift'); void box.offsetWidth; box.classList.add('shift'); } last = s.gear;
} });
