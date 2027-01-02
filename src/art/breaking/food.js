// How things break: what one eats. What the fields mean: index.js
export default {
  watermelon: { cuts: 5, full: true, rough: .006, grain: .03, core: (p, d) => d < .012 ? ['peel', '#dfe8b8'] : d < .02 ? ['flesh', '#f0b8a0'] : ['flesh', '#d8342f'] },
};
