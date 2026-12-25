G.starterCar = false; await run(.3); const shots = [];
const eye = async (n, x, y, z, tx, ty, tz) => { me.pos.set(x, y, z); const d = V3(tx, ty, tz).sub(V3(x, y + .72, z)); me.yaw = Math.atan2(d.x, d.z); me.pitch = -Math.atan2(d.y, Math.hypot(d.x, d.z)); await run(.03); me.pos.y = y; await frames(16); await shot(n); };
const a = G.spawnCar('nettle', { pos: [-2.6, .02, 0], wear: .05, fuel: 10, yaw: .5 }), b = G.spawnCar('tusker', { pos: [2.6, .02, 0], wear: .05, fuel: 10, yaw: -.4 }); await run(1);
await eye('front', 0, 1.2, 6.6, 0, .9, 0); await eye('back', 0, 1.4, -6.8, 0, .9, 0); await eye('side', -8, 1.0, 1.5, -2.6, .8, 0); await eye('side2', 8.4, 1.2, 1.5, 2.6, 1, 0);
for (const c of [a, b]) { for (const n of ['hood', 'trunk', 'doorL', 'doorBL']) P.act(c.rt.slots[n], 'open'); c.state.lights = true; c.state.on = true; } await run(2); await eye('openF', 0, 1.6, 6.2, 0, .9, 0); await eye('openB', 0, 1.6, -6.6, 0, .9, 0);
for (const [c, n] of [[a, 'inA'], [b, 'inB']]) { P.sit(me, c, 0); me.yaw = 0; me.pitch = .12; await run(.5); await frames(14); await shot(n); P.stand(me); }
const l = ['engineTurbo', 'engineSix', 'engineBlown', 'engineTwin', 'batteryVault', 'wheelGravel', 'wheelTrail', 'twinClutch']; l.forEach((k, i) => { const e = P.spawn(k, { pos: [-2.8 + i * .85, .5, 14] }); }); await run(1.5); await eye('parts', .2, .9, 17.2, .2, .15, 14);
return Object.fromEntries([a, b].map(e => [e.state.body, { top: J(G.vehicles.potential(e), 0), M: J(e.rt.M, 0), y: J(e.p.y, 2) }]));
