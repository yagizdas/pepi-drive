go(99.985, 0); look(0, 0); await wait(2500); const pv = () => G.goal.paver, z = pv().state.z;
cam(-7, 2.4, z - 16, 0, 3.0, z); await shot('rear'); cam(0, 1.7, z - 30, 0, 3, z); await shot('driver'); cam(9, 3, z + 13, 0, 2.4, z); await shot('front');
sky(1, .15); await wait(900); cam(-7, 2.4, z - 16, 0, 3.0, z); await shot('rear-night'); cam(9, 3, z + 13, 0, 2.4, z); await shot('front-night'); cam(0, 1.7, z - 60, 0, 3, z); await shot('driver-night');
for (const [d, n] of [[500, 'n500'], [1500, 'n1500']]) { cam(0, 1.7, z - d, 0, 3, z); await wait(600); await shot(n); } sky(0); for (const [d, n] of [[250, 'd250'], [500, 'd500'], [1500, 'd1500']]) { cam(0, 1.7, z - d, 0, 3, z); await wait(500); await shot(n); }
