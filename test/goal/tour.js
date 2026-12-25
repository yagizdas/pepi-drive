// one or more pictures of every milestone
const settle = async (ms = 1300) => { await wait(ms); }, ents = k => [...G.ents.values()].filter(e => e.kind === k), A = z => z + G.origin.z;
go(.018, 1); look(.25, -.02); await settle(); await shot('00-start');
go(.99, 1.5); look(-.55, 0); await settle(); await shot('01-post1');
go(5.2, 0); await settle(); for (let k = 5; k < 12 && !ents('paintDrum').length; k += .2) { go(k, 0); await wait(350); } let d = ents('paintDrum')[0]; if (d) { cam(d.p.x * .2, 1.6, A(d.p.z) - 6, d.p.x, .4, A(d.p.z) + 1); await settle(500); await shot('05-drums'); } cam();
for (let k = 15; k < 24 && !ents('paintDrum').some(e => A(e.p.z) > 15000); k += .2) { go(k, 0); await wait(350); } d = ents('paintDrum').find(e => A(e.p.z) > 15000); if (d) { cam(d.p.x * .2, 1.6, A(d.p.z) - 5, d.p.x, .4, A(d.p.z) + 1); await settle(500); await shot('15-drums'); } cam();
go(15.99, 0); look(-.42, 0); await settle(); await shot('15-post');
go(29.985, 1.5); look(-.1, -.02); await settle(); await shot('30-liner'); cam(2.2, 1.7, 30001.8, 0, .7, 30000.4); await settle(900); await shot('30-liner-close'); cam(-2.6, 1.1, 29997.8, 0, .7, 30000.4); await settle(600); await shot('30-liner-back'); sky(1); await wait(500); cam(2.2, 1.7, 30002.8, 0, .7, 30000.4); await wait(400); await shot('30-liner-night'); sky(0); cam();
for (let k = 50; k < 56 && !ents('cone').length; k += .15) { go(k, 0); await wait(350); } d = ents('cone')[0]; if (d) { cam(d.p.x * .1, 1.6, A(d.p.z) - 5, d.p.x * .6, .2, A(d.p.z) + 10); await settle(500); await shot('50-cones'); } cam();
for (let k = 52; k < 62 && !ents('paintDrum').some(e => e.state.paint && A(e.p.z) > 50000); k += .2) { go(k, 0); await wait(350); } d = ents('paintDrum').find(e => e.state.paint); if (d) { cam(d.p.x * .5, 1.9, A(d.p.z) - 2, d.p.x, .5, A(d.p.z)); await settle(500); await shot('50-paint'); } cam();
go(91.985, 1.4); look(-.1, -.12); await settle(4000); await shot('90-number');
go(98.5, 1.3); look(-.12, -.18); await settle(); await shot('98-string'); cam(1.4, .5, 98500, -.1, .1, 98504); await settle(400); await shot('98-string-low'); cam();
go(100.09, 0); look(0, 0); await settle(900); await shot('100-beyond');
