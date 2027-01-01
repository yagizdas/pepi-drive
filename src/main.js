import { G, boot, loop, tick, spawn, remove, mount, unmount, place, on, emit, act, system, near, get, km, rebase, tidy } from './core.js';
import { tools } from "./art/work.js"; import { makePerson } from "./art/people.js";
import { listen, input } from './input.js';
import { makeHud } from './hud.js';
import * as P from './player.js';
import * as B from './bonds.js';
import { present } from './look.js';
import 'mods';                                                        // every file in src/mods, or only those named in MODS=a,b (see build.mjs)

const $ = s => document.querySelector(s), canvas = $('canvas'), q = new URLSearchParams(location.search);
makeHud(document.body); listen(canvas); system({ name: 'hud', order: 90, frame: dt => G.hud.tick(dt) }); system({ name: 'tidy', order: 99, frame: tidy });
if (__TEST__) window.PEPI = { G, present, tools, makePerson, tick, spawn, remove, mount, unmount, place, on, emit, act, near, get, km, rebase, input, ...B, ...P };
const seed = Number(q.get('seed')) || (Date.now() % 1e9 | 0);
boot({ canvas, seed }).then(() => { document.body.classList.add('ready'); if (__TEST__) window.PEPI.ready = true; requestAnimationFrame(loop); }).catch(e => { console.error('boot', e); document.body.classList.add('broken'); document.documentElement.classList.remove('again'); document.querySelector('#dark')?.remove(); window.pepiLoading?.hide(); });
on('lock', l => document.body.classList.toggle('playing', l));
