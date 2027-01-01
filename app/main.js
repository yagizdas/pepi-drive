// PEPI: Drive as a program of its own: one window with the same page everybody plays in the browser.
// The page always lives at HOME, so saves stay in one place and app and browser can play together. Where its text comes from:
//   1. the newest one from HOME, 2. the last one that was downloaded, 3. the one packed into this program. So it also starts without internet.
const { app, BrowserWindow, ipcMain, net, protocol, session, shell, screen } = require('electron');
const fs = require('fs'), path = require('path');

const HOME = 'https://yagizdas.github.io/pepi-drive/', ORIGIN = new URL(HOME).origin, WAIT = 5000, MOST = 250e6;      // MOST: a page bigger than this is refused. Far above what the game weighs (61 MB in January 2027; up to 1.0.6 it was 60 and the game grew past it). build.mjs warns long before
const packed = path.join(__dirname, 'game', 'index.html'), dir = () => path.join(app.getPath('userData'), 'game'), kept = () => path.join(dir(), 'index.html'), tag = () => path.join(dir(), 'etag.txt'), look = () => path.join(app.getPath('userData'), 'window.json');
const whole = b => b.length > 1e6 && b.length < MOST && b.subarray(0, 4096).includes('<title>PEPI: Drive') && b.subarray(-64).includes('</html>');      // not a login page of some hotel, and not half a file
const read = f => { try { return fs.readFileSync(f); } catch { return null; } };

if (process.env.PEPI_DATA) app.setPath('userData', process.env.PEPI_DATA);        // for the tests, like PEPI_NET and PEPI_FROM
app.commandLine.appendSwitch('force_high_performance_gpu'); app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
app.commandLine.appendSwitch('disable-features', 'CalculateNativeWinOcclusion');   // whoever hosts keeps the world running behind other windows
if (!app.requestSingleInstanceLock()) app.quit();
let win = null, from = '';
// An invite link opened in the browser hands over to this program with pepi-drive://join/CODE (src/toapp.js). Windows starts the program again with that as its last word; nothing but a room code is ever taken from it.
const room = argv => argv.map(x => /^pepi-drive:\/\/join\/([a-z]{5})\/?$/i.exec(x)?.[1]).find(Boolean)?.toUpperCase();
app.on('second-instance', (e, argv) => { if (!win) return; if (win.isMinimized()) win.restore(); win.focus(); const code = room(argv); if (code) win.loadURL(HOME + '#' + code); });      // the page notices the new code by itself and joins
if (app.isPackaged && process.platform === 'win32') app.setAsDefaultProtocolClient('pepi-drive');

function old() { const b = read(kept()); if (b && whole(b)) { from = 'kept'; return b; } from = 'packed'; return read(packed); }
// Which version a page is; what the menu shows about the one on its way: { v, at: percent } while it loads, { v, ready } when it is on this computer, null when there is no telling
const number = b => +(b?.subarray(0, 4096).toString().match(/name="version" content="(\d+)"/)?.[1] || 0); let coming = null, state = null; const report = o => { state = o; win?.webContents.send('game', o); };
const newest = () => coming ||= fetchPage().then(b => { report({ v: number(b), ready: true }); return b; }, e => { report(e.v ? { v: e.v, bad: true } : state?.ready ? state : null); throw e; }).finally(() => { coming = null; });      // never two downloads of the same thing at once
let refused = null; const no = r => Object.assign(new Error('not the game'), { no: true, v: r.v });      // the page that was no good: not loaded again and again while it stays the same
async function fetchPage() {
  if (process.env.PEPI_NET === 'off') throw new Error('test');
  const have = read(kept()), t = have && whole(have) ? read(tag())?.toString() : null;
  const stop = new AbortController(); let quiet = 0; const alive = () => { clearTimeout(quiet); quiet = setTimeout(() => stop.abort(), 30000); }; alive(); try {      // half a minute without a byte: give up, try again later
  const r = await net.fetch(process.env.PEPI_FROM || HOME, { bypassCustomProtocolHandlers: true, cache: 'no-store', signal: stop.signal, headers: t ? { 'If-None-Match': t } : {} });
  if (r.status === 304 && have) { from = 'same'; return have; } if (!r.ok) throw new Error('status ' + r.status); const e = r.headers.get('etag'); if (e && e === refused?.tag) { stop.abort(); throw no(refused); }
  const size = (have || read(packed))?.length || 16e6, bits = []; let got = 0, v = 0, last = -1;      // how big it is unpacked nobody says beforehand; about as big as the one before
  for await (const c of r.body) { alive(); bits.push(Buffer.from(c)); got += c.length; v ||= number(bits.length > 1 ? Buffer.concat(bits.slice(0, 4)) : bits[0]); const at = Math.min(99, Math.floor(got / size * 100)); if (v && at > last) { last = at; report({ v, at }); } }
  const b = Buffer.concat(bits); if (!whole(b)) { refused = { tag: e, v: number(b) }; throw no(refused); }
  try { fs.mkdirSync(dir(), { recursive: true }); fs.rmSync(tag(), { force: true }); fs.writeFileSync(kept() + '.new', b); fs.renameSync(kept() + '.new', kept()); if (r.headers.get('etag')) fs.writeFileSync(tag(), r.headers.get('etag')); } catch { /* full disk: it still plays */ }
  from = 'new'; return b; } finally { clearTimeout(quiet); }
}
function watch() { newest().then(() => 300000, e => e.no ? 300000 : 30000).then(ms => setTimeout(watch, ms)); }      // while the game is open: is there a newer one? With nothing new this costs a few bytes
// A slow line does not hold up the start: after WAIT the old one is played, and the download goes on, and the menu offers it as soon as it is there.
async function page() { const n = newest().catch(() => null), first = await Promise.race([n, new Promise(r => setTimeout(r, WAIT, 'late'))]); return first && first !== 'late' ? first : old(); }

const mayLoad = u => { try { const x = new URL(u); return x.origin === ORIGIN && x.pathname.startsWith('/pepi-drive'); } catch { return false; } };
// the car radio: only the houses the stations of src/mods/sound.js send from, only to listen. Passed on as it comes in, it never ends
const RADIO = ['radyotvonline.net', 'streamtheworld.com'], isRadio = u => { try { const x = new URL(u); return x.protocol === 'https:' && RADIO.some(h => x.hostname.endsWith('.' + h)); } catch { return false; } };
async function radio(r) { try { return await net.fetch(r, { bypassCustomProtocolHandlers: true }); } catch { return new Response('', { status: 502 }); } }      // the request exactly as the page made it: with a plainer one of our own the MP3 stations hang up after two seconds
function make() {
  let at = {}; try { at = JSON.parse(read(look())) || {}; } catch { /* first start */ }
  const area = screen.getPrimaryDisplay().workAreaSize; win = new BrowserWindow({ width: Math.min(1600, Math.round(area.width * .85)), height: Math.min(900, Math.round(area.height * .85)), minWidth: 640, minHeight: 400, show: false, fullscreen: at.full !== false, backgroundColor: '#1d1714', title: 'PEPI: Drive', icon: path.join(__dirname, 'icon.png'), autoHideMenuBar: true,
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, sandbox: true, backgroundThrottling: false, spellcheck: false } });
  win.removeMenu(); win.once('ready-to-show', () => win.show()); const c = win.webContents, full = v => { win.setFullScreen(v); };
  const say = () => { c.send('full', win.isFullScreen()); try { fs.writeFileSync(look(), JSON.stringify({ full: win.isFullScreen() })); } catch { /* not important */ } }; win.on('enter-full-screen', say); win.on('leave-full-screen', say);
  c.on('before-input-event', (e, k) => { if (k.type !== 'keyDown' || k.isAutoRepeat) return; if (k.key === 'F11' || k.key === 'Enter' && k.alt) { e.preventDefault(); full(!win.isFullScreen()); } else if (k.key === 'Escape') c.send('esc'); });
  c.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  c.on('will-navigate', (e, u) => { if (!mayLoad(u)) e.preventDefault(); }); c.on('will-attach-webview', e => e.preventDefault()); c.on('zoom-changed', () => c.setZoomFactor(1));
  c.on('render-process-gone', (e, d) => { if (d.reason !== 'clean-exit' && !make.again) { make.again = true; c.reload(); } });      // the graphics driver gave up once: the trip is saved, open it again
  ipcMain.handle('full', () => { full(!win.isFullScreen()); }); ipcMain.handle('is-full', () => win.isFullScreen()); ipcMain.handle('quit', () => app.quit()); win.on('closed', () => { win = null; }); const code = room(process.argv); win.loadURL(HOME + (code ? '#' + code : ''));
}
app.whenReady().then(() => {
  const s = session.defaultSession; s.setPermissionRequestHandler((c, what, ok, how) => ok(['pointerLock', 'fullscreen', 'keyboardLock'].includes(what) || what === 'media' && how?.mediaTypes?.every(t => t === 'audio'))); s.setPermissionCheckHandler((c, what, from, how) => ['pointerLock', 'fullscreen', 'keyboardLock'].includes(what) || what === 'media' && how?.mediaType === 'audio');      // the microphone for voice chat, never a camera
  s.protocol.handle('https', async r => isRadio(r.url) && r.method === 'GET' ? radio(r) : mayLoad(r.url) && r.method === 'GET' ? new Response(await page(), { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-pepi-from': from } }) : new Response('', { status: 404 }));      // nothing but the game and its radio is ever loaded; meeting friends uses sockets, which do not pass here
  ipcMain.handle('game', () => state); renew(); make(); setTimeout(watch, 8000);
});
// The program itself: a newer one among the releases on GitHub is fetched while you play. The menu says so and offers to restart; else it is put in when you quit. If any of it fails, the old one goes on.
let fresh = null, updater = null; const tell = o => { fresh = o; win?.webContents.send('update', o); };
function renew() {
  ipcMain.handle('version', () => app.getVersion()); ipcMain.handle('update', () => fresh); ipcMain.handle('renew', () => { if (fresh?.ready) updater.quitAndInstall(true, true); });
  if (!app.isPackaged || process.platform !== 'win32' || process.env.PEPI_NET === 'off') return;
  try { const u = updater = require('electron-updater').autoUpdater; let v = '', last = -1; u.disableDifferentialDownload = true; u.on('error', () => { if (fresh) tell(null); }); u.on('update-available', i => { v = i.version; tell({ v, at: 0 }); }); u.on('download-progress', p => { const at = Math.floor(p.percent); if (at > last) { last = at; tell({ v, at }); } }); u.on('update-downloaded', i => tell({ v: i.version, ready: true })); setTimeout(() => u.checkForUpdates().then(r => r?.downloadPromise).catch(() => {}), 15000); } catch { /* still plays */ }
}
app.on('before-quit', () => session.defaultSession.flushStorageData()); app.on('window-all-closed', () => app.quit());
