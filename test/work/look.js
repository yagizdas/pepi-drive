// every rig once, untouched
const out = {}; for (const f of Object.keys(G.work.GAMES)) { const id = f === 'puncture' ? 'puncture:wheelFL' : f; const b = await bench(id); await wait(400); await shot('rig-' + f); await key('KeyE'); await wait(500); out[f] = !job(); }
return out;
