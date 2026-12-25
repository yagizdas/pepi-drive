// node build.mjs [out.html]   TEST=1 keeps the test hooks (window.PEPI) in
import { execFileSync } from 'child_process'; import { build } from 'esbuild'; import { readFileSync as read, writeFileSync as write, readdirSync as dir } from 'fs';
const out = process.argv[2] || 'index.html', test = !!process.env.TEST, at = p => new URL(p, import.meta.url).pathname;
const all = dir(at('src/mods')).filter(f => f.endsWith('.js')).map(f => f.slice(0, -3)).sort(), want = process.env.MODS === undefined ? all : process.env.MODS.split(',').filter(Boolean);
const mods = { name: 'mods', setup(b) { b.onResolve({ filter: /^mods$/ }, () => ({ path: 'mods', namespace: 'mods' })); b.onLoad({ filter: /.*/, namespace: 'mods' }, () => ({ contents: want.map(m => `import './mods/${m}.js';`).join('\n'), resolveDir: at('src') })); } };
// the number in the corner of the menu: how many commits there are; with changes on top, the number the next one gets. Needs the whole history (fetch-depth 0 in the workflow)
let version = 0; try { const git = (...a) => execFileSync('git', a, { cwd: at('.'), stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(); version = +git('rev-list', '--count', 'HEAD') + (git('status', '--porcelain') ? 1 : 0); } catch { /* a copy without git */ }
const r = await build({ plugins: [mods], entryPoints: [at('src/main.js')], bundle: true, minify: !test, format: 'esm', target: 'es2022', write: false, legalComments: 'none', define: { __TEST__: String(test), __VERSION__: String(version) }, loader: { '.json': 'json', '.jpg': 'dataurl' } });
const parts = { '/*CSS*/': read(at('src/style.css'), 'utf8'), '/*JS*/': r.outputFiles[0].text.replace(/<\/script/g, '<\\/script') };
let h = read(at('src/template.html'), 'utf8'); for (const [k, v] of Object.entries(parts)) h = h.replace(k, () => v);
write(out, h); console.log(out, (h.length / 1048576).toFixed(2) + ' MB');
