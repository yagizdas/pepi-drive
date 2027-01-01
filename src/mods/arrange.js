// The editor for buildings (user, 2 January 2027: "not while on the game, but select the houses and edit them"). Only on the page that `npm run edit` opens (tools/edit.mjs): a button on the main screen leads to ?studio=<kind of place>, where one place
// stands alone: no menu, no trip, a camera that flies and the mouse free. It writes src/art/arranged.json, the rules are in art/arranged.js. Players never have any of this.
// Every change is a new list: commit(list) sends the difference to tools/edit.mjs and builds the place again, so what stands there is what players get. While something is dragged only its picture moves.
//   G.arrange   { open(kind, version), place, list, pick(x, y), select(piece), remove(all), move(by, turn), add(what), undo(), put(c) back, cam, saved() }     also for tests
import * as T from 'three';
import { G, on, system, remove, ray, place } from '../core.js';
import { stand } from '../player.js';
import { clamp } from '../lib.js';
import { PLACES, nameOf } from '../words.js';
import { REAL } from '../art/real.js'; import { SIZE } from '../art/models.js';
import { CUTS, pieces } from '../art/arranged.js';

const E = globalThis.PEPI_ARRANGE, STUDIO = E && new URLSearchParams(location.search).get('studio'), el = (tag, o = {}, ...c) => { const n = Object.assign(document.createElement(tag), o); n.append(...c); return n; }, btn = (textContent, onclick, o) => el('button', { type: 'button', textContent, onclick, ...o });
if (E) document.head.append(el('style', { textContent: `.arr,.arr *{box-sizing:border-box;text-transform:none;letter-spacing:0}.arr{position:fixed;z-index:90;font:500 14px/1.4 system-ui,sans-serif;color:#f6e6c8}.arr button,.arr input,.arr select{min-height:32px;padding:0 11px;border:0;border-radius:7px;background:#f6e6c820;color:inherit;font:inherit;cursor:pointer}.arr button:hover{background:#f6e6c83c}.arr button:focus-visible,.arr input:focus-visible{outline:2px solid #ff9a3c;outline-offset:1px}.arr button:disabled{opacity:.4;cursor:default}.arr input{width:100%;background:#f6e6c8;color:#2a201b;cursor:text}.arr .hot{background:#ff9a3c;color:#2a201b;font-weight:700}.arr .hot:hover{background:#ffb469}
#arrgo{right:24px;top:24px}#arrgo button{min-height:46px;padding:0 20px;font-size:17px}.playing #arrgo{display:none}body.studio>*:not(canvas):not(.arr):not(script):not(style){display:none!important}#arrl,#arrr{top:0;bottom:0;width:270px;padding:14px;background:#1d1714f2;display:flex;flex-direction:column;gap:9px}#arrl{left:0}#arrr{right:0}.arr h2{margin:4px 0 0;font-size:15px;color:#ffb469}.arr p{margin:0;color:#f6e6c8b8;font-size:13px}.arr .list{flex:1 1 0;min-height:70px;overflow:auto;display:flex;flex-direction:column;gap:3px;scrollbar-width:thin;scrollbar-color:#f6e6c855 transparent}.arr .list button{flex:none;text-align:left;background:none}.arr .list button:hover{background:#f6e6c820}.arr .list button[aria-pressed=true]{background:#f6e6c8;color:#2a201b}.arr .list div{display:flex;gap:6px;align-items:center;justify-content:space-between;padding:3px 0;border-bottom:1px solid #f6e6c81c}.arr .row{display:flex;flex-wrap:wrap;gap:6px}.arr .row button{flex:1 1 auto}
#arrb{left:290px;right:290px;bottom:12px;text-align:center;pointer-events:none}#arrb p{display:inline-block;padding:6px 12px;border-radius:8px;background:#1d1714c8;color:#f6e6c8}` }));

if (E && !STUDIO) { const go = el('div', { id: 'arrgo', className: 'arr' }, btn('Edit buildings', () => { location.href = '?studio=motel&seed=7'; }, { className: 'hot' })); document.body.append(go); }
if (STUDIO) {
  document.body.classList.add('studio'); G.starterCar = false;
  const words = s => s.replace(/^place_/, '').replace(/_?\d+$/, '').replace(/_/g, ' ').replace(/([a-z])([A-Z])/g, '$1 $2').toLowerCase(), cap = s => s[0].toUpperCase() + s.slice(1), called = k => PLACES[k] || cap(words(k)), house = k => { const n = called(k); return KINDS0().some(o => o !== k && called(o) === n) ? `${n} (${words(k)})` : n; }, KINDS0 = () => Object.keys({ ...G.places.BUILDINGS, ...G.places.SERVICES, ...G.places.YARDS, ...G.places.EVENTS });
  const nice = what => { const i = what.indexOf(':'), k = what.slice(0, i), n = what.slice(i + 1); return k === 'sign' ? n === 'picture' ? 'Drawn sign' : `Sign "${n}"` : cap(nameOf(k === 'prop' || k === 'thing' ? 'place_' + n : n) || words(n)); };
  const canvas = document.querySelector('canvas'), old = [], r3 = n => +n.toFixed(3), V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0), idOf = c => [c.in, c.what, c.add ? 'new' : '', c.all ? 'all' : c.at.join()].join('|');
  let kind = '', version = 5, P = null, parts = [], sel = null, drag = null, building = false, made = new Set(), waiting = 0, failed = '', home = 3000;
  const frame = new T.LineSegments(new T.EdgesGeometry(new T.BoxGeometry(1, 1, 1)), new T.LineBasicMaterial({ color: '#ff9a3c', depthTest: false, transparent: true })); Object.assign(frame, { matrixAutoUpdate: false, renderOrder: 999, visible: false, frustumCulled: false });

  /* ---------- one place, alone. It is taken down and built again after every change ---------- */
  on('spawn', e => { if (building) made.add(e); });
  function down() { if (!P) return; G.places.shut(P, true); for (const e of [...G.ents.values()]) if (made.has(e) || typeof e.state.at === 'string' && (e.state.at === P.id || e.state.at.startsWith(P.id + '/'))) remove(e); made.clear(); for (const k of ['places', 'broken']) delete G.save?.[k]?.[P.id]; for (const f of [P.flat, P.pit]) { const i = f ? G.flat.indexOf(f) : -1; if (i >= 0) G.flat.splice(i, 1); } P = null; }
  function up() { down(); building = true; try { P = G.places.show(kind, home, 1, version); } finally { building = false; } parts = pieces(P.b).filter(x => !x.d.cut); P.root.updateMatrixWorld(true); }
  function open(k, n = 5) { const fresh = k !== kind; kind = k; version = n; sel = drag = null; up(); if (fresh) front(); history.replaceState(null, '', `?studio=${k}&seed=7&v=${n}`); paint(); }
  const ents = () => { const m = new Map(); for (const e of G.ents.values()) if (typeof e.state.at === 'string' && !e.gone) m.set(e.state.k ? e.state.at + '/' + e.state.k : e.state.at, e); return m; };
  const count = what => { const o = P.b; return pieces(o).filter(x => x.what === what && !x.d.added).length; }, origin = x => x.d.from || V().setFromMatrixPosition(x.m).toArray();

  /* ---------- the camera ---------- */
  const cam = { p: V(), yaw: 0, pitch: 0 }, keys = new Set(), look = V(); const aimed = () => look.set(Math.sin(cam.yaw) * Math.cos(cam.pitch), Math.sin(cam.pitch), Math.cos(cam.yaw) * Math.cos(cam.pitch));
  function front() { const o = P.root.position, r = clamp((P.def.r || 8) * 1.1, 7, 26); cam.p.copy(V(r * .45, r * .55 + 1, r).applyAxisAngle(UP, P.yaw)).add(o); const d = V().copy(o).setY(o.y + 1.2).sub(cam.p).normalize(); cam.yaw = Math.atan2(d.x, d.z); cam.pitch = Math.asin(d.y); }
  const shot = (x, y) => { const d = V(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2, .5).unproject(G.camera).sub(G.camera.position).normalize(); return new T.Ray(G.camera.position.clone(), d); };

  /* ---------- what is under the mouse ---------- */
  const where = (x, all = ents()) => { if (!x.key) return { box: x.box, m: P.root.matrixWorld.clone().multiply(x.m) }; const e = all.get(P.id + '/' + x.key); return e && !e.mount ? { e, box: G.hands.boxOf(e), m: new T.Matrix4().compose(e.p, e.q, V(1, 1, 1)) } : null; };
  function pick(x, y) { const R = shot(x, y), wall = ray(R.origin, R.direction, 200, 0xffff, G.me)?.d ?? 200, L = new T.Ray(), I = new T.Matrix4(), h = V(), all = ents(); let best = null, bd = wall + .05; for (const x of parts) { const w = where(x, all); if (!w) continue; L.copy(R).applyMatrix4(I.copy(w.m).invert()); if (w.box.containsPoint(L.origin) || !L.intersectBox(w.box, h)) continue; const d = h.applyMatrix4(w.m).distanceTo(R.origin); if (d < bd) { bd = d; best = x; } } return best; }
  const select = x => { sel = x; paint(); return x; };

  /* ---------- changing it ---------- */
  
  let line = Promise.resolve(); function send(o) { waiting++; status(); line = line.then(async () => { const r = await fetch('arrange', { method: 'POST', headers: { 'content-type': 'application/json', 'x-arrange': E.token }, body: JSON.stringify(o) }); if (!r.ok) throw new Error(await r.text()); }).catch(e => { console.warn('[arrange]', e); failed = 'NOT SAVED. Is the window of "npm run edit" still open? Close nothing here, start it again and reload.'; }).finally(() => { waiting--; status(); }); }
  function commit(next, keep = true) {
    const was = new Map(CUTS.map(c => [idOf(c), c])), will = new Map(next.map(c => [idOf(c), c])); if (keep) { old.push([...CUTS]); if (old.length > 200) old.shift(); }
    for (const [k, c] of was) if (!will.has(k)) send({ drop: c }); for (const [k, c] of will) if (JSON.stringify(was.get(k)) !== JSON.stringify(c)) send({ add: c }); CUTS.splice(0, CUTS.length, ...will.values()); sel = drag = null; up(); paint();
  }
  const entry = x => ({ in: kind, what: x.what, at: origin(x).map(r3), ...(count(x.what) === 1 && { only: 1 }) }), others = c => CUTS.filter(o => idOf(o) !== idOf(c));
  function drop(all) { const x = sel; if (!x) return; if (all) return commit([...CUTS.filter(c => !(c.in === kind && c.what === x.what)), { in: kind, what: x.what, all: 1 }]); if (x.d.added) return commit(CUTS.filter(c => c !== x.d.added)); const c = entry(x); commit([...others(c), c]); }
  function move(by, turn = 0) {
    const x = sel; if (!x) return; const o = V().setFromMatrixPosition(x.m), A = x.d.added; let c; if (A) c = { ...A, at: [A.at[0] + by[0], A.at[1] + by[1], A.at[2] + by[2]].map(r3), turn: r3((A.turn || 0) + turn) }; else { const f = origin(x), t = r3((x.d.turned || 0) + turn); c = { ...entry(x), by: [o.x + by[0] - f[0], o.y + by[1] - f[1], o.z + by[2] - f[2]].map(r3), ...(t && { turn: t }) }; }
    const to = o.add(V(...by)); commit([...(A ? CUTS.filter(q => q !== A) : others(c)), c]); let best = null, bd = .2; for (const y of parts) if (y.what === x.what) { const d = V().setFromMatrixPosition(y.m).distanceTo(to); if (d < bd) { bd = d; best = y; } } select(best);
  }
  function add(what) { const R = shot(innerWidth / 2, innerHeight / 2), h = ray(R.origin, R.direction, 14, 0xffff, G.me), u = h ? h.p.clone() : R.at(4, V()), flat = what.startsWith('model:') && h && Math.abs(h.n.y) < .5; if (!h || !flat && h.n.y < .5) { if (h) u.addScaledVector(h.n, .5); const g = ray(u, V(0, -1, 0), 20, 0xffff, G.me); if (g) u.y = g.p.y; }      // on a wall, if one looks at a wall
    const turn = Math.atan2(flat ? h.n.x : -R.direction.x, flat ? h.n.z : -R.direction.z) - P.yaw, room = !!ray(u.clone().add(V(0, .3, 0)), UP, 9, 0xffff, G.me); u.applyMatrix4(P.root.matrixWorld.clone().invert()); const c = { in: kind, what, at: u.toArray().map(r3), add: 1, turn: r3(turn), ...(room && { room: 1 }) }; commit([...CUTS, c]); select(parts.find(x => x.d.added && idOf(x.d.added) === idOf(c))); return c; }
  const undo = () => { const l = old.pop(); if (l) commit(l, false); }, put = c => commit(CUTS.filter(o => o !== c));
  // while the mouse holds it: only what one sees moves, in the frame of the place
  function preview(by, turn = 0) {
    const x = sel, o = V().setFromMatrixPosition(x.m), D = new T.Matrix4().makeTranslation(o.x + by.x, o.y + by.y, o.z + by.z).multiply(new T.Matrix4().makeRotationY(turn)).multiply(new T.Matrix4().makeTranslation(-o.x, -o.y, -o.z)), w = where(x); drag.D = D;
    if (w?.e) { const e = w.e, W = P.root.matrixWorld, M = (drag.m0 ||= w.m.clone()).clone().premultiply(W.clone().invert()).premultiply(D).premultiply(W), p = V(), q = new T.Quaternion(); M.decompose(p, q, V()); e.body?.setEnabled(false); place(e, p, q); return; }
    const a = V(); for (const r of x.d.shown || []) { const [m, at, n] = r, A = m.geometry.attributes.position, s = r.was ||= A.array.slice(at * 3, (at + n) * 3); for (let i = 0; i < n; i++) { a.fromArray(s, i * 3).applyMatrix4(D); A.setXYZ(at + i, a.x, a.y, a.z); } A.needsUpdate = true; }
  }

  /* ---------- mouse and keys: the game itself hears nothing ---------- */
  const typing = e => /^(INPUT|TEXTAREA|SELECT)$/.test(e.target?.tagName || ''), hush = e => e.stopImmediatePropagation(); let turning = false;
  addEventListener('mousedown', e => { if (e.target !== canvas) return; hush(e); e.preventDefault(); document.activeElement?.blur?.(); if (e.button === 2 || e.button === 1) { turning = true; return; } if (e.button) return; const x = pick(e.clientX, e.clientY); select(x); if (!x) return;
    const o = V().setFromMatrixPosition(x.m).applyMatrix4(P.root.matrixWorld), n = V().setFromMatrixColumn(x.m, 2).transformDirection(P.root.matrixWorld), flat = !x.key && !x.d.solid && Math.abs(n.y) < .5, pl = new T.Plane().setFromNormalAndCoplanarPoint(flat ? n : UP, flat ? o : V(o.x, where(x).m.elements[13], o.z)), g = shot(e.clientX, e.clientY).intersectPlane(pl, V()); drag = g && { pl, g, x0: e.clientX, y0: e.clientY, by: null }; }, true);      // what hangs on a wall slides along the wall, everything else over the floor
  addEventListener('mousemove', e => { if (turning) { cam.yaw -= e.movementX * .0042; cam.pitch = clamp(cam.pitch - e.movementY * .0042, -1.5, 1.5); } if (!drag || !sel || !drag.by && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) < 5) return; const g = shot(e.clientX, e.clientY).intersectPlane(drag.pl, V()); if (!g || g.distanceTo(drag.g) > 40) return; drag.by = g.sub(drag.g).applyAxisAngle(UP, -P.yaw); preview(drag.by); }, true);
  addEventListener('mouseup', e => { turning = false; const d = drag; drag = null; if (d?.by && e.button === 0) move(d.by.toArray()); }, true); addEventListener('contextmenu', e => e.preventDefault()); addEventListener('blur', () => { turning = false; keys.clear(); });
  addEventListener('wheel', e => { if (e.target !== canvas) return; hush(e); cam.p.addScaledVector(aimed(), -Math.sign(e.deltaY) * .7); }, { capture: true, passive: true });
  const NUDGE = { ArrowLeft: [-1, 0, 0], ArrowRight: [1, 0, 0], ArrowUp: [0, 0, 1], ArrowDown: [0, 0, -1], PageUp: [0, 1, 0], PageDown: [0, -1, 0] };
  const nudge = (a, k) => { const q = Math.round((cam.yaw - P.yaw) / (Math.PI / 2)) * Math.PI / 2; move(V(-a[0], a[1], a[2]).applyAxisAngle(UP, q).multiplyScalar(k).toArray()); };      // as one sees it, along the walls
  addEventListener('keyup', e => { keys.delete(e.code); hush(e); }, true);
  addEventListener('keydown', e => { hush(e); if (typing(e)) { if (e.key === 'Escape') e.target.blur(); return; } const ctrl = e.ctrlKey || e.metaKey; if (ctrl && e.key.toLowerCase() === 'z') { e.preventDefault(); return undo(); } if (ctrl || e.altKey) return; if (e.code === 'Escape') return select(null);
    if (sel && !drag) { if (e.code === 'Delete' || e.code === 'Backspace') { e.preventDefault(); return drop(); } if (e.code === 'KeyR') return move([0, 0, 0], (e.shiftKey ? -1 : 1) * Math.PI / 12); if (NUDGE[e.code]) { e.preventDefault(); return nudge(NUDGE[e.code], e.shiftKey ? .01 : .05); } } if (/^(Key[WASDQE]|Shift(Left|Right))$/.test(e.code)) keys.add(e.code); }, true);

  /* ---------- the two panels ---------- */
  const find = el('input', { type: 'search', placeholder: 'Find a building', oninput: () => paintKinds() }), kinds = el('div', { className: 'list' }), ver = el('p'), stuff = el('input', { type: 'search', placeholder: 'Find something to add', oninput: () => paintStuff() }), shelf = el('div', { className: 'list' }), what = el('h2'), tools = el('div', { className: 'row' }), done = el('div', { className: 'list' }), doneT = el('h2'), say = el('p'), back = btn('Undo (Ctrl+Z)', () => undo()), hint = el('p', { textContent: 'Right mouse button: look around.  W A S D: fly, Q E: down and up, Shift: fast.  Click: select, drag: move.' });
  say.setAttribute('role', 'status'); document.body.append(el('div', { id: 'arrl', className: 'arr' }, btn('Back to the main screen', () => { location.href = './'; }), el('h2', { textContent: 'Buildings' }), find, kinds, ver, el('div', { className: 'row' }, btn('Another version', () => open(kind, version + 1)), btn('First version', () => open(kind, 5)))), el('div', { id: 'arrr', className: 'arr' }, what, tools, el('h2', { textContent: 'Add something' }), stuff, shelf, doneT, done, back, say), el('div', { id: 'arrb', className: 'arr' }, hint));
  const KINDS = () => KINDS0().sort((a, b) => house(a).localeCompare(house(b))), GOODS = [...Object.keys(REAL).map(n => 'furn:' + n), ...Object.keys(SIZE).filter(n => !Object.hasOwn(REAL, n)).map(n => 'model:' + n)].sort((a, b) => nice(a).localeCompare(nice(b))), has = (t, f) => t.toLowerCase().includes(f.value.trim().toLowerCase());
  const paintKinds = () => kinds.replaceChildren(...KINDS().filter(k => has(house(k) + ' ' + k, find)).map(k => { const n = CUTS.filter(c => c.in === k).length, b = btn(house(k) + (n ? ` (${n})` : ''), () => open(k)); b.setAttribute('aria-pressed', String(k === kind)); return b; })), paintStuff = () => shelf.replaceChildren(...GOODS.filter(g => has(nice(g) + ' ' + g, stuff)).map(g => btn(nice(g), () => add(g))));
  const status = () => { say.textContent = failed || (waiting ? 'Saving ...' : 'Saved. Commit and push src/art/arranged.json, and everybody has it.'); say.style.color = failed ? '#ff8a6a' : ''; };
  function paint() {
    paintKinds(); ver.textContent = `Version ${version}. The game builds each ${house(kind)} a little differently. Your changes count in all of them.`; what.textContent = sel ? nice(sel.what) : 'Nothing selected'; const Q = Math.PI / 12;
    tools.replaceChildren(...(sel ? [btn('Remove (Del)', () => drop(), { className: 'hot' }), ...(sel.d.added ? [] : [btn('Remove all of these', () => drop(true))]), btn('Turn left', () => move([0, 0, 0], Q)), btn('Turn right', () => move([0, 0, 0], -Q)), btn('Up', () => move([0, .05, 0])), btn('Down', () => move([0, -.05, 0]))] : [el('p', { textContent: 'Click a piece of furniture, a picture or a sign.' })]));
    const l = CUTS.filter(c => c.in === kind); doneT.textContent = `Changes here: ${l.length}`; done.replaceChildren(...[...l].reverse().map(c => el('div', {}, el('span', { textContent: `${nice(c.what)}: ${c.add ? 'new' : c.by ? 'moved' : c.all ? 'all removed' : 'removed'}` }), btn('Put back', () => put(c))))); back.disabled = !old.length; status();
  }

  const quiet = () => { for (const k of ['rain', 'dust', 'fog', 'snow', 'hail', 'heat', 'night']) if (G.weather[k]) G.weather[k] = 0; };
  G.arrange = { open, get place() { return P; }, get parts() { return parts; }, get sel() { return sel; }, list: CUTS, pick, select, remove: drop, move, add, undo, put, cam, where, saved: () => line.then(() => !failed), goods: GOODS, KINDS };
  on('ready', () => {
    G.edge = { z: 1e9, speed: 0, past: z => z - 1e9 }; G.mobs.auto = false; if (G.surprises) G.surprises.off = true; Object.assign(G.dev, { god: true, fly: true }); if (G.me.seat) stand(G.me); while (!G.places.free(home - 200, home + 200)) home += 100; G.warp(home / 1000); G.scene.add(frame);
    const q = new URLSearchParams(location.search), all = KINDS(); setTimeout(() => { G.setDay?.(.5); paintStuff(); open(all.includes(STUDIO) ? STUDIO : all[0], +q.get('v') || 5); }, 400);
  });
  system({ name: 'arrange', order: 195, frame(dt) {
    if (!P) return; quiet(); const o = P.root.position; G.me.pos.set(o.x, o.y + 30, o.z); G.me.vel.set(0, 0, 0); G.me.body.setTranslation(G.me.pos, true); const k = (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 14 : 4) * dt, f = aimed(), s = V(-Math.cos(cam.yaw), 0, Math.sin(cam.yaw)), ax = (a, b) => keys.has(a) - keys.has(b);
    cam.p.addScaledVector(f, ax('KeyW', 'KeyS') * k).addScaledVector(s, ax('KeyD', 'KeyA') * k); cam.p.y = Math.max(cam.p.y + ax('KeyE', 'KeyQ') * k, o.y - 3); G.camera.position.copy(cam.p); G.camera.lookAt(V().copy(cam.p).add(f)); G.camera.updateMatrixWorld();
    const w = sel && where(sel); frame.visible = !!w; if (w) { const z = w.box.getSize(V()).addScalar(.02), c = w.box.getCenter(V()), m = w.e || !drag?.D ? w.m : P.root.matrixWorld.clone().multiply(drag.D).multiply(sel.m); frame.matrix.copy(m).multiply(new T.Matrix4().makeTranslation(c.x, c.y, c.z)).multiply(new T.Matrix4().makeScale(z.x, z.y, z.z)); frame.matrixWorldNeedsUpdate = true; }
  } }); on('rebase', (dx, dz) => { cam.p.x -= dx; cam.p.z -= dz; });
}
