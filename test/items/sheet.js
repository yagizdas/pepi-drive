// contact sheets of every item, 32 to a page: MODS=items node test/shot.mjs test/items/sheet.js out
const { G } = P, T = G.T; G.paused = true; for (const s of G.systems) if (s.name === 'player' || s.name === 'itemHands') s.frame = null; document.querySelectorAll('body > *:not(canvas)').forEach(e => e.style.display = 'none');
G.scene.background = new T.Color('#8f8a80'); G.scene.add(new T.HemisphereLight('#fff4e0', '#5a5148', 1.6)); const sun = new T.DirectionalLight('#ffe9c8', 2.6); sun.position.set(3, 6, 5); G.scene.add(sun);
const kinds = Object.keys(G.defs).filter(k => G.defs[k].mine), W = 8, H = 4, N = W * H; let page = 0; const info = { count: kinds.length, tris: {}, draws: {} };
const lab = document.createElement('div'); lab.style.cssText = 'position:fixed;inset:0;font:12px monospace;color:#111;z-index:99'; document.body.append(lab);
for (let i = 0; i < kinds.length; i += N) {
  const list = kinds.slice(i, i + N), ents = []; lab.innerHTML = '';
  list.forEach((k, j) => { const e = P.spawn(k, { pos: [0, 50, 0] }); if (e.body) { G.phys.removeRigidBody(e.body); e.body = null; } const b = new T.Box3().setFromObject(e.mesh), s = b.getSize(new T.Vector3()), c = b.getCenter(new T.Vector3()).sub(e.mesh.position), g = new T.Group(), m = 1.5 / Math.max(s.x, s.y, s.z); G.scene.add(g); g.add(e.mesh); e.mesh.position.copy(c).negate(); g.scale.setScalar(m); g.rotation.set(.42, -.55 + (e.def.round ? -.6 : 0) + (e.def.melee ? .5 : 0), 0); g.position.set((j % W - W / 2 + .5) * 2, (H / 2 - .5 - Math.floor(j / W)) * 2, 0); ents.push([e, g]); let n = 0, dr = 0; e.mesh.traverse(o => { if (o.geometry) { dr++; n += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; } }); info.tris[k] = n | 0; if (dr > 1) info.draws[k] = dr;
    const d = document.createElement('div'); d.textContent = k; d.style.cssText = `position:absolute;left:${(j % W) * 12.5}%;top:${Math.floor(j / W) * 25 + 22.5}%;width:12.5%;text-align:center`; lab.append(d); });
  G.camera.position.set(0, 0, 23); G.camera.quaternion.identity(); G.camera.aspect = 1280 / 720; G.camera.fov = 20; G.camera.updateProjectionMatrix(); await wait(150); await shot('sheet' + page++); for (const [e, g] of ents) { G.scene.add(e.mesh); P.remove(e); g.removeFromParent(); }
}
return info;
