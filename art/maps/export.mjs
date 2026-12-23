// Bakes the real map (terrain and every placed prop) to raw float32 triangles for Blender.  node art/maps/export.mjs <id> <folder>
import { registerHooks } from 'node:module';
import { writeFileSync, mkdirSync } from 'node:fs';
registerHooks({ load: (u, c, next) => u.includes('/src/') ? next(u, { ...c, format: 'module' }) : next(u, c) });
const { MAPS, buildMap } = await import('../../src/maps.js');
const [id, out] = process.argv.slice(2), def = MAPS.find((m) => m.id === id), map = buildMap(id);
mkdirSync(out, { recursive: true });
/** x y z r g b per corner, linear colour */
const bake = (list) => {
  const a = new Float32Array(list.reduce((n, p) => n + p.geometry.attributes.position.count * p.transforms.length, 0) * 6); let o = 0;
  for (const { geometry: { attributes: { position: p, color: c } }, transforms } of list) for (const { elements: e } of transforms) for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    a.set([e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14], c.getX(i), c.getY(i), c.getZ(i)], o); o += 6;
  }
  return a;
};
const water = map.props.filter((p) => p.water), props = map.props.filter((p) => !p.water);
for (const [name, list] of [['terrain', [{ geometry: map.terrain, transforms: [{ elements: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1] }] }]], ['water', water], ['props', props]]) writeFileSync(`${out}/${name}.f32`, bake(list));
writeFileSync(`${out}/map.json`, JSON.stringify({ ...def, snowy: id === 'frostgate' }));
