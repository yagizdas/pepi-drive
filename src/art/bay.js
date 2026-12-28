// The place in a car where the bomb waits: a steel tub behind the lid (art/heart.js hatch), rails, two telescopic pistons and the steel case with the bomb folded up in it. What drives it: src/mods/heart.js.
//   bay(w, h) → group; 0 is the middle of the opening, +z out of the car, y towards the hinge, w and h the opening in metres
//   userData.set(u, open, lamp, q, p): u 0 case at rest, 1 pushed straight out, 2 at p with the turn q (both seen from the group). open 0..1: the case comes apart in two halves. lamp 0..1: red to green
//   userData.case: the case itself. LONG: how long it is
// The panels of the cars have no holes. So all of this carries a shader that shows what lies inside the car only along lines of sight through the opening, and gives it the depth of the opening: nothing sticks out of the car anywhere, and whoever stands in front of the lid hides it as usual.
import * as T from 'three';
import { PI, clamp, lerp, smooth, kit, group } from '../lib.js';

export const LONG = .86; const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), DEEP = LONG + .22;
const see = (m, u) => {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;').replace('#include <project_vertex>', '#include <project_vertex>\nvAt=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;uniform mat4 uBay,projectionMatrix;uniform vec3 uGap,uLamp,uTub;').replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
      vec3 bp=(uBay*vec4(vAt,1.)).xyz,bc=(uBay*vec4(cameraPosition,1.)).xyz;gl_FragDepth=gl_FragCoord.z;
      bool bin=bp.z<0.&&bp.z>-uTub.z&&abs(bp.x)<uTub.x&&abs(bp.y)<uTub.y;      // beside and below the tub it is out in the open again
      if(bin){
        if(bc.z<=0.)discard;float bt=bc.z/(bc.z-bp.z);vec2 bh=abs(mix(bc.xy,bp.xy,bt));if(bh.x>uGap.x||bh.y>uGap.y)discard;
        float bl=length(bp-bc),bs=bl*(1.-bt),co=max((bc.z-bp.z)/bl,.15);vec3 bv=(viewMatrix*vec4(vAt,1.)).xyz*bt;bv*=1.-min(.5,uGap.z*(1.-.9*bs/(bs+.5))/co/length(bv));
        gl_FragDepth=.5*(projectionMatrix[2][2]*bv.z+projectionMatrix[3][2])/-bv.z+.5;
      }`);
    if (m.isMeshStandardMaterial) s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', 'if(bin){float bd=distance(bp,vec3(0.,uGap.y,-.16));totalEmissiveRadiance+=diffuseColor.rgb*uLamp*(.5/(1.+bd*bd*22.));diffuseColor.rgb*=.16+.84*exp(bp.z*3.2);}');
  }; m.customProgramCacheKey = () => 'bay' + m.type; return m;
};
const rod = (mat, r) => { const k = kit(); k.cyl(1, 1, 1, '#c9ced0', 0, .5, 0, 0, 0, 0, 14); const c = kit(); c.cyl(1.35, 1.35, .022, '#2c3032', 0, 0, 0, 0, 0, 0, 14); const parts = [1, .8, .62].map(f => { const a = k.mesh(mat), b = c.mesh(mat); a.scale.set(r * f, 1, r * f); b.scale.set(r * f, 1, r * f); return [a, b]; }), g = group(...parts.flat()), d = V(), up = V(0, 1, 0); g.userData.span = (a, b) => { d.copy(b).sub(a); const l = d.length(); g.visible = l > .012; if (!g.visible) return; g.position.copy(a); g.quaternion.setFromUnitVectors(up, d.divideScalar(l)); parts.forEach(([x, y], i) => { x.position.y = l * i / 3; x.scale.y = l / 3; y.position.y = l * (i + 1) / 3 - .012; }); }; return g; };

export function bay(w, h, up = false) {                                      // up: the opening is on top, so the case comes out head first and stands the right way round already
  const uni = { uBay: { value: new T.Matrix4() }, uGap: { value: V(w / 2, h / 2, .004) }, uLamp: { value: V() }, uTub: { value: V(w / 2 + .04, h / 2 + .04, DEEP + .04) } }, steel = see(new T.MeshStandardMaterial({ vertexColors: true, metalness: .55, roughness: .42 }), uni), hot = see(new T.MeshBasicMaterial({ color: '#f00', toneMapped: false }), uni);
  const W = w + .012, H = h + .012, t = .02, a = '#8b9194', b = '#6d7376', dk = '#33383a', ye = '#d9a520', k = kit();
  /* the tub: closed on all sides, plates with ribs and rivets */ for (const s of [-1, 1]) k.box(t, H + t * 2, DEEP, a, s * (W + t) / 2, 0, -DEEP / 2).box(W, t, DEEP, b, 0, s * (H + t) / 2, -DEEP / 2); k.box(W + t * 2, H + t * 2, t, b, 0, 0, -DEEP);
  for (let i = 0; i < 5; i++) { const z = -.09 - i * .22; for (const s of [-1, 1]) { k.box(.008, H, .028, dk, s * (W / 2 - .004), 0, z); for (const y of [-.32, .32]) k.cyl(.005, .005, .012, a, s * (W / 2 - .006), y * H, z, 0, 0, PI / 2, 8); } k.box(W, .008, .028, dk, 0, H / 2 - .004, z); }
  for (const s of [-1, 1]) k.box(.022, .012, DEEP - .03, '#b9bfc1', s * W * .30, -H / 2 + .006, -DEEP / 2);      // the rails
  /* the frame round the opening hides that the panel behind it is bent */ for (const s of [-1, 1]) k.box(.016, h + .032, .012, dk, s * (w / 2 + .008), 0, .003).box(w, .016, .012, dk, 0, s * (h / 2 + .008), .003);
  const tub = k.mesh(steel), l = kit(); l.box(w * .5, .006, .02, '#fff', 0, H / 2 - .012, -.16); for (const s of [-1, 1]) l.box(.005, .012, .03, '#fff', s * (W / 2 - .010), H * .2, -.05); const lamps = l.mesh(hot);
  /* the case: y along it, as the bomb stands in it. e: the end it is pushed out with */
  const cw = w - .034, ch = h - .036, e = up ? 1 : -1, L = LONG, halves = [-1, 1].map(s => {
    const c = kit(), g = kit(), q = cw / 2, m = .009, x = s * (q - m / 2), P = '#7b8274', R = '#59605a'; c.box(m, L, ch, P, x, 0, 0).box(q, L, m, P, s * q / 2, 0, ch / 2 - m / 2).box(q, L, m, P, s * q / 2, 0, -ch / 2 + m / 2); for (const y of [-1, 1]) c.box(q, .014, ch, dk, s * q / 2, y * (L / 2 - .007), 0);
    for (const y of [-.30, -.02, .26]) c.box(q, .034, ch + .010, R, s * q / 2, y, 0).box(.006, .034, ch, R, s * (q + .002), y, 0); for (let i = 0; i < 4; i++) c.box(q / 4 + .0005, .05, ch + .004, (i + (s > 0)) % 2 ? ye : '#15120e', s * (i + .5) * q / 4, e * (L / 2 - .062), 0).box(q / 4 + .0005, .004, ch * .94, (i + (s > 0)) % 2 ? ye : '#15120e', s * (i + .5) * q / 4, e * (L / 2 + .001), 0);
    for (const y of [-.16, .12]) c.box(.03, .05, .012, '#c4c9cb', s * .016, y, ch / 2 + .004);      // the catches along the seam
    if (s > 0) { const r = Math.min(.062, q * .42), z = ch / 2 + .002; c.cyl(r, r, .004, ye, q * .52, .19, z, PI / 2, 0, 0, 28).cyl(r * .17, r * .17, .006, '#15120e', q * .52, .19, z, PI / 2, 0, 0, 14); for (let i = 0; i < 3; i++) c.add(new T.CylinderGeometry(r * .86, r * .86, .0055, 8, 1, false, i * PI * 2 / 3, PI / 3), '#15120e', q * .52, .19, z, PI / 2); }
    g.box(.012, L * .5, .004, '#fff', s * .007, -.02, ch / 2 + .001).box(q * .5, .006, ch * .16, '#fff', s * q * .25, e * (L / 2 + .002), 0); return group(c.mesh(steel), g.mesh(hot));
  });
  const bar = kit(), by = -e * (L / 2 + .018); bar.box(cw * .86, .028, Math.min(.05, ch * .6), dk, 0, by, 0).cyl(.011, .011, cw * .98, '#c9ced0', 0, by, 0, 0, 0, PI / 2, 12); const box = group(...halves, bar.mesh(steel)), px = w * .27, r = Math.min(.021, h * .11), rods = [-1, 1].map(s => [rod(steel, r), rod(steel, r * .92), s]), knee = kit(); knee.cyl(r * 1.5, r * 1.5, px * 2 + r * 4, dk, 0, 0, 0, 0, 0, PI / 2, 16).cyl(r * .8, r * .8, px * 2 + r * 6, '#c9ced0', 0, 0, 0, 0, 0, PI / 2, 12); const joint = knee.mesh(steel);
  const g = group(tub, lamps, box, joint, ...rods.flatMap(o => [o[0], o[1]])), red = new T.Color('#ff2a12'), green = new T.Color('#5dff3a'), KNEE = up ? .8 : .12, q0 = new T.Quaternion().setFromAxisAngle(V(1, 0, 0), up ? PI / 2 : -PI / 2), A = V(), B = V(), E = V(), at = V(); g.userData.case = box; g.userData.back = -DEEP;
  g.traverse(o => { o.raycast = () => {}; if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; o.onBeforeRender = () => { uni.uBay.value.copy(g.matrixWorld).invert(); }; } });
  g.userData.lid = v => { uni.uGap.value.z = lerp(.004, .022, clamp(v)); };
  g.userData.set = (u, open, lamp, q, p) => {
    const out = clamp(u), sw = clamp(u - 1), z0 = -L / 2 - .05, z1 = L / 2 + .036 + KNEE; at.set(0, 0, lerp(z0, z1, out)); box.quaternion.copy(q0); if (sw > 0) { A.set(at.x, at.y, at.z); const s = smooth(.05, .85, sw), d = smooth(.25, 1, sw); A.lerp(p, s); B.copy(at).lerp(p, d); /* back first, down later */ at.set(lerp(at.x, p.x, s), 0, 0); at.y = up ? A.y : B.y; at.z = up ? B.z : A.z; box.quaternion.slerp(q, smooth(.10, .95, sw)); }
    box.position.copy(at); halves.forEach((o, i) => { o.position.x = (i ? 1 : -1) * .13 * open; }); for (const o of box.children) for (const m of o.isMesh ? [o] : o.children) m.castShadow = u > .5;
    for (const [one, two, s] of rods) { A.set(s * px, 0, -DEEP + .03); B.set(s * px, by + (up ? -.012 : .012), 0).applyQuaternion(box.quaternion).add(at); E.set(s * px, 0, KNEE); if (u <= 1) { one.userData.span(A, B); two.visible = false; } else { one.userData.span(A, E); two.userData.span(E, B); } } joint.visible = u > 1; joint.position.set(0, 0, KNEE);
    const c = hot.color.copy(red).lerp(green, lamp); uni.uLamp.value.set(c.r, c.g, c.b).multiplyScalar(2.2);
  };
  g.userData.off = () => { g.removeFromParent(); g.traverse(o => o.geometry?.dispose()); steel.dispose(); hot.dispose(); }; g.userData.set(0, 0, 0); return g;
}
