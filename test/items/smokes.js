// Cigarettes: one lies at the first car, a click lights one, it goes on burning with empty hands and at the wheel, a second click ends it, an empty packet gives none.   node test/fast.mjs test/items/smokes.js
const { G } = P, me = G.me, bad = [], ok = (n, v) => { if (!v) bad.push(n); }, use = e => e.def.act(e, 'smoke', me); G.mobs.auto = false; await wait(300);
const e = P.spawn('cigpack', { pos: me.pos.toArray() }); P.grab(me, e); await wait(300); const n = e.state.left, acts = () => e.def.uses(e, me).map(a => a.text).join();
ok('offers a light', /Light/.test(acts())); use(e); ok('one less', e.state.left === n - 1); ok('lit', G.smokes.left(me) === 1); ok('offers to throw it away', /Throw/.test(acts())); const rest = me.needs?.rest;
P.drop(me); await wait(20000); const l = G.smokes.left(me); ok('burns with empty hands ' + l, l < .95 && l > .7);
use(e); ok('thrown away', G.smokes.left(me) === 0 && e.state.left === n - 1); while (e.state.left > 0) { use(e); use(e); } use(e); ok('an empty packet gives none', G.smokes.left(me) === 0 && !acts()); ok('looks empty', e.state.used === 1);
e.state.left = 1; use(e); G.pockets.bag(me).state.cig = G.pockets.bag(me).cigNow = .02; await wait(6000); ok('goes out by itself', G.smokes.left(me) === 0);
console.log(bad.length ? 'FAIL ' + bad.join(', ') : 'smokes ok'); return bad.length ? 0 : 1;
