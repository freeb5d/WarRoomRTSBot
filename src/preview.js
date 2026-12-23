// Pictures for review, rendered on GitHub Actions. ?shot=<name>; window.SHOTS lists the names.
import * as THREE from 'three';
import { makeScene } from './scene.js';
import { material, box } from './geo.js';
import { FACTIONS, TYPES, buildUnit } from './units.js';
import { BUILDINGS, buildBuilding } from './buildings.js';
import { MAPS, buildMap, drawPreview } from './maps.js';

window.SHOTS = [...Object.keys(FACTIONS).map((f) => 'units-' + f), ...TYPES.map((t) => 'type-' + t), ...Object.keys(FACTIONS).map((f) => 'base-' + f), ...BUILDINGS.map((t) => 'building-' + t), ...MAPS.flatMap((m) => ['map-' + m.id, 'close-' + m.id, 'mini-' + m.id])];
const shot = new URLSearchParams(location.search).get('shot') ?? SHOTS[0];
const kind = shot.split('-')[0], id = shot.slice(kind.length + 1);
const canvas = document.querySelector('canvas'), mat = material();
const add = (scene, geo, x = 0, y = 0, z = 0, ry = 0) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; scene.add(m); return m;
};
const tris = (g) => g.attributes.position.count / 3;

if (kind === 'mini') { canvas.width = canvas.height = 720; canvas.style.cssText = 'width:720px;height:720px'; drawPreview(canvas, id); window.READY = 'mini'; }
else {
  const { renderer, scene, camera, look } = makeScene(canvas);
  let info = '';
  if (['units', 'type', 'base', 'building'].includes(kind)) {
    const build = kind === 'base' || kind === 'building' ? buildBuilding : buildUnit;
    const list = kind === 'units' ? TYPES.map((t) => [id, t]) : kind === 'base' ? BUILDINGS.map((t) => [id, t]) : Object.keys(FACTIONS).map((f) => [f, id]);
    const cols = Math.ceil(Math.sqrt(list.length * 1.6)), units = list.map(([f, t]) => ({ n: `${f}/${t}`, u: build(f, t) }));
    let x = 0, z = 0, rowDepth = 0, maxX = 0;
    units.forEach(({ n, u }, i) => {
      const r = Math.max(2, u.body.boundingSphere.radius);
      if (i % cols === 0 && i) { x = 0; z += rowDepth; rowDepth = 0; }
      const y = u.air ? 3 : 0;
      x += r; add(scene, u.body, x, y, z, .6);
      if (u.turret) { const p = new THREE.Vector3(...u.turretPivot).applyAxisAngle(new THREE.Vector3(0, 1, 0), .6); add(scene, u.turret, x + p.x, y + p.y, z + p.z, .3); }
      x += r + 1; rowDepth = Math.max(rowDepth, r * 2 + 1); maxX = Math.max(maxX, x);
      info += `${n}:${tris(u.body) + (u.turret ? tris(u.turret) : 0)} `;
    });
    add(scene, box(800, 1, 800, '#a08c62', [0, -.5, 0]));
    look(maxX / 2, 0, z / 2, Math.max(maxX * 1.15, z * 2.4, 14), 42);
  } else {
    const def = MAPS.find((m) => m.id === id), map = buildMap(id);
    add(scene, map.terrain); info = `terrain:${tris(map.terrain)}`;
    for (const p of map.props) {
      const im = new THREE.InstancedMesh(p.geometry, mat, p.transforms.length);
      p.transforms.forEach((t, i) => im.setMatrixAt(i, t)); im.castShadow = im.receiveShadow = true; scene.add(im);
      info += ` prop:${tris(p.geometry)}x${p.transforms.length}`;
    }
    const [sx, sz] = def.starts[0];
    kind === 'map' ? look(0, 0, 0, def.size * 1.75, 55) : look(sx * .6, map.heightAt(sx * .6, sz * .6), sz * .6, 110, 48);
  }
  renderer.render(scene, camera);
  window.READY = `${shot} calls=${renderer.info.render.calls} ${info}`;
}
