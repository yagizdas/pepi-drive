// A dummy car, some light, and a hand that moves the way a real mouse does.
const { G, input } = P, T = G.T, raf = () => new Promise(r => requestAnimationFrame(r)), V3 = (...a) => new T.Vector3(...a);
G.scene.background = new T.Color('#c4cfd0'); const sun = new T.DirectionalLight('#fff1d8', 3); sun.position.set(6, 9, 4); G.scene.add(sun, new T.HemisphereLight('#cfe0ea', '#8d6f4c', 1.3));
const floor = new T.Mesh(new T.PlaneGeometry(80, 80).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ color: '#b08a5c' })); G.scene.add(floor); { const b = G.phys.createRigidBody(G.R.RigidBodyDesc.fixed().setTranslation(0, -.5, 0)); G.phys.createCollider(G.R.ColliderDesc.cuboid(80, .5, 80), b); }
const paintMat = new T.MeshStandardMaterial({ vertexColors: true, roughness: .38, metalness: .25 });
const sheet = (w, h, f, color, nu = 24, nv = 12) => { const g = new T.PlaneGeometry(1, 1, nu, nv), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setXYZ(i, ...f(p.getX(i) + .5, p.getY(i) + .5)); g.computeVertexNormals(); const c = new T.Color(color), a = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) c.toArray(a, i * 3); g.setAttribute('color', new T.BufferAttribute(a, 3)); const m = new T.Mesh(g, paintMat); m.castShadow = true; return m; };
const zone = (m, z, paint = true) => { m.userData.zone = z; m.userData.paintable = paint; return m; };
G.defs.dummy = { kind: 'dummy', mass: 1000, tags: ['car'], parts: true, layer: 2, shape: [{ t: 'box', w: 1.6, h: 1.1, d: 4, at: [0, .75, 0] }], state: { dirt: .55, rust: .28, km: 0, faults: {} },
  model() {
    const g = new T.Group(), side = s => sheet(4, .8, (u, v) => [s * (.82 + .06 * Math.sin(v * 3)), .35 + v * .75, (s > 0 ? .5 - u : u - .5) * 4], '#2f6f73');
    g.add(zone(side(1), 'sideL'), zone(side(-1), 'sideR'), zone(sheet(1.5, 1.2, (u, v) => [(u - .5) * 1.6, 1.1 + .07 * Math.sin(u * 3.14), 2 - v * 1.2], '#2f6f73'), 'hood'), zone(new T.Mesh(new T.BoxGeometry(1.66, .4, .1).translate(0, .75, 2.02), new T.MeshStandardMaterial({ color: '#2f6f73' })), 'nose'));
    const eng = zone(new T.Mesh(new T.BoxGeometry(.8, .3, .5).translate(0, 1.25, -1), new T.MeshStandardMaterial({ color: '#444' })), 'engine', false), bat = zone(new T.Mesh(new T.BoxGeometry(.3, .3, .3).translate(.6, 1.25, -1), new T.MeshStandardMaterial({ color: '#833' })), 'battery', false); g.add(eng, bat); return g; } };
const car = P.spawn('dummy', { pos: [0, .1, 0] }), me = G.me; await wait(300); steps(30); await wait(200);
// stand somewhere and look at a point
const look = async (from, at) => { me.pos.set(...from); me.vel.set(0, 0, 0); me.body.setTranslation(me.pos, true); await raf(); await raf(); const d = V3(...at).sub(me.eye).normalize(); me.yaw = Math.atan2(d.x, d.z); me.pitch = -Math.asin(d.y); await raf(); await raf(); await raf(); };
const key = async (c, ms = 60) => { input.fake(c, true); await wait(ms); input.fake(c, false); await raf(); };
const give = async kind => { const o = P.spawn(kind, { pos: [me.eye.x, me.eye.y, me.eye.z] }); P.grab(me, o); await wait(150); return o; };
// the bench hand: go to rig coordinates by feeding mouse movement, at a human speed (units per second)
const job = () => G.work.job, U = 1 / (innerHeight * .5) * .85, grip = d => { if (d !== input.held('Mouse0')) input.fake('Mouse0', d); };
const hand = async (x, y, sp = 3.2) => { for (let i = 0; i < 400; i++) { const j = job(); if (!j || j.won) return; const h = j.h, dx = x - h.x, dy = y - h.y, l = Math.hypot(dx, dy); if (l < .012) return; const s = Math.min(l, sp / 60); input.dx += dx / l * s / U; input.dy -= dy / l * s / U; await raf(); } };
const circle = async (x, y, r, turns, dir = 1, sp = 5) => { const n = Math.ceil(Math.abs(turns) * 6.283 * r / sp * 60), a0 = Math.atan2(job().h.y - y, job().h.x - x); for (let i = 0; i <= n; i++) { const j = job(); if (!j || j.won) return; const a = a0 - dir * i / n * turns * 6.283; const tx = x + Math.cos(a) * r, ty = y + Math.sin(a) * r; input.dx += (tx - j.h.x) / U; input.dy -= (ty - j.h.y) / U; await raf(); } };
const scrub = async (x, y, w, test, sp = 7) => { let s = 1; for (let i = 0; i < 90 && job() && !job().won && test(); i++) { await hand(x + s * w, y + (i % 5 - 2) * w * .25, sp); s = -s; } };
const bench = async (f, held) => { car.state.faults[f] = .7; let q = null; const stop = P.on('repair', (c, id, v) => { q = [id, +v.toFixed(2)]; }); await look([1.6, .9, -1.2], [.5, 1.3, -1]); G.work.begin(car, f, null, { p: V3(.35, 1.32, -1) }); await wait(700); return { end: async () => { grip(false); for (let i = 0; i < 80 && job(); i++) await wait(50); stop(); return { repaired: q, left: car.state.faults[f] ?? null, stillOpen: !!job(), owner: input.owner }; } }; };
const seconds = t => +((performance.now() - t) / 1000).toFixed(1);
