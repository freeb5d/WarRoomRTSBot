// Landform engine. Everything that decides height or passability uses only + - * / Math.sqrt,
// Math.floor and Math.imul, which are bit exact in every browser (lockstep safe).
// Do not add Math.sin/cos/pow/exp/hypot here.
const { floor, sqrt, imul, min, max, abs } = Math;
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
export const smooth = (t) => (t = clamp(t), t * t * (3 - 2 * t));
export const lerp = (a, b, t) => a + (b - a) * t;
export function hash(x, z, seed) {
  let h = imul(x | 0, 374761393) ^ imul(z | 0, 668265263) ^ imul(seed | 0, 974634533);
  h = imul(h ^ (h >>> 13), 1274126177); h = imul(h ^ (h >>> 16), 1911520717);
  return ((h ^ (h >>> 15)) >>> 0) / 4294967296;
}
/** Value noise, 0..1 */
export function noise(x, z, seed) {
  const ix = floor(x), iz = floor(z); let u = x - ix, v = z - iz;
  u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  const a = hash(ix, iz, seed), b = hash(ix + 1, iz, seed), c = hash(ix, iz + 1, seed), d = hash(ix + 1, iz + 1, seed);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
export const fbm = (x, z, s) => (noise(x, z, s) * 4 + noise(x * 2.03, z * 2.03, s + 1) * 2 + noise(x * 4.1, z * 4.1, s + 2)) / 7;
/** Seeded generator, 0..1 */
export const rng = (seed) => () => { seed = (seed + 0x6D2B79F5) | 0; let t = imul(seed ^ (seed >>> 15), 1 | seed); t = (t + imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** [cos, sin] of degrees by Taylor series, identical everywhere. */
export function dir(deg) {
  deg -= 360 * floor((deg + 180) / 360);
  const ser = (x, t) => { let s = 0; for (let n = t === 1 ? 1 : 2, term = t; n < 40; n += 2) { s += term; term *= -x * x / (n * (n + 1)); } return s; };
  const x = deg * 0.017453292519943295;
  return [ser(x, 1), ser(x, x)];
}

export const N = 172; // cells per side: 2 * 172 * 172 = 59168 triangles

/** Rounded path through control points, about `step` metres between samples. */
export function curve(pts, step = 3) {
  if (pts.length < 3) pts = [pts[0], [(pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2], pts[1]];
  const out = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[max(0, i - 1)], b = pts[i], c = pts[i + 1], d = pts[min(pts.length - 1, i + 2)];
    const L = sqrt((c[0] - b[0]) ** 2 + (c[1] - b[1]) ** 2), n = max(2, floor(L / step));
    for (let k = 0; k < n; k++) {
      const t = k / n, f = (j) => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t);
      out.push([f(0), f(1)]);
    }
  }
  out.push(pts[pts.length - 1].slice(0, 2));
  return out;
}

export function buildField(def) {
  const { size, sym, seed } = def, LEVEL = def.level ?? -1.3, supply = def.depots, cell = size / N, V = N + 1, half = size / 2;
  const at = (i) => i * cell - half, L = new Float64Array(V * V), H = new Float32Array(V * V);
  const wet = new Float32Array(V * V).fill(99), road = new Float32Array(V * V).fill(99), calm = new Float32Array(V * V).fill(99), soil = new Uint8Array(V * V);
  const deck = new Uint8Array(V * V), ramp = new Uint8Array(V * V), pit = new Float32Array(V * V);
  const rots = Array.from({ length: sym }, (_, k) => dir(360 * k / sym));
  const rot = ([x, z], k) => { const [c, s] = rots[k]; return [c * x - s * z, s * x + c * z]; };
  /** Visit the vertices near a symmetric feature; fn gets the vertex index and its position in the feature's own frame. */
  const stamp = (pts, reach, fn) => {
    for (let k = 0; k < sym; k++) {
      let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9;
      for (const p of pts) { const q = rot(p, k); x0 = min(x0, q[0]); x1 = max(x1, q[0]); z0 = min(z0, q[1]); z1 = max(z1, q[1]); }
      const i0 = max(0, floor((x0 - reach + half) / cell)), i1 = min(N, floor((x1 + reach + half) / cell) + 1);
      const j0 = max(0, floor((z0 - reach + half) / cell)), j1 = min(N, floor((z1 + reach + half) / cell) + 1);
      const [c, s] = rots[k];
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const x = at(i), z = at(j); fn(j * V + i, c * x + s * z, c * z - s * x); }
    }
  };
  const seg = (x, z, a, b) => { const dx = b[0] - a[0], dz = b[1] - a[1], t = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1)), ex = x - a[0] - dx * t, ez = z - a[1] - dz * t; return [sqrt(ex * ex + ez * ez), t]; };
  /** Signed distance (negative inside) to a feature: {pts:[[x,z,r]]}, {ring:[r, halfWidth]}, {rim:r} or {frame:inset}. */
  const shape = (f, i, fn, margin = 6) => {
    const wob = f.wob ?? 3, sd = seed + i * 17 + 5;
    const go = (idx, x, z, d) => { if (d < wob + margin) fn(idx, d + (noise(x * .09, z * .09, sd) - .5) * 2 * wob + (noise(x * .31, z * .31, sd + 1) - .5) * wob * .7, x, z); };
    if (f.pts) {
      const r = max(...f.pts.map((p) => p[2]));
      stamp(f.pts, r + wob + margin, (idx, x, z) => {
        let d = 1e9;
        if (f.pts.length === 1) { const p = f.pts[0], ex = x - p[0], ez = z - p[1]; d = sqrt(ex * ex + ez * ez) - p[2]; }
        for (let n = 1; n < f.pts.length; n++) { const a = f.pts[n - 1], b = f.pts[n], q = seg(x, z, a, b); d = min(d, q[0] - lerp(a[2], b[2], q[1])); }
        go(idx, x, z, d);
      });
    } else for (let j = 0; j < V; j++) for (let i = 0; i < V; i++) { // whole-map outlines: same edge for everybody, visited once
      const x = at(i), z = at(j), r = sqrt(x * x + z * z), idx = j * V + i;
      let d = f.ring ? abs(r - f.ring[0]) - f.ring[1] : f.rim ? f.rim - r : half - f.frame - max(abs(x), abs(z));
      if (d > wob + margin) continue;
      if (d > -16) { let w = 0; for (let k = 0; k < sym; k++) { const [c, s] = rots[k], lx = c * x + s * z, lz = c * z - s * x; w = max(w, noise(lx * .09, lz * .09, sd) - .3 + (noise(lx * .31, lz * .31, sd + 1) - .5) * .35); } d -= (w - .2) * 2 * wob * smooth((d + 16) / 5); }
      fn(idx, d, x, z);
    }
  };

  // 1. raised ground: cliffs in two steps, so walls get a ledge
  (def.cliffs ?? []).forEach((f, i) => shape(f, i, (idx, d, x, z) => {
    if (d >= 0) return;
    const w = f.w ?? 2.6;
    let h = f.flat ? f.h * smooth(-d / w) : f.h * (.6 * smooth(-d / w) + .4 * smooth((-d - w - 2.2) / w));
    if (!f.flat) h *= .8 + .45 * noise(x * .06, z * .06, seed + 40 + i);
    if (f.peak) h += f.peak * smooth(-d / 34) * (.35 + fbm(x * .035, z * .035, seed + 70) * 1.1);
    if (h > L[idx]) L[idx] = h;
  }));
  // 2. sunken ground
  (def.pits ?? []).forEach((f, i) => shape(f, i + 20, (idx, d) => {
    if (d >= 0) return;
    const t = smooth(-d / 2.8), t2 = .55 * t + .45 * smooth((-d - 4.4) / 2.4);
    pit[idx] = max(pit[idx], t); L[idx] = lerp(max(L[idx], 0), f.h, f.flat ? t : t2);
  }));
  // 3. ramps: straight slopes that cut through cliffs
  for (const f of def.ramps ?? []) stamp([f.a, f.b], f.w, (idx, x, z) => {
    const dx = f.b[0] - f.a[0], dz = f.b[1] - f.a[1], len = sqrt(dx * dx + dz * dz), s = ((x - f.a[0]) * dx + (z - f.a[1]) * dz) / len, u = abs((x - f.a[0]) * dz - (z - f.a[1]) * dx) / len;
    if (s < -2 || s > len + 2 || u > f.w / 2 + 1.6) return;
    const y = lerp(f.ha, f.hb, smooth(s / len) * .4 + clamp(s / len) * .6), k = smooth((f.w / 2 + 1.6 - u) / 1.6);
    L[idx] = lerp(L[idx], y, k); calm[idx] = 0; if (k > .5) ramp[idx] = 1;
  });
  // 4. roads, fields and other places that must stay level
  const roads = (def.roads ?? []).map((r) => ({ ...r, line: curve(r.pts) }));
  for (const r of roads) for (let n = 1; n < r.line.length; n++) stamp([r.line[n - 1], r.line[n]], 14, (idx, x, z) => { const d = seg(x, z, r.line[n - 1], r.line[n])[0] - r.w / 2; if (d < road[idx]) road[idx] = d; });
  const rect = (f, grow, fn) => { const [c, s] = dir(f[4] ?? 0), q = f[2] / 2, p = f[3] / 2; stamp([[f[0], f[1]]], q + p + grow, (idx, x, z) => { const ex = x - f[0], ez = z - f[1], d = max(abs(c * ex + s * ez) - q, abs(c * ez - s * ex) - p); if (d < grow) fn(idx, d); }); };
  for (const f of def.fields ?? []) rect(f, 10, (idx, d) => { calm[idx] = min(calm[idx], max(0, d)); if (d < .4) soil[idx] = f[5]; });
  const res = [];
  const spot = (p, r) => stamp([p], r + 10, (idx, x, z) => { const ex = x - p[0], ez = z - p[1]; calm[idx] = min(calm[idx], max(0, sqrt(ex * ex + ez * ez) - r)); });
  supply.forEach((p) => { spot(p, 7); for (let k = 0; k < (p[0] || p[1] ? sym : 1); k++) res.push(rot(p, k)); });
  // 5. combine with rolling ground, water beds, start pads
  for (let j = 0; j < V; j++) for (let i = 0; i < V; i++) {
    const idx = j * V + i, x = at(i), z = at(j), k = min(smooth((road[idx] - 1) / 12), smooth(calm[idx] / 9));
    H[idx] = L[idx] + ((fbm(x * .02, z * .02, seed + 90) - .5) * 3.4 + (noise(x * .14, z * .14, seed + 95) - .5) * .5) * (.12 + .88 * k);
  }
  (def.water ?? []).forEach((f, i) => shape(f, i + 40, (idx, d) => { wet[idx] = min(wet[idx], d); H[idx] = min(H[idx], max(LEVEL - 3.3, LEVEL + d * (f.bank ?? .5))); }, 9));
  const S = def.starts[0];
  stamp([S], 36, (idx, x, z) => { const ex = x - S[0], ez = z - S[1], r = sqrt(ex * ex + ez * ez); calm[idx] = min(calm[idx], max(0, r - 26)); H[idx] = lerp(H[idx], 0, smooth((36 - r) / 8)); });
  // 6. bridge decks are terrain; the bridge prop only dresses them
  for (const f of def.bridges ?? []) stamp([f.a, f.b], f.w, (idx, x, z) => {
    const dx = f.b[0] - f.a[0], dz = f.b[1] - f.a[1], len = sqrt(dx * dx + dz * dz), s = ((x - f.a[0]) * dx + (z - f.a[1]) * dz) / len, u = abs((x - f.a[0]) * dz - (z - f.a[1]) * dx) / len;
    if (s < -7 || s > len + 7 || u > f.w / 2) return;
    H[idx] = lerp(H[idx], DECK, s < 0 ? smooth((s + 7) / 7) : s > len ? smooth((len + 7 - s) / 7) : 1); if (s > -1 && s < len + 1) deck[idx] = 1;
  });

  // Same triangles as the mesh: the diagonal flips in a checkerboard.
  const heightAt = (x, z) => {
    const fx = clamp((x + half) / cell, 0, N - 1e-6), fz = clamp((z + half) / cell, 0, N - 1e-6), i = floor(fx), j = floor(fz), u = fx - i, v = fz - j, o = j * V + i;
    const a = H[o], b = H[o + 1], c = H[o + V], d = H[o + V + 1];
    if ((i + j) & 1) return u + v <= 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v);
    return u >= v ? a + (b - a) * u + (d - b) * v : a + (d - c) * u + (c - a) * v;
  };

  // Placed objects (no geometry here). Footprints block the grid.
  const blocked = new Uint8Array(N * N), items = [], solid = new Float32Array(V * V);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const o = j * V + i, a = H[o], b = H[o + 1], c = H[o + V], d = H[o + V + 1], hi = max(a, b, c, d), lo = min(a, b, c, d);
    if (hi - lo > cell * .62 || lo < LEVEL + .04 || i < 2 || j < 2 || i > N - 3 || j > N - 3) blocked[j * N + i] = 1;
  }
  const steep = blocked.slice();
  const block = (x, z, w, d, [c, s], mark = 1) => {
    const r = (w + d) / 2 + cell;
    for (let j = max(0, floor((z - r + half) / cell)); j <= min(N - 1, floor((z + r + half) / cell)); j++) for (let i = max(0, floor((x - r + half) / cell)); i <= min(N - 1, floor((x + r + half) / cell)); i++) {
      const ex = at(i) + cell / 2 - x, ez = at(j) + cell / 2 - z;
      if (abs(c * ex + s * ez) < w / 2 + .5 && abs(c * ez - s * ex) < d / 2 + .5) { blocked[j * N + i] = mark; solid[j * V + i] = 1; }
    }
  };
  const FOOT = def.foot, R = rng(seed + 999);
  // `turn` is degrees clockwise seen from above; the model's front (+z) turns with it
  for (const [type, x, z, turn = 0, alt] of def.things ?? []) for (let k = 0; k < sym; k++) {
    const p = rot([x, z], k), t = turn + 360 * k / sym, name = alt && k % 2 ? alt : type, f = FOOT[type];
    items.push({ type: name, x: p[0], z: p[1], turn: t, s: name === 'tank' ? min(...f) / FOOT.tank[0] : 1 });
    if (f) block(p[0], p[1], f[0], f[1], dir(t));
  }
  // Groves are solid woods: one blocked disc, trees scattered inside it.
  for (const [x, z, r, kinds] of def.groves ?? []) for (let k = 0; k < sym; k++) {
    const p = rot([x, z], k), n = floor(r * r * .19) + 2, own = [];
    for (let j = max(0, floor((p[1] - r + half) / cell)); j <= min(N - 1, floor((p[1] + r + half) / cell)); j++) for (let i = max(0, floor((p[0] - r + half) / cell)); i <= min(N - 1, floor((p[0] + r + half) / cell)); i++) {
      const ex = at(i) + cell / 2 - p[0], ez = at(j) + cell / 2 - p[1];
      if (ex * ex + ez * ez < (r - .6) * (r - .6)) { blocked[j * N + i] = 1; solid[j * V + i] = 1; }
    }
    for (let t = 0; t < n * 5 && own.length < n; t++) {
      const ex = (R() * 2 - 1) * r, ez = (R() * 2 - 1) * r;
      if (ex * ex + ez * ez > (r - .8) * (r - .8) || own.some((q) => (q[0] - ex) ** 2 + (q[1] - ez) ** 2 < 5)) continue;
      own.push([ex, ez]); const y = heightAt(p[0] + ex, p[1] + ez); if (y < LEVEL + .3) continue;
      items.push({ type: kinds[floor(R() * kinds.length)], x: p[0] + ex, z: p[1] + ez, turn: R() * 360, s: .75 + R() * .55, tree: 1 });
    }
  }
  for (const [x, z, turn] of def.depots) for (let k = 0; k < (x || z ? sym : 1); k++) {
    const p = rot([x, z], k), t = turn + 360 * k / sym, d = dir(t);
    items.push({ type: 'depot', x: p[0], z: p[1], turn: t, s: 1 }); block(p[0] + d[1] * 5.9, p[1] - d[0] * 5.9, 8.6, .4, d);
  }

  // Ground nobody can walk to (mesa tops, highlands) is not passable either.
  const cellOf = (x, z) => { const i = floor((x + half) / cell), j = floor((z + half) / cell); return i < 0 || j < 0 || i >= N || j >= N ? -1 : j * N + i; };
  const starts = Array.from({ length: sym }, (_, k) => rot(S, k)), seen = new Uint8Array(N * N), queue = [cellOf(...S)];
  seen[queue[0]] = 1;
  for (let q = 0; q < queue.length; q++) for (const d of [1, -1, N, -N]) { const n = queue[q] + d; if (!blocked[n] && !seen[n]) { seen[n] = 1; queue.push(n); } }
  for (let i = 0; i < blocked.length; i++) if (!seen[i]) blocked[i] = 1;
  const passable = (x, z) => { const c = cellOf(x, z); return c >= 0 && !blocked[c]; };
  return { def, level: LEVEL, cell, V, half, at, H, wet, road, calm, soil, deck, ramp, pit, blocked, steep, solid, items, roads, rot, rots, res, starts, heightAt, passable };
}
export const DECK = .5;
