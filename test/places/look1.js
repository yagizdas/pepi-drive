G.me.pos.set(0, 1, -60); const list = (window.LIST || ['filling', 'motel']); const res = {};
for (const [i, id] of list.entries()) { const p = G.places.show(id, 200 + i * 80, 1, 5); res[id] = [p.b.solids.length, p.b.doors.length, p.b.spots.length]; look(p, [6, 3, 24], [0, 2, -2]); await wait(500); await shot('a_' + id); }
return res;
