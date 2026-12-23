// CONTRACT (stub, owned by the units agent). Metres; forward is +Z; ground is y=0; centred on x=z=0.
import { box, wedge, cyl, merge } from './geo.js';
export const FACTIONS = {
  iran:    { name: 'Iran',    color: '#3f9b4f' },
  usa:     { name: 'USA',     color: '#3f78c9' },
  china:   { name: 'China',   color: '#d23b30' },
  russia:  { name: 'Russia',  color: '#8b5fbf' },
  israel:  { name: 'Israel',  color: '#2fb3c4' },
  ukraine: { name: 'Ukraine', color: '#e8b820' },
};
export const TYPES = ['tank'];
/** -> { body, turret?, turretPivot?: [x,y,z], muzzle?: [x,y,z] }. turret geometry is centred on its own pivot. */
export function buildUnit(faction, type) {
  const c = FACTIONS[faction].color;
  return {
    body: merge([wedge(3.4, 1, 7, 3, 6, '#8c7a55', [0, 1.1, 0]), box(.8, .9, 7, '#2a2a28', [1.6, .45, 0]), box(.8, .9, 7, '#2a2a28', [-1.6, .45, 0]), box(3, .1, 1, c, [0, 1.62, -2.4])]),
    turret: merge([wedge(2.4, .8, 3, 1.8, 2.2, '#8c7a55', [0, .4, 0]), cyl(.12, .14, 4.4, '#3a382f', [0, .45, 3.4], [Math.PI / 2, 0, 0], 8)]),
    turretPivot: [0, 1.6, 0], muzzle: [0, .45, 5.6],
  };
}
