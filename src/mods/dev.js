// Developer mode: fly, never get hurt, go to any kind of place, bring any car, engine or thing into the world. Off until somebody types the word (WORD) anywhere in the game or the menu; then J opens it, and it stands in the Esc menu. The word once more, or closing the game, turns it off.
//   G.dev   { allowed, fly, god, move(p), page, go(z, place), next(type, dir), give(kind), car(body), rebuild(car, parts) }     Only the host can use it: the world is on that computer.
// menu.js puts `page` into the menu; player.js asks for `fly` and `god`, death.js for `god`.
import * as T from 'three';
import { G, STEP, on, emit, spawn, remove, mount, get, is, system } from '../core.js';
import { input } from '../input.js';
import { sit, stand } from '../player.js';
import { damp } from '../lib.js';
import { PLACES, LIQUID, nameOf } from '../words.js';

const el = (tag, o = {}, ...c) => { const n = Object.assign(document.createElement(tag), o); n.append(...c); return n; }, chip = (text, onclick) => el('button', { type: 'button', textContent: text, onclick }), V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const say = el('p', { className: 'told' }); say.setAttribute('role', 'status'); const tell = t => { say.textContent = t; }, here = () => G.me.pos.z + G.origin.z, ground = (x, z) => G.height(x + G.origin.x, z + G.origin.z), rideOf = () => { const p = G.me, e = p?.seat && get(p.seat.to); return e?.def.parts ? e : null; };

/* ---------- flying: where you look, through everything but the ground ---------- */
const want = V(); let tapped = -9;
function move(p) {
  const free = !input.owner, f = free ? input.axis('KeyS', 'KeyW') : 0, s = free ? input.axis('KeyA', 'KeyD') : 0, up = free ? (input.held('Space') ? 1 : 0) - (input.held('KeyC') || input.held('ControlLeft') ? 1 : 0) : 0, k = input.held('ShiftLeft') ? 45 : 13;
  want.set(Math.sin(p.yaw) * f - Math.cos(p.yaw) * s, 0, Math.cos(p.yaw) * f + Math.sin(p.yaw) * s); if (want.lengthSq() > 1) want.normalize(); want.y = up * .7; want.multiplyScalar(k); for (const a of ['x', 'y', 'z']) p.vel[a] = damp(p.vel[a], want[a], 9, STEP);
  p.pos.addScaledVector(p.vel, STEP); p.pos.y = Math.max(p.pos.y, ground(p.pos.x, p.pos.z) + .84); p.grounded = false; p.body.setNextKinematicTranslation(p.pos);
}
const fly = v => { D.fly = v; if (!v && G.me) G.me.vel.set(0, 0, 0); paint(); };

/* ---------- going somewhere. A car you sit in comes along ---------- */
function go(z, p, free) {                                             // free: out there on purpose, the machine stays where it is
  if (!host()) return; const e = G.edge; if (!free && e?.push && z > e.z - 900) e.push(z + 6000);                         // out there nothing exists yet: the machine is sent ahead, so that it does
  const at = Math.max(4, z - (p ? p.kind === 'depot' ? 34 : 24 : 0)); G.warp(at / 1000); const me = G.me, c = rideOf(); let x = me.pos.x, zz = me.pos.z; if (p?.on) { x = G.road.trailX(p.on, at) - G.origin.x; const y = G.road.trailY(p.on, at); me.pos.set(x, y + 1, zz); if (c) { c.body.setTranslation({ x, y: y + 1, z: zz }, true); c.p.set(x, y + 1, zz); } }
  if (!c) { me.yaw = p?.x !== undefined ? Math.atan2(p.x - G.origin.x - x, p.z - G.origin.z - zz) : 0; me.pitch = 0; me.body.setTranslation(me.pos, true); } tell(`You are at ${(at / 1000).toFixed(1)} km${p ? ', in front of: ' + title(p) : ''}`);
}
const title = p => p.kind === 'depot' ? `Depot ${p.n}` : PLACES[p.type] || p.type;
function next(type, dir = 1) {                                         // the nearest one of its kind in that direction, side roads too
  const from = here() + 45 * dir, fits = p => type === 'any' ? p.kind === 'building' : type === 'side' ? p.on && p.kind !== 'event' : p.type === type; for (let i = 0; i < 20; i++) { const a = dir > 0 ? from + i * 15000 : from - (i + 1) * 15000, l = G.places.plan(Math.max(0, a), Math.max(0, a + 15000)).filter(p => fits(p) && (dir > 0 ? p.z > from : p.z < from)).sort((p, q) => (p.z - q.z) * dir); if (l[0]) return l[0]; if (a < 0) return null; } return null;
}
// the way through the ending, step by step. Whoever goes past the machine finds it gone, as if the bomb had been there
const past = () => { if (!host()) return false; D.fuse = 0; if (!G.edge.dead) G.edge.destroy(); G.beyond.open(); return true; }, MARK = { rise: 700, spiral: 1700, last: 3962 };
const toMachine = d => { D.fuse = 0; if (G.edge.dead) G.edge.push(G.edge.z); go(Math.max(4, G.edge.z - d), null, true); tell('The big machine is in front of you.'); };
const ending = { 'The big machine': () => { if (host()) toMachine(130); }, 'Blow up the big machine': () => { if (!host()) return; if (rideOf()) stand(G.me); toMachine(260); D.fuse = G.time + 8; tell('The bomb is on it. Close this page and look.'); }, 'Just behind the machine': () => { if (past()) { go(G.edge.z + 60, null, true); tell('The machine is gone. Nothing has been made here yet.'); } },
  'Where the road goes up': () => { if (past()) { go(G.beyond.zOf(MARK.rise), null, true); tell('The road goes up into the sky here.'); } }, 'Sky roads': () => { if (past()) { go(G.beyond.zOf(MARK.spiral), null, true); tell('You are between the roads in the sky.'); } }, 'The last machine': () => { if (!past()) return; if (G.me.seat) stand(G.me); go(G.beyond.zOf(MARK.last), null, true); tell('The last machine is in front of you. Sit down with F.'); } };
const visit = (type, dir) => { if (!host()) return; const p = next(type, dir); if (p) go(p.z, p); else tell('There is none that way.'); };

/* ---------- bringing things ---------- */
const ahead = d => { const p = G.me; return V(p.pos.x + Math.sin(p.yaw) * d, 0, p.pos.z + Math.cos(p.yaw) * d); };
function clear(d0, room) { for (let d = d0; d < d0 + 60; d += room) { const v = ahead(d); let ok = true; for (const e of G.ents.values()) if (e.def.parts && !e.mount && Math.hypot(e.p.x - v.x, e.p.z - v.z) < room) ok = false; if (ok) return v; } return ahead(d0); }
function car(body) { if (!host()) return; const c = G.cars[body], v = clear(rideOf() ? 9 : 6, c.L * .5 + 3), yaw = G.me.yaw + Math.PI / 2, y = Math.max(...[-1, 1].flatMap(a => [-1, 1].map(b => ground(v.x + a * 2, v.z + b * 2)))); const e = G.spawnCar(body, { pos: [v.x, y + .06, v.z], yaw, wear: 0, fuel: c.tank * .95, charge: 1 }); tell(`${c.name} stands in front of you, full and ready.`); return e; }
// The same car once more, whole, clean and full, with these parts in it. Whoever sits in it and whatever lies in its boot stays
function rebuild(old, parts = {}, as) {
  const s = old.state, c = G.cars[s.body], now = {}, l = old.body.linvel(), f = V(0, 0, 1).applyQuaternion(old.q), sat = [...G.players.values()].filter(p => p.seat?.to === old.id).map(p => [p, p.seat.i]), kids = [...G.ents.values()].filter(k => k.mount?.to === old.id && !(k.mount.slot in c.slots)).map(k => [k, k.mount.slot, k.mount.pos.slice?.() || k.mount.pos, k.mount.rot]);
  for (const k in c.slots) { const p = old.rt.slots[k]; if (p) now[k] = p.kind; } const gy = ground(old.p.x, old.p.z), n = G.spawnCar(s.body, { pos: [old.p.x, old.p.y > gy + 1.5 ? old.p.y : Math.max(gy, Math.min(old.p.y, gy + .2)) + .06, old.p.z], yaw: Math.atan2(f.x, f.z), paint: s.paint, wear: 0, missing: as ? Object.keys(c.slots).filter(k => !now[k] && !parts[k]) : [], charge: 1, fuel: c.tank * .95, parts: { ...now, ...parts }, state: { ...as, km: s.km, habits: s.habits, ...(s.starter ? { starter: true } : {}), ...(s.frame ? { frame: s.frame } : {}) } });
  for (const [p] of sat) stand(p); for (const [k, slot, pos, rot] of kids) mount(k, n, slot, pos, rot); for (const k of [...G.ents.values()]) if (k.mount?.to === old.id) remove(k); remove(old); for (const [p, i] of sat) sit(p, n, i); n.body.setLinvel({ x: l.x, y: 0, z: l.z }, true); return n;
}
const SLOT = d => d.engine ? 'engine' : d.gearbox ? 'gearbox' : d.battery ? 'battery' : /^wheel/.test(d.kind) ? 'wheel' : '';
function give(kind) {
  if (!host()) return; const d = G.defs[kind], c = rideOf(), slot = SLOT(d); if (c && slot) {
    const C = G.cars[c.state.body], ok = slot === 'engine' ? d.engine.size <= C.engine.size : slot !== 'wheel' || Math.abs(d.round.r / C.wheelR - 1) < .2; if (ok) { const parts = {}; if (slot === 'wheel') { for (const k in C.slots) if (k.startsWith('wheel')) parts[k] = kind; } else parts[slot] = kind; rebuild(c, parts); return tell(`${nameOf(kind)} is in your car now, with the right fuel.`); } tell(`${nameOf(kind)} is too big for this car. It lies in front of you.`);
  } else tell(`${nameOf(kind)} is in front of you.`);
  const v = ahead(c ? 5 : d.tags.includes('mob') ? 8 : 1.7), y = Math.max(ground(v.x, v.z) + .5, c || d.tags.includes('mob') ? 0 : G.me.pos.y + .1); v.y = y; if (d.sag) return G.mobs.spawn(d.sag, v); const best = d.cap && G.items?.lives(kind)?.[0]; return spawn(kind, { pos: v.toArray(), state: best ? { label: best, tank: { cap: d.cap, mix: { [best]: d.cap } } } : d.battery ? { charge: 1 } : {} });
}

/* ---------- the page ---------- */
const host = () => { if (G.host) return true; tell('Only the friend who opened the room can do this.'); return false; };
const flip = (name, get, set) => { const b = chip(name, () => { if (host()) set(!get()); paint(); }); b.now = get; return b; };
const flips = [flip('Fly', () => D.fly, v => fly(v)), flip('Nothing hurts, never hungry', () => D.god, v => { D.god = v; })], paint = () => { for (const b of flips) b.setAttribute('aria-pressed', String(!!b.now())); };
const row = (...c) => el('div', { className: 'chips' }, ...c), DAY = { Morning: .27, Noon: .5, Evening: .77, Night: .95 };
const doing = row(...flips, chip('Repair and fill my car', () => { if (!host()) return; const c = rideOf(); if (!c) return tell('Sit in the car first.'); rebuild(c); tell('Your car is whole and full.'); }), chip('+100 money', () => { if (host()) { emit('money', 100, G.me.pos.clone()); tell('100 more.'); } }), ...[['supplies', 'drop'], ['bomb', 'bomb']].map(([n, m]) => chip('Emergency button: ' + n, () => { if (!host()) return; const c = rideOf(); if (!c) return tell('Sit in the car first.'); tell(G.sos.press(c, m) ? 'Pressed. Close this page.' : 'It is still busy.'); })), ...Object.entries(DAY).map(([n, d]) => chip(n, () => { if (host()) { G.setDay(d); tell(n + '.'); } })));
const km = el('input', { type: 'number', min: 0, step: .5, placeholder: 'km' }), jump = () => { if (km.value !== '' && Number.isFinite(+km.value)) go(Math.max(0, +km.value) * 1000); }; km.onkeydown = e => { if (e.key === 'Enter') jump(); }; km.setAttribute('aria-label', 'Kilometre');
const going = row(chip('Next depot', () => visit('depot')), chip('Depot before', () => visit('depot', -1)), chip('Next house', () => visit('any')), chip('Next side road', () => visit('side')), chip('Start', () => go(0)), km, chip('Go to this km', jump)), houses = row(), looks = row(), greens = row(), ends = row(...Object.entries(ending).map(([n, f]) => chip(n, f)));
const find = el('input', { type: 'search', placeholder: 'Search: engine, tusker, rope' }), list = row(), kindsRow = row(); find.setAttribute('aria-label', 'Search for something to bring'); let group = 'Cars', all = null;
const GROUPS = { Cars: 0, Engines: d => d.engine, Gearboxes: d => d.gearbox, Batteries: d => d.battery, Wheels: d => /^wheel/.test(d.kind), Tools: d => d.tags.includes('tool'), Weapons: d => d.gun || d.tags.includes('melee') || d.tags.includes('ammo'), Liquids: d => d.cap || d.tags.includes('boost'), Food: d => d.tags.includes('food') || d.tags.includes('drink'), Cargo: d => d.goods, Creatures: d => d.tags.includes('mob'), Other: () => true };
function stock() {                                                     // everything with a name that is a thing of its own. The first group that wants it gets it
  if (all) return all; all = Object.entries(G.cars || {}).map(([k, c]) => ({ name: c.name, group: 'Cars', run: () => car(k) })); const seen = new Set();
  for (const d of Object.values(G.defs)) { if (!d.model && !d.sag || d.tags.includes('nozzle') || d.fixed || d.parts || d.bot || d.tags.includes('body') && !d.tags.includes('tool') || d.tags.includes('limb') || d.kind === 'strapRoll') continue; const mob = d.sag || d.kind === 'gorilla', name = mob ? (d.sag || 'gorilla').replace(/^./, c => c.toUpperCase()) : nameOf(d.kind); if (!name || !mob && d.tags.includes('mob')) continue; const g = Object.keys(GROUPS).find(k => GROUPS[k] && GROUPS[k](d)), id = g + name; let label = name; if (seen.has(id)) label = `${name} (${d.kind})`; seen.add(id); all.push({ name: label, group: g, run: () => give(d.kind) }); }
  return all.sort((a, b) => a.name < b.name ? -1 : 1);
}
function fill() { const q = find.value.trim().toLowerCase(), l = stock().filter(o => q ? (o.name + ' ' + o.group).toLowerCase().includes(q) : o.group === group); list.replaceChildren(...(l.length ? l.map(o => chip(o.name, o.run)) : ['Nothing with that name.'])); for (const b of kindsRow.children) b.setAttribute('aria-pressed', String(!q && b.textContent === group)); }
find.oninput = fill; kindsRow.append(...Object.keys(GROUPS).map(g => chip(g, () => { group = g; find.value = ''; fill(); })));
const page = [el('h2', { textContent: 'Developer mode' }), el('p', { textContent: 'J opens and closes this. Tap Space twice to fly: Space goes up, C goes down, Shift is fast.' }), say, doing, el('div', { className: 'two' }, el('div', {}, el('h3', { textContent: 'Go to' }), going, el('h3', { textContent: 'The ending' }), ends, el('h3', { textContent: 'What the last machine looks like' }), looks, el('h3', { textContent: 'The green valley on its screen' }), greens, el('h3', { textContent: 'Next place of a kind' }), houses), el('div', {}, el('h3', { textContent: 'Bring. Engines, gearboxes, batteries and wheels go into the car you sit in' }), find, kindsRow, list))];
document.head.append(el('style', { textContent: `
#menu .chips{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:14px}#menu .chips button{min-height:36px;padding:0 13px;border:0;border-radius:9px;background:#f6e6c824;color:#f6e6c8;font-family:inherit;font-weight:700;font-size:15px;line-height:1;cursor:pointer}#menu .chips button:hover{background:#f6e6c840}#menu .chips button[aria-pressed=true]{background:#f6e6c8;color:#2a201b}#menu .chips button:focus-visible{outline:3px solid #ff9a3c;outline-offset:2px}
#menu input[type=search],#menu input[type=number]{min-height:36px;padding:0 12px;border:0;border-radius:9px;background:#f6e6c8;color:#2a201b;font:700 15px/1 inherit;font-family:inherit}#menu input[type=search]{width:min(340px,100%);margin-bottom:10px}#menu input[type=number]{width:84px}#menu .told{position:sticky;top:-6px;z-index:1;padding:6px 0;color:#ffb469;background:#1d1714}
#menu[data-page=dev]{background:linear-gradient(90deg,#1d1714f7,#1d1714e6 60%,#1d171480)}#menu[data-page=dev] #title{display:none}#menu[data-page=dev] .page{width:min(1080px,88vw);max-height:88vh}#menu[data-page=dev] p{max-width:none;margin-bottom:10px}#menu .told:empty{display:none}` }));
const D = G.dev = { allowed: false, fuse: 0, ending, fly: false, god: false, move, page, go, next, give, car, rebuild, stock,
  allow(v) { D.allowed = !!v; if (!v) { D.god = false; if (D.fly) fly(false); } }, opened() { tell(''); paint(); if (!houses.children.length) for (const k in { ...G.places?.SERVICES, ...G.places?.BUILDINGS }) houses.append(chip(PLACES[k] || k, () => visit(k))); const A = G.beyond.art, lit = () => { [...looks.children].forEach((b, i) => b.setAttribute('aria-pressed', String(i === A.look.n))); [...greens.children].forEach((b, i) => b.setAttribute('aria-pressed', String(!i === A.look.green))); }; if (!greens.children.length) greens.append(...['On', 'Off'].map((n, i) => chip(n, () => { A.showGreen(!i); lit(); tell(`The green valley is ${n.toLowerCase()}, whatever the machine looks like. It stays so on this computer.`); }))); if (!looks.children.length) looks.append(...A.LOOKS.map((l, i) => chip(l.name, () => { A.choose(i); lit(); tell(`The last machine is now: ${l.name}. It stays so on this computer until you choose another one.`); }))); lit(); fill(); } };

const WORD = 'hesoyam', MEMO = 'pepi-drive.dev'; let typed = '';        // the letters as they stand on the keyboard, whatever its layout
function unlock(v) { D.allow(v); try { v ? sessionStorage.setItem(MEMO, '1') : sessionStorage.removeItem(MEMO); } catch { /* private window */ } }
try { if (sessionStorage.getItem(MEMO)) D.allow(true); } catch { /* private window */ }
addEventListener('keydown', e => { if (e.repeat || e.key?.length !== 1 || /^(INPUT|TEXTAREA)$/.test(e.target?.tagName || '')) return; typed = (typed + e.key.toLowerCase()).slice(-WORD.length); if (typed !== WORD) return; typed = ''; unlock(!D.allowed); G.sfx?.play(D.allowed ? 'coins' : 'click', null, .8); if (input.locked) G.tell?.(D.allowed ? 'Developer mode is on. J opens it.' : 'Developer mode is off.', 5); emit('dev', D.allowed); });
addEventListener('keydown', e => { if (e.code !== 'KeyJ' || e.repeat || !D.allowed || e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA)$/.test(e.target?.tagName || '')) return; if (input.locked) { G.menu.want = 'dev'; document.exitPointerLock(); } else if (G.menu.at === 'dev') G.menu.drive(); });
system({ name: 'dev', order: 96, fixed() { if (D.fuse && G.host) { if (G.sos.strike()) D.fuse = 0; else if (G.time > D.fuse) D.fuse = 0; } if (!D.god || !G.host) return; for (const p of G.players.values()) if (!p.dead) { p.hp = 100; const n = p.needs; n.food = n.water = n.rest = 100; n.pee = Math.min(n.pee, 20); n.poop = Math.min(n.poop, 20); } },
  frame() { const p = G.me; if (!D.allowed || !p || p.seat || p.dead || input.owner || !G.host) return; if (input.pressed('Space')) { const t = performance.now() / 1000; if (t - tapped < .32) { fly(!D.fly); tapped = -9; } else tapped = t; } } });
