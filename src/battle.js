// The 3D battlefield: backdrop of the lobby and, once started, the match view.
import * as THREE from 'three';
import { makeScene } from './scene.js';
import { material } from './geo.js';
import { TYPES, buildUnit } from './units.js';
import { BUILDINGS, buildBuilding } from './buildings.js';
import { MAPS, buildMap } from './maps.js';

const SQUADS = { infantry: 16, rocket: 6, tank: 12, artillery: 3, antiair: 3, harvester: 2, aircraft: 3, drone: 3, special: 2 }; // 50 per army
const HEIGHT = { aircraft: 16, drone: 9 }, heightOf = (type, u) => u.air ? HEIGHT[type] ?? 12 : 0;

export function createBattle(canvas) {
  const { renderer, scene, camera, look } = makeScene(canvas);
  const mat = material(), world = new THREE.Group(), movers = [];
  scene.add(world);
  const view = { x: 0, z: 0, dist: 120, drift: true, limit: 100 };
  let map = null, units = 0, frames = 0, fps = 0, mark = performance.now();
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1), UP = new THREE.Vector3(0, 1, 0);

  const mesh = (geo, n) => {
    const m = new THREE.InstancedMesh(geo, mat, n);
    m.castShadow = m.receiveShadow = true; m.frustumCulled = false; world.add(m);
    return m;
  };

  /** Nearest free flat spot around a base, spiralling outwards. */
  function placer([cx, cz]) {
    const used = [];
    return (w, d) => {
      for (let r = 0; r < 60; r += 2) for (let k = 0, n = Math.max(1, Math.round(r * 1.6)); k < n; k++) {
        const x = cx + Math.cos(k / n * 6.2832) * r, z = cz + Math.sin(k / n * 6.2832) * r;
        if (used.some((u) => Math.abs(u.x - x) < (u.w + w) / 2 && Math.abs(u.z - z) < (u.d + d) / 2)) continue;
        const h = map.heightAt(x, z), corners = [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, 0]].map(([a, b]) => [x + a * w / 2, z + b * d / 2]);
        if (corners.every(([a, b]) => map.passable(a, b) && Math.abs(map.heightAt(a, b) - h) < 0.8)) { used.push({ x, z, w, d }); return [x, z]; }
      }
      return null;
    };
  }

  function place(type, army, u, spots, face) {
    const body = mesh(u.body, spots.length), turret = u.turret && mesh(u.turret, spots.length);
    const pivot = new THREE.Vector3(...(u.turretPivot ?? [0, 0, 0])), lift = heightOf(type, u);
    const group = { body, turret, pivot, lift, spots: spots.map(([x, z], i) => ({ x, z, y: map.heightAt(x, z) + lift, face, phase: i * 1.7 + army.length })) };
    spots.forEach((_, i) => pose(group, i, 0));
    if (turret || lift) movers.push(group);
  }
  function pose(g, i, t) {
    const s = g.spots[i];
    let { x, y, z, face } = s;
    if (g.lift) { const a = t * .25 + s.phase, r = 9 + i * 4; x += Math.cos(a) * r; z += Math.sin(a) * r; y += Math.sin(t + s.phase); face = -a; }
    Q.setFromAxisAngle(UP, face);
    g.body.setMatrixAt(i, M.compose(P.set(x, y, z), Q, ONE));
    if (!g.turret) return;
    P.copy(g.pivot).applyQuaternion(Q); P.x += x; P.y += y; P.z += z;
    Q.setFromAxisAngle(UP, face + Math.sin(t * .4 + s.phase) * .7);
    g.turret.setMatrixAt(i, M.compose(P, Q, ONE));
  }

  function load(mapId, players) {
    world.traverse((o) => { o.geometry?.dispose(); o.dispose?.(); });
    world.clear(); movers.length = 0; units = 0;
    const def = MAPS.find((m) => m.id === mapId) ?? MAPS[0];
    map = buildMap(def.id);
    const ground = new THREE.Mesh(map.terrain, mat); ground.receiveShadow = true; world.add(ground);
    for (const p of map.props) { const m = mesh(p.geometry, p.transforms.length); p.transforms.forEach((t, i) => m.setMatrixAt(i, t)); }
    for (const { army, start } of players) {
      const base = def.starts[start], free = placer(base), face = Math.atan2(-base[0], -base[1]);
      for (const type of BUILDINGS) {
        const b = buildBuilding(army, type), [w, d] = b.footprint ?? [10, 10], at = free(Math.max(w, d) + 1, Math.max(w, d) + 1);
        if (at) place(type, army, b, [at], 0);
      }
      for (const type of TYPES) {
        const u = buildUnit(army, type), n = SQUADS[type] ?? 2, foot = type === 'infantry' || type === 'rocket', gap = foot ? 2.6 : 8.5;
        const cols = Math.ceil(Math.sqrt(n)), rows = Math.ceil(n / cols), at = u.air ? base : free(cols * gap, rows * gap);
        if (!at) continue;
        units += n;
        place(type, army, u, Array.from({ length: n }, (_, i) => u.air ? at : [at[0] + (i % cols - (cols - 1) / 2) * gap, at[1] + (Math.floor(i / cols) - (rows - 1) / 2) * gap]), face);
      }
    }
    view.limit = def.size / 2;
  }

  // Touch and mouse: drag to pan, pinch or wheel to zoom.
  const touches = new Map();
  let spread = 0;
  const zoom = (k) => { view.dist = Math.min(view.limit * 2.6, Math.max(35, view.dist * k)); };
  canvas.addEventListener('pointerdown', (e) => { if (view.drift) return; canvas.setPointerCapture(e.pointerId); touches.set(e.pointerId, [e.clientX, e.clientY]); spread = 0; });
  canvas.addEventListener('pointermove', (e) => {
    const p = touches.get(e.pointerId);
    if (!p) return;
    const k = view.dist / canvas.clientHeight * .63 / touches.size;
    view.x = THREE.MathUtils.clamp(view.x - (e.clientX - p[0]) * k, -view.limit, view.limit);
    view.z = THREE.MathUtils.clamp(view.z - (e.clientY - p[1]) * k * 1.3, -view.limit, view.limit);
    touches.set(e.pointerId, [e.clientX, e.clientY]);
    if (touches.size === 2) {
      const [a, b] = [...touches.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
      if (spread) zoom(spread / d);
      spread = d;
    }
  });
  for (const type of ['pointerup', 'pointercancel']) canvas.addEventListener(type, (e) => { touches.delete(e.pointerId); spread = 0; });
  canvas.addEventListener('wheel', (e) => { e.preventDefault(); if (!view.drift) zoom(e.deltaY > 0 ? 1.12 : .89); }, { passive: false });

  renderer.setAnimationLoop((now) => {
    if (!map) return;
    const t = now / 1000;
    for (const g of movers) {
      for (let i = 0; i < g.spots.length; i++) pose(g, i, t);
      g.body.instanceMatrix.needsUpdate = true;
      if (g.turret) g.turret.instanceMatrix.needsUpdate = true;
    }
    view.drift ? look(Math.sin(t * .05) * view.limit * .3, 0, 0, view.limit * 1.5, 38, Math.sin(t * .03) * .5) : look(view.x, map.heightAt(view.x, view.z), view.z, view.dist, 50);
    renderer.render(scene, camera);
    frames++;
    if (now - mark > 1000) { fps = Math.round(frames * 1000 / (now - mark)); frames = 0; mark = now; }
  });

  return {
    load,
    enter([x, z]) { Object.assign(view, { x, z, dist: 95, drift: false }); },
    stats: () => ({ fps, units, calls: renderer.info.render.calls }),
  };
}
