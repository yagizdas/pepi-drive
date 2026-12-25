import * as T from 'three';
import * as A from '../../src/art/cars.js';
const canvas = document.getElementById('c'), W = 1680, H = 1050, R = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.ACESFilmicToneMapping; R.autoClear = false;
const tris = o => { let n = 0; o.traverse(m => { if (m.isMesh) n += (m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count) / 3; }); return Math.round(n); }, calls = o => { let n = 0; o.traverse(m => { if (m.isMesh) n++; }); return n; };
export function stage() {
  const s = new T.Scene(); s.background = new T.Color('#c9b391'); s.add(new T.HemisphereLight('#dfe8f0', '#a5825c', 1.6)); const sun = new T.DirectionalLight('#fff0d8', 3); sun.position.set(5, 9, 6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .02; Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 30 }); s.add(sun);
  const g = new T.Mesh(new T.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ color: '#b08d63', roughness: 1 })); g.receiveShadow = true; s.add(g); s.floor = g; s.sun = sun; return s;
}
const cam = new T.PerspectiveCamera(40, 1, .03, 100);
function view(s, x, y, w, h, eye, to, fov = 40) { cam.fov = fov; cam.aspect = w / h; cam.updateProjectionMatrix(); cam.position.set(...eye); cam.lookAt(...to); R.setViewport(x, y, w, h); R.setScissor(x, y, w, h); R.setScissorTest(true); R.clear(); R.render(s, cam); }
const sheets = {};
function contact(name, list, cols = 6, dist = 1) {                   // [[label, object], ...]
  const s = stage(), rows = Math.ceil(list.length / cols), cw = Math.floor(W / cols), ch = Math.floor(H / rows); R.setClearColor('#222'); R.setScissorTest(false); R.clear(); const info = {};
  list.forEach(([label, o], i) => { s.add(o); o.updateWorldMatrix(true, true); const b = new T.Box3().setFromObject(o), c = b.getCenter(new T.Vector3()), z = b.getSize(new T.Vector3()).length() * dist; s.floor.position.y = b.min.y - .002; s.sun.position.set(c.x + 3, c.y + 6, c.z + 4); s.sun.target.position.copy(c); s.sun.target.updateMatrixWorld(); const d = sheets[name + ':dir'] || [.9, .62, .95], v = o.userData.view || d; const l = Math.hypot(...v); view(s, (i % cols) * cw, H - (Math.floor(i / cols) + 1) * ch, cw - 2, ch - 2, [c.x + v[0] / l * z * 1.55, c.y + v[1] / l * z * 1.55, c.z + v[2] / l * z * 1.55], c.toArray(), 38); s.remove(o); info[label] = tris(o); });
  label(list.map(l => l[0]), cols, rows); return info;
}
function label(names, cols, rows) { document.querySelectorAll('i').forEach(e => e.remove()); names.forEach((n, i) => { const e = document.createElement('i'); e.textContent = n; e.style.cssText = `position:absolute;left:${(i % cols) * Math.floor(W / cols) + 6}px;top:${Math.floor(i / cols) * Math.floor(H / rows) + 4}px;font:600 14px monospace;color:#201810`; document.body.append(e); }); }
window.ART = { A, T, R, stage, view, contact, tris, calls, label, jobs: () => [], draw: () => null };
import('./jobs.js').catch(() => {});
