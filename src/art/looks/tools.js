// tools: what is special about these things: { kind: { name, tint, over } }, see tools/forge/README.md
import { SPRAY } from '../props.js';
const H = Math.PI / 2;

export default {
  spraycan: { tint: ({ v }) => SPRAY[v % 12] },
  cardbox: { name: ({ on }) => on ? 'cardboxOpen' : 'cardbox' },
  filmpack: { over: ({ label }) => label('film', .092, .05, 0, .018, .0156) },
  patchkit: { over: ({ label }) => label('patch', .118, .074, 0, .0226, 0, -H) },
  fusetin: { over: ({ label }) => label('fuse', .072, .048, 0, .0176, 0, -H) },
};
