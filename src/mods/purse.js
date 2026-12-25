// Top right: the money all of you share, and for a moment what just came in or went out. The total lives in the ledger (cargo.js).
import { G, system, on } from '../core.js';
const el = (tag, ...c) => { const n = document.createElement(tag); n.append(...c); return n; }, sum = el('strong'), diff = el('b'), box = el('div', el('small', 'Money'), sum, diff); box.id = 'purse'; box.hidden = true; document.body.append(box);
document.head.append(Object.assign(el('style'), { textContent: `
#purse{position:fixed;right:26px;top:20px;display:flex;align-items:baseline;gap:9px;padding:7px 14px 8px;border-radius:12px;background:#1d1714b8;color:#f6e6c8;pointer-events:none;font-variant-numeric:tabular-nums}#purse[hidden],body:not(.playing) #purse{display:none}
#purse small{font-size:15px;color:#f6e6c8b8}#purse strong{font-size:34px;line-height:1;font-weight:900;color:#ffc07a}#purse b{position:absolute;right:4px;top:calc(100% + 6px);font-size:22px;font-weight:800;opacity:0;transition:opacity .5s;text-shadow:0 1px 3px #000c}#purse.moved b{opacity:1;transition:none}#purse .in{color:#a8e08a}#purse .out{color:#ff9a7a}` }));
let last = null, add = 0, until = 0; on('spawn', e => { if (e.kind === 'ledger') last = null; }); on('lobby', () => { last = null; });      // G.bank: on the host from the ledger, on the others from net.js
system({ name: 'purse', order: 73, frame() {
  const on1 = G.bank !== undefined && !!G.me && !G.view; if (box.hidden === on1) box.hidden = !on1; if (!on1) return; const n = Math.round(G.bank || 0);
  if (n !== last) { if (last !== null) { add = (G.time < until ? add : 0) + n - last; until = G.time + 3; diff.textContent = (add < 0 ? '−' : '+') + Math.abs(add); diff.className = add < 0 ? 'out' : 'in'; box.classList.toggle('moved', add !== 0); } last = n; sum.textContent = n; }
  else if (until && G.time > until) { until = 0; box.classList.remove('moved'); }
} });
