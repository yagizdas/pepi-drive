// toys: what is special about these things: { kind: { name, tint, over } }, see tools/forge/README.md
const of = (...c) => ({ tint: ({ v = 0 }) => c[v] ?? c[0] });
export default {
  gasbottle: of('#d9772b', '#5d8f9c', '#b9b23c'), duck: of('#f0c02e', '#e8703a', '#4aa3b5'), bouncer: of('#3a7fd0', '#e8703a'), poopswirl: of('#7a4a26', '#5d3a1f', '#8a5f2c'),
};
