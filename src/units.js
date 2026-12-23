// CONTRACT. Metres; forward is +Z; ground is y=0; centred on x=z=0. Flying models are centred on y=0.
import { ARMIES } from './units/armies.js';
import { vehicle } from './units/vehicles.js';
import { aircraft, drone, strikeJet } from './units/air.js';
import { soldier } from './units/infantry.js';
export const FACTIONS = {
  iran:    { name: 'Iran',    color: ARMIES.iran.c },
  usa:     { name: 'USA',     color: ARMIES.usa.c },
  china:   { name: 'China',   color: ARMIES.china.c },
  russia:  { name: 'Russia',  color: ARMIES.russia.c },
  israel:  { name: 'Israel',  color: ARMIES.israel.c },
  ukraine: { name: 'Ukraine', color: ARMIES.ukraine.c },
};
export const TYPES = ['tank', 'artillery', 'antiair', 'special', 'harvester', 'aircraft', 'drone', 'infantry', 'rocket'];
const LIFT = 3; // review only, removed before hand-over
/**
 * -> { body, turret?, turretPivot?: [x,y,z], muzzle?: [x,y,z], air?: true }
 * turret geometry is centred on its own pivot. muzzle is relative to the pivot when there is a turret; supply trucks have none.
 * air marks flying models (aircraft, drone, the USA special): the game must lift them.
 */
export function buildUnit(faction, type) {
  if (type === 'infantry' || type === 'rocket') return soldier(faction, type === 'rocket');
  const u = type === 'aircraft' ? aircraft(faction) : type === 'drone' ? drone(faction) : type === 'special' && faction === 'usa' ? strikeJet() : null;
  if (u) { if (LIFT) u.body.translate(0, LIFT, 0); return u; }
  return vehicle(faction, type);
}
