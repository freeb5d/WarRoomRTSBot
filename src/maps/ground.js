// Colours the field and turns it into meshes: terrain, water surface, draped roads. Colour only, never gameplay.
import * as THREE from 'three';
import { N, clamp, smooth, lerp, noise, fbm, hash } from './field.js';

const hex = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16) / 255);
const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const lin = (v) => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
const themeOf = (def) => def.rgb ??= Object.fromEntries(Object.entries(def.theme).map(([k, v]) => [k, Array.isArray(v) ? v.map(hex) : typeof v === 'string' ? hex(v) : v]));

function blur(src, V, r) {
  const pass = (a, dx, dy) => { const o = new Float32Array(a.length);
    for (let j = 0; j < V; j++) { let s = 0; const g = (i) => a[clamp(i, 0, V - 1) * dx + j * dy];
      for (let i = -r; i <= r; i++) s += g(i);
      for (let i = 0; i < V; i++) { o[i * dx + j * dy] = s / (2 * r + 1); s += g(i + r + 1) - g(i - r); } }
    return o; };
  return pass(pass(src, 1, V), V, 1);
}
/** Layered rock colour at a height. */
export const strata = (T, y, x, z) => { const n = T.rock.length, t = (y * .42 + noise(x * .05, z * .05, 7) * 1.6 + 40), i = Math.floor(t); return mix(T.rock[i % n], T.rock[(i + 1) % n], smooth((t - i - .6) / .4)); };

/** sRGB colour per vertex, rows of V*V. */
export function paintField(F) {
  if (F.rgb) return F.rgb;
  const { def, V, at, H, cell, level: LEVEL } = F, T = themeOf(def), s = def.seed, out = F.rgb = new Float32Array(V * V * 3);
  const wide = blur(H, V, 4), near = blur(H, V, 1);
  for (let j = 0; j < V; j++) for (let i = 0; i < V; i++) {
    const o = j * V + i, x = at(i), z = at(j), h = H[o];
    const gx = (H[o + (i < N ? 1 : 0)] - H[o - (i ? 1 : 0)]) / (2 * cell), gz = (H[o + (j < N ? V : 0)] - H[o - (j ? V : 0)]) / (2 * cell), slope = Math.sqrt(gx * gx + gz * gz);
    const big = fbm(x * .013 + 9, z * .013, s + 200), mid = fbm(x * .045, z * .045, s + 210), fine = noise(x * .35, z * .35, s + 220), wind = noise(x * .02 + z * .05, z * .16 - x * .07, s + 230);
    let c = mix(T.ground[0], T.ground[1], smooth((big - .3) / .4));
    c = mix(c, T.ground[2], .85 * smooth((mid - .52) / .13));
    c = mix(c, T.ground[3], .8 * smooth((.42 - mid + (wind - .5) * .2) / .12));
    c = mix(c, T.patch, .75 * smooth((fbm(x * .03 + 50, z * .03, s + 240) + (fine - .5) * .12 - .6) / .06));
    if (T.dune) c = mix(c, T.ground[1], .3 * smooth((wind - .55) / .15));
    if (T.lush) c = mix(c, T.lush, .75 * smooth((13 - F.wet[o] + (mid - .5) * 14) / 10));
    if (F.pit[o] > .3) c = mix(c, T.floor ?? c, .7 * F.pit[o]);
    if (h > 4) c = mix(c, T.top, smooth((h - 4) / 3) * .8);
    if (T.snowline) c = mix(c, T.snow, smooth((h - T.snowline) / 5));
    if (F.soil[o]) c = mix(T.fields[F.soil[o] - 1], T.dirt, .25 * fine);
    // worn earth by the roads and on the building pads
    c = mix(c, T.dirt, .8 * smooth((3.4 - F.road[o] + (fine - .5) * 4) / 4));
    let pad = 1e9; for (const [sx, sz] of F.starts) pad = Math.min(pad, (x - sx) ** 2 + (z - sz) ** 2);
    if (pad < 1300) c = mix(c, T.pad, .62 * smooth((27 - Math.sqrt(pad) + (mid - .5) * 16) / 5));
    if (T.stain) c = mix(c, T.stain, .8 * smooth((stainAt(F, x, z) + (fine - .5) * .5) / .35));
    // shore, then bed
    if (F.wet[o] < 6) c = mix(c, T.shore, smooth((LEVEL + 1.15 - h) / .7));
    // baked light: hollows darker, crests lighter
    const ao = clamp((wide[o] - h) * .055, 0, .34) + clamp((near[o] - h) * .12, 0, .16), crest = clamp((h - wide[o]) * .035, 0, .14);
    if (slope > .75) c = mix(c, strata(T, h, x, z), smooth((slope - .75) / .5));
    const k = (1 - ao + crest) * (.93 + .14 * fine) * (.97 + .06 * hash(i, j, s));
    out[o * 3] = clamp(c[0] * k); out[o * 3 + 1] = clamp(c[1] * k); out[o * 3 + 2] = clamp(c[2] * k);
  }
  return out;
}
const stainAt = (F, x, z) => { let best = -1; for (const p of F.items) if (p.type === 'pumpjack' || p.type === 'derrick') { const d = ((x - p.x) ** 2 + (z - p.z) ** 2); if (d < 110) best = Math.max(best, 1 - Math.sqrt(d) / 6.5); } return best; };

class Mesh {
  constructor() { this.p = []; this.n = []; this.c = []; }
  tri(a, b, c, ca, cb, cc, na, nb, nc) {
    if (!na) { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2], n = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx], l = Math.hypot(...n) || 1; na = nb = nc = n.map((v) => v / l); }
    this.p.push(...a, ...b, ...c); this.n.push(...na, ...nb, ...nc);
    for (const q of [ca, cb, cc]) this.c.push(lin(q[0]), lin(q[1]), lin(q[2]));
  }
  quad(a, b, c, d, ca, cb = ca, cc = ca, cd = ca) { this.tri(a, b, c, ca, cb, cc); this.tri(a, c, d, ca, cc, cd); }
  geometry() {
    const g = new THREE.BufferGeometry();
    for (const [k, v] of [['position', this.p], ['normal', this.n], ['color', this.c]]) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(v), 3));
    g.computeBoundingSphere(); return g;
  }
}

export function terrainMesh(F) {
  const { V, at, H, cell, def } = F, T = themeOf(def), C = paintField(F), M = new Mesh();
  const P = (i, j) => [at(i), H[j * V + i], at(j)], col = (i, j) => { const o = (j * V + i) * 3; return [C[o], C[o + 1], C[o + 2]]; };
  const nor = (i, j) => { const g = (a, b) => H[clamp(b, 0, N) * V + clamp(a, 0, N)], x = g(i - 1, j) - g(i + 1, j), z = g(i, j - 1) - g(i, j + 1), y = 2 * cell, l = Math.sqrt(x * x + y * y + z * z); return [x / l, y / l, z / l]; };
  const face = (a, b, c) => {
    const p = [a, b, c].map((v) => P(...v)), ux = p[1][0] - p[0][0], uy = p[1][1] - p[0][1], uz = p[1][2] - p[0][2], vx = p[2][0] - p[0][0], vy = p[2][1] - p[0][1], vz = p[2][2] - p[0][2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.sqrt(nx * nx + ny * ny + nz * nz);
    if (ny / l < .72) { // cliff: flat facets, rock layers
      const mx = (p[0][0] + p[1][0] + p[2][0]) / 3, mz = (p[0][2] + p[1][2] + p[2][2]) / 3, k = .84 + .26 * hash(a[0] + b[0] * 3, a[1] + c[1] * 5, 3);
      const cc = p.map((q) => strata(T, q[1], mx, mz).map((v) => v * k)); M.tri(...p, ...cc);
    } else M.tri(...p, col(...a), col(...b), col(...c), nor(...a), nor(...b), nor(...c));
  };
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const a = [i, j], b = [i + 1, j], c = [i, j + 1], d = [i + 1, j + 1];
    if ((i + j) & 1) { face(a, c, b); face(b, c, d); } else { face(a, c, d); face(a, d, b); }
  }
  // cut edge of the map, like a block of earth
  const low = -9;
  for (let i = 0; i < N; i += 2) for (const [a, b] of [[[i + 2, 0], [i, 0]], [[i, N], [i + 2, N]], [[0, i], [0, i + 2]], [[N, i + 2], [N, i]]]) {
    const p = P(...a), q = P(...b), s = strata(T, 0, i, 0).map((v) => v * .7), t = strata(T, 3, i, 9).map((v) => v * .5);
    M.quad([p[0], low, p[2]], [q[0], low, q[2]], q, p, t, t, s, s);
  }
  return M.geometry();
}

export function waterMesh(F) {
  const { V, at, H, def, level: LEVEL } = F, T = themeOf(def), M = new Mesh();
  const col = (i, j) => {
    const x = at(i), z = at(j), d = LEVEL - H[j * V + i];
    let c = d < .7 ? mix(T.water[0], T.water[1], smooth(d / .7)) : mix(T.water[1], T.water[2], smooth((d - .7) / 2.4));
    const r = noise(x * .12 + z * .22, z * .5 - x * .3, 77);
    c = mix(c, T.water[0], .32 * smooth((r - .66) / .1));
    if (T.ice) c = mix(c, T.ice, .85 * smooth((fbm(x * .07, z * .07, 78) + clamp(.9 - d) * .3 - .54) / .05));
    return c;
  };
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const o = j * V + i; if (Math.min(H[o], H[o + 1], H[o + V], H[o + V + 1]) >= LEVEL) continue;
    const p = (a, b) => [at(a), LEVEL, at(b)];
    M.quad(p(i, j), p(i, j + 1), p(i + 1, j + 1), p(i + 1, j), col(i, j), col(i, j + 1), col(i + 1, j + 1), col(i + 1, j));
  }
  return M.geometry();
}

/** All roads in one draped mesh: crisp edges, worn lanes, paint. */
export function roadMesh(F) {
  const T = themeOf(F.def), M = new Mesh(); let lift = .13;
  // tracks first, asphalt over them
  [...F.roads].sort((a, b) => (b.kind === 'dirt') - (a.kind === 'dirt')).forEach((r, ri) => {
    const paved = r.kind !== 'dirt', base = paved ? T.road : T.track, edge = mix(base, T.dirt, paved ? .55 : .8), worn = mix(base, paved ? [0, 0, 0] : T.dirt, paved ? .16 : .5);
    F.rots.forEach((_, k) => {
      const line = r.line.map((p) => F.rot(p, k)), w = r.w / 2, off = [-w - .9, -w, -w * .62, -w * .3, w * .3, w * .62, w, w + .9], cols = [T.dirt, edge, base, worn, worn, base, edge, T.dirt];
      let prev, run = 0; lift = .13 + ri * .03 + k * .004;
      const joined = (v) => F.road[Math.round((v[2] + F.half) / F.cell) * F.V + Math.round((v[0] + F.half) / F.cell)] < -.3;
      line.forEach((p, i) => {
        const a = line[Math.max(0, i - 1)], b = line[Math.min(line.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
        const row = off.map((o, q) => { const jag = q === 0 || q === 7 ? (hash(i, q, ri) - .5) * 1 : 0, x = p[0] + nx * (o + jag), z = p[1] + nz * (o + jag); return [x, F.heightAt(x, z) + (q === 0 || q === 7 ? -.06 : lift), z]; });
        const f = .9 + .2 * noise(p[0] * .2, p[1] * .2, 31), near = Math.min(...F.starts.map(([x, z]) => Math.hypot(p[0] - x, p[1] - z))), fade = 1 - smooth((near - 2) / 16), cc = cols.map((c) => mix(c, T.pad, fade * .9).map((v) => v * f));
        if (prev) {
          for (let q = 0; q < 7; q++) if ((q && q < 6) || !(joined(row[q ? 7 : 0]) || joined(prev.row[q ? 7 : 0]))) M.quad(prev.row[q], prev.row[q + 1], row[q + 1], row[q], prev.cc[q], prev.cc[q + 1], cc[q + 1], cc[q]);
          if (paved && r.w > 6 && (i & 1) && i > 1 && i < line.length - 2 && near > 18) {
            const at2 = (P, N1, s) => [P[0] + N1[0] * s, 0, P[1] + N1[1] * s], q = [at2(prev.p, prev.n, -.16), at2(p, [nx, nz], -.16), at2(p, [nx, nz], .16), at2(prev.p, prev.n, .16)];
            for (const v of q) v[1] = F.heightAt(v[0], v[2]) + lift + .05; M.quad(q[0], q[3], q[2], q[1], T.paint);
          }
        }
        prev = { row, cc, p, n: [nx, nz] };
      });
    });
  });
  return M.geometry();
}

/** Top-down picture as RGBA bytes, px * px. Pure, so it can be timed in Node. */
export function reliefPixels(F, px) {
  const { V, H, cell, def, level: LEVEL } = F, T = themeOf(def), C = paintField(F), out = new Uint8ClampedArray(px * px * 4), W = T.water;
  // sun shadow from the north-west, marched once over the grid
  const sh = new Float32Array(V * V); for (let j = 1; j < V; j++) for (let i = 1; i < V; i++) { const o = j * V + i, q = o - V - 1; sh[o] = Math.max(H[q], sh[q]) - cell * 1.15; }
  for (let y = 0; y < px; y++) for (let x = 0; x < px; x++) {
    const fx = (x + .5) / px * N, fz = (y + .5) / px * N, i = Math.min(N - 1, fx | 0), j = Math.min(N - 1, fz | 0), u = fx - i, v = fz - j, o = j * V + i, q = o + V, w0 = (1 - u) * (1 - v), w1 = u * (1 - v), w2 = (1 - u) * v, w3 = u * v;
    const h = H[o] * w0 + H[o + 1] * w1 + H[q] * w2 + H[q + 1] * w3, gx = (H[o + 1] - H[o]) * (1 - v) + (H[q + 1] - H[q]) * v, gz = (H[q] - H[o]) * (1 - u) + (H[q + 1] - H[o + 1]) * u;
    const k = (y * px + x) * 4; out[k + 3] = 255;
    if (h < LEVEL) { const d = LEVEL - h, a = d < .7 ? W[0] : W[1], b = d < .7 ? W[1] : W[2], t = d < .7 ? d / .7 : clamp((d - .7) / 2.4); for (let c = 0; c < 3; c++) out[k + c] = 255 * lerp(a[c], b[c], t); continue; }
    const s = sh[o] * w0 + sh[o + 1] * w1 + sh[q] * w2 + sh[q + 1] * w3, light = clamp(1.04 + (gx + gz) * .42 / cell, .45, 1.5) * (1 - .38 * clamp((s - h) * .8));
    for (let c = 0; c < 3; c++) out[k + c] = 255 * light * (C[o * 3 + c] * w0 + C[(o + 1) * 3 + c] * w1 + C[q * 3 + c] * w2 + C[(q + 1) * 3 + c] * w3);
  }
  return out;
}
