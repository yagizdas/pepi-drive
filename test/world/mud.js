// node test/fast.mjs test/world/mud.js     A car gets its mud from wet dirt: the wheels first, the body later. Dry dirt and wet road give none; wet road and the car wash take it off again.
const { G } = P, T = G.T, me = G.me, o = {}, bad = [], ok = (n, v) => { if (!v) bad.push(n); }; G.dev.allow(1); G.dev.god = true; G.mobs.auto = false; if (G.surprises) G.surprises.off = true; if (me.seat) P.stand(me);
// the same shower over a car on wet dirt, on wet road, and in the car wash
const wheels = c => [...G.ents.values()].filter(e => e.mount?.to === c.id && /^wheel/.test(e.mount.slot || '')), mud = c => wheels(c).reduce((s, e) => s + (e.state.mud || 0), 0) / 4;
let z = 0; for (let q = 4000; q < 90000 && !z; q += 100) if (['dirt', 'mud'].includes(G.surface(G.roadX(q) + 12, q)) && G.road.quiet(q - 40, q + 500)) z = q; G.dev.go(z, null); steps(60);
const car = G.spawnCar('mallow', { pos: [G.roadX(z) - G.origin.x, G.height(G.roadX(z), z) + .3, z - G.origin.z], yaw: 0, wear: .05, fuel: 20 }); steps(60);
// it stands where it is and only the dirt believes that it drives: 15 m/s for so many metres
const S = G.systems.find(s => s.name === 'work.host'), real = S.fixed; let on = false; S.fixed = function (dt) { if (on) car.body.linvel = () => ({ x: 0, y: 0, z: 15 }); real.call(this, dt); delete car.body.linvel; };
const roll = (off, m) => { const X = G.roadX(z) + off; P.place(car, new T.Vector3(X - G.origin.x, G.height(X, z) + .1, z - G.origin.z)); on = true; steps(Math.round(m / 15 * 60)); on = false; ok('four wheels', wheels(car).length === 4); return mud(car); };
G.setWeather('clear', 0, 9000); steps(60 * 5); o.dry = roll(12, 150); G.setWeather('rain', 0, 9000, 1); steps(60 * 35); o.road = roll(0, 150); o.dirt = roll(12, 450); o.body = car.state.skin?._?.now?.[1]; ok('dry dirt makes no mud', o.dry < .05); ok('wet road makes no mud', o.road < .1); ok('wet dirt does', o.dirt > .5); ok('the body later than the wheels', o.body > .05 && o.body < o.dirt); 
o.after = roll(0, 450); ok('the wet road takes it off', o.after < o.dirt * .7); for (const e of wheels(car)) { e.state.mud = 1; e.mudded = 1; } for (let i = 0; i < 60; i++) P.emit('washed', car, .13 / 6); o.washed = mud(car); ok('the car wash too', o.washed === 0);
o.bad = bad; if (bad.length) throw new Error(bad.join(', ') + ' ' + JSON.stringify(o)); return o;
