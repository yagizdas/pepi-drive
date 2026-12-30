// Several people (or agents) work here at the same time: at most n of a kind run at once on this computer, the rest wait their turn.   const free = await slot('view', 3); ... free();
import { mkdirSync, rmdirSync, statSync } from 'fs'; import { tmpdir } from 'os'; import { join } from 'path';
export async function slot(kind, n) {
  for (;;) {
    for (let i = 0; i < n; i++) { const d = join(tmpdir(), `forge-slot-${kind}-${i}`); try { mkdirSync(d); let on = true; const free = () => { if (on) try { on = false; rmdirSync(d); } catch { } }; process.on('exit', free); for (const s of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(s, () => process.exit(1)); return free; } catch { try { if (Date.now() - statSync(d).mtimeMs > 6e5) rmdirSync(d); } catch { } } }
    await new Promise(r => setTimeout(r, 250));
  }
}
