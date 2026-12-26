// The places that do something for you (art/services.js): one picture per angle. window.ONLY = ['casino'] looks at one of them
const CAMS = { casino: [['front', [7, 3.2, 14], [0, 2.4, -3]], ['in', [0, 1.75, -3.2], [-1, 1.2, -12]], ['slots', [0, 1.7, -4.5], [-7, 1.1, -8]], ['table', [6.6, 2, -4.6], [3.4, .9, -7.4]], ['bar', [4.5, 1.7, -8], [-1.5, 1.2, -12]], ['right', [-1, 1.8, -5], [7, 1, -10]], ['wheel', [2.9, 1.9, -6], [2.9, .95, -6.9]]],
  garage: [['front', [6, 3.4, 16], [0, 2, -4]], ['shop', [2.6, 1.7, -4], [2.4, 1.3, -12]], ['bay', [-3, 1.8, -4], [-5.4, 1, -12]], ['vends', [1.5, 1.7, -10.5], [7, 1.2, -7.5]], ['side', [-13, 2.4, 3], [-4, 1.4, -3]], ['wall', [-3.4, 2, -9.5], [-2.6, 1.8, -13]]],
  clinic: [['front', [6, 3, 13], [0, 2, -3]], ['in', [-1.1, 1.7, -3.6], [3.6, 1, -10]], ['beds', [5.6, 1.8, -4.6], [2.2, .8, -10]], ['desk', [-.6, 1.7, -4.2], [-5, .9, -10]]],
  ambulance: [['front', [5, 2.2, 12], [0, 1.2, 4]], ['back', [-7, 1.9, 5], [0, 1.2, 4]]] }, res = {};
day(window.HOUR || .42); clear(); document.querySelector('#hud')?.style.setProperty('visibility', 'hidden'); for (const t of window.ONLY || Object.keys(CAMS)) {
  const p = first(t, 500); await warp(p.z - 5, 1500); stand(p, 0, t === 'ambulance' ? 1 : 2); await wait(2200); G.places.now(); await wait(900); const q = G.places.live.get(p.id); res[t] = { km: round(p.z / 1000), solids: q.b.solids.length, has: q.ents.filter(e => e.serve).map(e => e.kind + (e.state.items ? ' ' + e.state.items.join() : '')).join(' | ') };
  for (const [n, a, b] of CAMS[t]) { look(q, a, b); await wait(300); await shot(t + '_' + n); } eyes();
}
return res;
