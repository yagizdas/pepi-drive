// node test/fast.mjs test/mobs/creep.js   a car creeps into creatures: nobody rides along upright on the bumper, they go down, are hurt and are rolled over
const { G } = P, T = G.T, V = (x, y, z) => new T.Vector3(x, y, z), out = {}, bad = []; G.mobs.auto = false; await wait(300); G.paused = true;
const car = [...G.ents.values()].find(e => e.def.parts && e.rt?.slots); for (const e of [...G.ents.values()]) if (e.sag) P.remove(e); const home = car.p.clone(), hq = car.q.clone(), O = { x: 0, y: 0, z: 0 };
const fwd = V(0, 0, 1).applyQuaternion(car.q).setY(0).normalize(), left = V(1, 0, 0).applyQuaternion(car.q).setY(0).normalize();
for (const kind of ['napper', 'dawdler', 'pilfer', 'heaver']) for (const sp of [1.5, 3, 4.5]) {
  car.body.setTranslation(home, true); car.body.setRotation(hq, true); car.body.setLinvel(O, true); car.body.setAngvel(O, true); steps(20); const at = car.p.clone().addScaledVector(fwd, 3.6).addScaledVector(left, .3);
  const e = G.mobs.spawn(kind, V(at.x, car.p.y - .5, at.z), { mode: 'idle' }); steps(5); const m = e.sag, hp = e.state.hp, z0 = e.p.clone(); let slid = 0, down = -1, high = 0;
  for (let i = 0; i < 240 && !e.gone; i++) { const v = car.body.linvel(), a = car.body.angvel(); car.body.setLinvel({ x: fwd.x * sp, y: v.y, z: fwd.z * sp }, true); car.body.setAngvel({ x: a.x, y: 0, z: a.z }, true); steps(1); high = Math.max(high, car.p.y - home.y); if (down < 0) { if (['flop', 'dead'].includes(m.mode)) down = i; else slid = e.p.clone().sub(z0).dot(fwd); } }
  out[`${kind} ${sp}`] = { slid: +slid.toFixed(1), down, hp: [Math.round(hp), e.gone ? 0 : Math.round(e.state.hp)], high: +high.toFixed(2) }; if (down < 0 || slid > 2.5) bad.push(`${kind} at ${sp} m/s: rides along on the bumper`); if (!e.gone && e.state.hp > hp - 2) bad.push(`${kind} at ${sp} m/s: unhurt`); if (high > .8) bad.push(`${kind} at ${sp} m/s: throws the car up`); if (!e.gone) P.remove(e); }
if (bad.length) console.error(bad.join('\n')); out.bad = bad; return out;
