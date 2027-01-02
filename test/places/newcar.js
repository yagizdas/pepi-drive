// The first car of a new model on the trip still stands there, the same model, when the players drive on and come back.
//   node test/fast.mjs test/places/newcar.js
const { G } = window.PEPI, me = G.me; G.mobs.auto = false; if (G.surprises) G.surprises.off = true; G.dev.god = true; await wait(2500); G.edge = { z: 1e9, speed: 0, past: z => z - 1e9 };
const go = async z => { const x = G.roadX(z); G.warp(z / 1000); me.pos.set(x - G.origin.x, G.height(x, z) + 1.2, z - G.origin.z); me.body.setTranslation(me.pos, true); await wait(1500); for (let i = 0; i < 6; i++) { G.places.now(); await wait(300); } };
const cars = p => [...G.ents.values()].filter(e => typeof e.state.at === 'string' && e.state.at.startsWith(p.id + '/c') && e.state.body).map(e => e.state.at.split('/').pop() + ':' + e.state.body).sort().join(), met = () => Object.keys(G.save.met || {}).length;
// also one that something has bumped into since: it no longer says where it is from, but it stands there
const there = (p, l) => l.split(',').every(c => [...G.ents.values()].some(e => e.def.parts && !e.gone && e.state.body === c.split(':')[1] && Math.hypot(e.p.x + G.origin.x - p.x, e.p.z + G.origin.z - p.z) < 40));
let seen = 0; for (const p of G.places.plan(4000, 90000)) { if (p.kind === 'event' || p.kind === 'depot') continue; const before = met(); await go(p.z); const a = cars(p); if (met() === before || !a) continue; seen++; await go(p.z + 1500); await go(p.z); const b = cars(p); if (a !== b && !there(p, a)) console.error(`${p.type} at km ${(p.z / 1000).toFixed(1)}: ${a} became ${b || 'nothing'}`); if (seen > 1) break; }
if (!seen) console.error('no new model was met'); return { seen };
