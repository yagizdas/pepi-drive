// node test/net/pings.mjs [outdir]   Six people on a trip: the Esc screen of everybody shows who is there and how long their way to the host is, and all six stand on the main screen.
import { lab, wait, until } from './lib.mjs';
const L = await lab({ out: process.argv[2], mods: 'all', toys: false }), { ok } = L, ev = (p, f, ...a) => p.evaluate(f, ...a), host = await L.page('host', '?bus&classic&menu&seed=7');
await ev(host, () => { PEPI.G.mobs.auto = false; }); ok('alone there is no list', await ev(host, () => { document.body.classList.remove('playing'); return document.querySelector('#menu .pings').hidden; }));
await ev(host, () => PEPI.G.net.open()); await until(host, () => PEPI.G.net.ready, 15000); const code = await ev(host, () => PEPI.G.net.code), g = [];
for (let n = 2; n <= 6; n++) { g.push(await L.page('g' + n, '?bus&classic&menu&t=' + n + '#' + code)); await until(host, n => PEPI.G.players.size === n, 15000, n); }
// one of them is far away: their answers come 300 ms late
await ev(g[1], () => { const l = PEPI.G.net.link, s = l.send; l.send = m => m?.t === 'q' ? setTimeout(() => s.call(l, m), 300) : s.call(l, m); });
const list = p => ev(p, () => { document.body.classList.remove('playing'); PEPI.G.menu.page('main'); return [...document.querySelectorAll('#menu .pings div')].map(d => [d.children[1].textContent, d.children[2].textContent, d.children[2].className]); }), all = [host, ...g];
for (const p of all) await list(p); await wait(16000);
const l = await Promise.all(all.map(list)); console.log(JSON.stringify(l[0]), '\n', JSON.stringify(l[2]), '\n', JSON.stringify(l[5]));
ok('everybody sees six people', l.every(r => r.length === 6)); ok('the first is the host', l.every(r => r[0][1] === 'Host')); ok('everybody finds themselves', l.every((r, i) => r.filter(x => /\(you\)/.test(x[0])).length === 1 && /\(you\)/.test(r[i][0])));
ok('all the others have a ping', l.every(r => r.slice(1).every(x => /^\d+ ms$/.test(x[1])))); ok('the far one is marked for the host and the other guests', [0, 1, 3, 4, 5].every(i => l[i][2][2] === 'bad' && parseInt(l[i][2][1]) >= 250), l.map(r => r[2][1]).join());
ok('all six stand on the main screen', await ev(host, () => PEPI.G.lobby.on && PEPI.G.lobby.crew.size === 6)); await L.shot(host, 'pings-front');
await ev(host, () => PEPI.G.menu.page('friends')); await wait(400); ok('the friends page shows them too', await ev(host, () => [...document.querySelectorAll('#room .crew em')].map(e => e.textContent).filter(t => t === 'Host' || / ms$/.test(t)).length) === 6); await L.shot(host, 'pings-friends');
await ev(g[4], () => PEPI.G.menu.page('main')); await wait(300); await L.shot(g[4], 'pings-guest');
await g[4].close(); await until(host, () => PEPI.G.players.size === 5, 15000); ok('who leaves is gone from the list', (await list(host)).length === 5);
await L.done();
