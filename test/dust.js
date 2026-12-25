// Left click pulls a dirty car, only the middle button (or Z) draws in its dust.   node test/shot.mjs test/dust.js outdir
const { G, input } = P, T = G.T, me = G.me, out = {}; await wait(1200); const car = [...G.ents.values()].find(e => e.state.starter), box = new T.Box3().setFromObject(car.mesh);
me.pos.set((box.min.x + box.max.x) / 2, me.pos.y, box.min.z - 1); me.vel.set(0, 0, 0); me.yaw = 0; me.pitch = .15; await wait(700); out.hint = document.getElementById('hints').innerText.replace(/\s+/g, ' ').trim(); await shot('dust-hint');
const tryKey = async k => { input.fake(k, true); await wait(350); const r = { tug: !!me.tug, draws: input.owner === 'care' }; for (let i = 0; i < 20; i++) { input.dx += 6; input.dy += i % 2 ? 9 : -9; await wait(16); } if (r.draws) await shot('dust-' + k); input.fake(k, false); await wait(250); r.after = { tug: !!me.tug, owner: input.owner }; return r; };
for (const k of ['Mouse0', 'Mouse1', 'KeyZ']) out[k] = await tryKey(k); return out;
