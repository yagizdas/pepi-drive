// node tools/arrangedversions.mjs <file>     Every published version of src/art/arranged.json from git, newest first: [{ v: build, t: when, list }]. The editor for buildings shows them in a menu; it is a file of its own beside the page, so players never load it.
import { execFileSync } from 'child_process'; import { writeFileSync } from 'fs'; import { fileURLToPath } from 'url'; import { resolve } from 'path';
const FILE = 'src/art/arranged.json', MOST = 40;
export function versions(root) {
  const git = (...a) => execFileSync('git', a, { cwd: root, stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 1 << 26 }).toString(), out = []; let top = ''; try { top = git('rev-parse', '--verify', '-q', 'origin/main').trim(); } catch { top = 'HEAD'; } if (process.env.GITHUB_ACTIONS) top = 'HEAD';
  try { for (const l of git('log', '-n', String(MOST), '--format=%H %cI', top, '--', FILE).trim().split('\n').filter(Boolean)) { const [h, t] = l.split(' '); try { out.push({ v: +git('rev-list', '--count', h), t, list: JSON.parse(git('show', `${h}:${FILE}`)) }); } catch { /* broken there */ } } } catch { /* no git here */ } return out;
}
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) { const l = versions(fileURLToPath(new URL('..', import.meta.url))); writeFileSync(process.argv[2], JSON.stringify(l)); console.log(`${l.length} published versions of the buildings`); }
