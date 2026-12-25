// MODS=items,needs,sound,vehicles,world node test/shot.mjs test/needs/flow.js out
const { G, input } = P, T = G.T, n = G.me.needs, r = {}, me = G.me, press = (c, on) => input.fake(c, on), f1 = x => +(+x).toFixed(1);
document.querySelector('#hints') && 0; const heard = {}; const pl = G.sfx.play; G.sfx.play = (k, ...a) => { heard[k] = (heard[k] || 0) + 1; return pl.call(G.sfx, k, ...a); }; let sp = 0, spl = {}; P.on('splash', (p, k, l) => { sp++; spl[k] = (spl[k] || 0) + l; });
steps(90); me.yaw = .6; me.pitch = .35; n.pee = 100; await wait(200); await shot('0full'); press('KeyX', true); await wait(1600); await shot('1pee'); r.midPee = f1(n.pee); r.relief = G.needs.busy(me);
input.dx = 400; await wait(200); await shot('2sweep'); G.weather.speed = 14; await wait(1300); r.can = null; const p0 = P.near(me.pos, 9, e => e.kind === 'serum').length; r.serumNear = p0;
// into a bucket
const b = P.spawn('bucket', { pos: [me.pos.x, me.pos.y, me.pos.z] }); n.pee = 100; await wait(500); { const e = [...G.ents.values()].find(e => e.kind === 'relief'), to = e?.end?.to; if (to) { P.place(b, to.clone().setY(to.y + .16)); } } await wait(2500); r.bucket = b.state.tank.mix; await shot('3bucket'); press('KeyX', false); await wait(400); r.after = G.needs.busy(me); P.remove(b);
r.canDrinkFull = (n.pee = 95, G.needs.canDrink(me)); r.canEat = G.needs.canEat(me); n.pee = 10; r.splash = [sp, spl];
// crouch and argue
n.poop = 90; press('KeyC', true); await wait(500); press('KeyX', true); await wait(300); r.poopMode = G.needs.busy(me); const t0 = G.time; let k = 0; while (G.needs.busy(me) === 'poop' && k++ < 60) { await wait(300); if (k === 5) await shot('4effort'); } press('KeyX', false); press('KeyC', false); r.poopSecs = f1(G.time - t0); r.strokes = k; r.poopLeft = f1(n.poop); r.owner = input.owner; await wait(500); const sw = [...G.ents.values()].filter(e => e.kind === 'poopswirl'); r.swirls = sw.length; if (sw[0]) { const q = sw[0].p; me.pos.set(q.x, me.pos.y, q.z - 1.3); me.yaw = 0; me.pitch = .75; await wait(500); await shot('5swirl'); r.grab = P.grab(me, sw[0]); await wait(300); P.drop(me, 14); }
// accident
n.pee = 100; me.late = 39.5; await wait(1500); await shot('6accident'); r.afterAccident = f1(n.pee); r.stink = [...G.ents.values()].filter(e => e.kind === 'relief').map(e => e.state.m);
// tired, faint
n.rest = 4; await wait(4000); await shot('7tired'); n.rest = 0; me.out = 8.8; await wait(1500); r.faint = G.needs.busy(me); await shot('8faint'); steps(60 * 15); await wait(600); r.up = [G.needs.busy(me), f1(n.rest), input.owner]; await wait(1500); await shot('9up');
// nap in the car
const car = [...G.ents.values()].find(e => e.def.tags.includes('car') && e.body); if (car) { P.sit(me, car, 0); n.rest = 30; await wait(200); press('KeyH', true); await wait(1200); press('KeyH', false); r.nap = G.needs.busy(me); const d0 = G.day; await wait(300); steps(60 * 20); r.dayGain = +(G.day - d0).toFixed(3); r.restNow = f1(n.rest); await shot('91nap'); await wait(1300); press('Space', true); await wait(300); press('Space', false); r.woke = G.needs.busy(me); await wait(800);
  n.pee = 100; me.pitch = .5; press('KeyX', true); await wait(1500); await shot('92seat'); r.inCar = G.needs.busy(me); me.lean = 0; press('KeyQ', true); await wait(1000); await shot('93lean'); press('KeyQ', false); press('KeyX', false); }
r.heard = heard; r.sounds = Object.keys(heard); return r;
