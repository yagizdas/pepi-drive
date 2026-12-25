// a second body without a network: G.holds is faked. MODS=items,needs,sound,vehicles,world,mobs
const { G, input } = P, me = G.me, r = {}, f = x => +(+x).toFixed(3); const keys = {}; G.holds = (p, c) => p === me ? input.held(c) && !input.owner : !!keys[c]; G.mobs && (G.mobs.auto = false); steps(60);
const o = P.makePlayer('p2'); o.camq = me.camq.clone(); o.pos.set(me.pos.x + 1.2, me.pos.y, me.pos.z + 1); const feed = () => { o.eye.copy(o.pos); o.eye.y += .72; const q = new G.T.Euler(-.75, Math.PI, 0, 'YXZ'); o.camq.setFromEuler(q); o.dir.set(0, 0, -1).applyQuaternion(o.camq); o.grounded = true; }; G.systems.unshift({ name: 'fake', order: 0, fixed: feed, frame() {} });
o.needs.pee = 100; keys.KeyX = 1; steps(30); const b = P.spawn('bucket', { pos: [o.pos.x, 0, o.pos.z + 1] }); b.state.tank = { cap: 8, mix: {} }; await wait(400); const e = [...G.ents.values()].find(e => e.kind === 'relief'); r.of = e?.state; P.place(b, e.end.to.clone().setY(e.end.to.y + .12)); me.pos.copy(o.pos); me.pos.x -= 1.6; me.pos.z += .4; me.yaw = 1.3; me.pitch = .5; await wait(700); await shot('remote'); steps(240); r.bucket = b.state.tank.mix; r.left = f(o.needs.pee); keys.KeyX = 0; steps(30); r.gone = ![...G.ents.values()].some(e => e.kind === 'relief');
// bottle in hand
const c = P.spawn('petbottle', { pos: me.eye.toArray(), state: { label: 'pee', tank: { cap: 1.5, mix: {} } } }); P.grab(me, c); me.needs.pee = 90; me.pitch = .7; input.fake('KeyX', true); await wait(1500); await shot('bottle'); steps(200); input.fake('KeyX', false); r.bottle = c.state.tank.mix; P.drop(me);
// accident in company
steps(60); me.needs.pee = 100; me.late = 41; const heard = {}, pl = G.sfx.play; G.sfx.play = (k, ...a) => { heard[k] = (heard[k] || 0) + 1; return pl.call(G.sfx, k, ...a); }; steps(200); r.accident = heard; r.gagged = !!o.gagT; 
// a filler
const car = [...G.ents.values()].find(e => e.def.tags.includes('car') && e.body), F = G.cars?.[car.state.body]?.fillers; r.fillers = F && Object.keys(F); if (F) { const at = new G.T.Vector3(...(F.fuel || F.tank || Object.values(F)[0]).at); car.mesh.updateWorldMatrix(true, false); car.mesh.localToWorld(at); P.emit('splash', at, 'pee', .05); r.tank = car.state.tank.mix; }
// chased Sags near a swirl
return r;
