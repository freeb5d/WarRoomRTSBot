// Six armies, ten buildings each. Same units and return shape as buildUnit in units.js.
import { FACTIONS } from './units.js';
import { finish } from './buildings/kit.js';
import iran from './buildings/iran.js';
import usa from './buildings/usa.js';
import china from './buildings/china.js';
import russia from './buildings/russia.js';
import israel from './buildings/israel.js';
import ukraine from './buildings/ukraine.js';

const ARMIES = { iran, usa, china, russia, israel, ukraine };
export const BUILDINGS = ['hq', 'factory', 'airfield', 'superweapon', 'barracks', 'power', 'supply', 'radar', 'turret', 'aadefence'];
/** -> { body, turret?, turretPivot?, muzzle?, footprint: [width, depth] in metres }.
 *  turret is centred on its pivot and aims along +z; muzzle is relative to the pivot. */
export function buildBuilding(faction, type) {
  const { body: parts, turret, ...rest } = ARMIES[faction][type](FACTIONS[faction].color), body = finish(parts);
  body.computeBoundingBox();
  // Blocked ground: whatever stands lower than a tall vehicle. Cranes, rotor blades and lamps may reach over the edge.
  const p = body.attributes.position; let w = 0, d = 0;
  for (let i = 0; i < p.count; i++) if (p.getY(i) < 3) { w = Math.max(w, Math.abs(p.getX(i))); d = Math.max(d, Math.abs(p.getZ(i))); }
  return { body, ...(turret && { turret: finish(turret, false) }), ...rest, footprint: [Math.ceil(2 * w - .1), Math.ceil(2 * d - .1)] };
}
