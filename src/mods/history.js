// Older saves to go back to, when something broke the trip. Every two and a half minutes of driving the save that is written anyway (save.js) is laid into a drawer of this browser as well, with a small picture.
// The last eight stay, and before them one every ten minutes. Only the host has them: the trip lives there.
//   G.past = { list(), on(f), back(k), before(sec) the text of a save at least that old }
import { G, system, on, km } from '../core.js';
import { drawer } from '../drawer.js';
import { draw, blob, canvas } from '../shot.js';

const EVERY = 150, FIRST = 20, CLOSE = 8, APART = 6e5, MOST = 14, D = drawer('pepi-drive.past'), heard = new Set(), tell = () => { for (const f of heard) f(); }; let all = [], due = Infinity, busy = false, off = false;
const list = () => [...all].sort((a, b) => b.at - a.at), over = () => G.death?.over || G.beyond?.k > 0 || G.limbo?.active || [...G.players.values()].every(p => p.dead);
const small = () => draw(c => { if (!c?.width) return null; const o = canvas(320, 180), k = Math.max(320 / c.width, 180 / c.height); o.getContext('2d').drawImage(c, 160 - c.width * k / 2, 90 - c.height * k / 2, c.width * k, c.height * k); return o; }).then(c => blob(c, .72));
async function store(why = '') {
  const [text, pic] = await Promise.all([G.keep.take(), why ? null : small()]); if (!text) return false; const h = { k: Date.now().toString(36) + Math.floor(Math.random() * 1296).toString(36), at: Date.now(), t: Math.round(G.time), seed: G.seed, km: Math.round(km() * 10) / 10, why, pic }; if (!await D.put(h, { text })) return false;
  all.push(h); const l = list(); let last = Infinity, n = 0; for (const [i, o] of l.entries()) { const stays = n < MOST && (i < CLOSE || last - o.at >= APART); if (stays) { last = o.at; n++; } else { all = all.filter(x => x !== o); D.drop(o.k); } } tell(); return true;
}
G.past = { list, on: f => { heard.add(f); },
  async before(sec) { const o = list().find(h => h.seed === G.seed && h.at < Date.now() - sec * 1000); return o ? D.file(o.k, 'text') : null; },
  async back(k) {                                                       // what is now is kept too: going back can be taken back
    const text = await D.file(k, 'text'); if (typeof text !== 'string') { D.drop(k); all = all.filter(h => h.k !== k); tell(); return false; } off = true; await Promise.race([store('left'), new Promise(ok => setTimeout(ok, 2500))]).catch(() => {});
    if (!G.keep.put(text)) return false; try { sessionStorage.setItem('pepi-drive.again', String(G.who ?? 0)); } catch { /* private window: the main screen comes first */ } location.reload(); return true;
  } };
D.heads().then(l => { all = l.filter(h => typeof h?.k === 'string' && Number.isFinite(h.at)); tell(); });
on('ready', () => { due = G.time + FIRST; });
system({ name: 'history', order: 97, frame() { if (busy || off || !G.host || G.paused || G.time < due) return; if (over()) { due = G.time + 10; return; } due = G.time + EVERY; busy = true; store().catch(() => {}).finally(() => { busy = false; }); } });
