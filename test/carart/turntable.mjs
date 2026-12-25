// node test/carart/turntable.mjs [outdir] [id,id,...|parts|stats]   Photographs every vehicle and part without the game around it.
import { build } from 'esbuild'; import { mkdtempSync, writeFileSync, mkdirSync } from 'fs'; import { tmpdir } from 'os'; import { join, resolve } from 'path'; import { pathToFileURL } from 'url'; import puppeteer from 'puppeteer-core';
const here = new URL('.', import.meta.url).pathname, tmp = mkdtempSync(join(tmpdir(), 'carart-')), out = resolve(process.argv[2] || tmp), want = (process.argv[3] || '').split(',').filter(Boolean); mkdirSync(out, { recursive: true });
const r = await build({ entryPoints: [join(here, 'page.js')], bundle: true, format: 'esm', target: 'es2022', write: false, sourcemap: 'inline' });
writeFileSync(join(tmp, 'i.html'), `<!doctype html><meta charset=utf8><style>body{margin:0;background:#222}canvas{display:block}</style><canvas id=c width=1680 height=1050></canvas><script type=module>${r.outputFiles[0].text.replace(/<\/script/g, '<\\/script')}</script>`);
const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, protocolTimeout: 240000, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--window-size=1680,1050', `--user-data-dir=${join(tmp, 'profile')}`] }); let bad = 0;
try {
  const p = await b.newPage(); await p.setViewport({ width: 1680, height: 1050 }); p.on('console', m => { if (m.type() === 'error') bad++; console.log(`[${m.type()}]`, m.text()); }); p.on('pageerror', e => { bad++; console.log('[pageerror]', e.stack || e.message); });
  await p.goto(pathToFileURL(join(tmp, 'i.html')).href); await p.waitForFunction('window.ART', { timeout: 30000 });
  const jobs = await p.evaluate(w => window.ART.jobs(w), want);
  for (const j of jobs) { const info = await p.evaluate(j => window.ART.draw(j), j); if (j !== 'stats') await p.screenshot({ path: join(out, j.replace(/[^a-zA-Z0-9_-]+/g, '_') + '.png') }); if (info) console.log(j, typeof info === 'string' ? info : JSON.stringify(info)); }
} finally { await b.close(); } console.log(out, bad ? `${bad} error(s)` : 'no errors'); process.exit(bad ? 1 : 0);
