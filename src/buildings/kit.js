// Building primitives and small props. y is always the BOTTOM of a part, so things stack easily.
// Every helper returns a geometry or a (nested) array of them; finish() paints, trims and merges.
import * as THREE from 'three';
import { box, cyl, wedge, part, merge } from '../geo.js';

const PI = Math.PI;
/** Repeatable noise 0..1, so every player gets the same model. */
export const rnd = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
export const each = (n, f) => Array.from({ length: n }, (_, i) => f(i, i - (n - 1) / 2)); // f(index, offset from the middle)

export const B = (w, h, d, c, x = 0, y = 0, z = 0, ry = 0) => box(w, h, d, c, [x, y + h / 2, z], [0, ry, 0]);
/** Box with a smaller top; tw=w and td=.01 makes a gable, shift moves the top along z. */
export const W = (w, h, d, tw, td, c, x = 0, y = 0, z = 0, ry = 0, shift = 0) => wedge(w, h, d, tw, td, c, [x, y + h / 2, z], [0, ry, 0], shift);
export const C = (rTop, rBottom, h, c, x = 0, y = 0, z = 0, sides = 10) => cyl(rTop, rBottom, h, c, [x, y + h / 2, z], undefined, sides);
/** Lying cylinder, centred. */
export const H = (r, l, c, x, y, z, axis = 'x', sides = 10, r2 = r) => cyl(r, r2, l, c, [x, y, z], axis === 'x' ? [0, 0, -PI / 2] : [PI / 2, 0, 0], sides);
/** Rod between two points (no end caps). */
export function R(a, b, r, c, sides = 4) {
  const A = new THREE.Vector3(...a), D = new THREE.Vector3(...b).sub(A), g = new THREE.CylinderGeometry(r, r, D.length(), sides, 1, true);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), D.clone().normalize()));
  return part(g, c, A.addScaledVector(D, .5).toArray());
}
export const pipe = (pts, r, c, sides = 6) => pts.slice(1).map((p, i) => R(pts[i], p, r, c, sides));
const shape = (pts) => new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
/** Outline in the XY plane, extruded along z and centred; hole is another outline. */
export function P(pts, d, c, x = 0, y = 0, z = 0, ry = 0, hole) {
  const s = shape(pts); if (hole) s.holes.push(shape(hole));
  return part(new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }).translate(0, 0, -d / 2), c, [x, y, z], [0, ry, 0]);
}
/** Floor plan [[x,z]...] raised by h; the top is scaled by t. */
export function F(pts, h, c, x = 0, y = 0, z = 0, t = 1) {
  const g = new THREE.ExtrudeGeometry(shape(pts.map(([a, b]) => [a, -b])), { depth: h, bevelEnabled: false }).rotateX(-PI / 2), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) if (p.getY(i) > h / 2) p.setXYZ(i, p.getX(i) * t, h, p.getZ(i) * t);
  return part(g, c, [x, y, z]);
}
export const oct = (w, d, k) => { const a = w / 2, b = d / 2; return [[-a + k, -b], [a - k, -b], [a, -b + k], [a, b - k], [a - k, b], [-a + k, b], [-a, b - k], [-a, -b + k]]; };
export const trap = (w, tw, h) => [[-w / 2, 0], [w / 2, 0], [tw / 2, h], [-tw / 2, h]];
export const arch = (w, h, n = 8) => each(n + 1, (i) => [Math.cos(i / n * PI) * w / 2, Math.sin(i / n * PI) * h]);
/** Barrel vault along z. */
export const V = (w, h, d, c, x = 0, y = 0, z = 0, ry = 0, n = 8) => P(arch(w, h, n), d, c, x, y, z, ry);
/** Painted panel lying on a surface; give the surface coordinate, it floats 6 cm above. spin turns it in its own plane. */
const FACE = { z: [0, 0, 0, 0, 1], '-z': [0, PI, 0, 0, -1], x: [0, PI / 2, 1, 0, 0], '-x': [0, -PI / 2, -1, 0, 0], y: [-PI / 2, 0, 0, 1, 0] };
export function Q(w, h, c, x, y, z, face = 'z', spin = 0, lift = .06) {
  const [rx, ry, nx, ny, nz] = FACE[face], g = new THREE.PlaneGeometry(w, h); if (spin) g.rotateZ(spin);
  return part(g, c, [x + nx * lift, y + ny * lift, z + nz * lift], [rx, ry, 0]);
}
/** Row of n panels centred on (x,y,z). */
export const row = (n, pitch, w, h, c, x, y, z, face = 'z') => each(n, (_, o) => Q(w, h, c, face.endsWith('x') ? x : x + o * pitch, y, face.endsWith('x') ? z + o * pitch : z, face));
export const S = (r, c, x, y, z, ws = 10, hs = 4, squash = 1) => part(new THREE.SphereGeometry(r, ws, hs, 0, PI * 2, 0, PI / 2).scale(1, squash, 1), c, [x, y, z]);
export const ball = (r, c, x, y, z, detail = 1) => part(new THREE.IcosahedronGeometry(r, detail), c, [x, y, z]);
/** Turn (rx tilts, then ry turns) and move a group. */
export const G = (parts, x = 0, y = 0, z = 0, ry = 0, rx = 0) => [parts].flat(Infinity).filter(Boolean).map((g) => { g.rotateX(rx).rotateY(ry).translate(x, y, z); return g; });
/** Dish looking along +z before tilt (up) and yaw; origin at its back. rim: ring colour; sx, sy stretch it to an oval. */
export function dish(r, face, back, x, y, z, tilt = .6, yaw = 0, sides = 14, depth = .3, rim, sx = 1, sy = 1) {
  const curve = (o) => [0, .4, .75, 1].map((t) => new THREE.Vector2(r * t, r * depth * t * t + o));
  const lathe = (pts, c) => part(new THREE.LatheGeometry(pts, sides), c, undefined, [PI / 2, 0, 0]), f = r * .85;
  const stretch = (g) => { g.scale(sx, sy, 1); g.computeVertexNormals(); return g; };
  return G([[lathe(curve(0), back), lathe(curve(.12).reverse(), face), rim && part(new THREE.TorusGeometry(r, .09 + r * .022, 3, sides), rim, [0, 0, r * depth + .08])].filter(Boolean).map(stretch),
    each(3, (i) => { const a = i * PI * 2 / 3 + PI / 2; return R([Math.cos(a) * r * .8 * sx, Math.sin(a) * r * .8 * sy, r * depth * .6], [0, 0, f], .05 + r * .012, back, 3); }),
    H(r * .07, r * .18, '#3a3a3a', 0, 0, f, 'z', 6)], x, y, z, yaw, -tilt);
}
/** Irregular rock or earth heap: rings of jittered points. */
export function mound(rx, h, rz, c, x, z, seed = 1, n = 10, prof = [[1, 0], [.86, .5], [.55, .85], [.2, 1]]) {
  const pt = (k, i) => { const a = i % n / n * PI * 2, [s, y] = prof[k], j = s * (.86 + .24 * rnd(seed + (i % n) * 7 + k * 3)); return [Math.cos(a) * rx * j, h * (y + (k ? .1 * (rnd(seed * 3 + i % n + k * 17) - .5) : 0)), -Math.sin(a) * rz * j]; };
  const v = []; prof.slice(1).forEach((_, k) => each(n, (i) => v.push(pt(k, i), pt(k, i + 1), pt(k + 1, i + 1), pt(k, i), pt(k + 1, i + 1), pt(k + 1, i))));
  const top = prof.length - 1; each(n, (i) => v.push(pt(top, i), pt(top, i + 1), [0, h, 0]));
  return part(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(v.flat(), 3)), c, [x, 0, z]);
}

const shade = (c, k) => '#' + new THREE.Color(c).multiplyScalar(k).getHexString();
/** Rain streaks and worn paint: thin darker strips hanging from the top edge (y) of a wall of colour c. */
export const streaks = (n, w, x, y, z, c, face = 'z', seed = 1) => each(n, (i, o) => { const s = seed * 9 + i, h = .8 + rnd(s) * 2, at = (o + rnd(s + 40) * .7 - .35) * w / n; return Q(.25 + rnd(s + 7) * .55, h, shade(c, .66 + .14 * rnd(s + 3)), face.endsWith('x') ? x : x + at, y - h / 2, face.endsWith('x') ? z + at : z, face, 0, .03); });
/** Oil and tyre stains on a yard of colour c. */
export const stains = (n, w, d, x, y, z, c, seed = 1) => each(n, (i) => { const s = seed * 13 + i, r = .5 + rnd(s) * 1.1; return part(new THREE.CircleGeometry(r, 7).scale(1, .6 + rnd(s + 5) * .5, 1), shade(c, .6 + rnd(s + 8) * .15), [x + (rnd(s + 1) - .5) * w, y + .085 + i * .006, z + (rnd(s + 2) - .5) * d], [-PI / 2, 0, 0]); });

// Props
export const crates = (x, y, z, c = '#7a6340', s = 1) => [B(1.7 * s, 1.4 * s, 1.7 * s, c, x, y, z, .1), B(1.5 * s, 1.2 * s, 1.5 * s, c, x + 1.8 * s, y, z + .2, -.2), B(1.4 * s, 1.1 * s, 1.4 * s, c, x + .7 * s, y + 1.4 * s, z, .35)];
export const drums = (n, c, x, y, z) => each(n, (i) => C(.5, .5, 1.4, i % 3 ? c : '#5b5148', x + (i % 3) * 1.15, y, z + Math.floor(i / 3) * 1.15, 6));
export const lamp = (x, z, h = 6, ry = 0, c = '#3f4346') => G([C(.09, .14, h, c, 0, 0, 0, 4), B(.14, .12, 1, c, 0, h, .35), B(.4, .16, .55, '#ffe9a8', 0, h - .1, .75)], x, 0, z, ry);
export const ac = (x, y, z, c = '#b4b8b6', s = 1) => [B(1.8 * s, 1.1 * s, 1.8 * s, c, x, y, z), part(new THREE.CircleGeometry(.65 * s, 8), '#2f3335', [x, y + 1.1 * s + .05, z], [-PI / 2, 0, 0])];
export const vent = (x, y, z, h = 1.4, r = .45, c = '#7b8083') => [C(r, r, h, c, x, y, z, 6), C(.05, r * 1.5, r, c, x, y + h, z, 6)];
/** Lattice mast with cross arms and a red light. */
export const mast = (x, y, z, h, c = '#54585a', arms = 3) => [each(3, (i) => { const a = i * 2.094; return R([x + Math.cos(a) * h * .07, y, z + Math.sin(a) * h * .07], [x, y + h, z], .08, c, 3); }), each(arms, (i) => B(h * (.2 - i * .04), .14, .14, c, x, y + h * (.55 + i * .16), z, i * 1.2)), B(.3, .35, .3, '#e2432f', x, y + h, z)];
export const whip = (x, y, z, h, c = '#3c3f40') => C(.03, .09, h, c, x, y, z, 3);
/** Steps going up away from the viewer (towards -z). */
export const stairs = (n, w, rise, run, c, x, y, z, ry = 0) => G(each(n, (i) => B(w, rise * (i + 1), run, c, 0, 0, -i * run)), x, y, z, ry);
/** Wall of sandbags between two ground points. */
export function bags(x0, z0, x1, z1, rows = 3, c = '#a8926a', y = 0) {
  const L = Math.hypot(x1 - x0, z1 - z0), ry = Math.atan2(-(z1 - z0), x1 - x0);
  return each(rows, (k) => { const n = Math.max(1, Math.round((L - (k % 2) * .8) / 1.6)), s = (L - (k % 2) * .8) / n; return each(n, (i, o) => { const t = o * s; return W(s * .97, .45, .85 - k * .08, s * .75, .5, i + k & 1 ? c : new THREE.Color(c).multiplyScalar(.86).getStyle(), (x0 + x1) / 2 + Math.cos(ry) * t, y + k * .42, (z0 + z1) / 2 - Math.sin(ry) * t, ry); }); });
}
export const barrier = (x, z, ry = 0, c = '#a5a299', l = 2.6) => W(l, 1.1, .9, l, .3, c, x, 0, z, ry);
export const rail = (pts, c = '#c9a227', h = 1.1) => [pts.slice(1).map((p, i) => R([pts[i][0], pts[i][1] + h, pts[i][2]], [p[0], p[1] + h, p[2]], .06, c, 3)), pts.map((p) => B(.1, h, .1, c, ...p))];
export const container = (c, x, y, z, ry = 0, l = 6) => G([B(2.5, 2.6, l, c), each(3, (i, o) => B(2.6, 2.3, .18, c, 0, .15, o * l / 3)), Q(2.1, 2.2, '#3d3a34', 0, 1.3, l / 2), Q(.1, 2.2, c, 0, 1.3, l / 2 + .03)], x, y, z, ry);
export const tyres = (x, y, z, n = 3) => each(n, (i) => C(.62, .62, .4, i % 2 ? '#2b2b2a' : '#363534', x + rnd(i + x) * .15, y + i * .42, z, 7));
export const truck = (c, x, z, ry = 0, y = 0) => G([B(2.3, .5, 6.4, '#2f302e', 0, .7, 0), W(2.4, 1.9, 1.9, 2.2, 1.3, c, 0, 1, 2.2, 0, -.2), Q(1.9, .7, '#26343d', 0, 2.25, 2.95), B(2.5, 1.5, 4, c, 0, 1.2, -1.1), W(2.5, .5, 4, 1.4, 3.6, c, 0, 2.7, -1.1), each(3, (i) => H(.6, 2.6, '#232322', 0, .6, [2.1, -1, -2.4][i], 'x', 7))], x, y, z, ry);
/** Rows of dark lines or slots painted on the ground: runway paint, parking bays. */
export const runway = (l, w, c, line, y, z, edge = line) => [B(l, .16, w, c, 0, y, z), each(7, (_, o) => Q(l / 12, .35, line, o * l / 8.4, y + .16, z, 'y')), each(2, (_, s) => [each(4, (_, o) => Q(2.4, .45, line, s * (l - 4.4), y + .16, z + o * w / 5, 'y')), Q(l - .8, .2, edge, 0, y + .16, z + s * (w - .8), 'y')])];
/** Camouflage net: sagging sheet over a grid of heights, seen from both sides. cells: grid of [x,y,z]. */
export function net(w, d, h, cols, x, y, z, nx = 5, nz = 4, sag = 1.2, seed = 3) {
  const at = (i, j) => [(i / nx - .5) * w, h - sag * rnd(seed + i * 5 + j * 11) - ((i === 0 || i === nx || j === 0 || j === nz) ? sag * .8 : 0), (j / nz - .5) * d];
  return each(nx, (i) => each(nz, (j) => {
    if (rnd(seed + i * 3.3 + j * 7.7) < .1) return []; // torn hole
    const a = at(i, j), b = at(i + 1, j), c = at(i + 1, j + 1), e = at(i, j + 1), v = [a, e, c, a, c, b, a, c, e, a, b, c];
    return part(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(v.flat(), 3)), cols[Math.floor(rnd(seed + i * 2.1 + j * 4.7) * cols.length)], [x, y, z]);
  }));
}

/** Cheap ageing: grime near the ground, sun-bleached tops, slightly different tint per part; ground-side faces removed. */
export function finish(parts, grounded = true) {
  const c = new THREE.Color();
  return merge([parts].flat(Infinity).filter(Boolean).map((g, k) => {
    const p = g.attributes.position.array, n = g.attributes.normal.array, col = g.attributes.color.array, tint = p.length > 18 ? .94 + .12 * rnd(k) : 1, keep = [];
    for (let t = 0; t < p.length; t += 9) {
      if (grounded && n[t + 1] < -.95 && p[t + 1] < .1) continue;
      for (let i = t; i < t + 9; i += 3) {
        const y = p[i + 1], up = n[i + 1] > .8, f = tint * (up ? 1.05 : grounded ? .74 + .26 * Math.min(1, Math.max(0, y) / 6) : .92);
        c.setRGB(col[i], col[i + 1], col[i + 2]).multiplyScalar(f).toArray(col, i);
      }
      keep.push(t);
    }
    if (keep.length * 9 < p.length) for (const name of ['position', 'normal', 'color']) {
      const a = g.attributes[name].array, o = new Float32Array(keep.length * 9);
      keep.forEach((t, i) => o.set(a.subarray(t, t + 9), i * 9));
      g.setAttribute(name, new THREE.BufferAttribute(o, 3));
    }
    return g;
  }));
}
/** Upside-down U: a door frame with sloping sides. Outer w>tw,h ; opening ow>otw,oh. */
export const U = (w, tw, h, ow, otw, oh, d, c, x = 0, y = 0, z = 0, ry = 0) => P([[-w / 2, 0], [-ow / 2, 0], [-otw / 2, oh], [otw / 2, oh], [ow / 2, 0], [w / 2, 0], [tw / 2, h], [-tw / 2, h]], d, c, x, y, z, ry);
