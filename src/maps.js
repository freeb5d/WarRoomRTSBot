// Maps. x is east, z is south, centred on 0,0. Layouts: maps/defs.js, landforms: maps/field.js.
import * as THREE from 'three';
import { DEFS } from './maps/defs.js';
import { N, DECK, buildField, rng, noise, hash } from './maps/field.js';
import { terrainMesh, waterMesh, roadMesh, reliefPixels } from './maps/ground.js';
import { model, bridgeModel } from './maps/props.js';

const cache = new Map();
const field = (id) => { if (!cache.has(id)) cache.set(id, buildField(DEFS.find((d) => d.id === id))); return cache.get(id); };
const startsOf = (d) => Array.from({ length: d.sym }, (_, k) => { const a = 2 * Math.PI * k / d.sym, c = Math.cos(a), s = Math.sin(a), [x, z] = d.starts[0]; return [c * x - s * z, s * x + c * z].map((v) => Math.round(v * 100) / 100); });
/** starts: up to 6 [x, z] base positions; players = starts.length */
export const MAPS = DEFS.map((d) => ({ id: d.id, name: d.name, size: d.size, starts: startsOf(d) }));

const m4 = (x, y, z, deg, sx = 1, sy = sx, sz = sx) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -deg * Math.PI / 180), new THREE.Vector3(sx, sy, sz));

/** Rock slabs along every cliff, facing downhill. */
function crags(F, put) {
  const { H, V, at, cell, steep, deck, ramp } = F, taken = new Uint8Array(N * N), R = rng(F.def.seed + 5), CANAL = F.def.theme.snowy;
  for (let j = 3; j < N - 3; j++) for (let i = 3; i < N - 3; i++) {
    const o = j * V + i, c = j * N + i; if (!steep[c] || taken[c]) continue;
    const gx = (H[o + 1] + H[o + V + 1] - H[o] - H[o + V]) / 2, gz = (H[o + V] + H[o + V + 1] - H[o] - H[o + 1]) / 2, g = Math.hypot(gx, gz); if (g < cell * 1.05) continue;
    let lo = 1e9, hi = -1e9, bad = false;
    const dx = gx / g, dz = gz / g;
    for (let b = -2; b <= 3; b++) for (let a = -2; a <= 3; a++) { const q = o + b * V + a; lo = Math.min(lo, H[q]); hi = Math.max(hi, H[q]); if (deck[q] || (ramp[q] && a * a + b * b < 6) || (CANAL && F.wet[q] < 3)) bad = true; }
    if (bad || hi - lo < 2.5) continue;
    // keep to the middle of the slope
    const mid = (H[o] + H[o + V + 1]) / 2; if (mid < lo + (hi - lo) * .2 || mid > lo + (hi - lo) * .75) continue;
    for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) taken[c + b * N + a] = 1;
    const x = at(i) + cell / 2 + dx * .5, z = at(j) + cell / 2 + dz * .5, h = Math.min(hi - lo, 9);
    // front (+z) must point downhill: (-sin t, cos t) = -(dx, dz)
    put('crag', m4(x, Math.max(lo, hi - 9) - .3, z, Math.atan2(dx, -dz) * 180 / Math.PI + (R() - .5) * 24, .8 + R() * .45, h * (.82 + R() * .28), .8 + R() * .4));
    if (R() < .4) put('stone', m4(x - dx * 3.4 + R() * 2, F.heightAt(x - dx * 3.4, z - dz * 3.4), z - dz * 3.4, R() * 360, .8 + R() * 1.1));
  }
}
function scatter(F, put) {
  const { def, half, blocked, solid, cell, V, road, wet, soil, heightAt } = F, R = rng(def.seed + 77), inner = half - 3;
  const small = { tuft: 1, bush: 1, stone: 1, reeds: 1 };
  for (const [type, count] of Object.entries(def.scatter)) {
    let left = count;
    for (let t = 0; t < count * 14 && left; t++) {
      const x = (R() * 2 - 1) * inner, z = (R() * 2 - 1) * inner, i = Math.floor((x + half) / cell), j = Math.floor((z + half) / cell), o = j * V + i, y = heightAt(x, z), free = !blocked[j * N + i];
      if (type === 'floe') { if (wet[o] < -1.8 && y < F.level - 1) { put(type, m4(x, F.level + .03, z, R() * 360, .5 + R() * .7)); left--; } continue; }
      if (type === 'reeds') { if (y > F.level - .35 && y < F.level + .5 && wet[o] < 3 && noise(x * .08, z * .08, 5) > .5) { put(type, m4(x, y, z, R() * 360, .8 + R() * .6)); left--; } continue; }
      if (y < F.level + .8 || road[o] < 1.5 || solid[o] || soil[o] || noise(x * .06, z * .06, def.seed + type.length * 7) < .3 + R() * .35) continue;
      if (F.starts.some(([a, b]) => (a - x) ** 2 + (b - z) ** 2 < 729) || F.res.some(([a, b]) => (a - x) ** 2 + (b - z) ** 2 < 64)) continue;
      // trees that do not block may only stand where nobody can drive
      if (free ? !small[type] : F.steep[j * N + i]) continue;
      put(type, m4(x, y - .05, z, R() * 360, .7 + R() * .7)); left--;
    }
  }
  const step = 5, kinds = def.rimTrees; // woods on the highlands around the map
  for (let z = -half + 3; z < half - 3; z += step) for (let x = -half + 3; x < half - 3; x += step) {
    const px = x + R() * step, pz = z + R() * step, i = Math.floor((px + half) / cell), j = Math.floor((pz + half) / cell), y = heightAt(px, pz);
    if (px > half - 3 || pz > half - 3 || !blocked[j * N + i] || F.steep[j * N + i] || solid[j * V + i] || y < 3 || noise(px * .05, pz * .05, def.seed + 8) < (def.rimDensity ?? .42)) continue;
    put(kinds[Math.floor(R() * kinds.length)], m4(px, y - .1, pz, R() * 360, .7 + R() * .6));
  }
}

const built = new Map();
/** -> { heightAt(x,z), passable(x,z), terrain: geometry, props: [{ geometry, transforms: Matrix4[] }], resources: [[x,z]] }
 *  The prop with water: true is the water surface.
 *  resources[i] for i < starts.length is the supply spot of starts[i]; the rest are contested. */
export function buildMap(id) {
  if (built.has(id)) return built.get(id);
  const F = field(id), { def } = F, lists = new Map(), props = [];
  const put = (type, m) => { if (!lists.has(type)) lists.set(type, []); lists.get(type).push(m); };
  for (const p of F.items) put(p.type, m4(p.x, F.heightAt(p.x, p.z) - (p.tree ? .15 : 0), p.z, p.turn, p.s, p.s * (p.tree ? .9 + .3 * hash(p.x, p.z, 3) : 1)));
  crags(F, put); scatter(F, put);
  for (const f of def.fields ?? []) { // crop rows, 7 m tiles
    const nx = Math.max(1, Math.floor(f[2] / 7)), nz = Math.max(1, Math.floor(f[3] / 7)), t = f[4] * Math.PI / 180, c = Math.cos(t), s = Math.sin(t);
    if (f[5] < 3) F.rots.forEach((_, k) => { for (let a = 0; a < nx; a++) for (let b = 0; b < nz; b++) { const u = (a - (nx - 1) / 2) * 7, v = (b - (nz - 1) / 2) * 7, [x, z] = F.rot([f[0] + c * u - s * v, f[1] + s * u + c * v], k); if (F.heightAt(x, z) > F.level + .5) put((f[5] + (k & 1)) % 2 ? 'wheat' : 'greens', m4(x, F.heightAt(x, z), z, f[4] + 360 * k / def.sym)); } });
  }
  const once = (geometry, extra) => geometry.attributes.position.count && props.push({ geometry, transforms: [new THREE.Matrix4()], ...extra });
  once(waterMesh(F), { water: true }); once(roadMesh(F));
  for (const b of def.bridges ?? []) {
    const L = Math.hypot(b.b[0] - b.a[0], b.b[1] - b.a[1]), deg = Math.atan2(b.b[1] - b.a[1], b.b[0] - b.a[0]) * 180 / Math.PI;
    props.push({ geometry: bridgeModel(L, b.w, !def.theme.snowy), transforms: F.rots.map((_, k) => { const [x, z] = F.rot([(b.a[0] + b.b[0]) / 2, (b.a[1] + b.b[1]) / 2], k); return m4(x, DECK + .2, z, deg + 360 * k / def.sym); }) });
  }
  for (const [type, transforms] of lists) props.push({ geometry: model(type, def.theme), transforms });
  const map = { heightAt: F.heightAt, passable: F.passable, terrain: terrainMesh(F), props, resources: F.res };
  built.set(id, map); return map;
}

const COLOR = { adobe: '#dcb98a', villa: '#ecd6ae', ruin: '#a08a6e', farmhouse: '#b0573f', barn: '#7f7a74', silo: '#c7cbca', chapel: '#66707a', windmill: '#e6dcc6', warehouse: '#62737c', plant: '#8a5a48', flats: '#8f897e', cooling: '#b9b8b0', tank: '#d5cab2', containers: '#a64b34', pumpjack: '#c4622d', derrick: '#59646a', tower: '#a7826a', boulder: '#8a7a68' };
const LEAF = { palm: '#55702f', acacia: '#76803d', cactus: '#5d7a3f', oak: '#48682f', birch: '#87923d', pine: '#2c4d34', fir: '#4d6c63', snag: '#6b5a4a' };
/** Top-down lobby picture, square, WITHOUT start markers (the lobby draws those). */
export function drawPreview(canvas, id) {
  const F = field(id), { def } = F, w = canvas.width, g = canvas.getContext('2d'), k = w / def.size, px = Math.min(400, w), X = (v) => (v + F.half) * k;
  const off = document.createElement('canvas'); off.width = off.height = px;
  off.getContext('2d').putImageData(new ImageData(reliefPixels(F, px), px, px), 0, 0);
  g.imageSmoothingQuality = 'high'; g.drawImage(off, 0, 0, w, canvas.height);
  g.save(); g.lineJoin = g.lineCap = 'round';
  for (const pass of [0, 1]) for (const r of F.roads) for (let s = 0; s < def.sym; s++) {
    g.beginPath(); for (const p of r.line) { const q = F.rot(p, s); g.lineTo(X(q[0]), X(q[1])); }
    g.lineWidth = (r.w + (pass ? -.4 : 2)) * k; g.strokeStyle = pass ? (r.kind === 'dirt' ? def.theme.track : def.theme.road) : 'rgba(40,28,16,.32)'; g.stroke();
  }
  const rect = (x, z, W, D2, deg, color, lift) => { g.save(); g.translate(X(x), X(z)); g.rotate(deg * Math.PI / 180); if (lift) { g.shadowColor = 'rgba(15,12,20,.55)'; g.shadowBlur = 2 * k; g.shadowOffsetX = g.shadowOffsetY = lift * k; } g.fillStyle = color; g.fillRect(-W / 2 * k, -D2 / 2 * k, W * k, D2 * k); g.restore(); };
  for (const b of def.bridges ?? []) for (let s = 0; s < def.sym; s++) { const p = F.rot(b.a, s), q = F.rot(b.b, s), L = Math.hypot(q[0] - p[0], q[1] - p[1]), a = Math.atan2(q[1] - p[1], q[0] - p[0]) * 180 / Math.PI, x = (p[0] + q[0]) / 2, z = (p[1] + q[1]) / 2; rect(x, z, L + 4, b.w + 2, a, '#d0c6b0', 1); rect(x, z, L + 5, b.w - 1.2, a, def.theme.road); }
  const dot = (x, z, r) => { g.moveTo(X(x) + r * k, X(z)); g.arc(X(x), X(z), r * k, 0, 7); };
  const trees = F.items.filter((p) => p.tree);
  g.fillStyle = 'rgba(12,18,14,.4)'; g.beginPath(); for (const t of trees) dot(t.x + .9, t.z + .9, 2 * t.s); g.fill();
  for (const type of new Set(trees.map((t) => t.type))) { g.fillStyle = LEAF[type]; g.beginPath(); for (const t of trees) if (t.type === type) dot(t.x, t.z, 1.9 * t.s); g.fill(); }
  g.fillStyle = 'rgba(255,255,220,.16)'; g.beginPath(); for (const t of trees) dot(t.x - .5, t.z - .5, 1 * t.s); g.fill();
  for (const p of F.items) if (COLOR[p.type]) { const f = def.foot[p.type], s = f[0] - 1, t = f[1] - 1; rect(p.x, p.z, s, t, p.turn, COLOR[p.type], 1.2); rect(p.x, p.z, s * .55, t * .55, p.turn, 'rgba(255,255,255,.13)'); }
  for (const [x, z] of F.res) { // supply spots
    const r = Math.max(4.2 * k, 6); g.beginPath(); g.moveTo(X(x), X(z) - r); g.lineTo(X(x) + r, X(z)); g.lineTo(X(x), X(z) + r); g.lineTo(X(x) - r, X(z)); g.closePath();
    g.fillStyle = '#ffc93c'; g.strokeStyle = 'rgba(30,20,8,.85)'; g.lineWidth = Math.max(1.5, r * .24); g.stroke(); g.fill();
  }
  g.restore();
  const v = g.createRadialGradient(w / 2, w / 2, w * .4, w / 2, w / 2, w * .74); v.addColorStop(0, 'rgba(10,8,6,0)'); v.addColorStop(1, 'rgba(10,8,6,.4)'); g.fillStyle = v; g.fillRect(0, 0, w, w);
}
