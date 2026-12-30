// a hand that holds a broken part together: once it is gone, however it went, the fault is back
const { G, sit, stand, makePlayer, tick, emit } = P, me = G.me, run = n => { for (let i = 0; i < n; i++) tick(); }, bad = []; G.mobs.auto = false; if (G.surprises) G.surprises.off = true; await wait(500); G.paused = true;
const x = me.pos.x + 5, z = me.pos.z, car = G.spawnCar('mallow', { pos: [x, G.height(x + G.origin.x, z + G.origin.z) + .4, z], yaw: 0, wear: 0, charge: 1, fuel: 5 }); run(60);
for (const how of ['disconnects', 'lets go', 'gets out', 'dies']) {
  const p = how === 'disconnects' ? makePlayer('p1') : me, ask = ok => car.def.act(car, 'pax', p, { k: 'hold', f: 'radiatorLeak', ok }); if (p !== me) p.slot = 1; car.state.faults = { radiatorLeak: .8 }; car.state.hold = {}; if (p.seat) stand(p); sit(p, car, 1); run(5); ask(true); run(60); const held = car.state.faults.radiatorLeak;
  if (how === 'lets go') ask(false); if (how === 'gets out') stand(p); if (how === 'dies') { p.safe = 0; P.die(p, 'test'); } if (how === 'disconnects') { stand(p); emit('leave', p); G.players.delete(p.id); }
  run(180); const after = car.state.faults.radiatorLeak, ok = held < .3 && after > .7; if (!ok) bad.push(how); console.log(ok ? 'ok ' : 'BAD', how, 'held', held, 'after', after);
}
if (bad.length) console.error('failed: ' + bad.join(', ')); return bad.length;
