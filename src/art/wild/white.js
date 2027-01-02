// Salt and glass. How this works: index.js. Modelled in tools/forge/make/site_wildwhite.py
// What breaks is drawn of its pieces: 'strike_a', 'strike_b' ... stand there together; '_in' is the break, which only shows on a piece that lies there
import { has } from '../moulds.js';
const W = 'wildwhite/';
export default (S, t) => {
  const put = (k, n, o) => t.mould(k, W + n, o), whole = (name, group, o) => { S[name] = [group, k => put(k, name, o)]; S[name].lo = k => put(k, name + '_lo', o); };
  const broken = (name, group, parts) => { const L = [...parts].map(c => name + '_' + c); S[name] = [group, k => { for (const n of L) put(k, n); }]; S[name].lo = k => put(k, name + '_lo'); S[name].bits = L.map(n => k => { put(k, n); if (has(W + n + '_in')) put(k, n + '_in'); }); };
  broken('crystal', 'solid', 'abcde'); whole('cone', 'solid'); whole('saltrock', 'solid'); whole('comb', 'solid', { wear: { paint: .55, iron: .7 } });
  broken('shards', 'shard', 'abcdef'); broken('strike', 'shard', 'abcdef'); whole('spire', 'shard'); whole('puddleglass', 'shard'); whole('goldrock', 'solid');
};
export const hit = {
  crystal: { gives: { k: 'box', F: 5e4, kg: 45, snd: 'crate_break', puff: '#f4ece6' }, solid: [[{ box: [1.1, .62, .95], y: .25 }]] },
  cone: { solid: [[{ cyl: [1.05, .5], y: .2 }, { cyl: [.6, .6], y: .7 }]] },
  saltrock: { solid: [[{ cyl: [1.95, 3.4], x: -1, y: .3 }, { cyl: [1.7, 2.8], x: .75, z: -.1, y: .1 }, { cyl: [1.1, 1.7], x: 2.45, z: .5, y: .1 }]] },
  comb: { solid: [[{ box: [5.2, 1.2, .26], y: .62 }, { box: [1.14, 1.0, 1.3], y: .5, z: -1.25 }]] },
  shards: { gives: { k: 'box', F: 6e4, kg: 45, snd: 'glass_break', puff: '#cfeee0' }, solid: [[{ cyl: [.5, 2.1], y: .9 }]] },
  strike: { gives: { k: 'box', F: 1.5e5, kg: 70, snd: 'glass_break', puff: '#cfeee0' }, solid: [[{ cyl: [.2, 3.4], y: 1.6 }]] },
  spire: { solid: [[{ cyl: [.6, 6.6], y: 3.1 }, { box: [3, 2, 1.7], y: .8 }]] },
  goldrock: { solid: [[{ ball: .9, y: .1 }]] },
};
