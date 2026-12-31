// node tools/forge/run.mjs tools/forge/make/<file>.py name ... [-q]    runs one file of make/ in Blender and prints only what matters. -q: a rough bake to judge the shape by.   BLENDER: where blender is; FORGE_OUT, FORGE_CACHE: see forge.py
import { spawn } from 'child_process'; import { slot } from './slot.mjs'; const [file, ...a] = process.argv.slice(2), free = await slot('bake', 5);
import { readFileSync, writeFileSync, mkdtempSync } from 'fs'; import { tmpdir } from 'os'; import { join, dirname } from 'path'; import { fileURLToPath, pathToFileURL } from 'url'; import { tidy } from '../../test/chrome.mjs';
if (/car_/.test(file)) {      // the numbers of the cars, for car.py
  const root = fileURLToPath(new URL('../..', import.meta.url)), { CARS, TRAILERS } = await import(pathToFileURL(join(root, 'src/cardata.js')).href), t = readFileSync(join(root, 'src/art/cars.js'), 'utf8'), i = t.indexOf('const LOOK = {') + 13, to = join(mkdtempSync(join(tmpdir(), 'forge-')), 'cars.json');
  writeFileSync(to, JSON.stringify({ cars: { ...CARS, ...TRAILERS }, look: Function('return ' + t.slice(i, t.indexOf('\n};', i) + 2))() })); process.env.FORGE_CARS = to; tidy(dirname(to));
}
const p = spawn(process.env.BLENDER || 'blender', ['-b', '--factory-startup', '--python-exit-code', '1', '--python', file, '--', ...a]); let rest = '';
const say = d => { const l = (rest + d).split(/\r?\n/); rest = l.pop(); for (const s of l) if (s.trim() && !/^Fra:|^Saved|Blender quit|INFO|Baking map|^Blender \d|^Read prefs/.test(s)) console.log(s.slice(0, 400)); }; p.stdout.on('data', say); p.stderr.on('data', say); p.on('close', c => { say('\n'); free(); process.exit(c ?? 1); }); p.on('error', e => { console.log('no Blender: set BLENDER.', e.message); free(); process.exit(1); });
