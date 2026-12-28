// Two endings side by side, to find out which one plays better. Both are loaded, one is on, and Settings (Ending: A / B) turns from one to the other at any moment.
//   G.ending   0 = A: the heart in the hall (mods/colossus.js, mods/heart.js, the way out in mods/collapse.js, art/colossus.js, art/heart.js, art/cores.js)
//              1 = B: the two exhausts and the roller (mods/exhaust.js, mods/bay.js, art/exhaust.js)
//   part(i, { colossus, climb, … })   what ending i puts into G while it is on: G.colossus is always the machine that stands there, G.heart exists only in A, G.bay only in B. Ask with ?.
//   turn(i)    changes over on this computer and tells everybody here: on('ending', i). mods/ending.js decides when (the host's setting) and clears up.
import { G, emit } from './core.js';

const PARTS = [{}, {}]; G.ending = 0;
export const part = (i, o) => { Object.assign(PARTS[i], o); if (G.ending === i) Object.assign(G, o); };
export function turn(i) { i = i ? 1 : 0; if (i === G.ending) return false; emit('endingOff', G.ending); for (const k in PARTS[G.ending]) G[k] = undefined; G.ending = i; Object.assign(G, PARTS[i]); emit('ending', i); return true; }
