// Budgets and sanity for all unit models, no rendering:
// npx esbuild src/units/check.mjs --bundle --platform=node --format=esm --outfile=node_modules/.check.mjs && node node_modules/.check.mjs
import assert from 'node:assert';
import { FACTIONS, TYPES, buildUnit } from '../units.js';
const BUDGET = { infantry: 250, rocket: 250, aircraft: 700, drone: 250 };
let bad = 0;
for (const t of TYPES) console.log(t.padEnd(10), Object.keys(FACTIONS).map((f) => {
  const u = buildUnit(f, t), n = [u.body, u.turret].reduce((s, g) => s + (g ? g.attributes.position.count / 3 : 0), 0);
  for (const g of [u.body, u.turret]) if (g) for (const k of ['position', 'normal', 'color']) assert(g.attributes[k].array.every(Number.isFinite), `${f}/${t} ${k}`);
  assert((t === 'harvester' || u.muzzle?.length === 3) && !u.turret === !u.turretPivot, `${f}/${t} contract`);
  u.body.computeBoundingBox(); const { min, max } = u.body.boundingBox, over = n > (u.air ? BUDGET[t] ?? 700 : BUDGET[t] ?? 900);
  const y = u.air ? Math.abs(min.y + max.y) < .02 : Math.abs(min.y) < .08; // flying: centred, otherwise on the ground
  if (u.muzzle && !u.air) { // the muzzle has to sit on the weapon, not in empty air
    const p = (u.turret ?? u.body).attributes.position.array; let d = 9;
    for (let i = 0; i < p.length; i += 3) d = Math.min(d, Math.hypot(p[i] - u.muzzle[0], p[i + 1] - u.muzzle[1], p[i + 2] - u.muzzle[2]));
    if (d > .8) { bad++; console.log(`${f}/${t} muzzle is ${d.toFixed(2)} m off`); }
  }
  if (over || !y) bad++;
  return `${f[0]}${f[1]} ${n}${over ? '!' : ''}${y ? '' : ` y=${min.y.toFixed(2)}..${max.y.toFixed(2)}`} [${[max.x - min.x, max.y - min.y, max.z - min.z].map((v) => v.toFixed(1)).join('x')}]`;
}).join(' | '));
process.exit(bad ? 1 : 0);
