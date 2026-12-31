"""Period patterns drawn by script (no stock pictures) -> assets/tex/<name>_{col,nor}.jpg. All tile. The carpets are in rugs.py."""
import math, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
O = Path(__file__).resolve().parent.parent / "assets/tex"; O.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(7)
def blob(d, pts, f=255): d.polygon([tuple(p) for p in pts], fill=f)
def leaf(d, x, y, a, l, w, f=255, bend=0.0):
    t = np.linspace(0, 1, 26); c = np.stack([t * l, bend * l * np.sin(t * math.pi / 2) ** 2], 1); ww = w * np.sin(math.pi * t ** .8) ** 1.1
    up = np.c_[c[:, 0], c[:, 1] + ww]; dn = np.c_[c[:, 0], c[:, 1] - ww]; p = np.r_[up, dn[::-1]]; ca, sa = math.cos(a), math.sin(a)
    blob(d, np.c_[x + p[:, 0] * ca - p[:, 1] * sa, y + p[:, 0] * sa + p[:, 1] * ca], f)
def curl(d, x, y, a, r, turns, w, sg=1, f=255):
    t = np.linspace(0, 1, 70); rr = r * (1 - t) ** .8 + r * .1; th = a + sg * t * turns * 2 * math.pi; px, py = x + np.cumsum(np.cos(th)) * rr * .085, y + np.cumsum(np.sin(th)) * rr * .085
    for i in range(70): s = w * (1 - .55 * t[i]); d.ellipse([px[i] - s, py[i] - s, px[i] + s, py[i] + s], fill=f)
    s = w * 1.7; d.ellipse([px[-1] - s, py[-1] - s, px[-1] + s, py[-1] + s], fill=f)
def noise(n, s, seed=0): g = np.random.default_rng(seed).standard_normal((n, n)); g = nd.gaussian_filter(g, s, mode="wrap"); return g / g.std()
def normal(h, k): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return ((n * .5 + .5) * 255).astype("uint8")
def save(n, col, nor): Image.fromarray(np.clip(col, 0, 255).astype("uint8")).save(O / f"{n}_col.jpg", quality=93); Image.fromarray(nor).save(O / f"{n}_nor.jpg", quality=95)
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)

def acanthus(d, x, y, a, l, w, bend=0.0, n=5, f=255, cut=0, sg=1):   # a leaf with lobes and a rib cut out of it
    t = np.linspace(0, 1, 90); c = np.stack([t * l, bend * l * np.sin(t * math.pi / 2) ** 2], 1); lob = .62 + .38 * np.abs(np.sin(t * math.pi * n)) ** .7; ww = w * np.sin(math.pi * np.clip(t, 0, 1) ** .75) ** .8 * lob; back = .16 * l * np.abs(np.sin(t * math.pi * n)) * np.sin(math.pi * t)
    up, dn = np.c_[c[:, 0] + back * .5, c[:, 1] + ww], np.c_[c[:, 0] + back * .5, c[:, 1] - ww]; p = np.r_[up, dn[::-1]]; ca, sa = math.cos(a), math.sin(a); R = lambda q: np.c_[x + q[:, 0] * ca - q[:, 1] * sa, y + q[:, 0] * sa + q[:, 1] * ca]; blob(d, R(p), f)
    if cut is not None:
        r = R(c[6:78]); d.line([tuple(q) for q in r], fill=cut, width=max(1, int(w * .085)), joint="curve")
        for i in range(n):
            k = int((i + .55) / n * 80) + 2; o = c[k]
            for s in (1, -1): e = np.array([[o[0], o[1]], [o[0] + l * .085, o[1] + s * ww[min(89, k + 6)] * .72]]); d.line([tuple(q) for q in R(e)], fill=cut, width=max(1, int(w * .05)))
def damask(S=2048):                                         # a silk damask of the 1700s and 1800s: pomegranates in a net of leaves, half-dropped. Grey, so one drawing serves for every colour
    Z = 2 * S; W, H = S, Z; m = Image.new("L", (Z, Z), 0); d = ImageDraw.Draw(m)
    def motif(cx, cy, k):
        for sg in (1, -1):                                  # the net: two stems that swell and meet, set with leaves
            t = np.linspace(0, 1, 160); px, py = cx + sg * (W * .5) * (.5 - .5 * np.cos(math.pi * t)) * .985, cy - H * .5 + H * .5 * t; th = 17 + 15 * np.sin(math.pi * t) ** 2
            for i in range(160): d.ellipse([px[i] - th[i], py[i] - th[i], px[i] + th[i], py[i] + th[i]], fill=255)
            px2, py2 = px, cy + H * .5 - H * .5 * t
            for i in range(160): d.ellipse([px2[i] - th[i], py2[i] - th[i], px2[i] + th[i], py2[i] + th[i]], fill=255)
            for i, u in enumerate((.2, .36, .52, .68, .84)):
                j = int(u * 159); a = math.atan2(py[j] - py[j - 4], px[j] - px[j - 4]); L = (250, 330, 380, 340, 250)[i]
                acanthus(d, px[j], py[j], a - sg * .75, L, L * .2, sg * .35, 4); acanthus(d, px[j], py[j], a + sg * .75, L * .8, L * .17, -sg * .35, 4); a2 = math.atan2(-(py[j] - py[j - 4]), px[j] - px[j - 4]); acanthus(d, px2[j], py2[j], a2 + sg * .75, L * .8, L * .17, -sg * .35, 4); acanthus(d, px2[j], py2[j], a2 - sg * .75, L, L * .2, sg * .35, 4)
        for sg in (1, -1):                                  # great leaves under the fruit
            for a, l, w, b, y, x in ((-.35, 470, 84, -.5, 330, 14), (.35, 380, 70, -.55, 420, 10), (-1.02, 520, 88, .42, 250, 30), (1.0, 300, 56, .35, 520, 8)): acanthus(d, cx + sg * x * k, cy + y * k, a if sg > 0 else math.pi - a, l * k, w * k, b * sg, 6)
        for i, a in enumerate(np.linspace(-math.pi * .98, -.02 * math.pi, 9)): acanthus(d, cx, cy + 60 * k, a, (430 + 190 * math.sin(-a) ** 2) * k, 66 * k, 0, 5)
        for r, f in ((270, 0), (250, 255), (214, 0)): d.ellipse([cx - r * .8 * k, cy - r * 1.05 * k + 30 * k, cx + r * .8 * k, cy + r * 1.05 * k + 30 * k], fill=f)
        for i in range(-4, 5):                              # seeds
            for j in range(-5, 6):
                x, y = (i + (j % 2) * .5) * 42 * k, j * 38 * k
                if (x / (150 * k)) ** 2 + (y / (205 * k)) ** 2 < 1: d.ellipse([cx + x - 13 * k, cy + 30 * k + y - 15 * k, cx + x + 13 * k, cy + 30 * k + y + 15 * k], fill=255)
        for i, a in enumerate((-2.2, -1.88, -1.57, -1.26, -.94)): acanthus(d, cx, cy - 235 * k, a, (190, 240, 290, 240, 190)[i] * k, 40 * k, 0, 4)
        d.ellipse([cx - 34 * k, cy + 300 * k, cx + 34 * k, cy + 368 * k], fill=255); acanthus(d, cx, cy + 640 * k, -math.pi / 2, 300 * k, 46 * k, 0, 5); acanthus(d, cx, cy + 620 * k, math.pi / 2, 190 * k, 44 * k, 0, 4)
    for i in range(-1, 4):
        for j in range(-1, 3): motif(i * W, j * H + (H * .5 if i % 2 else 0), 1.62)
    m = np.asarray(m.resize((1024, 1024), Image.LANCZOS), float) / 255; n = 1024; m = nd.gaussian_filter(m, .5, mode="wrap"); y, x = np.mgrid[0:n, 0:n]; tw = np.sin((x + y) * 2 * math.pi / 4) * .5; rib = np.sin(y * 2 * math.pi / 4) * .5; weave = m * tw + (1 - m) * rib          # satin figure on a ribbed ground
    e = m - nd.gaussian_filter(m, 3, mode="wrap"); v = .60 + .27 * m + e * .10 + weave * .025 + noise(n, 1.0, 1) * .008 + noise(n, 70, 2) * .012; save("damask", np.repeat((np.clip(v, 0, 1) * 255)[..., None], 3, 2), normal(nd.gaussian_filter(m, 1.1, mode="wrap") * .9 + weave * .05, 1.4)); ro = np.clip(.86 - .30 * m + noise(n, 40, 3) * .02, 0, 1); Image.fromarray((np.dstack([np.ones((n, n)), ro, np.zeros((n, n))]) * 255).astype("uint8")).save(O / "damask_arm.jpg", quality=92)
def tiled(S, Z=2):                                          # a big sheet on which whatever crosses an edge comes in again on the other side
    im = Image.new("RGB", (S * Z, S * Z)); return im, ImageDraw.Draw(im), S * Z
def round_(Z, x, y, r): return [(x + a * Z, y + b * Z) for a in (-1, 0, 1) for b in (-1, 0, 1) if -r < x + a * Z < Z + r and -r < y + b * Z < Z + r]
def paper(n, im, seed, gloss=.0, emb=None):                 # printed paper: a little uneven ink, faint fibres, soft fading
    c = np.asarray(im.resize((1024, 1024), Image.LANCZOS), float); c = c * (1 + (noise(1024, 60, seed) * .012 + noise(1024, .7, seed + 1) * .012)[..., None]); h = noise(1024, 1.1, seed + 2) * .05 + (0 if emb is None else emb); save(n, c, normal(h, 1.2))
def willow(S=1024):                                         # trailing willow boughs, the fashion of the 1870s and 1880s
    im, d, Z = tiled(S); im.paste(tuple(int(v) for v in hexc("c9cfae")), [0, 0, Z, Z]); g = np.random.default_rng(12); greens = [tuple(int(v) for v in hexc(h)) for h in ("5d7a4d", "6f8b58", "87a06a", "4b6643")]
    for k in range(260): x, y = g.random(2) * Z; r = g.uniform(3, 6); [d.ellipse([a - r, b - r, a + r, b + r], fill=(176, 184, 148)) for a, b in round_(Z, x, y, 20)]
    for lay, (dark, cnt, sc) in enumerate(((True, 5, .85), (False, 5, 1.05))):
        for b in range(cnt):
            x0 = (b + (.5 if lay else 0) + g.uniform(-.1, .1)) * Z / cnt; am, ph = Z * .055 * sc, g.uniform(0, 6.28); t = np.linspace(0, 1, 400); X = x0 + am * np.sin(2 * math.pi * t * 2 + ph) + am * .35 * np.sin(2 * math.pi * t * 3 + ph * 2); Y = t * Z; stem = (121, 104, 70) if not dark else (142, 134, 98)
            for ox in (-Z, 0, Z): d.line([(a + ox, c) for a, c in zip(X, Y)], fill=stem, width=9)
            for i in range(30):
                j = int((i + .5) / 30 * 399); sg = 1 if i % 2 else -1; a = math.atan2(Y[min(399, j + 3)] - Y[j - 3], X[min(399, j + 3)] - X[j - 3]) + sg * g.uniform(.45, .8); l = g.uniform(190, 265) * sc; col = greens[2] if dark else greens[int(g.integers(0, 2))]; bd = -sg * g.uniform(.1, .3)
                for ax, ay in round_(Z, X[j], Y[j], 420): leaf(d, ax, ay, a, l, 24 * sc, tuple(int(v * .78) for v in col), bd); leaf(d, ax + 2, ay - 3, a, l * .97, 19 * sc, col, bd); e = (ax + math.cos(a) * l * .8 - math.sin(a) * bd * l * .7, ay + math.sin(a) * l * .8 + math.cos(a) * bd * l * .7); d.line([(ax, ay), (ax + math.cos(a) * l * .42 - math.sin(a) * bd * l * .3, ay + math.sin(a) * l * .42 + math.cos(a) * bd * l * .3), e], fill=(214, 217, 178), width=3)
    paper("willow", im, 20)
def rose(d, x, y, r, c, g):                                 # a small printed rose: petals in three tones of one colour
    dk, md, lt = [tuple(int(min(255, v * k)) for v in c) for k in (.72, 1.0, 1.22)]
    for n, q, s, f in ((6, .62, .56, dk), (6, .54, .50, md), (5, .34, .40, lt), (4, .18, .27, md)):
        o = g.uniform(0, 6)
        for i in range(n): a = o + i * 2 * math.pi / n; u, v = x + math.cos(a) * r * q, y + math.sin(a) * r * q; d.ellipse([u - r * s, v - r * s, u + r * s, v + r * s], fill=f); d.arc([u - r * s, v - r * s, u + r * s, v + r * s], math.degrees(a) - 70, math.degrees(a) + 70, fill=dk, width=max(2, int(r * .06)))
    d.ellipse([x - r * .16, y - r * .16, x + r * .16, y + r * .16], fill=dk)
def print_paper(S=1024):                                    # a bedroom and parlour paper of about 1910: roses on a trailing stem between fine stripes. Pale ground, so that a tint colours it
    im, d, Z = tiled(S); im.paste((238, 234, 220), [0, 0, Z, Z]); g = np.random.default_rng(5); n = 4; w = Z / n
    for i in range(n):
        for q, c, k in ((0, (212, 214, 198), 26), (22, (226, 224, 208), 6), (-22, (226, 224, 208), 6)): d.rectangle([i * w + q - k / 2, 0, i * w + q + k / 2, Z], fill=c); d.rectangle([Z + q - k / 2, 0, Z + q + k / 2, Z], fill=c)
        t = np.linspace(0, 1, 300); X = (i + .5) * w + w * .17 * np.sin(2 * math.pi * (t * 2 + (i % 2) * .5)); Y = t * Z; d.line(list(zip(X, Y)), fill=(136, 152, 112), width=7)
        for k in range(4):
            j = int(((k + .25) / 4 % 1) * 299); x, y = X[j], Y[j]; s = 1 if k % 2 == i % 2 else -1
            for a, l in ((.5, 86), (1.5, 74), (2.6, 90), (3.8, 80), (4.7, 70), (5.6, 88)):
                for ax, ay in round_(Z, x, y, 200): leaf(d, ax, ay, a, l + 46, 22, (112, 134, 92), .2); leaf(d, ax, ay, a, l + 36, 12, (142, 162, 116), .2)
            st = g.bit_generator.state
            for ax, ay in round_(Z, x, y, 200): g.bit_generator.state = st; rose(d, ax, ay, 68, (198, 128, 122) if k % 2 else (214, 172, 124), g)
            j = int(((k + .75) / 4 % 1) * 299); x, y = X[j], Y[j]; a = math.pi / 2 - s * .9
            for ax, ay in round_(Z, x, y, 200):
                leaf(d, ax, ay, a, 84, 14, (128, 148, 104), .3 * s); leaf(d, ax, ay, a + math.pi, 74, 13, (128, 148, 104), .3 * s); u, v = ax + math.cos(a) * 66, ay + math.sin(a) * 66
                d.ellipse([u - 17, v - 17, u + 17, v + 17], fill=(204, 142, 134)); d.ellipse([u - 8, v - 12, u + 8, v + 4], fill=(226, 178, 166))
    paper("farmprint", im, 30)
def ingrain(S=1024):                                        # plain papers of 1900 to 1930: a pin stripe with a very small sprig, tone on tone
    im, d, Z = tiled(S); im.paste((226, 224, 218), [0, 0, Z, Z]); n = 8; w = Z / n
    for i in range(n * 3): d.rectangle([i * w / 3 - 2, 0, i * w / 3 + 2, Z], fill=(214, 211, 204))
    for i in range(n):
        for j in range(n):
            for ax, ay in round_(Z, (i + .5) * w, (j + (.5 if i % 2 else 0)) * w, 60):
                for a in (-1.57, -.5, -2.64, 1.57): leaf(d, ax, ay, a, 44, 8, (196, 191, 181), 0)
                d.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], fill=(240, 237, 230))
    paper("ingrain", im, 40)
def stencil(S=1024):                                        # New England walls of about 1820, painted through stencils: a vine, then sprigs and stars
    im, d, Z = tiled(S); im.paste((226, 228, 222), [0, 0, Z, Z]); gr, rd, dk = (104, 134, 110), (170, 88, 74), (84, 104, 92); W = Z / 2
    for i in range(2):
        x0 = (i + .25) * W; t = np.linspace(0, 1, 300); X = x0 + 36 * np.sin(2 * math.pi * t * 4); d.line(list(zip(X, t * Z)), fill=gr, width=8)
        for q in (-108, 108): d.rectangle([x0 + q - 5, 0, x0 + q + 5, Z], fill=gr); [d.ellipse([x0 + q * 1.22 - 8, y - 8, x0 + q * 1.22 + 8, y + 8], fill=rd) for y in np.arange(Z / 64, Z, Z / 32)]
        for k in range(16):
            y = (k + .5) / 16 * Z; j = int((k + .5) / 16 * 299); s = 1 if k % 2 else -1
            for ax, ay in round_(Z, X[j], y, 120): leaf(d, ax, ay, 1.57 - s * 1.0, 74, 17, gr, .2 * s); leaf(d, ax, ay, 1.57 - s * 2.0, 62, 15, gr, -.2 * s); u = ax - s * 44; d.ellipse([u - 15, ay - 15, u + 15, ay + 15], fill=rd); d.ellipse([u - 5, ay - 5, u + 5, ay + 5], fill=(226, 228, 222))
        x1 = (i + .75) * W
        for k in range(4):
            y = (k + .5 * (i % 2) + .25) / 4 * Z
            for ax, ay in round_(Z, x1, y, 220):
                if k % 2 == 0:                              # a pineapple, the sign of welcome
                    d.ellipse([ax - 46, ay - 62, ax + 46, ay + 62], fill=rd); [d.line([(ax + u - 46, ay - 62), (ax + u + 46, ay + 62)], fill=(226, 228, 222), width=5) for u in range(-60, 61, 30)]; [d.line([(ax + u + 46, ay - 62), (ax + u - 46, ay + 62)], fill=(226, 228, 222), width=5) for u in range(-60, 61, 30)]
                    for a in (-2.5, -2.05, -1.57, -1.09, -.64): leaf(d, ax, ay - 52, a, 78, 13, gr, 0)
                    for a in (.35, 2.79): leaf(d, ax, ay + 58, a, 92, 17, gr, .25 if a < 1 else -.25)
                else:
                    for q in range(8): leaf(d, ax, ay, q * math.pi / 4, 58 if q % 2 else 44, 11, dk if q % 2 else gr, 0)
                    d.ellipse([ax - 11, ay - 11, ax + 11, ay + 11], fill=rd)
    paper("stencil", im, 50)
def tin(S=1024):
    y, x = np.mgrid[0:S, 0:S] / S * 2; u, v = x % 1 - .5, y % 1 - .5; r = np.hypot(u, v); a = np.arctan2(v, u); q = np.maximum(abs(u), abs(v)); h = np.zeros((S, S)); ss = lambda e0, e1, t: np.clip((t - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((t - e0) / (e1 - e0), 0, 1))
    h += ss(.5, .47, q) * .5 + ss(.44, .41, q) * .4 - ss(.39, .36, q) * .5; h += ss(.30 + .035 * np.cos(8 * a), .24 + .035 * np.cos(8 * a), r) * (.55 + .3 * np.cos(8 * a)) + ss(.09, .04, r) * .6 + np.exp(-((r - .34) / .012) ** 2) * .35
    for sx in (-1, 1):
        for sy in (-1, 1): rr = np.hypot(u - .37 * sx, v - .37 * sy); h += ss(.06, .02, rr) * .5
    save("tin", np.ones((S, S, 3)) * hexc("e4dfd2") - (nd.gaussian_filter(h, 6, mode="wrap") - h)[..., None] * 60 + (noise(S, 30, 6) * 2)[..., None], normal(nd.gaussian_filter(h, 2.2, mode="wrap"), 9))
def linenfold(S=1024):                                      # carved oak of about 1520: four framed panels side by side, each a hanging cloth in folds with cut ends
    y, x = np.mgrid[0:S, 0:S] / S; n = 4; u = (x * n) % 1; q = np.minimum(u, 1 - u); v = np.minimum(y, 1 - y); ss = lambda e0, e1, t: np.clip((t - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((t - e0) / (e1 - e0), 0, 1)); w = (u - .5) / .34
    fold = np.abs(np.cos(np.clip(np.abs(w), 0, 1) * math.pi * 2.5)) ** .8; edge = .150 + .026 * np.cos(np.clip(w, -1, 1) * math.pi * 5) + .018 * np.abs(w); cloth = ss(edge, edge + .006, v) * ss(1.02, .97, np.abs(w)); field = ss(.115, .135, q) * ss(.088, .094, v); lip = np.exp(-((v - edge - .018) / .003) ** 2) * cloth
    h = -.55 * field + cloth * (.12 + .42 * fold) - .16 * lip + .10 * np.exp(-((q - .105) / .006) ** 2) * (v > .088) + .10 * np.exp(-((v - .084) / .0018) ** 2) * (q > .1)
    wo = Image.open(O.parent.parent / "source/tex/oak_veneer_01/col.jpg").convert("RGB").resize((S, S)); c = np.asarray(wo, float); g = c.mean(2, keepdims=True); c = (c * .4 + g * .6) * np.array([1.0, .90, .78]); joint = (np.abs(q - .0) < .0012) & (v > .088); ao = nd.gaussian_filter(h, 10, mode="wrap") - h; tone = 1 + .05 * np.sin(np.floor(x * n) * 2.4)[..., None]
    c = c * tone * (1 - np.clip(ao, -.12, .5)[..., None] * 1.25) * np.where(joint, .55, 1)[..., None]; c = c * np.where((v < .088)[..., None], .94, 1); save("linenfold", c * 1.12, normal(nd.gaussian_filter(h, 1.6, mode="wrap") + noise(S, 1.4, 60) * .006, 9))
def bead(S=512):
    x = (np.arange(S) / S * 8) % 1; p = np.where(x < .14, -np.sqrt(np.clip(1 - ((x - .07) / .07) ** 2, 0, 1)) * .8, 0) + np.exp(-((x - .22) / .045) ** 2) * .5; h = np.tile(nd.gaussian_filter1d(p, 1, mode="wrap"), (S, 1)); save("bead", np.ones((S, S, 3)) * 236 + (np.minimum(h, 0) * 60)[..., None] + (noise(S, 14, 8) * 1.5)[..., None], normal(h, 3))
def leather(S=1024):
    p = np.random.default_rng(9).random((5200, 2)) * S; g = np.zeros((S, S)); g[p[:, 1].astype(int), p[:, 0].astype(int)] = 1; e = nd.distance_transform_edt(np.tile(1 - g, (3, 3)))[S:2 * S, S:2 * S]; h = np.clip(e / 9, 0, 1) ** 1.4 * -1; save("leathergrain", np.ones((S, S, 3)) * 200 + (h * 40 + noise(S, 40, 10) * 7)[..., None], normal(nd.gaussian_filter(h, 1, mode="wrap"), 2.2))
import sys
if __name__ == "__main__": [globals()[k]() for k in sys.argv[1:] or ("damask", "willow", "print_paper", "ingrain", "stencil", "tin", "linenfold", "bead", "leather")]          # name some to draw only those
