// How a version is called. Every commit on main counts as one build, and everything that compares versions uses that plain number (version.txt, the page's meta tag, the desktop app).
// From build 100 on it is shown as v0.1.0, v0.1.1 ... To begin v0.2, add the build it starts with: [140, '0.2']
const FROM = [[100, '0.1'], [168, '0.2'], [202, '0.3']];
export const called = n => { const s = FROM.filter(([b]) => n >= b).pop(); return s ? `v${s[1]}.${n - s[0]}` : `Version ${n}`; };
