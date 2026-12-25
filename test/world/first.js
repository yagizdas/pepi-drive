await wait(1500); const { G } = P, s = G.worldStats, o = {};
await shot('first'); G.me.yaw = .5; G.me.pitch = -.02; await wait(300); await shot('side'); G.me.yaw = 0; G.me.pitch = .5; await wait(200); await shot('down');
o.ms = s.ms.map(v => +v.toFixed(1)); o.y = G.height(3, 0); o.info = G.renderer.info.render; o.biomes = [0, 6000, 12000, 20000, 30000, 40000, 50000, 60000].map(z => G.biome(z)); o.pos = G.me.pos; return o;
