// Modelling helpers on top of ../geo.js. Everything returns a coloured, non-indexed geometry.
import * as THREE from 'three';
import { part, merge as join, box, wedge } from '../geo.js';
export { box, wedge };
/** geo.js merge for nested lists, skipping falsy entries. */
export const merge = (parts) => join(parts.flat(9).filter(Boolean));

export const both = (f) => [f(1), f(-1)].flat();
const V = (p) => new THREE.Vector3(...p);
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (a) => { const l = Math.hypot(...a) || 1; return a.map((v) => v / l); };

function fromTris(tris, color, pos, rot) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(tris.flat(2), 3));
  return part(g, color, pos, rot);
}
const newell = (r) => {
  const n = [0, 0, 0];
  r.forEach((a, i) => { const c = cross(a, r[(i + 1) % r.length]); n[0] += c[0]; n[1] += c[1]; n[2] += c[2]; });
  return unit(n);
};
/** Triangulate a (possibly concave) ring, wound to face dir. */
function fill(ring, dir) {
  const n = newell(ring).map(Math.abs), k = n.indexOf(Math.max(...n)), [u, v] = [[1, 2], [0, 2], [0, 1]][k];
  return THREE.ShapeUtils.triangulateShape(ring.map((p) => new THREE.Vector2(p[u], p[v])), []).map(([a, b, c]) => {
    const t = [ring[a], ring[b], ring[c]];
    return dot(cross(sub(t[1], t[0]), sub(t[2], t[0])), dir) < 0 ? [t[0], t[2], t[1]] : t;
  });
}
/** Skin through rings with equal point counts. Winding is fixed by signed volume, so mirrored input is safe. */
export function loft(rings, color, pos, rot, caps = [1, 1]) {
  const t = [], n = rings[0].length, same = (a, b) => Math.hypot(...sub(a, b)) < 1e-4;
  for (let r = 0; r + 1 < rings.length; r++) for (let i = 0; i < n; i++) {
    const a = rings[r][i], b = rings[r][(i + 1) % n], c = rings[r + 1][(i + 1) % n], d = rings[r + 1][i];
    if (!same(a, b)) t.push([a, b, c]);
    if (!same(c, d)) t.push([a, c, d]);
  }
  const first = rings[0], last = rings.at(-1);
  if (caps[0]) t.push(...fill(first, newell(first).map((v) => -v)));
  if (caps[1]) t.push(...fill(last, newell(last)));
  const o = rings.flat().reduce((s, p) => s.map((v, i) => v + p[i]), [0, 0, 0]).map((v) => v / (n * rings.length));
  const vol = t.reduce((s, [a, b, c]) => s + dot(sub(a, o), cross(sub(b, o), sub(c, o))), 0);
  return fromTris(vol < 0 ? t.map(([a, b, c]) => [a, c, b]) : t, color, pos, rot);
}
/** Side profile [[z, y, width?], ...] extruded across x. */
export const prism = (profile, w, color, pos, rot) => loft([-.5, .5].map((s) => profile.map(([z, y, pw]) => [s * (pw ?? w), y, z])), color, pos, rot);
/** Top view, right half [[x, z], ...] front to back, mirrored in x, raised from y0 to y1 with a scaled, shifted top. */
export function plan(half, y0, y1, color, pos, { s = 1, dz = 0, sz = s, rot } = {}) {
  const ring = [...half, ...half.filter(([x]) => x > 1e-6).map(([x, z]) => [-x, z]).reverse()];
  return loft([ring.map(([x, z]) => [x, y0, z]), ring.map(([x, z]) => [x * s, y1, z * sz + dz])], color, pos, rot);
}
/** Fuselage: sections [[z, y, w, h], ...] with n-sided chamfered rings. */
export const hull = (sections, color, n = 8, pos, rot, caps) => loft(sections.map(([z, y, w, h]) => Array.from({ length: n }, (_, i) => {
  const t = (i + .5) / n * Math.PI * 2; return [Math.cos(t) * w / 2, y + Math.sin(t) * h / 2, z];
})), color, pos, rot, caps);
/** Round shape: profile [[radius, y], ...] bottom to top. */
export const lathe = (profile, color, pos, n = 10, rot, caps = [0, 1]) => loft(profile.map(([r, y]) => Array.from({ length: n }, (_, i) => {
  const t = (i + .5) / n * Math.PI * 2; return [Math.cos(t) * r, y, Math.sin(t) * r];
})), color, pos, rot, caps);
/** Wing or fin between two edges: a/b = [x, y, zLead, chord], diamond section of thickness t. */
export const wing = (a, b, t, color, up = false) => loft([a, b].map(([x, y, z, c], i) => {
  const h = t * (i ? .4 : 1) / 2;
  return up ? [[x, y, z], [x + h, y, z - c * .45], [x, y, z - c], [x - h, y, z - c * .45]]
    : [[x, y, z], [x, y + h, z - c * .45], [x, y, z - c], [x, y - h, z - c * .45]];
}), color, undefined, undefined, [0, 1]);
/** Tapered bar with n sides between two points. */
export function limb(p, q, w0, w1, color, n = 4, caps = [1, 1]) {
  const d = V(q).sub(V(p)).normalize(), u = new THREE.Vector3(...(Math.abs(d.y) > .9 ? [0, 0, 1] : [0, 1, 0])).cross(d).normalize(), v = d.clone().cross(u);
  const ring = (c, w) => Array.from({ length: n }, (_, i) => {
    const t = (i + .5) / n * Math.PI * 2, r = w / 2 / Math.cos(Math.PI / n);
    return V(c).addScaledVector(u, Math.cos(t) * r).addScaledVector(v, Math.sin(t) * r).toArray();
  });
  return loft([ring(p, w0), ring(q, w1)], color, undefined, undefined, caps);
}
/** Flat polygon facing dir. */
export const face = (pts, color, dir) => fromTris(fill(pts, dir), color);
/** Rectangle lying on y, size w by d. */
export const pad = (w, d, color, [x, y, z]) => face([[x - w / 2, y, z - d / 2], [x + w / 2, y, z - d / 2], [x + w / 2, y, z + d / 2], [x - w / 2, y, z + d / 2]], color, [0, 1, 0]);
/** Rectangle on a wall facing +-z or +-x. lean: metres the wall falls back per metre of height. */
export const pane = (w, h, color, [x, y, z], side = 'z', s = 1, lean = 0) => face(
  [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => side === 'z' ? [x + a * w / 2, y + b * h / 2, z - s * b * lean * h / 2] : [x - s * b * lean * h / 2, y + b * h / 2, z + a * w / 2]),
  color, side === 'z' ? [0, 0, s] : [s, 0, 0]);
/** Pane on the slope between two profile points [z, y], for windscreens and glacis plates. */
export function slope(p, q, w, color, inset = .12, off = .055) {
  const dz = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dz, dy);
  let nz = dy / l, ny = -dz / l; if (ny < -1e-6 || (Math.abs(ny) < 1e-6 && nz < 0)) { nz = -nz; ny = -ny; }
  const at = (t) => [p[1] + dy * t + ny * off, p[0] + dz * t + nz * off], a = at(inset), b = at(1 - inset);
  return face([[-w / 2, ...a], [w / 2, ...a], [w / 2, ...b], [-w / 2, ...b]], color, [0, ny, nz]);
}
/** Tyre with a hub on the outer side only (28 triangles). */
export function wheel(r, w, x, y, z, hub, tyre = '#232322', n = 8) {
  const s = Math.sign(x), ring = (X, R) => Array.from({ length: n }, (_, i) => { const t = (i + .5) / n * Math.PI * 2; return [X, y + Math.sin(t) * R, z + Math.cos(t) * R]; });
  return merge([loft([ring(x - s * w / 2, r), ring(x + s * w / 2, r)], tyre, undefined, undefined, [0, 1]), face(ring(x + s * (w / 2 + .03), r * .52), hub, [s, 0, 0])]);
}

export function rng(seed) { let s = seed * 7919 + 13; return () => ((s = (s * 16807) % 2147483647) / 2147483647); }

/**
 * Camouflage: 3D patches (convex cells) intersected with the skin, so patterns wrap over edges
 * instead of floating like stickers. style: blob, block or stripe. Adds at most max triangles.
 */
export function camo(geo, colors, { n = 6, size = 1.2, style = 'blob', seed = 1, min = .06, max = 200 } = {}) {
  const P = geo.attributes.position.array, R = rng(seed), out = [];
  geo.computeBoundingBox(); const { min: lo, max: hi } = geo.boundingBox;
  let used = 0;
  for (let i = 0; i < n; i++) {
    const at = (k, t) => lo[k] + (hi[k] - lo[k]) * t;
    const cx = [at('x', ((i * .618 + seed * .3) % 1) * .9 + .05), at('y', R()), at('z', (i + .2 + R() * .6) / n)];
    const s = size * (.7 + R() * .6), planes = [], tilt = R() * 3;
    if (style === 'stripe') { const q = .6 + (R() - .5) * .5, d = [Math.sin(q), .35, Math.cos(q)]; planes.push([d, s * .45], [d.map((v) => -v), s * .45]); }
    else for (let k = 0, dirs = style === 'blob' ? 6 : 4; k < dirs; k++) {
      const t = k / dirs * Math.PI * 2 + (style === 'blob' ? tilt + R() * .5 : 0);
      planes.push([[Math.cos(t), style === 'blob' ? (R() - .5) * .9 : 0, Math.sin(t)], s * (style === 'block' ? (k % 2 ? .75 : .5) : .55 + R() * .45)]);
    }
    const tris = [];
    for (let v = 0; v < P.length; v += 9) {
      const [a, b, c] = [0, 3, 6].map((o) => [P[v + o], P[v + o + 1], P[v + o + 2]]), N = cross(sub(b, a), sub(c, a));
      if (Math.hypot(...N) < .2) continue;
      const nn = unit(N); if (nn[1] < -.3) continue;
      let poly = [a, b, c];
      for (const [d, r] of planes) {
        const f = (p) => dot(sub(p, cx), d) - r, next = [];
        poly.forEach((p, j) => { const q = poly[(j + 1) % poly.length], fp = f(p), fq = f(q); if (fp <= 0) next.push(p); if (fp * fq < 0) next.push(p.map((x, m) => x + (q[m] - x) * fp / (fp - fq))); });
        poly = next; if (poly.length < 3) break;
      }
      if (poly.length < 3) continue;
      const off = poly.map((p) => p.map((x, m) => x + nn[m] * (.008 + .002 * i)));
      let area = 0; for (let j = 1; j + 1 < off.length; j++) area += Math.hypot(...cross(sub(off[j], off[0]), sub(off[j + 1], off[0]))) / 2;
      if (area > min) for (let j = 1; j + 1 < off.length; j++) tris.push([off[0], off[j], off[j + 1]]);
    }
    if (tris.length && used + tris.length <= max) { used += tris.length; out.push(fromTris(tris, colors[i % colors.length])); }
  }
  return merge([geo, ...out]);
}

/** Merge and bake cheap depth into vertex colours: dust near the ground, dark undersides, slight panel variation. */
export function finish(parts, { ground = 1.1, dust = .3, base = 0 } = {}) {
  const g = merge(parts), p = g.attributes.position, nn = g.attributes.normal, c = g.attributes.color, R = rng(5);
  for (let i = 0; i < p.count; i += 3) for (let k = i, j = 1 + (R() - .5) * .05; k < i + 3; k++) {
    const y = p.getY(k) + base, low = ground ? 1 - dust * Math.max(0, 1 - y / ground) : 1, m = j * low * (nn.getY(k) < -.4 ? .6 : nn.getY(k) > .8 ? 1.07 : 1);
    c.setXYZ(k, c.getX(k) * m, c.getY(k) * m, c.getZ(k) * m);
  }
  return g;
}
