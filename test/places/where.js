// which regions come where: QUERY='?seed=7'
const o = []; let last = ''; for (let z = 0; z < 80000; z += 200) { const b = G.biome(z).id; if (b !== last) { o.push([z / 1000, b].join(' ')); last = b; } } return { o };
