// A picture of what the canvas shows. The picture is only there until the browser has put it on the screen, so it is copied right behind the drawing (a microtask of the same frame).
import { G, system } from './core.js';
const wanted = []; export const canvas = (w, h) => Object.assign(document.createElement('canvas'), { width: Math.round(w), height: Math.round(h) });
system({ name: 'shot', order: 999, frame() { if (wanted.length) queueMicrotask(() => { for (const f of wanted.splice(0)) f(G.renderer?.domElement); }); } });
// draw(f): f gets the canvas right after the next picture was drawn. Should the game hang, f gets null after two seconds
export const draw = f => new Promise(ok => { let done = false; const go = c => { if (done) return; done = true; try { ok(f(c)); } catch { ok(null); } }; wanted.push(go); setTimeout(() => go(null), 2000); });
export const blob = (c, q = .85) => new Promise(ok => { if (!c) return ok(null); try { c.toBlob(ok, 'image/jpeg', q); } catch { ok(null); } });
