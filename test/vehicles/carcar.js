// car against car: head-on, into a parked one, from the side. What is crushed, how long a step takes, pictures
G.starterCar = false; await run(.3); const CE = console.error; console.error = (...a) => CE(...a.map(x => x?.stack || x));
const rep = e => Object.keys(e.rt.hung).map(n => n + '~').join(' ') + ' | gone ' + Object.keys(G.cars[e.state.body].slots).filter(n => !e.rt.slots[n] && !e.rt.hung[n]).join(' ');
const mostU = e => J(Math.max(0, ...[...(e.state.cage || '')].map(c => Math.abs(c.charCodeAt(0) - 1000) / 200)));
for (const [name, A, B, va, vb, yaw, off] of [['head-on 50+50', 'mallow', 'mallow', 50, 50, Math.PI, .4], ['rear 60 into parked', 'mallow', 'mallow', 60, 0, 0, 0], ['T-bone 60', 'mallow', 'mallow', 60, 0, Math.PI / 2, 0], ...(window.MORE || [])]) {
  for (const e of [...G.ents.values()]) if (!e.mount && !e.def?.person && e !== me.e) P.remove(e); me.pos.set(-30, 1, -30);
  const q = new T.Quaternion().setFromAxisAngle(V3(0, 1, 0), yaw), a = G.spawnCar(A, { pos: [0, .02, 0], wear: .1, fuel: 20 }), b = G.spawnCar(B, { pos: [off, .02, 9], q: [q.x, q.y, q.z, q.w], yaw, wear: .1, fuel: 20 }); if (yaw) b.body.setRotation(q, true); await run(.5);
  const kick = (e, v, s) => { e.state.park = !v; e.body.setLinvel({ x: 0, y: 0, z: s * v / 3.6 }, true); for (const k in e.rt.wheels) e.rt.wheels[k].w = v / 3.6 / .3; }; kick(a, va, 1); kick(b, vb, -1);
  let vm = 0, ym = 0, worst = 0, sum = 0, n = 0; for (let i = 0; i < 200; i++) { const t = performance.now(); steps(1); if (a.rt.crumple) { const d = performance.now() - t; worst = Math.max(worst, d); sum += d; n++; } vm = Math.max(vm, Math.hypot(a.body.linvel().x, a.body.linvel().z), Math.hypot(b.body.linvel().x, b.body.linvel().z)); ym = Math.max(ym, a.p.y, b.p.y); }
  console.log(`${name}: A crushed ${mostU(a)} ${rep(a)}\n   B crushed ${mostU(b)} ${rep(b)}\n   vmax ${J(vm * 3.6, 0)} ymax ${J(ym)} up ${J(upY(a))} ${J(upY(b))} steps ${n} mean ${J(sum / n, 1)} worst ${J(worst, 1)} ms apart ${J(a.p.distanceTo(b.p), 1)}`);
  me.pos.set(a.p.x - 4.5, a.p.y + 1.6, (a.p.z + b.p.z) / 2); me.yaw = Math.PI / 2; me.pitch = .25; await run(.05); await frames(10); await shot('cc_' + name.split(' ')[0]);
} return 1;
