// MODS=passengers node test/passengers/run.mjs lean.js[,more.js] [outdir]   Glues prelude.js + the scripts together and hands them to test/shot.mjs.
import { readFileSync, writeFileSync, mkdtempSync } from 'fs'; import { join } from 'path'; import { tmpdir } from 'os'; import { spawnSync } from 'child_process';
const at = f => new URL(f, import.meta.url).pathname, f = join(mkdtempSync(join(tmpdir(), 'pax-')), 'all.js');
writeFileSync(f, ['prelude.js', ...process.argv[2].split(',')].map(n => readFileSync(at(n), 'utf8')).join('\n'));
const r = spawnSync('node', [at('../shot.mjs'), f, ...(process.argv[3] ? [process.argv[3]] : [])], { stdio: 'inherit', env: { MODS: 'passengers', ...process.env } }); process.exit(r.status);
