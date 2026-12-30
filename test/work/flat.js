// a flat tyre is mended wherever the wheel is: on a car, on a trailer, on a motorbike, lying in the road. Aimed at and started with E, like a player.  node test/shot.mjs test/work/flat.js <out>
const { G, input, spawn } = P, me = G.me, bad = [], V = me.pos.constructor, raf = () => new Promise(r => requestAnimationFrame(r)); G.mobs.auto = false; if (G.surprises) G.surprises.off = true; await wait(1200);
const z0 = me.pos.z, at = (dx, dz, up = .3) => { const x = G.roadX(z0 + G.origin.z + dz) - G.origin.x + dx, z = z0 + dz; return [x, G.height(x + G.origin.x, z + G.origin.z) + up, z]; };
const aim = p => { const d = p.clone().sub(me.eye).normalize(); me.yaw = Math.atan2(d.x, d.z); me.pitch = -Math.asin(d.y); }, tap = async c => { input.fake(c, true); await raf(); await raf(); input.fake(c, false); await wait(120); };
const cases = {
  car: () => { const e = G.spawnCar('mallow', { pos: at(0, 14), wear: 0 }); return [e, () => e.rt.slots.wheelFL, 'wheelFL']; },
  trailer: () => { const e = G.spawnTrailer('tagalong', { pos: at(0, 24, .1), yaw: 0, wear: 0 }); return [e, () => Object.entries(e.rt.slots).find(([k]) => k.startsWith('wheel'))?.[1], 0]; },
  motorbike: () => { const e = spawn('motorbike', { pos: at(0, 34) }); return [e, () => e.r.slots.wheelF, 0]; },
  loose: () => { const e = spawn('wheelRoad' in G.defs ? 'wheelRoad' : Object.keys(G.defs).find(k => G.defs[k].tags?.includes('round')), { pos: at(0, 44) }); return [e, () => e, 0]; },
};
for (const [name, make] of Object.entries(cases)) {
  const [e, w] = make(); await wait(1500); const W = w(); if (!W) { bad.push(name); console.log('BAD', name, 'has no wheel'); continue; }
  W.state.flat = 1; W.state.hp = .3; if (e.state.faults && W.mount) e.state.faults['puncture:' + W.mount.slot] = 1; await wait(500);
  const c = () => W.mesh.getWorldPosition(new V()), out = c().sub(e.p).setY(0); if (out.length() < .1) out.set(1, 0, 0); if (W.mount) out.copy(new V(name === 'motorbike' ? 1 : Math.sign(new V().subVectors(c(), e.p).dot(new V(1, 0, 0).applyQuaternion(e.q))), 0, 0)).applyQuaternion(e.q).setY(0); out.normalize();
  const p = c().addScaledVector(out, name === 'motorbike' ? .95 : 1.35); me.pos.set(p.x, G.height(p.x + G.origin.x, p.z + G.origin.z) + .9, p.z); me.body.setTranslation(me.pos, true); const spot = () => name === 'motorbike' ? c().add(new V(0, .05, -.2).applyQuaternion(e.q)) : c(); for (let i = 0; i < 12; i++) { aim(spot()); await wait(50); }      // on the bike the fork is in front of the hub: at the rubber
  const hint = document.querySelector('#hints')?.textContent || '', looks = me.look?.e?.kind; await tap('KeyE'); await wait(700); const j = G.bench(); await shot('flat-' + name); const got = !!j;
  if (j) { j.won = true; j.q = .9; j.wonT = 0; await wait(1500); } const done = !W.state.flat && !Object.keys(e.state.faults || {}).some(k => k.startsWith('puncture')), shown = W.mesh.visible && W.mesh.layers.mask !== 0; let ms = 0; W.mesh.traverse(o => { if (o.isMesh && !o.layers.mask) ms++; }); const ok = got && done && shown && !ms && !G.bench() && !input.owner;
  if (!ok) bad.push(name); console.log(ok ? 'ok ' : 'BAD', name, 'looks at', looks, '| hint', /Mend the tyre/.test(hint), '| started', got, '| mended', done, '| hp', W.state.hp, '| seen again', shown);
}
if (bad.length) console.error('failed: ' + bad.join(', ')); return bad.length;
