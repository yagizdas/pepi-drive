// A picture of what the canvas shows. The picture is only there until the browser has put it on the screen, so it is copied right behind the drawing (a microtask of the same frame).
import { G, system, on } from './core.js';
const wanted = []; export const canvas = (w, h) => Object.assign(document.createElement('canvas'), { width: Math.round(w), height: Math.round(h) });
system({ name: 'shot', order: 999, frame() { if (wanted.length) queueMicrotask(() => { for (const f of wanted.splice(0)) f(G.renderer?.domElement); }); } });
// draw(f): f gets the canvas right after the next picture was drawn. Should the game hang, f gets null after two seconds
export const draw = f => new Promise(ok => { let done = false; const go = c => { if (done) return; done = true; try { ok(f(c)); } catch { ok(null); } }; wanted.push(go); setTimeout(() => go(null), 2000); });
// Packing a picture into a JPEG held up the game for most of a second (toBlob first waits until the graphics chip has nothing left to do), so a worker does it. Where that does not work it is packed here
let packer; const jobs = new Map(), here = (c, q) => new Promise(ok => { try { c.toBlob(ok, 'image/jpeg', q); } catch { ok(null); } });
const PACK = `onmessage=async e=>{const{id,b,q}=e.data;let r=null;try{const c=new OffscreenCanvas(b.width,b.height);c.getContext('2d').drawImage(b,0,0);b.close();r=await c.convertToBlob({type:'image/jpeg',quality:q});}catch{}postMessage({id,r});}`;
function worker() {
  if (packer !== undefined) return packer; try { if (typeof OffscreenCanvas === 'undefined') throw 0; packer = new Worker(URL.createObjectURL(new Blob([PACK], { type: 'text/javascript' }))); packer.onmessage = e => { jobs.get(e.data.id)?.(e.data.r); jobs.delete(e.data.id); }; packer.onerror = () => { packer = null; for (const f of jobs.values()) f(null); jobs.clear(); }; } catch { packer = null; } return packer;
}
let jobNo = 0; export async function blob(c, q = .85) {
  if (!c) return null; const w = worker(); if (!w) return here(c, q);
  try { const b = await createImageBitmap(c), r = await new Promise(ok => { const id = ++jobNo; jobs.set(id, ok); setTimeout(() => { if (jobs.delete(id)) ok(null); }, 5000); w.postMessage({ id, b, q }, [b]); }); if (r) return r; } catch { /* then here */ } return here(c, q);
}
// The very first picture that is read back costs up to a second, all later ones nothing: so one is taken while the loading screen is still up, and thrown away
on('ready', () => { draw(c => { if (!c?.width) return null; const o = canvas(16, 9); o.getContext('2d').drawImage(c, 0, 0, 16, 9); return o; }).then(c => blob(c, .5)); });
