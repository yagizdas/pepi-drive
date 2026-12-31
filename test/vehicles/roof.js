// A car thrown on its roof with the engine in gear: the engine dies, the wheels run down, the key does nothing, and on its wheels again it starts.
const Z = straight(600), over = (q, a) => new T.Quaternion().setFromAxisAngle(V3(0, 0, 1), a).premultiply(q); G.setDay(.45); await goTo(Z);
for (const [name, a] of [['tusker', Math.PI], ['mallow', Math.PI], ['foreman', Math.PI], ['pip', Math.PI / 2]]) {
  for (const c of [...G.ents.values()]) if (c.def.parts && c.body) P.remove(c); const c = carAt(name, Z + 40, 6), D = G.cars[name], spin = () => J(Math.max(...Object.values(c.rt.wheels).map(w => Math.abs(w.w)))); c.state.park = false; await run(.5); await start(c); const on = c.state.on, up = c.q.clone(); loose(); if (me.seat) P.stand(me); c.state.gear = 1;
  place(c, c.p.clone().add(V3(0, a > 3 ? D.H + .1 : 1.3, 0)), over(up, a)); for (const w of Object.values(c.rt.wheels)) w.w = 40; const w0 = []; for (let i = 0; i < 6; i++) { await run(1); w0.push(spin()); } const died = c.state.why?.k, off = !c.state.on;
  place(c, c.p.clone().add(V3(0, .4, 0)), up); await run(1.5); await start(c); out[name] = { on, off, died, spin: w0, again: c.state.on }; loose(); if (me.seat) P.stand(me);
}
return out;
