// What a traveller walks into: every house that stands beside the road is found in one of these states, decided by the seed. About one in three is just quiet; the further out, the more often something waits.
//   sitOf(p) => name, for a place of the plan (mods/places.js)      art/homes.js builds the house for it, mods/situations.js makes it happen
import { hash, rng } from './lib.js';

// w: how often; from: earliest km; more: how much more often by 60 km. A type of house takes part once it lists its own (sits in place(...))
export const SITS = {
  quiet: { w: 11 },
  dark: { w: 5 },                                                      // no current: the generator stands still, or the fuse is out
  locked: { w: 4.5 },                                                  // shut, nobody was here since: more is left
  robbed: { w: 3.5 },                                                  // everything thrown about, one thing overlooked
  light: { w: 3 },                                                     // the light burns, a radio plays, nobody is there
  barred: { w: 2.5, from: 3 },                                         // boards on every opening, furniture against the door
  phone: { w: 2.2, from: 4 },                                          // the telephone rings
  nest: { w: 3, from: 5, more: 2.4 },                                  // they sleep in there
  alarm: { w: 2.4, from: 6, more: 1.5 },                               // good things, a red lamp on the wall
  stand: { w: 2.6, from: 5, more: 1.3 },                               // somebody held out here for a while
  raiders: { w: 2.4, from: 9, more: 2 },                               // somebody is loading a car
  bait: { w: 1.8, from: 16, more: 2.2 },                               // good things in plain sight, and engines behind the house
  leak: { w: 2, from: 6 },                                             // petrol on the ground
  burning: { w: 1.6, from: 8, more: 1.6 },                             // smoke
  fallen: { w: 2, from: 5, more: 1.4 },                                // half the roof has come down
  buried: { w: 1.5, from: 10 },                                        // the desert is taking it back
};
export function sitOf(p) {
  if (p.sit !== undefined) return p.sit; const l = p.def?.sits; if (p.kind !== 'building' || !l) return ''; if (p.forced) return p.forced; if (p.id === 'b0') return 'light'; const km = p.z / 1000, r = rng(Math.floor(hash(p.seed, 611, 77) * 4294967295)); r(); let n = 0; const W = l.map(k => { const S = SITS[k], f = Math.min(1, km / 60), w = km < (S.from || 0) ? 0 : S.w * (S.more ? 1 + (S.more - 1) * f : k === 'quiet' ? 1 - .25 * f : 1); n += w; return w; });
  let x = r() * n; for (let i = 0; i < l.length; i++) if ((x -= W[i]) < 0) return l[i]; return 'quiet';
}
