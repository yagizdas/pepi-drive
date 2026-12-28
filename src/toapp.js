// Somebody opened an invite link in the browser and may have the program (app/) on this computer: ask Windows to open the trip there.
// A page is never told whether that worked. The only sign is that the window loses the focus, to the browser's question or to the program itself. Without a sign the page goes on as if nothing had happened.
const SEEN = 'pepi-drive.app', HERE = 'pepi-here', get = (s, k) => { try { return s.getItem(k); } catch { return null; } }, set = (s, k, v) => { try { v === null ? s.removeItem(k) : s.setItem(k, v); } catch { /* private window */ } };
export const stayHere = code => set(sessionStorage, HERE, code);      // typed in here, or chosen: a reload does not ask again
export async function toApp(code) {                                   // comes back when this page should join
  if (window.pepiApp || !/Windows NT/.test(navigator.userAgent) || get(sessionStorage, HERE) === code) return;
  while (document.hidden) await new Promise(r => document.addEventListener('visibilitychange', r, { once: true }));
  const left = new Promise(r => addEventListener('blur', () => r(true), { once: true })), known = get(localStorage, SEEN), url = 'pepi-drive://join/' + code;
  if (/Firefox/.test(navigator.userAgent)) { const f = document.createElement('iframe'); f.hidden = true; f.src = url; document.body.append(f); setTimeout(() => f.remove(), 9000); } else location.href = url;      // Firefox would show an error page in place of the game
  if (!await Promise.race([left, new Promise(r => setTimeout(r, known ? 8000 : 2200, false))])) return stayHere(code);      // who said "always open" is not asked any more, and the program takes a moment to start
  set(localStorage, SEEN, '1'); const box = document.createElement('div'), p = document.createElement('p'), b = document.createElement('button'); box.id = 'toapp'; p.textContent = 'Opened in the app'; b.type = 'button'; b.textContent = 'Play here instead';
  box.style.cssText = 'position:fixed;inset:0;z-index:99;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px;background:#1d1714;color:#f6e6c8;font:700 34px/1 "DIN Condensed","Bahnschrift","Arial Narrow",sans-serif;letter-spacing:.03em'; p.style.margin = 0; b.style.cssText = 'height:54px;padding:0 24px;border:0;border-radius:4px;background:#f6e6c8;color:#2a201b;font:inherit;font-size:24px;cursor:pointer'; box.append(p, b); document.body.append(box);
  await new Promise(r => { b.onclick = r; }); box.remove(); set(localStorage, SEEN, null); stayHere(code);
}
