// node src/buildings/check.mjs : budgets, footprints and turret data for all sixty buildings. No rendering.
import assert from 'node:assert';
import { FACTIONS } from '../units.js';
import { BUILDINGS, buildBuilding } from '../buildings.js';
const LIMIT = { superweapon: 3000, airfield: 3000, turret: 900, aadefence: 900 };
const MAX = { hq: [25, 22], factory: [24, 21], airfield: [42, 26], barracks: [16, 15], turret: [8, 9], aadefence: [8, 8], superweapon: [28, 28], power: [20, 18], supply: [20, 18], radar: [16, 16] };
let bad = 0;
const fail = (m) => { bad++; console.error('FAIL', m); };
for (const t of BUILDINGS) {
  const out = [];
  for (const f of Object.keys(FACTIONS)) {
    const b = buildBuilding(f, t), n = (b.body.attributes.position.count + (b.turret?.attributes.position.count ?? 0)) / 3, bb = b.body.boundingBox, id = f + '/' + t;
    out.push(`${f} ${n} [${b.footprint}] h${bb.max.y.toFixed(0)}`);
    if (n > (LIMIT[t] ?? 2200)) fail(`${id} has ${n} triangles`);
    if (b.footprint[0] > MAX[t][0] || b.footprint[1] > MAX[t][1]) fail(`${id} footprint ${b.footprint}`);
    if (bb.min.y < -.6) fail(`${id} goes ${bb.min.y} underground`);
    for (const g of [b.body, b.turret]) if (g) for (const k of ['position', 'normal', 'color']) if (!g.attributes[k].array.every(Number.isFinite)) fail(`${id} has NaN in ${k}`);
    if (t === 'turret' || t === 'aadefence') assert.ok(b.turret && b.turretPivot?.length === 3 && b.muzzle?.length === 3, id);
  }
  console.log(t.padEnd(12), out.join(' | '));
}
process.exit(bad ? 1 : 0);
