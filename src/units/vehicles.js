import { ARMIES, GUN, RUBBER, GLASS, STEEL, LAMP } from './armies.js';
import { both, box, camo, face, finish, hull, lathe, limb, merge, pad, pane, plan, prism, slope, wedge, wheel } from './kit.js';

const paintjob = (parts, a, more) => camo(merge(parts), a.camo, { size: a.size, style: a.style, seed: a.seed, n: 6, max: 110, ...more });
const tilt = (parts, e, [x, y, z]) => merge(parts).rotateX(-e).translate(x, y, z);
const aim = (e, l, [x, y, z]) => [x, y + Math.sin(e) * l, z + Math.cos(e) * l];
const disc = (r, x, y, z, color, n = 6, s = 1) => face(Array.from({ length: n }, (_, i) => { const t = (i + .5) / n * Math.PI * 2; return [x + Math.cos(t) * r, y + Math.sin(t) * r, z]; }), color, [0, 0, s]);
const roundel = (r, x, y, z, color, n = 8) => face(Array.from({ length: n }, (_, i) => { const t = (i + .5) / n * Math.PI * 2; return [x, y + Math.cos(t) * r, z + Math.sin(t) * r]; }), color, [Math.sign(x), 0, 0]);
const hatch = (x, y, z, color, r = .36) => lathe([[r, y], [r * .9, y + .14]], color, [x, 0, z], 6);
const aerial = (x, y, z, h = 1.8) => limb([x, y, z], [x, y + h, z - .25], .07, .03, GUN, 3, [0, 0]);
const cannon = (l, y, z, r, { brake = 1, sleeve = .45 } = {}) => [
  limb([0, y, z], [0, y, z + l], r * 2, r * 1.6, GUN, 6, [0, 1]),
  limb([0, y, z + l * sleeve], [0, y, z + l * (sleeve + .16)], r * 2.9, r * 2.9, STEEL, 6),
  brake && limb([0, y, z + l - .5], [0, y, z + l + .05], r * 3, r * 3, GUN, 6)];

// ---- running gear -------------------------------------------------------------------------
function tracks(x, w, L, h, n, a) {
  return both((s) => [
    prism([[-L / 2 + .8, 0], [L / 2 - 1, 0], [L / 2, h * .6], [L / 2 - .3, h], [-L / 2 + .3, h], [-L / 2, h * .55]], w, RUBBER, [s * x, 0, 0]),
    Array.from({ length: n }, (_, i) => { const z = -L / 2 + 1 + (L - 2.2) * i / (n - 1), X = s * (x + w / 2 + .03); return [roundel(h * .33, X, h * .36, z, a.hub), roundel(h * .12, X + s * .02, h * .36, z, a.dark, 4)]; }),
    [.05, .4, .75].map((t) => slope([L / 2 - .3 * t, h * (.6 + .4 * t)], [L / 2 - .3 * (t + .18), h * (.6 + .4 * (t + .18))], w * .96, '#6b675b', 0, .03).translate(s * x, 0, 0)),
    pad(w * .96, .1, '#6b675b', [s * x, h + .02, L / 2 - .5]), pad(w * .96, .1, '#6b675b', [s * x, h + .02, L / 2 - .75]),
  ]);
}
const skirts = (x, y, h, L, z, a, segments = 0) => both((s) => [
  box(.1, h, L, a.base, [s * x, y, z]),
  Array.from({ length: segments }, (_, i) => pane(.07, h * .96, a.dark, [s * (x + .07), y, z - L / 2 + L * (i + 1) / (segments + 1)], 'x', s)),
]);

function trackedHull(a, o) {
  const { W = 3.7, R = 3.5, N = 3.6, f = 1.5, top = 1.75, nose = 1.15, tiles = [0, 0] } = o, nw = W - 1.6;
  // the nose narrows between the tracks, so the track fronts stay visible from above
  const zk = Math.max(f + .1, N - 1.25), yk = top + (nose - top) * (zk - f) / (N - f), prof = [[-R, 1, W], [-R, top - .15, W], [f, top, W], [zk, yk, W], [N, nose, nw], [N - .25, .85, nw], [zk, .95, W]];
  const [rows, cols] = tiles, at = (t) => [zk + (N - zk) * t, yk + (nose - yk) * t];
  return {
    skin: [prism(prof, W, a.base), prism([[-R + .1, .45], [N - 1, .45], [N - .3, 1], [-R, 1.05]], W - 1.5, a.dark)],
    det: [
      tracks(W / 2 - .4, .76, R + N + .1, 1.14, o.wheels ?? 6, a),
      both((s) => [pad(1.15, 1.1, a.dark, [s * .72, top - .1, -R + .85]), pad(.95, .1, STEEL, [s * .72, top - .07, -R + .65]), pad(.95, .1, STEEL, [s * .72, top - .07, -R + 1.05]),
        box(.34, .22, .2, a.dark, [s * (nw / 2 - .25), nose + .2, N - .3]), pane(.24, .13, LAMP, [s * (nw / 2 - .25), nose + .2, N - .18]),
        box(.55, .3, 1.1, a.hub, [s * (W / 2 - .3), top + .02, -R + 2.1]), box(.1, .12, 1.6, STEEL, [s * (W / 2 - .15), top + .02, -.1])]),
      hatch(.55, top - .02, f - .35, a.dark, .32), box(nw * .95, .12, .08, a.dark, [0, at(.12)[1] + .06, at(.12)[0]]),
      Array.from({ length: rows * cols }, (_, i) => { const r = Math.floor(i / cols); return slope(at(.2 + r * .8 / rows), at(.2 + (r + 1) * .8 / rows), nw * .8 / cols - .08, a.hub, .06, .05).translate((i % cols - (cols - 1) / 2) * nw * .8 / cols, 0, 0); }),
    ],
  };
}

// ---- tanks --------------------------------------------------------------------------------
const cage = (w, y, z0, z1, a) => [
  both((s) => [[z0, .25], [z1, .25]].map(([z, y0]) => limb([s * w * .42, y0, z], [s * w * .47, y, z], .09, .09, STEEL, 3, [0, 0]))),
  both((s) => box(.09, .09, z1 - z0, STEEL, [s * w * .47, y, (z0 + z1) / 2])),
  Array.from({ length: 6 }, (_, i) => box(w, .05, .16, i % 2 ? STEEL : a.dark, [0, y + .06, z0 + (z1 - z0) * (i + .5) / 6])),
];
const TANKS = {
  iran: (a) => { // sharp cheeked turret, slatted rear
    const e = [[.45, 2.2], [1.45, .7], [1.45, -1], [1, -1.9]];
    return { hull: { f: 1.4, nose: 1.1, tiles: [1, 4] }, skirt: 4, pivot: 0, skin: [plan(e, 0, .85, a.base, undefined, { s: .74, dz: -.15 }), box(1.1, .4, .7, a.base, [0, .4, -2.1])],
      det: [cannon(4.6, .45, 1.6, .13), hatch(.45, .83, -.5, a.dark), box(.4, .3, .45, a.dark, [-.5, .95, .2]), pane(.26, .16, GLASS, [-.5, .97, .44]), both((s) => pane(1.1, .34, a.c, [s * 1.29, .4, -.4], 'x', s, .44))], tip: 6.25, y: .45 };
  },
  usa: (a) => { // broad slab with a long bustle
    const e = [[1.15, 1.75], [1.75, 1], [1.7, -1.9], [1.5, -2.2]];
    return { hull: { W: 3.8, f: 1.9, nose: 1.2, top: 1.7 }, skirt: 6, pivot: .1, skin: [plan(e, 0, .85, a.base, undefined, { s: .86, dz: -.08 }), box(2.6, .5, .65, a.dark, [0, .45, -2.45])],
      det: [box(.9, .55, .5, a.dark, [0, .42, 1.75]), cannon(4.2, .42, 1.8, .15, { brake: 0, sleeve: .4 }), box(.62, .42, .62, a.dark, [.75, 1.03, -.1]), pane(.44, .24, GLASS, [.75, 1.06, .23]), hatch(-.65, .84, -.5, a.dark), limb([-.65, 1.15, -.4], [-.65, 1.2, .75], .13, .09, GUN, 4), box(.18, .3, .3, a.dark, [-.65, 1.05, -.45]),
        both((s) => pane(1.1, .22, a.c, [s * 1.68, .4, -1.1], 'x', s, .27)), aerial(-1.2, .8, -1.8)], tip: 6.05, y: .42 };
  },
  china: (a) => { // arrow front, side baskets
    const e = [[.12, 2.45], [1.5, .55], [1.4, -1.5], [.85, -1.9]];
    return { hull: { f: 1.6, nose: 1.1, N: 3.7, tiles: [2, 3] }, skirt: 3, pivot: .1, skin: [plan(e, 0, .8, a.base, undefined, { s: .78, dz: -.2 })],
      det: [cannon(4.5, .42, 1.8, .13, { sleeve: .5 }), both((s) => [box(.35, .4, 1.3, a.dark, [s * 1.42, .4, -.85]), limb([s * 1.2, .55, .5], [s * 1.45, .75, .8], .16, .16, GUN, 4)]), box(.75, .34, .5, a.dark, [.5, .95, -.1]), pane(.55, .18, '#7f3440', [.5, .97, .16]), hatch(-.5, .78, -.5, a.dark), pad(.55, .9, a.c, [.05, .83, -1.2])], tip: 6.35, y: .42 };
  },
  russia: (a) => { // low dome with bricks, drums at the back
    return { hull: { f: 1.7, nose: 1.05, top: 1.6, R: 3.4, tiles: [2, 4] }, skirt: 5, pivot: .25, skin: [lathe([[1.75, 0], [1.65, .42], [1, .8]], a.base, undefined, 10)],
      det: [[-1.05, -.62, .62, 1.05].map((t) => box(.62, .42, .42, a.hub, [Math.sin(t) * 1.75, .33, Math.cos(t) * 1.7], [0, t, 0])), cannon(4.7, .38, 1.3, .13, { brake: 0, sleeve: .55 }), hatch(.55, .76, -.25, a.dark), limb([.55, 1.08, -.2], [.55, 1.2, .8], .13, .09, GUN, 4), box(.36, .34, .3, STEEL, [-.62, .85, .75]), pane(.26, .22, '#7f3440', [-.62, .86, .91]), box(1.5, .4, .5, a.dark, [0, .35, -1.75]), pane(.8, .26, a.c, [0, .36, -2.01], 'z', -1), both((s) => pane(.6, .2, a.c, [s * 1.71, .24, -.35], 'x', s, .2))], tip: 6.05, y: .38,
      rear: both((s) => limb([s * .25, 1.42, -3.65], [s * 1.35, 1.42, -3.65], .62, .62, a.hub, 7)) };
  },
  israel: (a) => { // everything set back, very long sloped nose
    const e = [[.3, 2.5], [1.55, .1], [1.6, -1.7], [1.2, -2.05]];
    return { hull: { W: 3.8, f: -.1, nose: 1.15, top: 1.95, N: 3.8, R: 3.5 }, skirt: 5, pivot: -1, skin: [plan(e, 0, .9, a.base, undefined, { s: .66, dz: -.35 })],
      det: [cannon(4.7, .38, 1.7, .14, { brake: 0, sleeve: .35 }), hatch(.4, .88, -.75, a.dark, .4), box(.42, .34, .42, a.dark, [-.45, 1, -.2]), pane(.28, .18, GLASS, [-.45, 1.02, .02]), box(2.3, .42, .5, a.dark, [0, .35, -2.2]), Array.from({ length: 5 }, (_, i) => limb([-.9 + i * .45, .2, -2.42], [-.9 + i * .45, -.25, -2.42], .13, .16, STEEL, 3, [0, 0])),
        both((s) => [lathe([[.26, .55], [.26, .85]], a.c, [s * 1.2, 0, -.9], 6), pane(1.2, .24, a.c, [s * 1.36, .4, -1], 'x', s, .55)])], tip: 6.45, y: .38,
      rear: both((s) => [.3, 1.45].map((z) => slope([z, 1.95 - (z + .1) * .205], [z + 1.05, 1.95 - (z + 1.15) * .205], .95, a.hub, .02).translate(s * 1.25, 0, 0))) };
  },
  ukraine: (a) => { // field modified: roof cage, logs, mixed boxes
    const e = [[.85, 1.55], [1.5, .6], [1.4, -1.3], [.95, -1.8]];
    return { hull: { f: 1.5, nose: 1.1, top: 1.65, R: 3.4, tiles: [2, 3] }, skirt: 4, pivot: .15, skin: [plan(e, 0, .75, a.base, undefined, { s: .76 })],
      det: [cannon(4.5, .4, 1.4, .13), cage(3, 1.75, -1.6, 1.2, a), hatch(.45, .73, -.4, a.dark), box(.7, .4, .5, '#7d6a42', [-.9, .3, -1.75]), box(.8, .36, .5, a.dark, [.4, .32, -1.95]), both((s) => pane(1.2, .22, a.c, [s * 1.31, .35, -.4], 'x', s, .45))], tip: 5.95, y: .4,
      rear: limb([-1.5, 1.45, -3.6], [1.5, 1.45, -3.6], .4, .4, '#6b4f33', 6) };
  },
};
function tank(f) {
  const a = ARMIES[f], t = TANKS[f](a), h = trackedHull(a, t.hull), W = t.hull.W ?? 3.7, top = (t.hull.top ?? 1.75) - .08;
  return {
    body: finish([paintjob(h.skin, a), h.det, skirts(W / 2 + .03, 1.12, .42, 5.6, -.3, a, t.skirt), t.rear]),
    turret: finish([paintjob(t.skin, a, { n: 5, max: 70 }), t.det, lathe([[1.3, -.12], [1.3, .02]], a.dark, undefined, 10, undefined, [0, 0]),
      both((s) => [0, 1].map((k) => limb([s * (.8 + k * .14), .4, .55 - k * .32], [s * (1.2 + k * .16), .8, .95 - k * .32], .18, .18, GUN, 4, [0, 1]))), f !== 'usa' && aerial(1, .7, -1.4, 1.5)], { ground: 0 }),
    turretPivot: [0, top, t.pivot], muzzle: [0, t.y, t.tip],
  };
}

// ---- trucks -------------------------------------------------------------------------------
// Cab profiles: [distance behind the front, height]; glass names the windscreen segment.
const CABS = {
  bonnet: { p: [[0, 0], [0, .85], [.2, 1.05], [1.25, 1.2], [1.65, 2.05], [2.9, 2.05], [2.9, 0]], glass: 3, door: 2.2, grille: .4 },
  old:    { p: [[0, 0], [0, .8], [.35, 1.1], [1.1, 1.2], [1.35, 2.1], [2.6, 2.1], [2.6, 0]], glass: 3, door: 1.95, grille: .4 },
  flat:   { p: [[.1, 0], [0, .95], [.55, 2.15], [2.2, 2.15], [2.2, 0]], glass: 1, door: 1.35, grille: .45 },
  tall:   { p: [[0, 0], [0, 1.15], [.18, 2.3], [2, 2.3], [2, 0]], glass: 1, door: 1.05, grille: .5 },
  nose:   { p: [[0, .1], [0, .7], [.95, .95], [1.35, 1.85], [2.7, 1.85], [2.7, 0]], glass: 2, door: 1.95, grille: .38 },
  slant:  { p: [[.35, 0], [0, .5], [1.35, 1.95], [2.7, 1.95], [2.7, 0]], glass: 1, door: 1.8, grille: .24 },
};
/** Chassis plus cab. L is the length, axles are z positions. Returns skin, det and the z where the load can begin. */
function truck(a, { L = 7.6, W = 2.7, axles = [2.5, -1.3, -2.7], r = .62, kind = a.cab, y = 1.05 } = {}) {
  const c = CABS[kind], front = L / 2, P = c.p.map(([d, h]) => [front - d, y - .25 + h]), len = Math.max(...c.p.map(([d]) => d)), [g0, g1] = [P[c.glass], P[c.glass + 1]];
  return {
    bed: y + .1, back: front - len - .15, front, roof: Math.max(...P.map((p) => p[1])),
    skin: [prism(P, W, a.base)],
    det: [
      box(W * .5, .35, L - .5, '#2b2c2b', [0, y - .1, -.1]), box(W * .98, .32, .35, a.dark, [0, y - .32, front + .02]),
      slope(g0, g1, W * .86, GLASS, kind === 'slant' ? .38 : .12), slope(g0, g1, .1, a.base, .1, .08),
      box(W * .5, .14, .7, a.dark, [0, Math.max(...P.map((p) => p[1])) + .05, front - len + .6]), both((s) => box(.12, .4, .22, GUN, [s * (W / 2 + .2), g1[1] - .45, g1[0] + .1])),
      pane(W * .5, .34, '#26282a', [0, y - .2 + c.grille, front + .03 - (c.p[0][0] ? .1 : 0)]),
      both((s) => [pane(.8, .55, GLASS, [s * (W / 2 + .05), P[c.glass + 1][1] - .5, front - c.door - .1], 'x', s), pane(.06, 1.2, a.dark, [s * (W / 2 + .025), y + .55, front - c.door - .62], 'x', s),
        pane(.3, .2, LAMP, [s * (W / 2 - .3), y - .18, front + .21]), axles.map((z) => [wheel(r, .5, s * (W / 2 - .18), r, z, a.hub)])]),
    ],
  };
}
const deck = (t, a, W = 2.7, y = t.bed) => box(W, .18, t.back + t.front - .1, a.dark, [0, y, (t.back - t.front + .1) / 2]);
const mount = (t, z, a, r = .8) => lathe([[r, t.bed], [r * .85, t.bed + .35]], a.dark, [0, 0, z], 8);

/** Rocket box firing along +z: front face carries visible tube mouths. */
function pod(w, h, l, nx, ny, a, { hole = '#16181a', color = a.base, r } = {}) {
  const R = r ?? Math.min(w / nx, h / ny) * .4;
  return [box(w, h, l, color, [0, 0, l / 2]), Array.from({ length: nx * ny }, (_, i) => disc(R, (i % nx + .5) / nx * w - w / 2, (Math.floor(i / nx) + .5) / ny * h - h / 2, l + .02, hole, nx * ny > 16 ? 4 : 6))];
}
const missile = (l, r, x, y, z, color, tip) => [
  hull([[z, y, r * 2, r * 2], [z + l * .78, y, r * 2, r * 2], [z + l, y, r * .2, r * .2]], color, 6).translate(x, 0, 0),
  tip && hull([[z + l * .7, y, r * 2.08, r * 2.08], [z + l * .78, y, r * 2.08, r * 2.08]], tip, 6, undefined, undefined, [0, 0]).translate(x, 0, 0)];
const dish = (r, y, z, color) => [lathe([[.12, 0], [r * .7, .14], [r, .42]], color, [0, y, z], 8, [Math.PI / 2, 0, 0], [1, 0]), disc(r * .88, 0, y, z + .43, '#b9bdb6', 8), limb([0, y, z + .3], [0, y, z + .95], .07, .07, GUN, 3, [0, 1])];

// ---- artillery ----------------------------------------------------------------------------
const spgHull = (a, o = {}) => trackedHull(a, { f: 1.9, top: 1.7, nose: 1.1, R: 3.6, N: 3.6, wheels: 6, ...o });
const ARTILLERY = {
  iran(a) {
    const t = truck(a, { L: 8 }), e = .5, at = [0, 1.1, -1.5];
    return { body: [paintjob(t.skin, a, { n: 3 }), t.det, deck(t, a), mount(t, -2, a), box(2.5, .5, .5, a.base, [0, t.bed + .3, t.back - .4])],
      turret: [box(1.5, .5, 1.6, a.dark, [0, .2, 0]), both((s) => prism([[-1, .2], [.7, .2], [-.4, 1.4], [-1, 1.4]], .16, a.dark, [s * .95, 0, 0])), tilt([pod(2.3, 1.25, 3.7, 7, 4, a, { color: a.hub }), [.25, 1.8, 3.35].map((z) => box(2.42, 1.37, .18, z === 1.8 ? a.c : a.dark, [0, 0, z]))], e, at)], pivot: [0, t.bed + .3, -2], muzzle: aim(e, 3.8, at) };
  },
  usa(a) {
    const h = spgHull(a, { W: 3.8 }), e = .3, at = [0, .85, 1.7];
    return { body: [paintjob(h.skin, a), h.det, skirts(1.93, 1.12, .42, 5.6, -.3, a, 4)],
      turret: [paintjob([plan([[1.2, 2], [1.75, 1.3], [1.75, -2.1]], 0, 1.55, a.base, undefined, { s: .88, dz: -.1 })], a, { n: 4, max: 60 }), box(2.4, .8, .5, a.dark, [0, .7, -2.35]), hatch(.7, 1.53, -.2, a.dark, .42), box(.5, .35, .5, a.dark, [-.75, 1.7, .5]), pane(.34, .2, GLASS, [-.75, 1.72, .76]), both((s) => pane(1.3, .3, a.c, [s * 1.69, .8, -.8], 'x', s, .13)), tilt([box(.9, .7, .7, a.dark, [0, 0, 0]), cannon(5.4, 0, 0, .18, { sleeve: .3 })], e, at), aerial(1.2, 1.5, -1.6)], pivot: [0, 1.62, -.9], muzzle: aim(e, 5.45, at) };
  },
  china(a) {
    const t = truck(a, { L: 9.4, W: 2.9, axles: [3.5, 2, -1.7, -3.2] }), e = .42, at = [0, 1.05, -2.1];
    return { body: [paintjob(t.skin, a, { n: 3 }), t.det, deck(t, a, 2.9), mount(t, -2.1, a, 1), box(2.7, .7, .7, a.base, [0, t.bed + .4, t.back - .5])],
      turret: [box(1.9, .5, 2, a.dark, [0, .25, -.4]), both((s) => limb([s * .5, .3, .8], [s * .5, 1.6, .7], .2, .16, STEEL, 4)), tilt([both((s) => merge([...pod(1.32, 1.3, 4.6, 2, 2, a, { r: .27 }).flat(), pane(1.6, .4, a.c, [s * .69, .1, 2.5], 'x', s), box(1.4, 1.38, .2, a.dark, [0, 0, 4.3]), box(1.4, 1.38, .2, a.dark, [0, 0, .5])]).translate(s * .73, 0, 0))], e, at)], pivot: [0, t.bed + .3, -2.1], muzzle: aim(e, 4.7, at) };
  },
  russia(a) {
    const h = spgHull(a, { f: 2, top: 1.6 }), e = .32, at = [0, 1, -1.5];
    return { body: [paintjob(h.skin, a), h.det, skirts(1.88, 1.12, .42, 5.6, -.3, a, 5), both((s) => limb([s * .25, 1.42, -3.8], [s * 1.35, 1.42, -3.8], .55, .55, a.hub, 6))],
      turret: [box(2, .5, 2.2, a.dark, [0, .2, 0]), both((s) => prism([[-1.4, .1], [1, .1], [.7, 1.3], [-1.4, 1.1]], .22, a.base, [s * 1.45, 0, 0])), tilt([pod(2.5, 1.35, 3.4, 6, 3, a, { r: .17 }), box(2.66, .16, 3.5, a.hub, [0, .74, 1.7]), box(2.62, 1.5, .3, a.dark, [0, 0, 3]), both((s) => pane(1.3, .3, a.c, [s * 1.28, .15, 1.8], 'x', s))], e, at)], pivot: [0, 1.55, -.8], muzzle: aim(e, 3.5, at) };
  },
  israel(a) {
    const h = spgHull(a, { W: 3.6, f: .2, top: 1.85, N: 3.7 }), e = .28, at = [0, .75, -1.3];
    return { body: [paintjob(h.skin, a), h.det, skirts(1.83, 1.12, .42, 5.6, -.3, a, 5)],
      turret: [plan([[.35, 1.7], [.8, .5], [.8, -1.6]], 0, 1.15, a.base, undefined, { s: .7, dz: -.2 }), hatch(0, 1.13, -.7, a.dark), box(.5, .4, .4, a.dark, [0, 1.3, .1]), pane(.36, .24, GLASS, [0, 1.32, .32]), tilt(both((s) => merge([...pod(1, 1.15, 3.6, 2, 2, a, { r: .2 }).flat(), pane(1, .4, a.c, [s * .53, 0, 1.6], 'x', s), box(1.08, 1.23, .2, a.dark, [0, 0, 3.3])]).translate(s * 1.38, 0, 0)), e, at)], pivot: [0, 1.75, -1], muzzle: aim(e, 3.7, [1.38, at[1], at[2]]) };
  },
  ukraine(a) {
    const t = truck(a, { L: 8.8, axles: [3.1, 1.6, -2, -3.4] }), e = .45, at = [0, 1.15, .2];
    return { body: [paintjob(t.skin, a, { n: 3 }), t.det, deck(t, a), mount(t, -2.2, a), box(2.5, .7, .8, '#7d6a42', [0, t.bed + .4, t.back - .5]), both((s) => [limb([s * 1.1, 1, -4.1], [s * 1.75, .12, -4.7], .24, .24, STEEL, 4), box(.6, .12, .6, STEEL, [s * 1.75, .08, -4.7])])],
      turret: [box(1.3, .6, 1.8, a.dark, [0, .3, -.3]), both((s) => prism([[-.9, .3], [.6, .3], [.3, 1.5], [-.4, 1.5]], .18, a.base, [s * .62, 0, 0])), both((s) => face([[s * .35, .5, .75], [s * 1.35, .5, .45], [s * 1.35, 1.7, .3], [s * .35, 1.9, .6]], a.base, [0, .2, 1])), both((s) => face([[s * .35, .5, .72], [s * 1.35, .5, .42], [s * 1.35, 1.7, .27], [s * .35, 1.9, .57]], a.dark, [0, -.2, -1])), both((s) => pane(.6, .25, a.c, [s * .85, 1.05, .62])), tilt([box(.6, .6, 1.7, a.dark, [0, 0, -.8]), limb([0, .38, -1.2], [0, .38, 1.6], .3, .3, a.base, 5), cannon(5.4, 0, 0, .17, { sleeve: .25 })], e, at)], pivot: [0, t.bed + .3, -2.2], muzzle: aim(e, 5.45, at) };
  },
};

// ---- anti-air -----------------------------------------------------------------------------
/** Eight-wheeled armoured carrier. */
function carrier(a, { L = 7.2, W = 2.9, nose = 1.6 } = {}) {
  const h = L / 2, P = [[-h, .75], [-h - .05, 1.5], [-h + .3, 2.05], [h - nose - .4, 2.05], [h, 1.25], [h - .5, .7]];
  return { top: 2.05, skin: [prism(P.map(([z, y]) => [z, y, y > 1.6 ? W * .74 : W]), W, a.base)],
    det: [both((s) => [[2.35, .85, -.75, -2.3].map((z) => wheel(.6, .5, s * (W / 2 - .06), .6, z, a.hub)), box(.3, .2, .2, a.dark, [s * 1, 1.45, h - .22]), pane(.22, .12, LAMP, [s * 1, 1.45, h - .1]), slope([h - nose - .4, 2.05], [h - nose * .55, 2.05 - .8 * (nose * .45 + .4) / (nose + .4)], .6, GLASS, .2).translate(s * .5, 0, 0)]),
      box(W * .6, .1, .08, a.dark, [0, 1.62, h - .8]), hatch(.6, 2.03, -2.5, a.dark, .4), pad(1.1, .7, a.dark, [-.5, 2.08, -2.6])] };
}
const AA = {
  iran(a) {
    const t = truck(a, { L: 8 }), e = .55, at = [0, 1.05, -1.3];
    return { body: [paintjob(t.skin, a, { n: 3 }), t.det, deck(t, a), mount(t, -2, a), box(1.2, 1, .8, a.base, [0, t.bed + .5, t.back - .5]), dish(.75, t.bed + 1.75, t.back - .5, a.hub), limb([0, t.bed + 1, t.back - .5], [0, t.bed + 1.8, t.back - .5], .2, .2, GUN, 4)],
      turret: [box(1.4, .6, 1.6, a.dark, [0, .2, 0]), both((s) => prism([[-1, .3], [.7, .3], [-.5, 1.2], [-1, 1.2]], .16, a.base, [s * .7, 0, 0])), tilt([-.85, 0, .85].map((x) => [box(.16, .2, 3.4, a.dark, [x, -.05, 1.7]), missile(4.2, .23, x, .3, 0, '#d8d3c2', a.c), box(.95, .06, .5, '#b9b4a4', [x, .3, .35]), box(.06, .95, .5, '#b9b4a4', [x, .3, .35])]), e, at)], pivot: [0, t.bed + .3, -2], muzzle: aim(e, 4.2, at) };
  },
  usa(a) {
    const h = carrier(a), e = .3, at = [0, .85, -.5];
    return { body: [paintjob(h.skin, a), h.det, both((s) => pane(1.1, .3, a.c, [s * 1.33, 1.65, -.2], 'x', s, .7))],
      turret: [plan([[.5, 1.1], [.85, .5], [.85, -1.1]], 0, .8, a.base, undefined, { s: .75 }), lathe([[.42, .8], [.42, 1.35]], '#c9cdcd', [0, 0, -.6], 8), tilt([both((s) => merge(pod(.75, .8, 1.9, 2, 2, a, { r: .16, color: a.dark }).flat()).translate(s * 1.2, 0, 0)), cannon(2.6, -.35, .6, .08, { brake: 0 })], e, at), box(.4, .35, .3, a.dark, [.3, .95, .6]), pane(.28, .22, GLASS, [.3, .97, .77])], pivot: [0, 2, -.4], muzzle: [1.2, .85 + Math.sin(e) * 1.95, -.5 + Math.cos(e) * 1.95] };
  },
  china(a) {
    const h = spgHull(a, { W: 3.5 }), e = .35, at = [0, .75, .2];
    return { body: [paintjob(h.skin, a), h.det, skirts(1.78, 1.12, .42, 5.6, -.3, a, 3)],
      turret: [paintjob([plan([[.7, 1.2], [1.05, .5], [1.05, -1.5]], 0, 1.2, a.base, undefined, { s: .85 })], a, { n: 3, max: 40 }), dish(.85, 1.95, -.7, a.dark), limb([0, 1.2, -.9], [0, 2, -.8], .3, .2, GUN, 4), pad(1, .5, a.c, [0, 1.23, .45]), tilt(both((s) => [box(.55, .7, 1.7, a.dark, [s * 1.4, 0, -.2]), [-.17, .17].map((y) => limb([s * 1.4, y, .6], [s * 1.4, y, 3.8], .17, .12, GUN, 5, [0, 1])), box(.34, .6, .22, STEEL, [s * 1.4, 0, 3.6])]), e, at)], pivot: [0, 1.62, -.4], muzzle: [1.4, .75 + Math.sin(e) * 3.8, .2 + Math.cos(e) * 3.8] };
  },
  russia(a) {
    const h = spgHull(a, { W: 3.6, top: 1.6 }), e = .42, at = [0, 1, -.4];
    return { body: [paintjob(h.skin, a), h.det, skirts(1.83, 1.12, .42, 5.6, -.3, a, 5)],
      turret: [prism([[1.2, 0], [.9, 1.1], [.2, 1.8], [-1.3, 1.8], [-1.5, 0]], 1.5, a.base), slope([1.2, 0], [.9, 1.1], 1.1, '#9aa08e', .12), box(1.7, 1.15, .2, a.dark, [0, 2.45, -.9], [-.2, 0, 0]), pane(1.5, .95, '#9aa08e', [0, 2.45, -.77], 'z', 1, .2), tilt(both((s) => [merge(pod(.8, .85, 2.5, 2, 2, a, { r: .17, color: a.hub }).flat()).translate(s * 1.35, .25, 0), [-.4, -.62].map((y) => limb([s * 1.3, y, 0], [s * 1.3, y, 3], .16, .12, GUN, 4, [0, 1])), pane(1, .3, a.c, [s * 1.78, .3, 1.2], 'x', s)]), e, at)], pivot: [0, 1.52, -.4], muzzle: [1.35, 1.25 + Math.sin(e) * 2.5, -.4 + Math.cos(e) * 2.5] };
  },
  israel(a) {
    const h = carrier(a, { nose: 2.3 }), e = .75, at = [0, .55, -.9];
    return { body: [paintjob(h.skin, a), h.det, both((s) => pane(1.1, .3, a.c, [s * 1.33, 1.65, -.2], 'x', s, .7))],
      turret: [plan([[.9, 1.1], [1.1, .3], [1.1, -1.4]], 0, .45, a.dark, undefined, { s: .9 }), box(1.5, 1.1, .2, a.dark, [0, 1, .95], [-.3, 0, 0]), pane(1.3, .9, '#d7d6c8', [0, 1.02, 1.1], 'z', 1, .3), tilt([pod(1.9, 1.05, 2.6, 4, 2, a, { r: .18 }), box(2, 1.15, .2, a.dark, [0, 0, 2.3]), box(2, 1.15, .2, a.dark, [0, 0, .5])], e, at)], pivot: [0, 2, -.7], muzzle: aim(e, 2.7, at) };
  },
  ukraine(a) {
    const t = truck(a, { L: 6, W: 2.4, axles: [1.9, -1.7], r: .6, y: .95, kind: 'old' }), e = .5, at = [0, 1.15, .3];
    return { body: [paintjob(t.skin, a, { n: 4, size: .8 }), t.det, deck(t, a, 2.4), both((s) => box(.12, .5, 3, a.base, [s * 1.16, t.bed + .3, -1.45])), box(2.4, .5, .12, a.c, [0, t.bed + .3, -2.95]), mount(t, -1.5, a, .5), box(.7, .45, .6, '#7d6a42', [.7, t.bed + .3, -.35])],
      turret: [lathe([[.22, 0], [.18, 1.1]], STEEL, undefined, 5), both((s) => face([[s * .2, .55, .6], [s * 1, .55, .35], [s * 1, 1.7, .2], [s * .2, 1.9, .5]], a.base, [0, .2, 1])), both((s) => face([[s * .2, .55, .57], [s * 1, .55, .32], [s * 1, 1.7, .17], [s * .2, 1.9, .47]], a.dark, [0, 0, -1])), tilt([box(1, .35, 1, a.dark, [0, 0, -.4]), both((s) => [limb([s * .22, 0, 0], [s * .22, 0, 2.7], .16, .12, GUN, 5, [0, 1]), limb([s * .22, 0, 2.35], [s * .22, 0, 2.7], .24, .24, GUN, 5), box(.3, .55, .5, a.vest, [s * .62, -.1, -.3])])], e, at), lathe([[.16, 0], [.36, .4]], '#e8e4c8', [-1, 1.7, .1], 7, [Math.PI / 2 - .4, 0, 0])], pivot: [0, t.bed + .4, -1.5], muzzle: aim(e, 2.7, at) };
  },
};

// ---- supply trucks ------------------------------------------------------------------------
const CARGO = {
  iran: (a, t, z, l) => [prism([[-1.3, 0], [-1.3, .9], [-.8, 1.65], [.8, 1.65], [1.3, .9], [1.3, 0]], l - .1, '#8d7c52', [0, t.bed + .5, z], [0, Math.PI / 2, 0]), box(2.7, .55, l, a.base, [0, t.bed + .3, z]), [-.33, 0, .33].map((k) => prism([[-1.34, 0], [-1.34, .92], [-.82, 1.7], [.82, 1.7], [1.34, .92], [1.34, 0]], .12, a.dark, [0, t.bed + .5, z + k * l], [0, Math.PI / 2, 0])), both((s) => pane(1.2, .3, a.c, [s * 1.38, t.bed + .3, z], 'x', s))],
  usa: (a, t, z, l) => [box(2.6, 2, l - .1, '#a7adb0', [0, t.bed + 1.15, z]), Array.from({ length: 6 }, (_, i) => box(2.72, 2.02, .14, a.dark, [0, t.bed + 1.15, z - l / 2 + .2 + i * (l - .4) / 5])), both((s) => pane(l * .7, .3, a.c, [s * 1.375, t.bed + 1.6, z], 'x', s)), pad(1.2, 1.2, a.c, [0, t.bed + 2.19, z])],
  china: (a, t, z, l) => [loft4(2.3, l - .8, t.bed + .1, 3.1, l + .1, t.bed + 1.5, z, a.base), [-.3, 0, .3].map((k) => box(3.05, 1.2, .16, a.dark, [0, t.bed + .9, z + k * l])), wedge(2.7, .55, l - .4, 1.1, l - 2, '#a8843f', [0, t.bed + 1.7, z]), box(3.2, .16, .16, a.c, [0, t.bed + 1.5, z + l / 2]), box(3.2, .16, .16, a.c, [0, t.bed + 1.5, z - l / 2])],
  russia: (a, t, z, l) => [hull([[z - l / 2, 0, 1.9, 1.5], [z - l / 2 + .3, 0, 2.6, 2], [z + l / 2 - .3, 0, 2.6, 2], [z + l / 2, 0, 1.9, 1.5]], a.base, 10, [0, t.bed + 1.1, 0]), hull([[z - .25, 0, 2.66, 2.06], [z + .25, 0, 2.66, 2.06]], a.c, 10, [0, t.bed + 1.1, 0], undefined, [0, 0]), [-1.1, 1.1].map((k) => lathe([[.4, 0], [.36, .22]], a.dark, [0, t.bed + 2.05, z + k], 8)), box(.9, .06, l - .5, STEEL, [0, t.bed + 2.12, z]), both((s) => box(.3, .4, l - .3, a.dark, [s * 1.15, t.bed + .25, z]))],
  israel: (a, t, z, l) => [[-1, 1].map((k) => [plan([[.95, l / 4 - .1], [1.3, l / 4 - .4], [1.3, -l / 4 + .1]], t.bed + .1, t.bed + 1.6, a.base, [0, 0, z + k * l / 4], { s: .88 }), [-.5, 0, .5].map((d) => box(1.75, .1, .22, a.dark, [0, t.bed + 1.62, z + k * l / 4 + d * l / 4 + .02])), both((s) => pane(.9, .35, a.c, [s * 1.27, t.bed + .75, z + k * l / 4], 'x', s, .1))]), limb([-1, t.bed, z + l / 2 + .1], [-1, t.bed + 2.3, z + l / 2 + .1], .3, .25, STEEL, 4), limb([-1, t.bed + 2.2, z + l / 2 + .1], [.7, t.bed + 2.7, z - .6], .24, .16, STEEL, 4), limb([.7, t.bed + 2.7, z - .6], [.7, t.bed + 2.05, z - .6], .06, .06, GUN, 3)],
  ukraine: (a, t, z, l) => [both((s) => [box(.12, .8, l, a.base, [s * 1.3, t.bed + .5, z]), pane(l, .16, a.c, [s * 1.38, t.bed + .75, z], 'x', s)]), box(2.6, .8, .12, a.base, [0, t.bed + .5, z - l / 2]), box(1.2, 1.1, 1.3, '#8a7142', [-.6, t.bed + .65, z + 1]), box(1.1, .8, 1.1, '#6f6a3c', [.65, t.bed + .5, z + 1.1]), box(1.1, .5, .9, '#9a8456', [.6, t.bed + 1.15, z + 1.1], [0, .3, 0]), [0, 1, 2].map((i) => wedge(1.15, .42, .7, .8, .5, '#b8a47a', [(i - 1) * .75, t.bed + .4 + (i === 1 ? .35 : 0), z - .5], [0, i * .4, 0])), [0, 1].map((i) => lathe([[.4, 0], [.4, 1.05]], i ? '#4c5f70' : '#6b4636', [i ? .55 : -.55, t.bed + .1, z - 1.6], 8))],
};
const loft4 = (w0, d0, y0, w1, d1, y1, z, color) => wedge(w0, y1 - y0, d0, w1, d1, color, [0, (y0 + y1) / 2, z]);
function harvester(f) {
  const a = ARMIES[f], big = f === 'china' || f === 'usa', t = truck(a, { L: big ? 9 : 8.2, W: big ? 2.9 : 2.7, axles: big ? [3.3, 1.8, -1.6, -3.1] : [2.7, -1.4, -2.9] });
  const l = t.back + t.front - .2, z = t.back - .1 - l / 2;
  return { body: finish([paintjob(t.skin, a, { n: 4 }), t.det, deck(t, a, 2.6), CARGO[f](a, t, z, l)]) };
}

// ---- specials (USA is in air.js) ------------------------------------------------------------
const SPECIAL = {
  iran(a) { // long transporter with one big missile, partly raised
    const t = truck(a, { L: 11, W: 3, axles: [4.3, 2.8, -1.4, -2.9, -4.4], r: .68, kind: 'flat' }), e = .2, at = [0, t.bed + .65, -5];
    return { body: [paintjob(t.skin, a, { n: 3 }), t.det, deck(t, a, 2.9), box(2.9, .8, 1, a.base, [0, t.bed + .4, t.back - .6]), both((s) => [box(.35, .7, 5, a.base, [s * 1.3, t.bed + .35, -2.4]), limb([s * .5, t.bed, -.6], [s * .5, t.bed + 1.55, -.9], .22, .18, STEEL, 4), box(.4, 1, .4, STEEL, [s * 1.35, .6, -5.2])]),
      tilt([box(1, .25, 8, a.dark, [0, 0, 4]), [1, 3.6, 6.2].map((z) => box(1.5, .5, .3, a.dark, [0, .2, z])), hull([[0, .95, 1, 1], [.3, .95, 1.25, 1.25], [6.6, .95, 1.25, 1.25], [8.5, .95, .7, .7], [9.8, .95, .06, .06]], '#cfc6a8', 10), hull([[6.1, .95, 1.29, 1.29], [6.6, .95, 1.29, 1.29]], a.c, 10, undefined, undefined, [0, 0]), hull([[2.2, .95, 1.28, 1.28], [2.45, .95, 1.28, 1.28]], a.dark, 10, undefined, undefined, [0, 0]), box(2.3, .07, .9, a.dark, [0, .95, .5]), box(.07, 2.1, .9, a.dark, [0, .95, .5])], e, at)], muzzle: aim(e, 9.8, [at[0], at[1] + .9, at[2]]) };
  },
  china(a) { // wide assault tank on four separate track units
    const W = 4.6, prof = [[-4.1, 1.25], [-4.2, 1.95], [1.6, 2.15], [4.3, 1.45], [4.1, 1.1]];
    const unitTrack = (s, z) => [prism([[-1.35, 0], [1.3, 0], [1.85, .75], [1.3, 1.35], [-1.3, 1.35], [-1.85, .75]], 1, RUBBER, [s * 1.95, 0, z]), [-1, 0, 1].map((k) => [roundel(.42, s * 2.48, .5, z + k, a.hub, 6), roundel(.15, s * 2.5, .5, z + k, a.dark, 4)])];
    const e = [[.75, 2.5], [2, .9], [2, -1.5], [1.4, -2.1]];
    return { body: [paintjob([prism(prof, W, a.base), box(2.6, .8, 7.4, a.dark, [0, .95, 0])], a, { n: 7, size: 1.2 }), both((s) => [unitTrack(s, 2.05), unitTrack(s, -2.05), box(.12, .6, 3.2, a.base, [s * 2.42, 1.4, 2]), box(.12, .6, 3.2, a.base, [s * 2.42, 1.4, -2]), pane(1.4, .3, a.c, [s * 2.5, 1.45, 2], 'x', s), pad(1.3, 1.4, a.dark, [s * .9, 2.06, -3.1]), pane(.36, .16, LAMP, [s * 1.7, 1.35, 4.33])])],
      turret: [paintjob([plan(e, 0, 1, a.base, undefined, { s: .8, dz: -.15 })], a, { n: 4, max: 60 }), both((s) => [merge(cannon(5, .5, 1.6, .17, { sleeve: .3 })).translate(s * .55, 0, 0), box(.5, .6, 1.9, a.dark, [s * 1.95, .55, -.6])]), box(1.9, .7, .6, a.dark, [0, .5, 1.75]), hatch(.8, .98, -.6, a.dark, .42), box(.7, .4, .6, a.dark, [-.7, 1.15, .1]), pane(.5, .24, '#7f3440', [-.7, 1.17, .42]), pad(.8, .8, a.c, [0, 1.03, -1.3])], pivot: [0, 2.05, -.4], muzzle: [0, .5, 6.65] };
  },
  russia(a) { // jammer truck: lattice mast, panels, dishes
    const t = truck(a, { L: 9.4, W: 2.8, axles: [3.5, 2, -1.7, -3.2] }), l = 5.6, z = t.back - .1 - l / 2;
    const mast = 3.9;
    return { body: [paintjob([...t.skin, box(2.7, 1.5, l, a.base, [0, t.bed + .85, z])], a, { n: 6 }), t.det, both((s) => [pane(1.6, .3, a.c, [s * 1.4, t.bed + 1.3, z + .8], 'x', s), pane(.9, .6, a.dark, [s * 1.4, t.bed + .7, z - 1.4], 'x', s), aerial(s * 1.2, t.bed + 1.6, z + 2.5, 3)]), box(1, .35, .9, a.dark, [.6, t.bed + 1.75, z - 1.9])],
      turret: [lathe([[.7, 0], [.6, .3]], a.dark, undefined, 8), both((s) => [-.35, .35].map((d) => limb([s * .35, .2, d], [s * .14, mast, d * .4], .13, .1, STEEL, 3, [0, 0]))), [1.2, 2.2, 3.1].map((y) => box(.75 - y * .12, .08, .75 - y * .12, STEEL, [0, y, 0])), box(3.6, .16, .16, STEEL, [0, mast, 0]), both((s) => [box(1.15, 1.7, .22, a.hub, [s * 1.35, mast, .2]), pane(.95, 1.5, '#a4aa98', [s * 1.35, mast, .33]), [-.4, 0, .4].map((y) => pane(.95, .07, a.dark, [s * 1.35, mast + y, .35]))]), dish(.75, mast + .1, .15, a.dark), limb([0, mast, 0], [0, mast + 1.7, 0], .14, .05, GUN, 3)], pivot: [0, t.bed + 1.6, z + .3], muzzle: [0, mast, .9] };
  },
  israel(a) { // interceptor battery: steep twelve-cell launcher
    const t = truck(a, { L: 9.4, W: 2.9, axles: [3.4, 1.9, -1.8, -3.3] }), e = 1, at = [0, .45, -1.1];
    return { body: [paintjob(t.skin, a, { n: 3 }), t.det, deck(t, a, 2.9), box(2.6, 1.3, 1.2, a.base, [0, t.bed + .7, t.back - .75]), box(1.9, 1.3, .2, a.dark, [0, t.bed + 2, t.back - .8], [-.35, 0, 0]), pane(1.7, 1.1, '#d7d6c8', [0, t.bed + 2.03, t.back - .66], 'z', 1, .36), both((s) => [box(.4, .9, .4, STEEL, [s * 1.4, .55, -4.5]), box(.7, .12, .7, STEEL, [s * 1.4, .08, -4.5])]), mount(t, -2.6, a, 1)],
      turret: [box(2.4, .4, 2.6, a.dark, [0, .2, -.3]), both((s) => limb([s * .85, .3, .8], [s * .85, 2, .25], .24, .18, STEEL, 4)), tilt([pod(2.9, 2.1, 3.9, 4, 3, a, { r: .27, color: '#aaa68c' }), [.15, 1.9, 3.6].map((z) => box(3.04, 2.24, .22, a.dark, [0, 0, z])), both((s) => pane(1.2, .7, a.c, [s * 1.48, .1, 2.75], 'x', s))], e, [0, 1.2, -1.1])], pivot: [0, t.bed + .3, -2.4], muzzle: aim(e, 4, [0, 1.2, -1.1]) };
  },
  ukraine(a) { // fast buggy with a rack of FPV drones
    const P = [[2.7, .75], [2.6, 1.15], [1.2, 1.4], [.5, 2.15], [-.5, 2.15], [-.6, 1.25], [-2.7, 1.25], [-2.7, .7]], W = 2.1;
    const quad = (x, y, z) => [box(.3, .14, .6, '#26292b', [x, y, z]), box(1, .05, .1, '#3b3f42', [x, y + .04, z], [0, .78, 0]), box(1, .05, .1, '#3b3f42', [x, y + .04, z], [0, -.78, 0]), both((s) => [-1, 1].map((k) => pad(.4, .4, '#8f9698', [x + s * .35, y + .12, z + k * .35]))), box(.18, .1, .24, a.c, [x, y + .11, z])];
    return { body: [paintjob([prism(P, W, a.base)], a, { n: 5, size: .8, min: .03 }), slope(P[2], P[3], W * .86, GLASS), both((s) => [pane(.8, .5, GLASS, [s * (W / 2 + .03), 1.78, 0], 'x', s), [1.75, -1.75].map((z) => [wheel(.68, .55, s * 1.25, .68, z, a.hub), box(.65, .1, 1.5, a.dark, [s * 1.25, 1.45, z])]), pane(.3, .2, LAMP, [s * .75, 1, 2.72]), limb([s * .95, 1.25, -.7], [s * .95, 2.65, -.9], .1, .1, STEEL, 3, [0, 0]), limb([s * .95, 1.25, -2.6], [s * .95, 2.65, -2.5], .1, .1, STEEL, 3, [0, 0])]), box(2.2, .3, .2, STEEL, [0, .75, 2.8]), [1.85, 2.65].map((y) => box(2.1, .08, 1.9, a.dark, [0, y, -1.7])), [-.5, .5].map((x) => [quad(x, 2.8, -1.25), quad(x, 2.8, -2.2)]), box(1.5, .45, 1.4, '#7d6a42', [0, 1.5, -1.7]), aerial(.8, 2.1, -.3, 2.8), aerial(-.8, 2.1, -.3, 2.2), pad(1, .5, a.c, [0, 2.18, 0])], muzzle: [0, 3, -1.7] };
  },
};

const fin = (u) => ({ body: finish(u.body), ...(u.turret && { turret: finish(u.turret, { ground: 0 }), turretPivot: u.pivot }), muzzle: u.muzzle });
export const vehicle = (f, type) => type === 'tank' ? tank(f) : type === 'harvester' ? harvester(f) : fin({ artillery: ARTILLERY, antiair: AA, special: SPECIAL }[type][f](ARMIES[f]));
