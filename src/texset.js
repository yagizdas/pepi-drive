// How the pictures on things are read: smaller copies for far away (mipmaps), how those are mixed (filter), how sharp they stay where one looks along them (anisotropy), and a shift towards the finer or the coarser copy (bias).
// The menu changes all four while the game runs. Imports nothing of the game (look.js needs it first).
// Left alone: pictures without smaller copies (screens, sheets of numbers), what the game draws into (mirrors, the finished picture), and the menus, which are not pictures on things at all.
import * as T from 'three';
export const TEX0 = { mip: 1, filter: 2, aniso: 8, bias: 0 }, FILTERS = ['Nearest', 'Bilinear', 'Trilinear'];
const now = { ...TEX0 }, all = new Set(), known = new WeakSet(), MIPPED = new Set([T.LinearMipmapLinearFilter, T.LinearMipmapNearestFilter, T.NearestMipmapLinearFilter, T.NearestMipmapNearestFilter]); let R = null, G = null, ext = null, max = 1, shifted = false, told = new WeakMap();
const ours = t => !t.isDataTexture && !t.isData3DTexture && !t.isRenderTargetTexture && !t.isCubeTexture && !t.isDepthTexture && MIPPED.has(t.minFilter);
// every picture that is ever sent to the graphics chip says so here
const was = Object.getOwnPropertyDescriptor(T.Texture.prototype, 'needsUpdate');
Object.defineProperty(T.Texture.prototype, 'needsUpdate', { ...was, set(v) { was.set.call(this, v); if (v !== true || known.has(this)) return; known.add(this); if (!this.onUpdate) { this.onUpdate = put; all.add(new WeakRef(this)); } } });
function put(t) {                                                      // it lies in the chip's hands right now
  if (!G || !ours(t)) return; const k = t.isDataArrayTexture ? G.TEXTURE_2D_ARRAY : G.TEXTURE_2D, f = now.filter; G.texParameteri(k, G.TEXTURE_MAG_FILTER, f ? G.LINEAR : G.NEAREST);
  G.texParameteri(k, G.TEXTURE_MIN_FILTER, !now.mip ? (f ? G.LINEAR : G.NEAREST) : [G.NEAREST_MIPMAP_NEAREST, G.LINEAR_MIPMAP_NEAREST, G.LINEAR_MIPMAP_LINEAR][f]); if (ext) G.texParameterf(k, ext.TEXTURE_MAX_ANISOTROPY_EXT, Math.max(1, Math.min(max, now.aniso)));
}
export const maxAniso = () => max;
if (__TEST__) window.__tex = o => setTextures(o);
export function setTextures(o) {
  const old = JSON.stringify(now); Object.assign(now, o); if (!R || JSON.stringify(now) === old) return;
  for (const r of all) { const t = r.deref(); if (!t) { all.delete(r); continue; } const p = R.properties.has(t) && R.properties.get(t).__webglTexture; if (!p || !ours(t)) continue; R.state.activeTexture(); R.state.bindTexture(t.isDataArrayTexture ? G.TEXTURE_2D_ARRAY : G.TEXTURE_2D, p); put(t); } biasAll();
}
// WebGL has no setting for the bias. So every shader that reads such pictures gets a number of its own for it; 0 is what it starts with, and as long as nobody moves it nothing has to be sent
const READS = /uniform sampler2D(?:Array)? (?:map|t_\w+)\s*;/, HEAD = '#define texture2D texture\n', WITH = 'uniform highp float uBias;\n#define texture2D(s,u) texture(s,u,uBias)\n#define textureGrad(s,u,x,y) textureGrad(s,u,(x)*exp2(uBias),(y)*exp2(uBias))\n';
function biasAll() { if (!now.bias && !shifted) return; shifted = true; let any = false; for (const p of R.info.programs) { if (told.get(p) === now.bias || !p.isReady()) continue; told.set(p, now.bias); const at = G.getUniformLocation(p.program, 'uBias'); if (!at) continue; any = true; G.useProgram(p.program); G.uniform1f(at, now.bias); } if (any) { R.state.useProgram(null); G.useProgram(null); } }
export const tickTextures = () => { if (now.bias && R) biasAll(); };     // shaders that were built since
export function useTextures(renderer) {
  R = renderer; G = R.getContext(); ext = G.getExtension('EXT_texture_filter_anisotropic'); max = R.capabilities.getMaxAnisotropy() || 1; const src = G.shaderSource.bind(G);
  G.shaderSource = (s, text) => src(s, text.includes('#define varying in') && READS.test(text) ? text.replace(HEAD, WITH) : text);
}
