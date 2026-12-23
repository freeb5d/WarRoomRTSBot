import { ARMIES, GUN, GLASS, STEEL } from './armies.js';
import { both, box, camo, face, finish, hull, limb, merge, pane, plan, wing } from './kit.js';

const paintjob = (parts, a, more) => camo(merge(parts), a.airCamo, { size: 1.9, style: a.style === 'block' ? 'blob' : a.style, seed: a.seed, n: 5, max: 110, ...more });
const done = (parts, muzzle) => {
  const g = finish(parts, { ground: 0 }); g.computeBoundingBox();
  const c = g.boundingBox.min.clone().add(g.boundingBox.max).multiplyScalar(-.5); // centred on every axis
  g.translate(0, c.y, c.z); g.computeBoundingSphere();
  return { body: g, muzzle: [muzzle[0], muzzle[1] + c.y, muzzle[2] + c.z], air: true };
};
const nozzle = (x, y, z, r) => hull([[z, 0, r * 2.1, r * 2.1], [z - .7, 0, r * 1.6, r * 1.6]], GUN, 8, [x, y, 0]);
const glow = (x, y, z, r) => face(Array.from({ length: 6 }, (_, i) => { const t = i / 6 * Math.PI * 2; return [x + Math.cos(t) * r, y + Math.sin(t) * r, z]; }), '#e08a3c', [0, 0, -1]);
const store = (x, y, z, l, color = '#d9d9d2') => hull([[z - l / 2, y, .26, .26], [z + l * .3, y, .26, .26], [z + l / 2, y, .04, .04]], color, 5, [x, 0, 0]);
const canopy = (z, y, l, w, h) => hull([[z - l * .55, y, w * .3, h * .2], [z - l * .1, y + .08, w, h], [z + l * .22, y, w * .9, h * .8], [z + l * .5, y - .12, w * .2, h * .1]], GLASS, 6);

/** Fighters share one recipe; planform, intakes and tails give each army its outline. */
const JETS = {
  iran:    { nose: 6.6, tail: -4.6, w: 1.5, h: 1.35, twin: .62, wing: [[.7, 0, 1.6, 4.2], [5, 0, -1.5, 1.5]], stab: [[.9, -.1, -3.2, 1.9], [2.9, -.1, -4.6, .9]], fin: [[.75, .5, -2.3, 2.3], [1.05, 2.5, -4.2, 1]], intake: 'box' },
  usa:     { nose: 6, tail: -4.6, w: 1.9, h: 1.3, twin: 0, wing: [[.8, 0, 2, 4.4], [4.5, 0, -1.1, 1.7]], stab: [[.9, 0, -3, 2], [3, 0, -4, 1.1]], fin: [[.8, .4, -2, 2.1], [1.75, 2.1, -3.4, 1.1]], intake: 'slant' },
  china:   { nose: 6.6, tail: -4.8, w: 1.5, h: 1.3, twin: .5, wing: [[.7, -.1, .9, 5.2], [4.5, -.1, -3.2, 1]], canard: [[.65, .3, 3.6, 1.5], [2.2, .4, 2.3, .6]], fin: [[.8, .4, -2.8, 2], [1.5, 2, -4.3, .9]], intake: 'box' },
  russia:  { nose: 7, tail: -5, w: 1.5, h: 1.4, twin: 1, wing: [[.9, 0, 2.8, 5.4], [5.4, 0, -2, 1.4]], stab: [[1.3, 0, -3.6, 2.2], [3.6, 0, -5.4, 1]], fin: [[1.35, .4, -2.7, 2.6], [1.45, 2.9, -4.8, 1.1]], intake: 'pod', sting: 1 },
  israel:  { nose: 6.4, tail: -4.4, w: 1.4, h: 1.4, twin: 0, wing: [[.6, -.25, 1.8, 5.6], [4.3, -.25, -2.9, .8]], canard: [[.6, .35, 3.1, 1.2], [1.8, .4, 2.3, .5]], fin: [[0, .5, -1.5, 2.9], [0, 2.8, -3.7, 1.1]], intake: 'side' },
  ukraine: { nose: 6.4, tail: -4.4, w: 1.4, h: 1.3, twin: .8, wing: [[.8, 0, 2.6, 4.7], [4.6, 0, -1.4, 1.5]], stab: [[1.1, 0, -3.1, 1.9], [3.1, 0, -4.7, .9]], fin: [[1.1, .4, -2.2, 2.3], [1.4, 2.4, -4, 1]], intake: 'pod' },
};
function jet(f) {
  const a = ARMIES[f], j = JETS[f], m = (p, s) => [p[0] * s, ...p.slice(1)], tip = j.wing[1], c = a.air, { nose: N, tail: T, w, h } = j, e = Math.max(j.twin, .35);
  const skin = [
    hull([[T + .5, 0, w * (j.twin ? .6 : .8), h * .6], [-1, 0, w * 1.05, h * .95], [2.2, .05, w, h], [4.2, 0, w * .75, h * .8], [N - .9, -.08, w * .42, h * .42]], c, 8),
    both((s) => [wing(m(j.wing[0], s), m(tip, s), .32, c), j.stab && wing(m(j.stab[0], s), m(j.stab[1], s), .18, c), j.canard && wing(m(j.canard[0], s), m(j.canard[1], s), .14, c),
      j.fin[0][0] && wing(m(j.fin[0], s), m(j.fin[1], s), .22, c, true),
      j.twin && hull([[T + .3, -.1, 1.1, 1.05], [-1.5, -.15, 1.2, 1.15], [1.6, -.2, 1, 1.1], [2.3, -.1, .95, 1]], c, 6, [s * e, 0, 0]),
      !j.twin && hull([[-1.5, -.1, .6, .7], [1.7, -.1, .75, 1], [2.5, .05, .7, .9]], c, 6, [s * w * .52, 0, 0])].filter(Boolean)),
    !j.fin[0][0] && wing(...j.fin, .26, c, true),
  ].flat(3).filter(Boolean);
  const X = Math.abs(j.fin[0][0]);
  return done([
    paintjob(skin, a), hull([[N - .9, -.08, w * .42, h * .42], [N, -.12, .05, .05]], GUN, 8), canopy(3.4, h * .42, 3, w * .55, .8),
    j.twin ? both((s) => [nozzle(s * e, -.1, T + .35, .48), glow(s * e, -.1, T - .36, .36), pane(.75, .75, GUN, [s * e, -.12, 2.33])]) : [nozzle(0, 0, T + .55, .6), glow(0, 0, T - .16, .46), both((s) => pane(.5, .7, GUN, [s * w * .52, .05, 2.53]))],
    // team stripe near each wing tip, on the upper surface
    both((s) => { const k = (t) => j.wing[0].map((v, i) => v + (tip[i] - v) * t), [p, q] = [k(.7), k(.84)], y = p[1] + .16; return face([[s * p[0], y, p[2] - p[3] * .08], [s * q[0], y, q[2] - q[3] * .08], [s * q[0], y, q[2] - q[3] * .92], [s * p[0], y, p[2] - p[3] * .92]], a.c, [0, 1, 0]); }),
    j.fin[0][0] ? both((s) => pane(.75, .4, a.c, [s * (j.fin[1][0] * .8 + X * .2 + .09), j.fin[1][1] * .78, (j.fin[1][2] - j.fin[1][3] * .5) + .1], 'x', s, (X - j.fin[1][0]) / (j.fin[1][1] - .4))) : both((s) => pane(.8, .45, a.c, [s * .1, 2.35, -3.9], 'x', s)),
    both((s) => [store(s * tip[0] * .5, -.45, j.wing[0][2] * .5 + tip[2] * .5 - .7, 2.4), store(s * tip[0], tip[1], tip[2] - .4, 2.2)]),
    j.sting && hull([[T + .5, .1, .5, .5], [T - 1.2, .1, .3, .3]], c, 6),
  ], [0, -.4, N - 1.5]);
}

function stealth(a) { // tailless kinked arrow with blended body
  const top = '#454c54', edge = '#6b747c', o = [[0, 6.4], [1.3, 3.4], [6.2, -2.4], [5.7, -3.6], [3.4, -2.6], [1.9, -4.6], [0, -3.5]];
  const up = (pts, color, off = .02) => face(pts.map(([x, y, z]) => [x, y + off, z]), color, [0, 1, 0]);
  return done([
    camo(plan(o, 0, .28, top, undefined, { s: .95 }), ['#3a4047', '#525a62'], { n: 5, size: 1.6, style: 'stripe', seed: 2, max: 50 }), plan(o, 0, -.35, edge, undefined, { s: .8 }),
    hull([[-3.2, .25, 1.4, .3], [-.8, .3, 2.6, 1.3], [2.4, .3, 2, 1.35], [4.9, .15, .5, .3]], top, 8), canopy(2.7, .85, 2.6, .95, .6),
    both((s) => [hull([[-2.7, .25, 1, .25], [-.6, .35, 1.25, .95], [1.1, .35, 1, .8]], '#4e565e', 6, [s * 1.75, 0, 0]), pane(.75, .5, '#15181b', [s * 1.75, .4, 1.13]), pane(1, .16, '#e08a3c', [s * 1.75, .3, -2.74], 'z', -1),
      wing([s * 2.1, .2, -1.7, 2], [s * 2.9, 1.6, -3, .9], .18, top, true), up([[s * 4.3, .28, -.5], [s * 4.75, .28, -1.05], [s * 4.75, .28, -2.75], [s * 4.3, .28, -2.75]], a.c), up([[s * 1.35, .28, 3], [s * 1.6, .28, 2.65], [s * 5.75, .28, -2.2], [s * 5.55, .28, -2.4]], edge)]),
  ], [0, -.3, 3]);
}

const prop = (x, y, z, r, axis = 'z') => axis === 'z' ? [box(r * 2, .16, .06, GUN, [x, y, z], [0, 0, .5]), hull([[z - .15, y, .22, .22], [z + .15, y, .22, .22]], STEEL, 5, [x, 0, 0])] : [];
const DRONES = {
  iran: (a, c) => [face([[.3, .1, .8], [1, .1, -.2], [.8, .1, -1.2], [.3, .11, -.7]], a.airCamo[0], [0, 1, 0]), face([[-.4, .1, .2], [-1.05, .1, -.6], [-.9, .1, -1.5], [-.35, .11, -1]], a.airCamo[1], [0, 1, 0]), hull([[-1.9, 0, .55, .5], [.6, 0, .6, .6], [1.7, 0, .4, .4], [2.3, 0, .06, .06]], c, 7), both((s) => [wing([s * .15, 0, 1.4, 2.9], [s * 1.9, 0, -1.2, .75], .2, c), wing([s * 1.9, -.45, -1.25, .7], [s * 1.9, .5, -1.4, .5], .1, c, true), pane(.45, .35, a.c, [s * 1.97, .15, -1.62], 'x', s), face([[s * 1.15, .085, -.2], [s * 1.45, .08, -.65], [s * 1.45, .08, -1.7], [s * 1.15, .085, -1.65]], a.c, [0, 1, 0])]), box(.36, .3, .7, GUN, [0, .3, -1.35]), wing([0, .2, .3, 1.4], [0, .5, -.5, .7], .16, a.airCamo[0], true), prop(0, 0, -2.05, .7)],
  usa: (a, c) => [hull([[-2.2, 0, .4, .4], [.8, 0, .5, .5], [1.9, .12, .7, .65], [2.6, .05, .3, .3]], c, 7), both((s) => [wing([s * .2, .15, .6, .85], [s * 4, .3, .3, .4], .16, c), wing([s * .1, .1, -1.6, .7], [s * .95, .85, -2, .4], .1, c), face([[s * 3, .35, .36], [s * 3.5, .37, .32], [s * 3.5, .37, -.1], [s * 3, .35, -.14]], a.c, [0, 1, 0]), store(s * 1.3, -.12, .2, 1.1)]), hull([[1.45, -.38, .3, .3], [1.85, -.38, .3, .3]], GLASS, 6), prop(0, 0, -2.35, .65)],
  china: (a, c) => [hull([[-1, 0, .5, .5], [.4, .05, .7, .75], [1.6, 0, .5, .5], [2.1, -.05, .15, .15]], c, 7), both((s) => [wing([s * .25, .2, .5, 1], [s * 3.2, .2, .2, .6], .18, c), limb([s * .95, .15, .3], [s * .95, .15, -2.4], .2, .14, c, 4), wing([s * .95, .15, -1.9, .7], [s * .7, .95, -2.2, .45], .1, c, true), pane(.4, .3, a.c, [s * .87, .6, -2.33], 'x', s, .3), face([[s * 2.3, .32, .28], [s * 2.8, .31, .22], [s * 2.8, .31, -.4], [s * 2.3, .32, -.44]], a.c, [0, 1, 0])]), box(1.6, .06, .45, c, [0, .95, -2.42]), prop(0, 0, -1.15, .6)],
  russia: (a, c) => [hull([[-1.8, 0, .35, .35], [.2, 0, .55, .55], [1.6, 0, .5, .5], [2, 0, .25, .25]], c, 7), both((s) => [wing([s * .2, .2, .7, 1], [s * 2.7, .35, -.5, .6], .18, c), wing([s * .1, .05, -1.1, .6], [s * .9, .6, -1.6, .4], .1, c), wing([s * .1, -.05, -1.1, .6], [s * .9, -.6, -1.6, .4], .1, c), face([[s * 1.9, .42, .05], [s * 2.35, .45, -.17], [s * 2.35, .45, -.85], [s * 1.9, .42, -.75]], a.c, [0, 1, 0])]), box(.35, .3, .6, a.airCamo[0], [0, .38, 0]), hull([[1, -.38, .34, .34], [1.4, -.38, .34, .34]], GLASS, 6), prop(0, 0, 2.05, .6)],
  israel: (a, c) => [hull([[-1.9, 0, .4, .4], [-1.6, 0, .56, .56], [1.9, 0, .56, .56]], c, 6), hull([[1.9, 0, .5, .5], [2.35, 0, .34, .34]], GLASS, 6), both((s) => [wing([s * .2, .16, 1.3, .7], [s * 2, .16, 1.1, .6], .12, c), wing([s * .2, .16, -.9, .7], [s * 2, .16, -1.1, .6], .12, c), wing([s * 1.95, .16, -1.1, .6], [s * 1.95, .75, -1.25, .45], .08, a.c, true), face([[s * 1.3, .25, 1.12], [s * 1.7, .25, 1.08], [s * 1.7, .25, .55], [s * 1.3, .25, .55]], a.c, [0, 1, 0])]), prop(0, 0, -2, .6)],
  ukraine: (a) => [plan([[.25, .9], [.42, .5], [.42, -.8]], -.1, .16, '#34383a', undefined, { s: .8 }), both((s) => [1, -1].map((k) => [limb([s * .2, .02, k * .4], [s * 1.15, .02, k * 1.15], .2, .15, '#26292b', 4, [0, 0]), limb([s * 1.15, -.08, k * 1.15], [s * 1.15, .26, k * 1.15], .3, .26, STEEL, 5, [0, 1]), box(1.5, .04, .16, '#a9b0b2', [s * 1.15, .3, k * 1.15], [0, s * k * .5, 0])])), box(.5, .26, .95, a.c, [0, .29, -.15]), limb([0, -.3, -.7], [0, -.3, .75], .34, .3, a.vest, 6), hull([[.75, -.3, .3, .3], [1.25, -.3, .04, .04]], a.dark, 6), pane(.24, .2, GLASS, [0, .1, .93]), limb([.2, .15, -.75], [.35, .75, -.95], .05, .05, GUN, 3, [0, 0])],
};
export const aircraft = jet;
export const drone = (f) => done(DRONES[f](ARMIES[f], ARMIES[f].air), [0, -.3, 1]);
export const strikeJet = () => stealth(ARMIES.usa);
