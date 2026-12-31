// Notes which functions of the game ran in this thread, for test/fast/touch.mjs. Without FAST_SEEN (a folder) it does nothing.
import { Session } from 'inspector'; import { writeFileSync } from 'fs'; import { basename, join } from 'path'; import { threadId } from 'worker_threads';
const dir = process.env.FAST_SEEN; let s = null;
export const begin = () => { if (!dir) return; s = new Session(); s.connect(); s.post('Profiler.enable'); s.post('Profiler.startPreciseCoverage', { callCount: false, detailed: false }); };
export const end = bundle => { if (!s) return; s.post('Profiler.takePreciseCoverage', (e, r) => { if (e) return; const o = r.result.find(x => x.url.endsWith('/' + basename(bundle))); if (o) writeFileSync(join(dir, `${process.pid}-${threadId}.json`), JSON.stringify({ bundle, ran: o.functions.filter(f => f.functionName !== '' || f.ranges[0].startOffset > 0).filter(f => f.ranges[0].count).map(f => f.ranges[0].startOffset) })); }); s.disconnect(); s = null; };
export const whole = () => { if (dir) writeFileSync(join(dir, 'whole'), ''); };      // the test came to its end and everybody has handed in their notes
