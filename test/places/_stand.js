// Stand-ins so places can be looked at alone: ground, sky, sun, a torch, loot and a camera you can put anywhere.
const { G } = P, T = G.T, R = G.R, W = !!G.weather?.kind; let cam = null, torch = null;
const amb = new T.HemisphereLight('#cfe0ee', '#a58a66', 2.1), sun = new T.DirectionalLight('#fff0d6', 3.2);
if (!W) {
  G.roadW ??= 8; const flat = (x, z) => 0; G.height = (x, z) => 0; G.scene.background = new T.Color('#c9d3cf'); G.scene.fog = new T.Fog('#c9d3cf', 200, 1400); G.scene.add(amb, sun, sun.target); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 200 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .04;
  const g = new T.Mesh(new T.PlaneGeometry(6000, 6000).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ color: '#b98d5c', roughness: 1 })); g.receiveShadow = true; const road = new T.Mesh(new T.PlaneGeometry(8, 6000).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ color: '#4c4745', roughness: 1, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4 })); road.position.y = .01; road.receiveShadow = true; G.scene.add(g, road);
  G.phys.createCollider(R.ColliderDesc.cuboid(4000, 1, 4000).setTranslation(0, -1, 0).setCollisionGroups(((1 << 16) | 0xffff) >>> 0));
}
torch = new T.SpotLight('#fff3d8', 0, 40, .5, .5, 1.4); G.scene.add(torch, torch.target);
const night = n => { G.weather.night = n; amb.intensity = 2.1 * (1 - n * .94); sun.intensity = 3.2 * (1 - n * .985); if (!W) { const c = new T.Color('#c9d3cf').lerp(new T.Color('#0b0f1c'), n); G.scene.background = c; G.scene.fog.color = c; } };
if (!G.loot) { const col = { fuel: '#e33', food: '#7c3', drink: '#3bd', parts: '#889', tools: '#fa0', rare: '#f0f', round: '#222' }; for (const k of ['stand']) P.G.defs[k] = { kind: k, mass: 1, tags: [], shape: [{ w: .22, h: .22, d: .22 }], model: e => new T.Mesh(new T.BoxGeometry(.22, .22, .22), new T.MeshStandardMaterial({ color: col[e.state.t] || '#fff' })) }; G.loot = (t, p) => P.spawn('stand', { pos: [p[0], p[1] + .1, p[2]], state: { t } }); }
P.G.systems.push({ name: 'cam', order: 200, frame() { if (cam) { G.camera.position.copy(cam.p); G.camera.lookAt(cam.t); } torch.position.copy(G.camera.position); G.camera.getWorldDirection(torch.target.position); torch.target.position.add(torch.position); } });
const at = (p, x, y, z) => new T.Vector3(p.x + x * p.cos + z * p.sin - G.origin.x, p.y + y, p.z - x * p.sin + z * p.cos - G.origin.z);
const look = (p, a, b) => { cam = { p: at(p, ...a), t: at(p, ...b) }; if (!W) { sun.target.position.copy(cam.t); sun.position.copy(cam.t).add(new T.Vector3(-30 * p.side - 14, 46, 26)); } };
const light = k => { torch.intensity = k; }; const frames = n => wait(n * 17);
