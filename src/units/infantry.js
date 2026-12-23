import { ARMIES, GUN, GLASS, SKIN, STEEL } from './armies.js';
import { both, box, finish, lathe, limb, loft, merge, pane } from './kit.js';

const HEAD = {
  iran: (a) => [lathe([[.31, 2.28], [.33, 2.42], [.2, 2.64]], a.helmet, undefined, 7), box(.44, .16, .42, '#8a7f63', [0, 2.02, .02])],
  usa: (a) => [lathe([[.36, 2.24], [.35, 2.46], [.22, 2.65]], a.helmet, undefined, 7), box(.4, .12, .1, GLASS, [0, 2.44, .33]), box(.2, .16, .14, GUN, [0, 2.58, .28])],
  china: (a) => [lathe([[.41, 2.28], [.31, 2.4], [.18, 2.63]], a.helmet, undefined, 7), pane(.16, .12, a.c, [0, 2.45, .33])],
  russia: (a) => [lathe([[.33, 2.2], [.35, 2.42], [.24, 2.68]], a.helmet, undefined, 7), box(.36, .24, .1, '#20241f', [0, 2.2, .22])],
  israel: (a) => [lathe([[.36, 2.3], [.47, 2.44], [.3, 2.66]], a.helmet, [0, 0, -.04], 7), pane(.3, .09, GLASS, [0, 2.26, .24])],
  ukraine: (a) => [lathe([[.32, 2.26], [.34, 2.4], [.23, 2.63]], a.helmet, undefined, 7), both((s) => box(.1, .2, .18, '#23262a', [s * .34, 2.24, 0]))],
};
const PACK = {
  iran: (a) => limb([-.36, 1.95, -.36], [.36, 1.95, -.36], .3, .3, '#8a7f63', 5),
  usa: (a) => box(.56, .7, .3, a.vest, [0, 1.6, -.38]),
  china: (a) => box(.5, .5, .3, a.vest, [0, 1.62, -.36]),
  russia: (a) => [box(.62, .82, .34, a.vest, [0, 1.58, -.4])],
  israel: (a) => [box(.48, .5, .26, a.vest, [0, 1.55, -.35]), limb([.2, 1.8, -.4], [.22, 2.9, -.5], .05, .03, GUN, 3, [0, 0])],
  ukraine: (a) => [box(.52, .6, .28, '#7d6a42', [0, 1.6, -.36]), limb([-.2, 1.85, -.4], [-.24, 2.75, -.5], .05, .03, GUN, 3, [0, 0])],
};
const quad = (w, d, y, z = 0) => [[-w, y, z - d], [w, y, z - d], [w, y, z + d], [-w, y, z + d]];

export function soldier(f, rocket) {
  const a = ARMIES[f], leg = a.cloth;
  const hand = rocket ? [[.3, 1.72, .5], [-.12, 1.78, .72]] : [[.2, 1.42, .5], [-.1, 1.5, .85]];
  const parts = [
    // mid-stride stance, left foot forward
    both((s) => { const z = s < 0 ? .34 : -.3; return [box(.25, .18, .46, '#2b2723', [s * .25, .09, z + .06]), limb([s * .25, .15, z], [s * .23, .66, z * .75 + .1], .21, .27, leg, 4, [0, 0]), limb([s * .23, .62, z * .75 + .1], [s * .17, 1.16, 0], .29, .36, leg, 4, [0, 0])]; }),
    loft([quad(.3, .21, 1.05), quad(.36, .23, 1.5), quad(.43, .22, 1.85), quad(.17, .14, 2.02)], a.cloth, undefined, undefined, [0, 0]),
    loft([quad(.35, .29, 1.22, .01), quad(.39, .31, 1.8, .01)], a.vest),
    rocket || box(.5, .2, .12, a.dark, [0, 1.36, .35]),
    box(.3, .34, .3, SKIN, [0, 2.16, .03]), HEAD[f](a), PACK[f](a),
    [1, -1].map((s, i) => { const elbow = [s * .56, rocket ? 1.5 : 1.4, .2], h = hand[i]; return [limb([s * .43, 1.82, 0], elbow, .25, .21, a.cloth, 4, [0, 0]), limb(elbow, h, .2, .16, a.cloth, 4, [0, 0]), limb(h, [h[0], h[1], h[2] + .13], .17, .15, '#3a332b', 4, [0, 1])]; }),
    both((s) => box(.22, .17, .27, a.c, [s * .47, 1.84, 0])),
  ];
  if (!rocket) {
    const y = 1.52, x = .12;
    parts.push(box(.11, .2, .62, GUN, [x, y, .56]), limb([x, y + .02, .85], [x, y + .02, 1.5], .1, .08, GUN, 3, [0, 1]), limb([x, y - .05, .6], [x, y - .36, .7], .12, .1, STEEL, 4, [0, 0]), box(.08, .16, .3, f === 'iran' || f === 'russia' ? '#6e4527' : GUN, [x + .03, y - .03, .16]));
  } else {
    const y = 2, x = .43, z0 = f === 'usa' || f === 'israel' ? -.75 : -1, tube = f === 'china' ? '#6f7d58' : a.hub;
    parts.push(limb([x, y, z0], [x, y, 1.1], .27, .27, tube, 6),
      ...(f === 'usa' || f === 'israel' ? [box(.42, .42, .2, GUN, [x, y, 1.1]), box(.42, .42, .2, GUN, [x, y, z0]), box(.24, .26, .4, GUN, [x - .24, y + .1, .35])]
        : [lathe([[.12, 0], [.21, .28], [.02, .75]], f === 'ukraine' ? a.vest : '#5a6a3a', [x, y, 1.05], 6, [Math.PI / 2, 0, 0], [0, 0]), lathe([[.13, 0], [.24, .3]], GUN, [x, y, z0 + .05], 6, [-Math.PI / 2, 0, 0], [0, 1])]));
  }
  return { body: finish(parts, { ground: .9, dust: .25 }), muzzle: rocket ? [.43, 2, 1.6] : [.12, 1.54, 1.5] };
}
