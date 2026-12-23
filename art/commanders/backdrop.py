"""Painted backdrops: layered silhouettes, haze and glow drawn with Pillow, no 3D needed behind a blurred portrait."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H = 960, 1200
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def sky(stops):
    y = np.linspace(0, 1, H); t = [s[0] for s in stops]; c = np.array([rgb(s[1]) for s in stops], float)
    return np.repeat(np.stack([np.interp(y, t, c[:, i]) for i in range(3)], -1)[:, None], W, 1)
def fbm(seed, sx, sy, oct=5):
    r = np.random.default_rng(seed); out = np.zeros((H, W)); a = 1
    for o in range(oct):
        n = Image.fromarray(r.random((int(sy * 2 ** o) + 2, int(sx * 2 ** o) + 2)).astype(np.float32)).resize((W, H), Image.BICUBIC); out += a * np.asarray(n); a *= .5
    return (out - out.min()) / np.ptp(out)
class Pic:
    def __init__(s, stops): s.a = sky(stops)
    def glow(s, x, y, r, c, k=1.):
        Y, X = np.mgrid[0:H, 0:W]; d = np.exp(-((X - x * W) ** 2 + (Y - y * H) ** 2) / (r * W) ** 2) * k; s.a += d[..., None] * np.array(rgb(c)); return s
    def cloud(s, seed, c, k, lo=.5, hi=.85, y0=0, y1=1, sx=3, sy=6):
        n = np.clip((fbm(seed, sx, sy) - lo) / (hi - lo), 0, 1); y = np.linspace(0, 1, H); m = np.clip((y - y0) / .12, 0, 1) * np.clip((y1 - y) / .15, 0, 1)
        n = n * m[:, None] * k; s.a = s.a * (1 - n[..., None]) + np.array(rgb(c)) * n[..., None]; return s
    def layer(s, draw, c, blur=2, k=1., add=False):
        im = Image.new('L', (W, H), 0); draw(ImageDraw.Draw(im)); m = np.asarray(im.filter(ImageFilter.GaussianBlur(blur))).astype(float)[..., None] / 255 * k
        s.a = s.a + m * np.array(rgb(c)) if add else s.a * (1 - m) + np.array(rgb(c)) * m; return s
    def done(s):
        a = np.clip(s.a, 0, 255); a += np.random.default_rng(1).normal(0, 1.5, a.shape); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
P = lambda pts: [(x * W, y * H) for x, y in pts]
def ridge(seed, y, amp, f=5):
    x = np.linspace(0, 1, 200); r = np.random.default_rng(seed); h = sum(r.uniform(.4, 1) / 2 ** o * np.abs(np.sin(x * f * 2 ** o + r.uniform(0, 6))) for o in range(5))
    return lambda d: d.polygon(P([(0, 1), *zip(x, y - amp * h / 1.6), (1, 1)]), fill=255)
def shape(pts, x, y, s, rot=0, flip=1):
    c, n = np.cos(rot), np.sin(rot); return [((x * W + s * W * (flip * u * c - v * n)), (y * H + s * W * (flip * u * n + v * c))) for u, v in pts]
def trail(d, pts, w0, w1, n=60):
    p = np.array(pts); t = np.linspace(0, 1, n); a, b, c = p
    for k in t: q = (1 - k) ** 2 * a + 2 * k * (1 - k) * b + k * k * c; r = (w0 + (w1 - w0) * k) * W; d.ellipse([q[0] * W - r, q[1] * H - r, q[0] * W + r, q[1] * H + r], fill=255)
MISSILE = [(-.03, .5), (-.03, -.35), (0, -.5), (.03, -.35), (.03, .5), (.09, .58), (-.09, .58)]
DELTA = [(0, -.35), (.06, -.1), (.5, .28), (.5, .36), (.1, .3), (0, .36), (-.1, .3), (-.5, .36), (-.5, .28), (-.06, -.1)]
JET = [(0, -.6), (.05, -.35), (.08, -.1), (.5, .22), (.5, .3), (.1, .24), (.1, .38), (.26, .52), (.26, .58), (0, .5), (-.26, .58), (-.26, .52), (-.1, .38), (-.1, .24), (-.5, .3), (-.5, .22), (-.08, -.1), (-.05, -.35)]
TANK = [(-.5, .1), (-.42, .2), (.42, .2), (.5, .08), (.42, .0), (.2, -.02), (.16, -.14), (-.14, -.16), (-.2, -.1), (-.75, -.13), (-.75, -.085), (-.22, -.04), (-.42, 0)]
def many(sh, spots): return lambda d: [d.polygon(shape(sh, *q), fill=255) for q in spots]

def iran():
    p = Pic([(0, '#14261f'), (.35, '#3d5a3f'), (.6, '#c98a4a'), (.72, '#e8b877'), (1, '#5a4028')]).glow(.78, .62, .35, '#ffb060', .5).cloud(3, '#24382c', .6, y1=.6)
    p.layer(ridge(4, .74, .12), '#7d6a4c', 5).layer(ridge(9, .82, .10, 8), '#43412f', 3)
    for x0, y0, x1, y1, w in [(.10, .80, .20, .12, .030), (.90, .80, .84, .22, .024), (.30, .8, .345, .07, .016)]:
        p.layer(lambda d: trail(d, [(x0, y0), (x0 + (x1 - x0) * .2, (y0 + y1) / 2), (x1, y1 + .06)], w, w * .3), '#e9d3b0', 9, .75).glow(x1, y1 + .055, .07, '#ffb347', 1.1).glow(x1, y1 + .05, .022, '#ffffff', 1)
        p.layer(many(MISSILE, [(x1, y1, .11, .05)]), '#1a1d18', 1.2)
    return p.layer(many(DELTA, [(.66, .10, .12, .5), (.93, .07, .08, .5), (.07, .33, .07, .5)]), '#17211b', 1.6).done()
def usa():
    p = Pic([(0, '#12305e'), (.45, '#4f8fd0'), (.75, '#cfe2f0'), (1, '#5b86ad')]).glow(.15, .5, .4, '#ffe2b0', .5).cloud(12, '#f4f8fc', .9, .45, .8, .30, 1.0, 3, 7).cloud(31, '#8fb4d6', .7, .5, .85, .55, 1.1)
    for x, y, s, r in [(.17, .20, .26, .75), (.83, .13, .20, .75), (.87, .37, .13, .75)]:
        p.layer(lambda d: trail(d, [(x - s * .35, y + s * .30), (x - s * 1.2, y + s * .95), (x - s * 2.5, y + s * 1.7)], .006, .02), '#ffffff', 5, .7)
        p.layer(many(JET, [(x, y, s, r)]), '#1c2a3c', 1.6).layer(many(JET, [(x - .006, y - .005, s * .8, r)]), '#3f5a78', 3, .7)
    return p.done()
def china():
    p = Pic([(0, '#3a1613'), (.22, '#a8452c'), (.42, '#f0a45c'), (.6, '#b8683c'), (1, '#3a1f16')]).glow(.2, .36, .22, '#ffd890', .8).cloud(5, '#5a2018', .7, y1=.55)
    p.layer(ridge(2, .44, .06), '#b5663f', 6)
    for y, s, n, c, b, o in [(.435, .11, 8, '#a55a3a', 3, 0), (.50, .20, 5, '#743a28', 2.5, .05), (.60, .36, 3, '#3f2018', 2.2, 0)]:
        p.layer(many(TANK, [((i + .5) / n + o, y, s, 0, 1 if i < n / 2 else -1) for i in range(n)]), c, b).cloud(int(y * 100), '#d98a55', .55, .35, .9, y, y + .2, 4, 8)
    return p.done()
def russia():
    p = Pic([(0, '#15121f'), (.4, '#3d3354'), (.68, '#8d7a9c'), (.8, '#5b4c66'), (1, '#1d1826')]).cloud(8, '#0f0d18', .85, .35, .8, 0, .75).cloud(18, '#a994b8', .4, .55, .9, .2, .8)
    p.layer(ridge(6, .57, .05), '#4b3f59', 5)
    def mast(d):
        for x, y0, w in [(.12, .10, .05), (.90, .20, .04)]:
            for s in (-1, 1): d.line(P([(x + s * w, .85), (x, y0)]), fill=255, width=6)
            for k in np.linspace(.12, .9, 9):
                y = y0 + (.85 - y0) * k; d.line(P([(x - w * k, y), (x + w * k, y)]), fill=255, width=4); d.line(P([(x - w * k, y), (x + w * (k + .09), y + .07)]), fill=255, width=3)
            for q, r in [(0, .05), (.09, .036)]: d.pieslice([(x - r) * W, (y0 + q) * H - r * W, (x + r) * W, (y0 + q) * H + r * W], -120, 60, fill=255)
    p.layer(mast, '#1a1524', 2)
    guns = [(.02, .60, .30, -.75), (.74, .60, .30, -.75), (.95, .66, .34, -.75), (-.1, .68, .36, -.75)]
    p.layer(lambda d: [(d.line([(x * W, y * H), (x * W + s * W * .75, y * H - s * W)], fill=255, width=17), d.polygon(shape([(-.35, .1), (-.2, -.2), (.25, -.2), (.4, .12)], x, y, .3), fill=255)) for x, y, s, r in guns], '#15111d', 2)
    for x, y, s, r in guns[:2]: p.glow(x + s * .78, y - s * 1.04 * W / H, .13, '#ff9d4a', .9).glow(x + s * .78, y - s * 1.04 * W / H, .05, '#fff0c0', 1)
    return p.done()
def israel():
    p = Pic([(0, '#061820'), (.4, '#0f4450'), (.68, '#3b8f93'), (.8, '#c9b48a'), (1, '#1a2c30')]).cloud(22, '#0a2a33', .7, y1=.7).layer(ridge(14, .77, .05), '#215055', 5)
    r = np.random.default_rng(3); b = [(x, r.uniform(.03, .13), r.uniform(.03, .07)) for x in np.linspace(0, 1, 22)]
    p.layer(lambda d: [d.rectangle([(x - w / 2) * W, (.80 - h) * H, (x + w / 2) * W, H], fill=255) for x, h, w in b], '#12343a', 2.5)
    p.layer(lambda d: [d.rectangle([q := (x + r.uniform(-w, w) * .35) * W, z := (.80 - h * r.uniform(.1, .9)) * H, q + 5, z + 7], fill=255) for x, h, w in b for _ in range(6)], '#ffd98a', 1.5, .9, True)
    for a, m, e in [((-.02, .8), (.05, .4), (.22, .13)), ((.12, .8), (.13, .5), (.07, .30)), ((1.0, .8), (.98, .4), (.80, .16)), ((.86, .8), (.90, .5), (.95, .33))]:
        p.layer(lambda d: trail(d, [a, m, e], .003, .006, 200), '#bff6ff', 5, .9, True).layer(lambda d: trail(d, [a, m, e], .0012, .003, 300), '#ffffff', 1, .9, True)
        p.glow(*e, .085, '#ffb866', .9).glow(*e, .03, '#ffffff', 1)
        p.layer(lambda d: [d.line([(e[0] * W, e[1] * H), (e[0] * W + 62 * np.cos(q), e[1] * H + 62 * np.sin(q))], fill=255, width=3) for q in np.linspace(0, 6.28, 12)[:-1]], '#ffdca0', 2.5, .8, True)
    return p.done()
def ukraine():
    p = Pic([(0, '#3b4a3c'), (.35, '#a89a5c'), (.6, '#f2cf74'), (.72, '#d9a94c'), (1, '#4d4a24')]).glow(.82, .55, .3, '#fff0b0', .7).cloud(27, '#6d7550', .5, y1=.6)
    r = np.random.default_rng(5)
    def trees(y, h, n):
        def go(d):
            d.rectangle([0, y * H, W, H], fill=255)
            for x in np.linspace(-.02, 1.02, n):
                k = h * r.uniform(.6, 1.15); w = k * .22
                for q in range(6): d.polygon(P([(x, y - k * (1 - q * .13)), (x - w * (q + 1.5) / 5, y - k * (.72 - q * .15)), (x + w * (q + 1.5) / 5, y - k * (.72 - q * .15))]), fill=255)
        return go
    p.layer(trees(.72, .14, 26), '#8d8748', 5).layer(trees(.78, .26, 15), '#3f4a2a', 3).layer(trees(.9, .30, 9), '#1f2918', 3)
    def quad(d):
        for x, y, s in [(.16, .16, .115), (.86, .12, .085), (.90, .33, .055), (.10, .36, .05)]:
            X, Y, s = x * W, y * H, s * W; d.rounded_rectangle([X - s * .3, Y - s * .14, X + s * .3, Y + s * .16], s * .1, fill=255); d.ellipse([X - s * .1, Y + s * .1, X + s * .1, Y + s * .32], fill=255)
            for q in (-1, 1): d.line([(X, Y), (X + q * s * .8, Y - s * .18)], fill=255, width=int(s * .09) + 1); d.rectangle([X + q * s * .8 - s * .05, Y - s * .34, X + q * s * .8 + s * .05, Y - s * .1], fill=255); d.ellipse([X + q * s * .8 - s * .45, Y - s * .37, X + q * s * .8 + s * .45, Y - s * .31], fill=255)
    return p.layer(quad, '#1b2016', 1.6).done()
if __name__ == '__main__':
    import sys
    s = Image.new('RGB', (6 * 320, 400))
    for i, f in enumerate((iran, usa, china, russia, israel, ukraine)): s.paste(f().resize((320, 400)), (i * 320, 0))
    s.save(sys.argv[1])
