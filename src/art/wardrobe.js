// Every kind of surface the places along the road are made of, once each, as a triangle without a size. mods/ready.js has them drawn while the game starts:
// the first drawing of a new kind holds the picture up for a third of a second to two seconds on Windows (the driver translates it then, not earlier), and the first house brings twenty of them at once.
// Which ones are missing here: visit every kind of place and list what G.renderer.info.programs gets that was not there before.
import * as T from 'three';
import { OUT, METAL, PAVE, SAND, roomCoat } from './buildings.js';
import { coat } from './real.js';
import { paint } from './models.js';

export function wardrobe() {
  const geos = {}, geo = (col, uv = 1) => geos[col + '|' + uv] ||= (() => { const g = new T.BufferGeometry(), put = (n, k, v = 0) => g.setAttribute(n, new T.BufferAttribute(new Float32Array(3 * k).fill(v), k)); put('position', 3); put('normal', 3); if (uv) put('uv', 2); if (col) put('color', col, 1); return g; })();
  const map = new T.DataTexture(new Uint8Array(4).fill(255), 1, 1); map.colorSpace = T.SRGBColorSpace; map.needsUpdate = true; const inside = roomCoat(), room = { open: inside.userData.open, base: inside.userData.base }, S = o => new T.MeshStandardMaterial(o), B = o => new T.MeshBasicMaterial(o), clear = { transparent: true, opacity: .5 };
  return [
    [geo(4, 0), PAVE, SAND], [geo(3, 0), OUT, METAL, inside], [geo(3), ...['matte', 'enamel', 'metal', 'dark', 'glass'].map(k => coat(k, room)), S({ vertexColors: true, ...clear })],
    [geo(0), ...[{ map }, { map, glass: 1 }, { map: null }, { map: null, glass: 1 }].flatMap(p => [paint(p, room), paint(p)]), S({ map, alphaTest: .5 }), S({ map }), B({ map, alphaTest: .5 }), B({}), B(clear), B({ map, ...clear }), B({ ...clear, side: T.DoubleSide, forceSinglePass: true }), S({ ...clear, side: T.DoubleSide, forceSinglePass: true })],
  ].flatMap(([g, ...l]) => l.map(m => { const o = new T.Mesh(g, m); o.receiveShadow = true; return o; }));
}
