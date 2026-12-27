// How far somebody has come: this trip, the farthest trip ever, and every kilometre together. Kept on this computer, for host and friends alike; the main screen (menu.js) shows it.
//   G.far = { trip, best, all, line() }   kilometres. Nothing counts while developer mode is on, nor while dead: what is travelled then is left out of the trip as well.
import { G, system, on } from '../core.js';
const KEY = 'pepi-drive.far', F = G.far = { trip: 0, best: 0, all: 0, line }; let at = null, n = 0, skip = 0, kept = '';
try { const o = JSON.parse(localStorage.getItem(KEY)) || {}; for (const k of ['best', 'all']) if (Number.isFinite(o[k]) && o[k] > 0) F[k] = o[k]; } catch { /* private window */ }
const keep = () => { const t = JSON.stringify({ best: +F.best.toFixed(3), all: +F.all.toFixed(3) }); if (t === kept) return; kept = t; try { localStorage.setItem(KEY, t); } catch { /* private window */ } };
const say = k => (k < 100 ? k.toFixed(1) : Math.round(k)) + ' km';
function line() { return [F.trip > .05 && ['This trip', say(F.trip)], F.best > .05 && ['Farthest', say(F.best)], F.all > .05 && ['All together', say(F.all)]].filter(Boolean); }
system({ name: 'far', order: 94, fixed() {
  if (++n % 30) return; const p = G.me; if (!p) return; const x = p.pos.x + G.origin.x, z = p.pos.z + G.origin.z, d = at ? Math.hypot(x - at[0], z - at[1]) : 0, own = !p.dead && !G.dev?.allowed && d < 60, S = G.save ||= {}; if (!own && at) { skip += z - at[1]; if (G.host) S.skip = skip; } at = [x, z]; if (!own) return; const km = (z - skip) / 1000;
  if (d > .2) F.all += d / 1000; if (d > .2 || !F.trip) { F.trip = Math.max(F.trip, km); if (G.host) S.far = F.trip; if (km > F.best) F.best = km; } if (n % 600 === 0) keep();
} });
on('ready', () => { skip = G.save?.skip || 0; F.trip = Math.max(0, G.save?.far || 0, (G.me?.pos.z + G.origin.z - skip) / 1000 || 0); }); on('lock', l => { if (!l) keep(); }); on('gameover', keep); on('newtrip', keep); addEventListener('pagehide', keep);
