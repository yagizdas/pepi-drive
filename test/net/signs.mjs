// node test/net/signs.mjs [outdir]   A car knocks the sign of a drop-off over: the friend sees it lie at the same place.
import { lab, wait, until } from './lib.mjs';
const L = await lab({ out: process.argv[2], mods: 'all', toys: false }), { ok } = L, ev = (p, f, ...a) => p.evaluate(f, ...a), host = await L.page('host', '?bus&seed=7'); await wait(1500);
await ev(host, () => { const { G } = PEPI; G.mobs.auto = false; if (G.surprises) G.surprises.off = true; G.edge = { z: 1e9, speed: 0, past: z => z - 1e9 }; G.net.open(); }); await until(host, () => PEPI.G.net.ready, 15000);
const g = await L.page('guest', '?bus#' + await ev(host, () => PEPI.G.net.code)); await until(g, () => PEPI.G.net.test.me()?.full, 15000); await wait(1000);
const go = (z, dx = 5) => ev(host, (z, dx) => { const { G } = PEPI; G.warp(z / 1000); for (const p of G.players.values()) { p.pos.set(G.roadX(z) - G.origin.x + dx * (p === G.me ? 1 : 1.4), G.height(G.roadX(z) + dx, z) + 1, z - G.origin.z); p.vel?.set(0, 0, 0); } }, z, dx);
const drop = await ev(host, () => { const d = PEPI.G.errands.drops(0, 60000).find(a => !a.turn && a.id.startsWith('b')); return { id: d.id, z: d.z }; }); await go(drop.z - 12); await wait(4000);
const post = p => ev(p, id => { const e = [...PEPI.G.ents.values()].filter(e => e.kind === 'droppost' && e.state.id === id), T = PEPI.G.T; return e.map(e => ({ up: +new T.Vector3(0, 1, 0).applyQuaternion(e.q).y.toFixed(2), at: e.p.toArray().map(v => +v.toFixed(2)) })); }, drop.id);
const up = l => l.length === 1 && l[0].up > .95; let a = await post(host), b = await post(g); ok('it stands for both', up(a) && up(b), JSON.stringify([a, b]));
await ev(host, id => { const { G } = PEPI, T = G.T, s = [...G.ents.values()].find(e => e.kind === 'droppost' && e.state.id === id), d = new T.Vector3(1, 0, 0).applyQuaternion(s.q), x = s.p.x - d.x * 6, z = s.p.z - d.z * 6, e = G.spawnCar('wattle', { pos: [x, G.height(x + G.origin.x, z + G.origin.z) + .3, z], yaw: Math.atan2(d.x, d.z), wear: 0 }); e.body.setLinvel({ x: d.x * 13, y: 0, z: d.z * 13 }, true); }, drop.id); await wait(5000);
a = await post(host); b = await post(g); ok('a car knocks it over', a.length === 1 && a[0].up < .6, JSON.stringify(a)); ok('the friend sees it lie at the same place', b.length === 1 && b[0].up < .6 && Math.hypot(...a[0].at.map((v, i) => v - b[0].at[i])) < .3, JSON.stringify(b));
await L.shot?.(g, 'friend');
await L.done();
