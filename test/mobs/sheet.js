// all seven, front and back
tele(0, -60); me.hp = 1e9; G.mobs.sheet = 1; const save = G.systems.find(s => s.name === 'mobs'), fixed = save.fixed; steps(2); save.fixed = null;
const row = (tier, turn) => { for (const m of [...G.mobs.list]) P.remove(m.e); KINDS.forEach((k, i) => { const e = G.mobs.spawn(k, V((3 - i) * 2.4, 0, 0), { mode: 'idle' }), m = e.sag; m.yaw = turn; const q = new T.Quaternion().setFromAxisAngle(V(0, 1, 0), turn); P.place(e, e.p, q); freeze(m); }); };
look(0, 1.5, 15, 0, 1.1, 0, 32); G.camera.layers.enableAll(); row(0, .45); await wait(700); await shot('front'); row(0, 2.6); await wait(600); await shot('back');
