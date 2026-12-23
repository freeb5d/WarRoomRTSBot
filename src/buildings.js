// CONTRACT (stub, owned by the buildings agent). Same units and return shape as buildUnit in units.js.
import { FACTIONS } from './units.js';
import { box, merge } from './geo.js';
export const BUILDINGS = ['hq'];
/** -> { body, turret?, turretPivot?, muzzle? }; optional footprint: [width, depth] in metres */
export function buildBuilding(faction, type) {
  return { body: merge([box(16, 6, 14, '#a5977c', [0, 3, 0]), box(16.2, .6, 14.2, FACTIONS[faction].color, [0, 5, 0])]), footprint: [18, 16] };
}
