// What a blow sounds and feels like. Every blow is two or three recordings at once: what the weapon says (VOICE), what was hit (ON), and for a heavy one or the last of three something deep below.
// thump(at, kind, what, power, last): power 0 to 1. Whoever plays a sound first is heard by everybody (net.js drops the twin), so a guest hears his own blow in the frame he sees it.
import { G, LAYER } from '../core.js';
import { clamp } from '../lib.js';

//            the recording, how high, how much of it is left in something soft; cut: an edge or a point goes in
const VOICE = {
  bat: ['mel_wood', 1, .8], rollingpin: ['mel_wood', 1.34, .7], tableleg: ['mel_wood', .84, .7], nailplank: ['mel_wood', 1.14, .5, 'cut'],
  prybar: ['mel_iron', 1.16, .6], spade: ['mel_iron', .78, .75], nineiron: ['mel_iron', 1.62, .55], panpan: ['mel_pan', 1, 1],
  hedgeblade: ['mel_blade', 1.22, .55, 'cut'], fireaxe: ['mel_blade', .92, .6, 'cut'], bumpaxe: ['mel_blade', .76, .65, 'cut'],
  sledge: ['mel_heavy', .88, .6], gearmace: ['mel_heavy', 1.16, .65], bumperclub: ['mel_hollow', 1.08, .7], mufflermaul: ['mel_hollow', .84, .75], sockball: ['mel_thud', .92, .8],
  aerialwhip: ['mel_whip', 1, 1], brollyspear: ['mel_whip', .72, .5, 'cut'], plunger: ['hit_pop', 1, 1], stiffish: ['mel_slap', .82, 1], slipper: ['mel_slap', 1.25, 1],
};
const ON = { flesh: 'on_flesh', stone: 'on_stone', wood: 'on_board', metal: 'on_sheet', dirt: 'on_dirt', soft: 'on_dirt', glass: 'glass' };
const DUST = { stone: ['#b8ab94', 1], wood: ['#a98a63', .8], metal: ['#ffd9a0', .6], dirt: ['#c9a877', 1.4], soft: ['#c9b89a', .7], glass: ['#e9f4f6', .7] };
const SORT = { glass: 'glass', wood: 'wood', knock: 'wood', plastic: 'wood', tin: 'metal', clank: 'metal', clang: 'metal', metal: 'metal', chain: 'metal', stone: 'stone', splat: 'flesh', soft: 'soft', rubber: 'soft' }, FRAG = { wood: 'wood', board: 'wood', post: 'wood', box: 'wood', deck: 'wood', tin: 'metal', steel: 'metal', sheet: 'metal', glass: 'glass', sand: 'dirt', cloth: 'soft', bed: 'soft' };

// what is there: t the thing (null: the ground or a wall), col the collider that was met (walls of houses know what they are made of, places.js)
export function madeOf(t, col, at) {
  if (t) { if (t.sag || t.ape || t.eye || t.kind === 'sagbit' || t.kind === 'raider') return 'flesh'; if (t.def?.parts || t.def?.part || t.def?.layer === LAYER.CAR || t.def?.tags.includes('car')) return /glass|windscreen/.test(t.kind) ? 'glass' : 'metal'; if (t.state?.style) return t.state.style === 'metal' ? 'metal' : 'wood'; const s = G.sfx.stuffOf?.(t); return SORT[s] || (t.def?.fixed ? 'stone' : 'wood'); }
  if (col?.made) return FRAG[col.made] || 'stone'; if (!at) return 'dirt'; const g = G.surface?.(at.x + G.origin.x, at.z + G.origin.z); return at.y - G.height(at.x + G.origin.x, at.z + G.origin.z) > .25 || g === 'road' || g === 'bridge' ? 'stone' : 'dirt';
}
export function thump(at, kind, what, power, last = false) {
  const [voice, pitch, soft, edge] = VOICE[kind] || ['mel_wood', 1, .7], play = G.sfx.play, flesh = what === 'flesh', M = G.defs[kind]?.melee || { heavy: 0, dmg: 10 }, k = clamp(power), v = .45 + k * .6; if (!play) return;
  play(voice, at, v * (flesh ? soft : what === 'dirt' || what === 'soft' ? .55 : 1), pitch * (last ? .93 : 1));
  play(flesh && edge ? 'on_cut' : ON[what] || 'on_stone', at, v * (flesh ? 1.15 : .6 + .4 * M.heavy), 1.12 - M.heavy * .22 - (last ? .05 : 0));
  if (flesh && (M.heavy > .45 || last && M.dmg > 14)) play('on_bone', at, .5 + k * .6, 1.06 - M.heavy * .14);           // something in there gives
  if (!flesh) { const [c, n] = DUST[what] || DUST.stone; G.breaks?.mist(at, c, Math.round((3 + k * 7) * n), 1.6 + k * 1.6, what === 'metal' ? .018 : .035 + k * .03, null, what === 'metal' ? .35 : .7); if (what === 'metal' || what === 'stone' && /iron|heavy|blade/.test(voice)) spark(at, 3 + k * 8 | 0); }
}
const spark = (at, n) => G.breaks?.mist(at, '#ffcf7a', n, 5.5, .012, null, .28, 9);
