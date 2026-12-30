// household: what is special about these things: { kind: { name, tint, over } }, see tools/forge/README.md
export default {
  vase: { name: ({ v }) => v ? 'vase_lava' : 'vase' },
  // the title is a patch of smooth leather glued on the cloth
  book: { tint: ({ v }) => ['#7c2f2a', '#2d5546', '#39415f'][v], over: ({ label }, { v }) => label('book' + v, .082, .111, .007, .018, .0219) },
  // rings and pupils that always glow, sunk into the block
  oddcube: { over: ({ glowB: g }) => { const H = Math.PI / 2; for (const [x, y, z, rx, ry] of [[0, 0, 1, 0, 0], [0, 0, -1, 0, 0], [1, 0, 0, 0, H], [-1, 0, 0, 0, H], [0, 1, 0, H, 0]]) { const k = .0546; g.torus(.0279, .0010, '#fff', x * k, y * k, z * k, rx, ry, 0, 24); g.ball(.0016, '#fff', x * .0591, y * .0591, z * .0591, 1, 6); } } },
};
