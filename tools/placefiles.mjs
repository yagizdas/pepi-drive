// For esbuild (build.mjs, test/fast/bundle.mjs): `import { FILES, SHAPES } from 'placefiles'` is every src/art/places/*.json by its name, packed (a tenth of the size; src/art/filed.js unpacks one when it is needed), and the shapes they are made of (src/art/filed.js). A new file is in the game without a word anywhere else.
import { readdirSync, readFileSync } from 'fs'; import { deflateRawSync } from 'zlib'; import { join } from 'path';
export const placefiles = src => ({ name: 'placefiles', setup(b) {
  const at = join(src, 'art/places'), list = d => { try { return readdirSync(join(at, d)).filter(f => f.endsWith('.json')).map(f => f.slice(0, -5)).sort(); } catch { return []; } }, q = JSON.stringify;
  b.onResolve({ filter: /^placefiles$/ }, () => ({ path: 'placefiles', namespace: 'placefiles' }));
  b.onLoad({ filter: /.*/, namespace: 'placefiles' }, () => { const a = list(''), s = list('shapes'); return { resolveDir: a.length ? at : src, contents: [...s.map((f, i) => `import s${i} from ${q('./shapes/' + f + '.json')};`), `export const FILES = { ${a.map(f => q(f) + ': ' + q(deflateRawSync(JSON.stringify(JSON.parse(readFileSync(join(at, f + '.json'), 'utf8'))), { level: 9 }).toString('base64')))} }, SHAPES = { ${s.map((f, i) => q(f) + ': s' + i)} };`].join('\n'), watchDirs: a.length ? [at] : [] }; });
} });
