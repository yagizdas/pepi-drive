// Blackjack in the casino (art/casino/machines.js draws it). Three places, anybody plays any of them, all from the common purse. The first chip starts the clock; then the robot deals. E: a chip, another card. F: stand.
// The host deals. state: ph 0 nobody, 1 chips, 2 cards, 3 the dealer, 4 who won; go: when it goes on; d: cards of the dealer (-1: face down, only the host knows it); s: three places { b: chips, c: cards, x: 0 plays, 1 stands, 2 over 21, 3 blackjack }
import { G, LAYER, define, emit, touch } from '../core.js';
import * as M from '../art/casino/machines.js'; import { clamp, damp, PI } from '../lib.js';
export const RULE = { chip: 10, most: 50, wait: 6, think: 20, pace: 1.1, show: 4.5 };
// what a hand is worth: an ace counts 11 as long as it can
export const worth = l => { let s = 0, a = 0; for (const c of l) if (c >= 0) { const r = c % 13; s += r ? Math.min(10, r + 1) : 11; if (!r) a++; } while (s > 21 && a) { s -= 10; a--; } return s; };
// what comes back for a place when the dealer has d: nothing, the chips, twice or two and a half times as much
export const comes = (p, d) => { const n = worth(p.c), D = worth(d), bd = D === 21 && d.length === 2; return !p.b || n > 21 ? 0 : p.x === 3 ? bd ? p.b : p.b * 2.5 : bd ? 0 : D > 21 || n > D ? p.b * 2 : n === D ? p.b : 0; };
const place = () => ({ b: 0, c: [], x: 0 }), snd = (n, e, vol = .6, k = 1) => G.sfx.play(n, e.p, vol, k), at = (e, x, y, z) => e.p.clone().set(x, y, z).applyQuaternion(e.q).add(e.p), on = e => e.state.s.filter(p => p.b), later = s => Math.round((G.time + s) * 60) / 60;
const draw = e => { const s = e.state, out = new Set([...s.d, ...s.s.flatMap(p => p.c), e.hole]); let c; do c = Math.floor(Math.random() * 52); while (out.has(c)); return c; };
function check(e) { const s = e.state; if (on(e).every(p => p.x)) { s.ph = 3; s.go = later(RULE.pace); } touch(e); }
function result(e) {
  const s = e.state; s.ph = 4; s.go = later(RULE.show); let won = 0; for (const p of on(e)) won += comes(p, s.d); if (!won) return snd('robot_no', e, .4, .8);
  emit('money', won, at(e, 0, 1, .4)); snd('chips_win', e, 1); snd('chime', e, .6); G.cargo.puff(at(e, 0, 1.1, .3), Math.min(40, 8 + won / 5), { c: ['#e3b64c', '#c4482f', '#efe3c4'], size: .025, up: 2.4, speed: 1.2, g: 5, life: 1.4, grow: 0 });
}
define('blackjack', { fixed: true, nosave: true, layer: LAYER.GROUND, tags: ['nograb'], model: () => M.blackjack(), shape: [{ t: 'box', w: M.BJ.w, h: .84, d: M.BJ.d, at: [0, .42, 0] }, { t: 'box', w: .5, h: 1.5, d: .4, at: [0, .75, -.98] }], state: { ph: 0, go: 0, n: 0, d: [], s: [place(), place(), place()] },
  actions(e, p, held, L) {
    const s = e.state, z = L?.zone || '', i = +z.slice(1), q = /^p\d$/.test(z) && s.s[i]; if (!q) return []; if (s.ph < 2) return q.b < RULE.most ? [{ id: 'bet', icon: 'coin', arg: i, text: q.b ? `${RULE.chip} more, ${q.b} are on it` : `Blackjack, ${RULE.chip}` }] : [];
    return s.ph === 2 && q.b && !q.x ? [{ id: 'hit', icon: 'hand', arg: i, text: `Another card, you have ${worth(q.c)}` }, { id: 'stay', key: 'KeyF', icon: 'hand', arg: i, text: 'Stand' }] : [];
  },
  act(e, id, p, i) {
    const s = e.state, q = s.s[i]; if (!q) return;
    if (id === 'bet') { if (s.ph > 1 || q.b >= RULE.most) return; if ((G.bank || 0) < RULE.chip) return void snd('robot_no', e, .5, 1.3); emit('money', -RULE.chip, e.p.clone()); q.b += RULE.chip; if (!s.ph) { s.ph = 1; s.go = later(RULE.wait); } touch(e); return void snd('chips_lay', e, .8); }
    if (s.ph !== 2 || !q.b || q.x) return; s.go = later(RULE.think);
    if (id === 'hit') { q.c.push(draw(e)); const n = worth(q.c); if (n > 21) { q.x = 2; snd('robot_no', e, .4, .8); } else if (n === 21) q.x = 1; check(e); } else if (id === 'stay') { q.x = 1; check(e); }
  },
  step(e) {
    const s = e.state; if (!s.ph || G.time < s.go) return;
    if (s.ph === 1) { s.n++; s.d = []; e.hole = -2; for (let r = 0; r < 2; r++) for (const p of on(e)) p.c.push(draw(e)); s.d.push(draw(e)); e.hole = draw(e); s.d.push(-1); for (const p of on(e)) if (worth(p.c) === 21) p.x = 3; s.ph = 2; s.go = later(RULE.think); return check(e); }
    if (s.ph === 2) { for (const p of on(e)) if (!p.x) p.x = 1; return check(e); }
    if (s.ph === 3) { s.go = later(RULE.pace); if (s.d[1] === -1) { s.d[1] = e.hole; e.hole = -2; } else if (worth(s.d) < 17 && on(e).some(p => p.x === 1)) s.d.push(draw(e)); else result(e); return touch(e); }
    s.ph = 0; s.go = 0; s.d = []; s.s = [place(), place(), place()]; touch(e);
  },
  view(e, dt) {                                                        // cards fly one after the other out of the shoe, the robot's hand with them
    const u = e.mesh.userData, s = e.state, B = M.BJ, K = u.cards.userData, l = e.lie ||= new Map(), first = e.shown === undefined, now = G.time; if (e.shown !== s.n || !s.ph) { l.clear(); e.shown = s.n; } e.free = Math.max(e.free || 0, now);
    const rows = [[s.d, 0, B.dealer], ...s.s.map((p, i) => [p.c, B.x[i], B.hand])], hand = B.rest.map(r => [...r]); let n = 0, busy = false; const say = (what, x, z, size) => K.tag(n++, what, x, B.y + .004, z, size);
    for (const [h, [c, x, z]] of rows.entries()) {
      let up = 0; for (const [i, card] of c.entries()) {
        const key = h * 20 + i; let o = l.get(key); if (!o) { o = { t: first ? -9 : e.free, k: card < 0 ? PI : 0 }; l.set(key, o); if (!first) e.free += .3; }
        const t = clamp((now - o.t) / .42), m = t * t * (3 - 2 * t); if (t > 0 && !o.snd) { o.snd = true; if (t < 1) snd('paper', e, .35, 1.5); } o.k = damp(o.k, card < 0 ? PI : 0, 9, dt); if (t <= 0) { busy = true; continue; }
        const X = x + (i - (h ? 1 : .5)) * (h ? .074 : .13), Z = z - (h ? i * .012 : 0), a = B.shoe; K.put(n++, card < 0 ? 0 : card, a[0] + (X - a[0]) * m, a[1] + (B.y + .003 + i * .0012 - a[1]) * m + Math.sin(t * PI) * .05, a[2] + (Z - a[2]) * m, (1 - m) * 1.2 + ((key * 7) % 5 - 2) * .02, o.k);
        if (t < 1) { busy = true; hand[1] = [a[0] + (X - a[0]) * m, B.y + .06 + Math.sin(t * PI) * .06, a[2] + (Z - a[2]) * m]; } else up++;
      }
      const tot = worth(c.slice(0, up)); if (up && tot) say(tot, x + (h ? -.235 : -.27), z + .01, .085); const p = h && s.s[h - 1]; if (!p || !p.b || !up || up < c.length) continue;
      const back = s.ph === 4 ? comes(p, s.d) : 0, w = p.x === 2 ? 'BUST' : s.ph === 4 ? back > p.b ? p.x === 3 ? 'BLACKJACK' : 'WIN' : back ? 'PUSH' : 'LOSE' : p.x === 3 ? 'BLACKJACK' : 0; if (w) say(w, x, z + .135, .07);
    }
    for (let i = n; i < (e.most ?? 40); i++) K.hide(i); e.most = n; K.done(); s.s.forEach((p, i) => { const c = u.chips[i], lost = s.ph === 4 && !comes(p, s.d); c.visible = p.b > 0 && !(lost && now > s.go - RULE.show + 1); c.scale.y = clamp(p.b / RULE.most, .2, 1); });
    if (s.ph === 3 && !busy) hand[0] = [-.05, B.y + .06, B.dealer]; if (s.ph === 2 && !busy && s.go - now < 6) hand[0][1] += Math.max(0, Math.sin(now * 5)) * .05;      // it drums with its fingers when one takes too long
    const D = u.dealer; D.arms.forEach((a, i) => { const w = hand[i], o = a.userData.to ||= [...w]; for (let j = 0; j < 3; j++) o[j] = damp(o[j], w[j], busy ? 18 : 7, dt); M.reach(a, o[0], o[1], o[2] - D.g.position.z); });
    const won = s.ph === 4 && on(e).some(p => comes(p, s.d) > p.b), mood = s.ph === 4 ? won ? -.8 : .8 : s.ph ? .2 + Math.sin(now * 2) * .1 : 0; e.mood = damp(e.mood || 0, mood, 4, dt); D.dial.userData.set(e.mood + Math.sin(now * 9) * .03);
    D.head.rotation.set(.12 + (busy ? .18 : 0) + (won ? .25 : 0), damp(D.head.rotation.y, busy ? hand[1][0] * .7 : Math.sin(now * .6) * .25, 5, dt), 0);
  } });
