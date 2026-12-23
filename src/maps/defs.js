// The four layouts. Everything here is written once, for player 1, and repeated by rotation for the others.
// Things: [type, x, z, turn, alternative for every second player]. Groves: [x, z, radius, tree types].
import { dir } from './field.js';
import { FOOT } from './props.js';

/** Polar coordinates around the centre; 0 degrees points at player 1. */
const polar = (axis) => (r, a, ...rest) => { const [c, s] = dir(axis + a); return [r * c, r * s, ...rest]; };
const face = (axis, a, out = 1) => axis + a + 90 * out; // front towards the centre (1) or away (-1)

// ---------------------------------------------------------------- Red Gulch
const redgulch = {
  id: 'redgulch', name: 'Red Gulch', size: 220, sym: 2, seed: 1301, level: -8.2, foot: FOOT,
  starts: [[-74, 66]],
  cliffs: [
    { frame: 9, h: 12, peak: 7, wob: 5 },
    { pts: [[-112, 12, 9], [-92, 15, 8], [-79, 13, 5]], h: 11 },
    { pts: [[-50, 8, 6], [-40, 2, 5]], h: 9 },
    { pts: [[-24, 82, 7], [-20, 64, 8], [-27, 50, 5]], h: 12 },
    { pts: [[14, 58, 6], [26, 66, 5]], h: 8 },
    { pts: [[-52, 38, 4]], h: 7, wob: 2 },
    { pts: [[62, 98, 8], [56, 88, 5]], h: 10 },
  ],
  pits: [{ pts: [[0, 0, 21], [-30, -38, 17], [-66, -60, 18], [-94, -78, 20]], h: -7, wob: 4 }],
  ramps: [
    { a: [-42, 33], b: [-9, 7], w: 14, ha: 0, hb: -7 },
    { a: [-88, -26], b: [-72, -57], w: 13, ha: 0, hb: -7 },
    { a: [-41, -91], b: [-61, -58], w: 13, ha: 0, hb: -7 },
  ],
  water: [{ pts: [[-37, -53, 4], [-30, -47, 4.5]], wob: 1.5, bank: .45 }],
  roads: [
    { pts: [[-74, 66], [-58, 50], [-40, 31], [-15, 11], [0, 0]], w: 6, kind: 'dirt' },
    { pts: [[-74, 66], [-70, 40], [-66, 16], [-76, -8], [-88, -26], [-75, -52], [-66, -58], [-57, -63], [-42, -88], [-10, -86], [30, -78], [74, -66]], w: 5, kind: 'dirt' },
    { pts: [[-74, 66], [-48, 88], [-16, 94], [24, 88]], w: 4.5, kind: 'dirt' },
  ],
  depots: [[-46, 74, 80], [30, 88, 100], [-94, -78, -60], [0, 0, 140]],
  things: [
    ['adobe', 2, 78, 20, 'ruin'], ['villa', 8, 96, 180, 'villa'], ['adobe', 44, 78, -70], ['tower', 44, 93, 0], ['adobe', -58, 2, 60, 'ruin'],
    ['ruin', -14, -28, 50], ['ruin', -88, -62, 20], ['wreck', -48, -56, 30], ['wreck', 9, 16, 100], ['wreck', -34, 20, 60], ['wreck', -56, 20, 140],
    ['boulder', -24, -22, 40], ['boulder', -66, -72, 10], ['boulder', 40, 62, 0], ['boulder', -100, -20, 0], ['boulder', -62, -30, 0], ['boulder', -14, 36, 0],
  ],
  groves: [[-41, -58, 3.6, ['palm']], [-24, -50, 3.6, ['palm']], [-104, -8, 5, ['acacia']], [-40, -14, 4, ['acacia', 'cactus']], [2, 60, 4.5, ['acacia']], [-100, 40, 4.5, ['acacia', 'cactus']], [16, 80, 3.5, ['palm']]],
  scatter: { tuft: 520, bush: 260, stone: 260, cactus: 70, snag: 26, acacia: 26 }, rimTrees: ['acacia', 'cactus', 'snag'],
  theme: {
    ground: ['#b9743f', '#d79a5c', '#a4592f', '#e2b276'], patch: '#8f4d2c', dirt: '#dcae78', pad: '#c99a68', floor: '#e3b987', top: '#b56a3d', shore: '#7d6a3c',
    rock: ['#a34a2b', '#c9743f', '#8a3b25', '#dc9a62', '#b35a32'], track: '#c89560', road: '#6b5e52', paint: '#e8d9b0', water: ['#8fc2a6', '#3d958f', '#1d6470'],
    tuft: ['#b59a4d', '#98853f', '#c9ad5e'], bush: ['#7c8145', '#959452'], dune: 1,
  },
};

// ---------------------------------------------------------------- Willow Fords
const willowfords = {
  id: 'willowfords', name: 'Willow Fords', size: 240, sym: 4, seed: 2207, foot: FOOT,
  starts: [[-76, -76]],
  cliffs: [
    { frame: 8, h: 7, peak: 9, wob: 6 },
    { pts: [[-60, -36, 5], [-46, -38, 7], [-37, -46, 6]], h: 9 },
    { pts: [[-113, -44, 6], [-104, -42, 5]], h: 8 },
    { pts: [[-42, -113, 7], [-40, -101, 5]], h: 8 },
  ],
  water: [
    { ring: [25, 5.5], wob: 1.6 },
    { pts: [[0, -26, 6], [7, -40, 6], [-3, -64, 6.5], [5, -88, 6.5], [-3, -106, 7], [2, -130, 8]], wob: 2 },
  ],
  bridges: [{ a: [-14, -64], b: [8, -64], w: 9 }, { a: [-6, -101], b: [12, -101], w: 7 }, { a: [-24, -24], b: [-12, -12], w: 9 }],
  roads: [
    { pts: [[-76, -76], [-52, -66], [-30, -64], [-14, -64], [8, -64], [26, -62], [48, -58], [62, -62], [76, -76]], w: 7 },
    { pts: [[-28, -64], [-25, -48], [-31, -33], [-24, -24], [-12, -12], [0, 0]], w: 6 },
    { pts: [[-76, -76], [-58, -92], [-32, -92], [-12, -101], [12, -101], [40, -96], [58, -92], [76, -76]], w: 4.5, kind: 'dirt' },
    { pts: [[-90, -52], [-91, -36], [-86, -24], [-64, -14]], w: 4, kind: 'dirt' },
  ],
  fields: [[-76, -32, 20, 14, 6, 1], [-100, -20, 16, 20, 0, 2], [-27, -80, 20, 13, -4, 2], [-60, -110, 22, 10, 0, 1], [24, -80, 18, 14, 4, 3], [-92, -100, 14, 14, 0, 3]],
  depots: [[-48, -80, 80], [-25, -106, 0], [0, 0, 45]],
  things: [
    ['farmhouse', -44, -54, 200, 'farmhouse'], ['barn', -109, -56, 90], ['silo', -110, -68], ['silo', -110, -73], ['farmhouse', -40, -73, 0], ['windmill', -40, -22, 200, 'chapel'],
    ['farmhouse', -52, -22, 150], ['farmhouse', 40, -72, 180, 'barn'], ['farmhouse', 30, -50, 0], ['ruin', -36, 14, 40],
    ['boulder', -30, -16, 0], ['boulder', 14, -48, 0],
    ['hay', -64, -28, 20], ['hay', -88, -30, 70], ['hay', -15, -84, 0], ['hay', 36, -84, 60], ['hay', -72, -106, 0],
    ['fence', -76, -23.5, 6], ['fence', -69, -24, 6], ['fence', -83, -24.5, 6], ['fence', -20, -72, -4], ['fence', -27, -72.5, -4], ['fence', 24, -71, 4], ['fence', 17, -71.5, 4], ['fence', -36, -58, 90], ['fence', -51, -58, 90],
  ],
  groves: [[-14, -48, 5, ['oak', 'birch']], [-19, -44, 3.5, ['oak']], [22, -44, 5, ['oak', 'birch']], [18, -94, 5, ['birch', 'oak']], [-58, -14, 5, ['oak', 'pine']], [-112, -88, 6, ['pine', 'oak']], [-100, -110, 6, ['pine']], [-14, -84, 3.5, ['pine', 'oak']], [-54, -48, 4.5, ['oak', 'pine']], [-86, -8, 5, ['oak', 'birch']], [-10, -80, 4, ['birch']], [-66, -43.5, 3.5, ['oak']]],
  scatter: { tuft: 900, bush: 330, stone: 90, oak: 50, birch: 50, reeds: 420 }, rimTrees: ['pine', 'oak', 'pine', 'birch'], rimDensity: .55,
  theme: {
    ground: ['#6f8a3c', '#8c9c4a', '#55762f', '#a3a558'], patch: '#96804c', dirt: '#a98d5f', pad: '#a29562', top: '#5f7c38', shore: '#c2ab78', lush: '#4f7d35',
    rock: ['#8f8874', '#a89f88', '#777160', '#bcb29a'], track: '#a5875a', road: '#66645e', paint: '#ddd6b8', water: ['#79b0a4', '#2f7f8c', '#1a5268'],
    fields: ['#b8923f', '#6b5233', '#7b6238'], tuft: ['#8fa648', '#6f8f3a', '#b3b45c'], bush: ['#53732f', '#6c8a3a'],
  },
};

// ---------------------------------------------------------------- Dustline
const D = 210, d = polar(D);
const dustline = {
  id: 'dustline', name: 'Dustline', size: 280, sym: 6, seed: 3109, foot: FOOT,
  starts: [d(98, 0)],
  cliffs: [
    { rim: 131, h: 12, peak: 12, wob: 6 },
    { pts: [[0, 0, 37]], h: 6, wob: 4, flat: 1 },
    { pts: [d(70, 30, 6), d(82, 31, 8), d(97, 29, 7)], h: 12 },
    { pts: [d(66, 13, 4), d(69, 18, 4)], h: 7, wob: 2 },
    { pts: [d(127, 26, 8)], h: 10 },
  ],
  ramps: [{ a: d(58, -3), b: d(31, 0), w: 13, ha: 0, hb: 6 }],
  roads: [
    { pts: [d(98, 0), d(78, -2), d(58, -3), d(31, 0), d(12, 0)], w: 7 },
    { pts: [d(53, 0), d(54, 10), d(52, 20), d(53, 30), d(54, 40), d(52, 50), d(53, 60)], w: 6 },
    { pts: [d(98, 0), d(112, 11), d(114, 22), d(113, 34), d(112, 47), d(98, 60)], w: 5, kind: 'dirt' },
  ],
  depots: [d(100, -17, D + 60), d(112, 37, D + 100), [0, 0, 0]],
  things: [
    ['pumpjack', ...d(26, 18), D + 20], ['pumpjack', ...d(25, 41), D + 110], ['derrick', ...d(17, 30), D],
    ['pumpjack', ...d(121, 41), D + 70], ['pumpjack', ...d(120, 33), D + 160], ['tank', ...d(71, -16), D], ['tank', ...d(65, -14), D], ['adobe', ...d(72, 44), D + 200, 'ruin'],
    ['containers', ...d(82, -20), D + 40], ['pipe', ...d(64, 6.5), D], ['adobe', ...d(65, 40), D + 120, 'adobe'], ['ruin', ...d(118, 16), D + 70, 'adobe'], ['tower', ...d(46, 30), D],
    ['wreck', ...d(58, 24), D], ['wreck', ...d(107, 27), D + 50], ['wreck', ...d(47, -5), D + 80],
    ['boulder', ...d(60, 33), 0], ['boulder', ...d(107, 32), 40], ['boulder', ...d(45, 14), 90], ['boulder', ...d(124, -10), 0], ['boulder', ...d(79, 21), 0],
  ],
  groves: [d(47, 40, 3, ['palm', 'acacia']), d(124, 12, 4, ['acacia']), d(78, 41, 3, ['palm'])],
  scatter: { tuft: 560, bush: 210, stone: 170, snag: 40, acacia: 40 }, rimTrees: ['acacia', 'snag'], rimDensity: .55,
  theme: {
    ground: ['#b69358', '#cfae70', '#96774a', '#dcc186'], patch: '#84683f', dirt: '#c9ab77', pad: '#b89e70', floor: '#c8a970', top: '#a88754', shore: '#8d7a4a',
    rock: ['#8d6e4d', '#a98a63', '#745a42', '#c2a377', '#92714c'], track: '#b89a68', road: '#5f5a52', paint: '#e2c46a', water: ['#7fae9a', '#3d7f80', '#23555f'],
    tuft: ['#a99a55', '#8f8448', '#bfae68'], bush: ['#74783f', '#8a8a4c'], stain: '#2f2822', dune: 1,
  },
};

// ---------------------------------------------------------------- Frostgate Works
const G = 210, f = polar(G);
const frostgate = {
  id: 'frostgate', name: 'Frostgate Works', size: 280, sym: 6, seed: 4421, foot: FOOT,
  starts: [f(100, 0)],
  cliffs: [
    { rim: 131, h: 9, peak: 16, wob: 6 },
    { pts: [f(104, 27, 5), f(112, 31, 7)], h: 9 },
  ],
  water: [{ ring: [48, 5.5], wob: .6, bank: 1.5 }],
  bridges: [{ a: f(56, 0), b: f(40, 0), w: 10 }],
  roads: [
    { pts: [f(100, 0), f(80, 0), f(56, 0), f(40, 0), f(12, 0)], w: 8 },
    { pts: [f(62, 0), f(62, 10), f(62, 20), f(62, 30), f(62, 40), f(62, 50), f(62, 60)], w: 7 },
    { pts: [f(100, 0), f(118, 8), f(122, 20), f(122, 32), f(120, 46), f(112, 56), f(100, 60)], w: 6 },
    { pts: [f(62, 30), f(80, 30), f(93, 30)], w: 6 },
    { pts: [f(36, 0), f(36, 15), f(36, 30), f(36, 45), f(36, 60)], w: 6 },
  ],
  depots: [f(100, -17, G + 60), f(94, 30, G + 120), [0, 0, 0]],
  things: [
    ['flats', ...f(72.5, 21), G + 110, 'warehouse'], ['plant', ...f(73, 39.5), G + 129], ['containers', ...f(94, 22), G + 30], ['containers', ...f(75, -14), G + 76],
    ['cooling', ...f(23, 30), 0, 'tank'],
    ['tower', ...f(73, 10), G], ['warehouse', ...f(110, 41), G + 131],
    ['wreck', ...f(71, 27), G], ['wreck', ...f(31, 12), G + 60], ['wreck', ...f(117, 14), G + 30],
    ['lamp', ...f(67, 5), G - 90], ['lamp', ...f(67, 16), G - 74], ['lamp', ...f(67, 45), G - 45], ['lamp', ...f(67, 55), G - 35], ['lamp', ...f(34, 14), G + 104 - 180], ['lamp', ...f(34, 46), G - 44], ['lamp', ...f(82, 3.8), G], ['lamp', ...f(57.5, 30), G + 120],
  ],
  groves: [f(116, 25, 4, ['fir', 'fir', 'snag']), f(124, -14, 4, ['fir']), f(84, -20, 3, ['fir']), f(41, 13, 2.6, ['fir'])],
  scatter: { tuft: 260, stone: 300, snag: 40, fir: 90, floe: 70, bush: 160 }, rimTrees: ['fir', 'fir', 'fir', 'snag'],
  theme: {
    ground: ['#a9b8c6', '#c0ccd6', '#93a5b6', '#ced7de'], patch: '#7f8a92', dirt: '#8b8e8f', pad: '#98a0a5', top: '#b9c7d3', shore: '#7d8a92', snow: '#d3dde6', snowline: 7,
    rock: ['#5f6a73', '#77838b', '#4d5760', '#8d979c'], track: '#85817a', road: '#474c52', paint: '#c9b87a', water: ['#6d97a8', '#2f5f78', '#17384f'], ice: '#a9c6d4',
    tuft: ['#8d8566', '#a39a78', '#776f55'], bush: ['#67706a', '#7c8580'], snowy: 1,
  },
};
export const DEFS = [redgulch, willowfords, dustline, frostgate];
