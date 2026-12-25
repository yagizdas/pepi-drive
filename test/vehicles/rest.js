// every body stands still after a drop, does not creep, does not tip, and falls asleep
const { G } = P; G.starterCar = false; steps(20); const out = {}, list = Object.keys(G.cars).map((b, i) => [b, G.spawnCar(b, { pos: [-6, 0, -30 + i * 9], wear: .1 })]);
steps(120); const p0 = list.map(([, e]) => e.p.clone()); let peak = {}; for (let i = 0; i < 600; i++) { steps(1); for (const [b, e] of list) peak[b] = Math.max(peak[b] || 0, e.rt.vs); }
list.forEach(([b, e], i) => { out[b] = { M: Math.round(e.rt.M), com: +e.rt.com.y.toFixed(2), y: +e.p.y.toFixed(3), creep: +e.p.distanceTo(p0[i]).toFixed(4), peak: +peak[b].toFixed(3), up: +(1 - 2 * (e.q.x ** 2 + e.q.z ** 2)).toFixed(4), asleep: e.body.isSleeping() }; });
G.me.pos.set(7, 1, -2); G.me.yaw = -Math.PI / 2; await wait(300); await shot('rest'); G.me.pos.set(-1.5, 1, -30); G.me.yaw = -Math.PI / 2 ; await wait(300); await shot('rest_pip'); return out;
