// Map rules, no rendering.  node dev/check-maps.mjs [folder for flat preview PNGs]
import assert from 'node:assert';
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
import { deflateSync, crc32 } from 'node:zlib';
registerHooks({ load: (u, c, next) => u.includes('/src/') ? next(u, { ...c, format: 'module' }) : next(u, c) });
const { MAPS, buildMap } = await import('../src/maps.js');
const { DEFS } = await import('../src/maps/defs.js');
const { buildField, N } = await import('../src/maps/field.js');
const { reliefPixels } = await import('../src/maps/ground.js');
const PLAYERS = { redgulch: 2, willowfords: 4, dustline: 6, frostgate: 6 };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const tris = (g) => g.attributes.position.count / 3;
let failed = 0;
const check = (ok, text) => { if (!ok) { failed++; console.error('  FAIL ' + text); } };

assert.deepEqual(MAPS.map((m) => m.id).sort(), Object.keys(PLAYERS).sort());
for (const m of MAPS) {
  const t0 = performance.now(), F = buildField(DEFS.find((d) => d.id === m.id)), t1 = performance.now(), px = reliefPixels(F, 400), t2 = performance.now(), map = buildMap(m.id), t3 = performance.now();
  check(m.starts.length === PLAYERS[m.id], 'player count');
  check(Buffer.compare(Buffer.from(F.blocked), Buffer.from(buildField(DEFS.find((d) => d.id === m.id)).blocked)) === 0, 'two builds give the same grid');
  const { passable, heightAt, resources } = map, cell = m.size / N;
  // walkable for a vehicle: 1.7 m clear on every side
  const wide = new Uint8Array(N * N), pos = (c) => [(c % N + .5) * cell - m.size / 2, (Math.floor(c / N) + .5) * cell - m.size / 2], at = ([x, z]) => Math.floor((z + m.size / 2) / cell) * N + Math.floor((x + m.size / 2) / cell);
  for (let c = 0; c < N * N; c++) { const [x, z] = pos(c); wide[c] = [[0, 0], [1.7, 0], [-1.7, 0], [0, 1.7], [0, -1.7], [1.2, 1.2], [-1.2, 1.2], [1.2, -1.2], [-1.2, -1.2]].every(([a, b]) => passable(x + a, z + b)); }
  /** Dijkstra with a radix of rounded distances; hole = [x, z, r] is closed. */
  const flood = (from, hole) => {
    const D = new Float64Array(N * N).fill(Infinity), prev = new Int32Array(N * N).fill(-1), buckets = [[at(from)]]; D[at(from)] = 0;
    for (let b = 0; b < buckets.length; b++) for (const c of buckets[b] ?? []) { if (Math.floor(D[c]) !== b) continue;
      for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) { const n = c + dz * N + dx, d = D[c] + cell * Math.sqrt(dx * dx + dz * dz); if (!wide[n] || !(dx || dz) || d >= D[n] || (hole && dist(pos(n), hole) < hole[2])) continue; D[n] = d; prev[n] = c; (buckets[Math.floor(d)] ??= []).push(n); } }
    return { to: (p) => D[at(p)], path: (p) => { const o = []; for (let c = at(p); c >= 0; c = prev[c]) o.push(pos(c)); return o; } };
  };
  const own = [], mid = []; let first;
  m.starts.forEach((s, i) => {
    const f = flood(s); first ??= f;
    m.starts.forEach((t, j) => check(f.to(t) < 1e6, `start ${i + 1} cannot reach start ${j + 1}`));
    resources.forEach((r, j) => check(f.to(r) < 1e6, `start ${i + 1} cannot reach resource ${j}`));
    own.push(f.to(resources[i])); mid.push(f.to([0, 0]));
    check(own[i] < 45, `resource ${i} is ${own[i]} m from its start`);
    let lo = 9, hi = -9, open = true; for (let z = -26; z <= 26; z++) for (let x = -26; x <= 26; x++) if (x * x + z * z <= 676) { const h = heightAt(s[0] + x, s[1] + z); lo = Math.min(lo, h); hi = Math.max(hi, h); open &&= passable(s[0] + x, s[1] + z); }
    check(hi - lo < .1 && open, `start ${i + 1} flat and open (${lo.toFixed(2)}..${hi.toFixed(2)}, open ${open})`);
    // a second route remains when the middle of the shortest one is closed
    const t = m.starts[(i + 1) % m.starts.length], path = f.path(t), c = path[path.length >> 1], alt = flood(s, [...c, 12]).to(t);
    check(alt < 1e6, `only one route ${i + 1} to ${(i + 1) % m.starts.length + 1}, closed at ${c.map(Math.round)}`);
    if (!i) console.log(`${m.id}: to next start ${f.to(t).toFixed(0)} m, detour ${alt.toFixed(0)} m, own supply ${own[0].toFixed(0)} m, centre ${mid[0].toFixed(0)} m`);
  });
  // 8-way steps make diagonal bearings up to 8% longer than straight ones, hence the slack
  for (const [n, v] of [['own supply', own], ['centre', mid]]) check(Math.max(...v) - Math.min(...v) < Math.max(5, .09 * mid[0]), `fair distance to ${n}: ${v.map((x) => x.toFixed(0))}`);
  // heightAt lies on the mesh
  const p = map.terrain.attributes.position.array; let worst = 0;
  for (let t = 0; t < N * N * 2; t += 37) { const o = t * 9, u = .2 + .3 * ((t * .37) % 1), v = .15 + .3 * ((t * .71) % 1), w = 1 - u - v, q = [0, 1, 2].map((k) => p[o + k] * u + p[o + 3 + k] * v + p[o + 6 + k] * w); worst = Math.max(worst, Math.abs(heightAt(q[0], q[2]) - q[1])); }
  check(worst < 1e-3, `heightAt is ${worst} off the mesh`);
  const sum = map.props.reduce((n, q) => n + tris(q.geometry) * q.transforms.length, 0), T = tris(map.terrain);
  check(T <= 60000, 'terrain budget ' + T); check(sum <= 120000, 'props budget ' + sum); check(map.props.length <= 25, 'prop kinds ' + map.props.length);
  for (const g of [map.terrain, ...map.props.map((q) => q.geometry)]) for (const n of ['position', 'normal', 'color']) check(g.attributes[n].array.every(Number.isFinite), 'bad number in ' + n);
  check(map.props.every((q) => q.transforms.every((t) => t.elements.every(Number.isFinite))), 'bad matrix');
  console.log(`  terrain ${T}, props ${sum} in ${map.props.length} draws, open ${(100 * F.blocked.filter((v) => !v).length / N / N).toFixed(0)}%, field ${(t1 - t0).toFixed(0)} ms, relief ${(t2 - t1).toFixed(0)} ms, meshes ${(t3 - t2).toFixed(0)} ms`);
  if (process.argv[2]) png(`${process.argv[2]}/${m.id}.png`, F, px, map, m, first);
  if (process.argv[3]) console.log(map.props.map((q) => tris(q.geometry) * q.transforms.length + '=' + q.transforms.length).join(' '));
}
/** Layout picture for debugging: relief, blocked ground in red, too narrow for vehicles in blue, starts white, supplies yellow. */
function png(file, F, px, map, m, first) {
  const S = 400, raw = Buffer.alloc(S * (S * 3 + 1));
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const wx = (x + .5) / S * m.size - m.size / 2, wz = (y + .5) / S * m.size - m.size / 2, o = y * (S * 3 + 1) + 1 + x * 3, k = (y * S + x) * 4, b = !map.passable(wx, wz);
    const mark = m.starts.some((s) => dist(s, [wx, wz]) < 3) ? [255, 255, 255] : map.resources.some((s) => dist(s, [wx, wz]) < 3) ? [255, 230, 0] : null;
    for (let c = 0; c < 3; c++) raw[o + c] = mark ? mark[c] : px[k + c] * (b ? .55 : 1) + (b && !c ? 90 : 0) + (c === 2 && !b && first.to([wx, wz]) > 1e6 ? 90 : 0); }
  const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), h = Buffer.alloc(4), e = Buffer.alloc(4); h.writeUInt32BE(d.length); e.writeUInt32BE(crc32(b)); return Buffer.concat([h, b, e]); }, I = Buffer.alloc(13); I.writeUInt32BE(S, 0); I.writeUInt32BE(S, 4); I[8] = 8; I[9] = 2;
  writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', I), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
}
console.log(failed ? `${failed} problems` : 'ok');
process.exit(failed ? 1 : 0);
