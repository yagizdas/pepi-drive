// node test/goal/run.mjs script.js [outdir]   Puts strip.js (a plain test road) in front of the script and hands it to test/shot.mjs. Env: MODS, QUERY.
import { readFileSync, writeFileSync, mkdtempSync } from 'fs'; import { tmpdir } from 'os'; import { join, resolve } from 'path'; import { spawnSync } from 'child_process';
const at = p => new URL(p, import.meta.url).pathname, tmp = join(mkdtempSync(join(tmpdir(), 'goal-')), 'script.js');
writeFileSync(tmp, readFileSync(at('strip.js'), 'utf8') + '\n' + readFileSync(resolve(process.argv[2]), 'utf8'));
process.exit(spawnSync('node', [at('../shot.mjs'), tmp, ...process.argv.slice(3)], { stdio: 'inherit', env: { MODS: 'goal', ...process.env } }).status);
