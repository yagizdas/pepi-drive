// Bottom left, only for whoever drives: the gate of the gearbox with the stick in it. The stick walks through neutral into the new gear, whoever chose it. "Gauges" in the settings hides it like the others.
import { G, system, get } from '../core.js';
const NS = 'http://www.w3.org/2000/svg', svg = (t, a = {}, p) => { const n = document.createElementNS(NS, t); for (const k in a) n.setAttribute(k, a[k]); p?.append(n); return n; }, box = document.createElement('div'); box.id = 'gear'; box.hidden = true; box.setAttribute('role', 'img'); document.body.append(box);
document.head.append(Object.assign(document.createElement('style'), { textContent: `
#gear{position:fixed;left:26px;bottom:26px;padding:6px 10px;border-radius:12px;background:#1d1714b8;pointer-events:none;transition:opacity .2s}#gear[hidden]{display:none}body:not(.playing) #gear{opacity:0}#gear svg{display:block}
#gear text{font:800 17px "DIN Condensed","Arial Narrow",sans-serif;text-anchor:middle;fill:#e9dcc0}#gear text.on{fill:#ffc07a;font-size:22px}#gear text.how{font-size:13px;letter-spacing:.06em;fill:#e9dcc0b0}` }));
const DX = 34, TOP = 30, MID = 52, LOW = 74, X0 = 24; let was = '', high = 0, gate = null;
// 1 up, 2 down, 3 up …; reverse is the slot after the last gear, always at the bottom
const slot = (g, n) => { if (g === 0) return [X0 + DX * Math.min(1, (Math.ceil((n + 1) / 2) - 1) / 2), MID]; const i = g < 0 ? n % 2 ? n : n + 1 : g - 1; return [X0 + DX * Math.floor(i / 2), i % 2 ? LOW : TOP]; }, name = g => g < 0 ? 'R' : g ? String(g) : 'N';
function build(n, auto) {
  const cols = Math.ceil((n + (n % 2 ? 1 : 2)) / 2), w = X0 * 2 + DX * (cols - 1), S = svg('svg', { width: w, height: 104, viewBox: `0 0 ${w} 104` }), line = (o, c) => { for (const g of [...Array(n).keys()].map(i => i + 1).concat(-1)) { const [x, y] = slot(g, n); svg('line', { x1: x, y1: y, x2: x, y2: MID, ...o, stroke: c }, S); } svg('line', { x1: X0, y1: MID, x2: X0 + DX * (cols - 1), y2: MID, ...o, stroke: c }, S); };
  line({ 'stroke-width': 11, 'stroke-linecap': 'round' }, '#8d8471'); line({ 'stroke-width': 8, 'stroke-linecap': 'round' }, '#0e0b09'); const labels = new Map(); for (let g = -1; g <= n; g++) if (g) { const [x, y] = slot(g, n), t = svg('text', { x, y: y === TOP ? 17 : 97 }, S); t.textContent = name(g); labels.set(g, t); }
  const k = svg('g', {}, S); svg('circle', { r: 10.5, fill: '#17110d' }, k); svg('circle', { r: 9, fill: '#a8432a' }, k); svg('circle', { r: 3, cx: -3, cy: -3, fill: '#e9b08a' }, k); let how = null; if (auto) { how = svg('text', { class: 'how', x: 0, y: 4 }, k); how.textContent = 'A'; how.setAttribute('style', 'fill:#f6e6c8'); } box.replaceChildren(S); return { n, auto, k, labels, at: null, way: [] };
}
system({ name: 'shifter', order: 6.5, frame(dt) {
  const p = G.me, car = p?.seat?.i === 0 && !p.dead && !G.view && G.gauges !== false && get(p.seat.to), s = car?.def?.parts && car.state, gb = s && car.rt.slots.gearbox?.def.gearbox, on = !!gb; if (box.hidden === on) box.hidden = !on; const h = on ? 128 : 0; if (h !== high) document.documentElement.style.setProperty('--gear', (high = h) + 'px'); if (!on) { was = ''; gate = null; return; }
  const n = gb.ratios.length, key = `${car.id}/${n}/${s.auto}`; if (key !== was) { was = key; gate = build(n, s.auto); } const a = gate;
  if (a.gear !== s.gear) { const to = slot(s.gear, n); a.way = a.at ? [[a.at[0], MID], [to[0], MID], to] : []; a.at ||= [...to]; a.gear = s.gear; for (const [g, t] of a.labels) t.setAttribute('class', g === s.gear ? 'on' : ''); box.setAttribute('aria-label', `Gear ${name(s.gear)}`); a.k.setAttribute('transform', `translate(${a.at})`); }
  let go = Math.min(dt || .016, .05) * 460; while (a.way.length && go > 0) { const w = a.way[0], dx = w[0] - a.at[0], dy = w[1] - a.at[1], d = Math.hypot(dx, dy); if (d <= go) { a.at = [...w]; a.way.shift(); go -= d; } else { a.at = [a.at[0] + dx / d * go, a.at[1] + dy / d * go]; go = 0; } a.k.setAttribute('transform', `translate(${a.at})`); }
} });
