// Helpers for tests in the whole game: go to a planned place, put a camera anywhere, walk with real keys.
const { G } = P, T = G.T, input = P.input; let cam = null; const V = (x, y, z) => new T.Vector3(x, y, z);
G.systems.push({ name: 'testcam', order: 200, frame() { if (!cam) return; G.camera.position.copy(cam.p()); G.camera.lookAt(cam.t()); } });
const at = (p, x, y, z) => V(p.x + x * p.cos + z * p.sin - G.origin.x, p.y + y, p.z - x * p.sin + z * p.cos - G.origin.z);
const look = (p, a, b) => { cam = { p: () => at(p, ...a), t: () => at(p, ...b) }; }, eyes = () => { cam = null; };
const day = d => G.setDay?.(d), clear = () => { for (const k of ['rain', 'dust', 'fog', 'snow', 'hail', 'heat']) G.weather[k] = 0; };
const warp = async (z, ms = 500) => { G.warp(z / 1000); await wait(ms); }, stand = (p, x, z, face) => { const v = at(p, x, 0, z); v.y = G.height(v.x + G.origin.x, v.z + G.origin.z) + .9; G.me.pos.copy(v); G.me.vel.set(0, 0, 0); if (face) { const w = at(p, ...face).sub(v); G.me.yaw = Math.atan2(w.x, w.z); G.me.pitch = 0; } };
const first = (type, from = 0) => { for (let z = from; z < 400000; z += 20000) { const p = G.places.plan(z, z + 20000).find(p => p.type === type); if (p) return p; } };
const press = (code, down) => dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code, bubbles: true }));
const round = v => Math.round(v * 100) / 100;
if (!window.EDGE) G.edge = { z: 1e9, speed: 0, past: z => z - 1e9 };        // the whole world is made, unless a test is about the edge
