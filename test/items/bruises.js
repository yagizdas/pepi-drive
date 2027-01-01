// The marks on your own arms: what leaves which, none for hunger, and gone when well again.   node test/fast.mjs test/items/bruises.js
const { G } = P, me = G.me, bad = [], ok = (n, v) => { if (!v) bad.push(n); }, t = ms => wait(ms), kinds = () => G.bruises.list.map(m => m.kind).join(''), sum = () => G.bruises.list.reduce((n, m) => n + m.n, 0);
G.mobs.auto = false; if (G.dev) G.dev.god = false; await t(300); me.hp = 100; await t(300); ok('none at first', !G.bruises.list.length);
const hit = async (n, w) => { me.safe = 0; P.emit('hurt', me, n, w); await t(120); };
await hit(8, 'hunger'); ok('hunger leaves none', !kinds()); await hit(12, 'mob'); ok('teeth', /1/.test(kinds())); await hit(10, 'crash'); ok('a bruise', /0/.test(kinds())); await hit(8, 'fire'); ok('a burn', /2/.test(kinds())); ok('as much as was lost ' + sum().toFixed(1), Math.abs(sum() - 30) < 2.5);
for (let i = 0; i < 9; i++) { await hit(5, i % 2 ? 'mob' : 'crash'); } ok('never more than eight', G.bruises.list.length <= 8); me.hp = 90; await t(300); ok('less with health', sum() <= 10.5); me.hp = 100; await t(4000); ok('gone when well', !G.bruises.list.length);
console.log(bad.length ? 'FAIL ' + bad.join(', ') : 'bruises ok'); return bad.length ? 0 : 1;
