// A drawer in the browser (IndexedDB) for things too big for localStorage. Two stores: `heads` is read as a whole for a list, `files` one at a time. In a private window it may not open: then everything comes back empty.
const made = new Map();
export function drawer(name) {
  if (made.has(name)) return made.get(name); let base = null;
  const open = () => base ||= new Promise(ok => { try { const r = indexedDB.open(name, 1); r.onupgradeneeded = () => { r.result.createObjectStore('heads', { keyPath: 'k' }); r.result.createObjectStore('files'); }; r.onsuccess = () => ok(r.result); r.onerror = r.onblocked = () => ok(null); } catch { ok(null); } });
  const go = async (mode, f) => { const db = await open(); if (!db) return null; try { const t = db.transaction(['heads', 'files'], mode), q = f(t.objectStore('heads'), t.objectStore('files')); return await new Promise(ok => { t.oncomplete = () => ok(q?.result ?? true); t.onerror = t.onabort = () => ok(null); }); } catch { return null; } };
  const D = { heads: async () => { const l = await go('readonly', h => h.getAll()); return Array.isArray(l) ? l : []; }, head: h => go('readwrite', H => { H.put(h); }), put: (h, files) => go('readwrite', (H, F) => { H.put(h); for (const n in files) F.put(files[n], h.k + '/' + n); }), file: async (k, n) => { const x = await go('readonly', (H, F) => F.get(k + '/' + n)); return x === true ? null : x; },
    drop: k => go('readwrite', (H, F) => { H.delete(k); F.delete(IDBKeyRange.bound(k + '/', k + '/\uffff')); }) }; made.set(name, D); return D;
}
