"""Period patterns drawn by script (no stock pictures) -> assets/tex/<name>_{col,nor}.jpg. All tile, except the rugs."""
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

def damask(S=2048):
    im = Image.new("L", (S, S)); W = S / 2
    def motif(d, cx, cy, k):
        for sg in (1, -1):
            for a, l, w, b, y in ((-1.45, 330, 46, .12, -60), (-1.05, 360, 52, .30, 10), (-.55, 330, 50, .42, 90), (0.0, 260, 42, .5, 190), (.75, 210, 36, .4, 270)): 
                aa = a if sg > 0 else math.pi - a; leaf(d, cx + sg * 14 * k, cy + y * k, aa, l * k, w * k, 255, b * sg)
            curl(d, cx + sg * 40 * k, cy + 330 * k, .9 if sg > 0 else math.pi - .9, 150 * k, .8, 9 * k, -sg); curl(d, cx + sg * 60 * k, cy - 250 * k, -.6 if sg > 0 else math.pi + .6, 170 * k, .85, 9 * k, sg)
            leaf(d, cx + sg * 30 * k, cy + 395 * k, 2.0 if sg > 0 else math.pi - 2.0, 180 * k, 26 * k, 255, .3 * sg)
        for i, a in enumerate(np.linspace(-math.pi, 0, 9)): leaf(d, cx, cy - 210 * k, a, (150 + 70 * math.sin(-a)) * k, 27 * k)
        d.ellipse([cx - 52 * k, cy - 262 * k, cx + 52 * k, cy - 158 * k], fill=0); d.ellipse([cx - 34 * k, cy - 244 * k, cx + 34 * k, cy - 176 * k], fill=255)
        leaf(d, cx, cy + 420 * k, -math.pi / 2, 560 * k, 34 * k); leaf(d, cx, cy + 400 * k, math.pi / 2, 150 * k, 30 * k)
    big = Image.new("L", (2 * S, 2 * S)); d = ImageDraw.Draw(big)
    for i in range(-1, 5):
        for j in range(-1, 5): motif(d, i * W + S * .25, j * W * 1.0 + (W / 2 if i % 2 else 0) + S * .25, 1.02)
    im = big.crop((S // 2, S // 2, S // 2 + S, S // 2 + S)); m = np.asarray(im.filter(ImageFilter.GaussianBlur(1.3)), float) / 255
    edge = np.clip(m - nd.gaussian_filter(m, 7, mode="wrap"), -1, 1); weave = np.sin(np.arange(S) * 2 * math.pi / 5)[None, :] * .5 + noise(S, .8, 1) * .25
    a, b = hexc("4d0f1a"), hexc("7c2a2b"); col = a + (b - a) * m[..., None] + (edge * 26 + weave * 3.0 + noise(S, 60, 2) * 2.4)[..., None]
    save("damask", np.asarray(Image.fromarray(np.clip(col, 0, 255).astype("uint8")).resize((1024, 1024), Image.LANCZOS)), normal(nd.zoom(nd.gaussian_filter(m, 3, mode="wrap") * 1.0 + weave * .02, .5, order=1, mode="wrap"), 3.2))
def print_paper(S=2048):
    base = np.ones((S, S, 3)) * hexc("b9c2ad"); st = (np.sin(np.arange(S) * 2 * math.pi * 8 / S) > .72)[None, :, None]; base = base - st * 9
    lay = Image.fromarray(base.astype("uint8")); d = ImageDraw.Draw(lay)
    for i in range(4):
        for j in range(4):
            for ox in (-S, 0, S):
                for oy in (-S, 0, S):
                    x, y = (i + .5 + (.5 if j % 2 else 0)) * S / 4 + ox, (j + .5) * S / 4 + oy
                    if not (-200 < x < S + 200 and -200 < y < S + 200): continue
                    for a, l in ((.6, 92), (2.4, 84), (4.2, 96), (5.4, 70)): leaf(d, x, y, a + (i + j) % 2 * .5, l, 15, (92, 112, 86), .2)
                    for k in range(5): a = k * 2 * math.pi / 5 + i; d.ellipse([x + 26 * math.cos(a) - 21, y + 26 * math.sin(a) - 21, x + 26 * math.cos(a) + 21, y + 26 * math.sin(a) + 21], fill=(188, 122, 110) if (i + j) % 2 else (206, 178, 122))
                    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(118, 84, 52))
    c = np.asarray(lay.resize((1024, 1024), Image.LANCZOS), float) + (noise(1024, .8, 3) * 2.5 + noise(1024, 50, 4) * 3)[..., None]; save("farmprint", c, normal(noise(1024, 1.2, 5) * .1, 1.5))
def tin(S=1024):
    y, x = np.mgrid[0:S, 0:S] / S * 2; u, v = x % 1 - .5, y % 1 - .5; r = np.hypot(u, v); a = np.arctan2(v, u); q = np.maximum(abs(u), abs(v)); h = np.zeros((S, S)); ss = lambda e0, e1, t: np.clip((t - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((t - e0) / (e1 - e0), 0, 1))
    h += ss(.5, .47, q) * .5 + ss(.44, .41, q) * .4 - ss(.39, .36, q) * .5; h += ss(.30 + .035 * np.cos(8 * a), .24 + .035 * np.cos(8 * a), r) * (.55 + .3 * np.cos(8 * a)) + ss(.09, .04, r) * .6 + np.exp(-((r - .34) / .012) ** 2) * .35
    for sx in (-1, 1):
        for sy in (-1, 1): rr = np.hypot(u - .37 * sx, v - .37 * sy); h += ss(.06, .02, rr) * .5
    save("tin", np.ones((S, S, 3)) * hexc("e4dfd2") - (nd.gaussian_filter(h, 6, mode="wrap") - h)[..., None] * 60 + (noise(S, 30, 6) * 2)[..., None], normal(nd.gaussian_filter(h, 2.2, mode="wrap"), 9))
def linenfold(S=1024):
    y, x = np.mgrid[0:S, 0:S] / S; u = (x * 2) % 1; q = np.minimum(u, 1 - u); inside = q > .1; yy = np.minimum(y, 1 - y)
    fold = .5 + .5 * np.cos((u - .5) * 2 * math.pi * 5) * np.exp(-((u - .5) / .42) ** 4); prof = .055 + .028 * np.cos((u - .5) * 2 * math.pi * 5); body = 1 / (1 + np.exp(-(yy - prof) / .004)); h = np.where(inside, -.45 + body * (.35 + .55 * fold), 0.0)
    h = nd.gaussian_filter(h, 2, mode="wrap"); w = Image.open(O.parent.parent / "source/tex/oak_veneer_01/col.jpg").convert("RGB").resize((S, S)); c = np.asarray(w, float) * np.array([.62, .53, .45]); ao = nd.gaussian_filter(h, 9, mode="wrap") - h; c = c * (1 - np.clip(ao, -.15, .5)[..., None] * 1.1)
    save("linenfold", c, normal(h, 8))
def rug(name, ground, border, ink, gold, seed, S=1536, H=1024):
    im = Image.new("RGB", (S, H), ground); d = ImageDraw.Draw(im); C = lambda c: tuple(int(v) for v in hexc(c)); g, b, k, y = C(ground[1:]), C(border[1:]), C(ink[1:]), C(gold[1:])
    for i, (m, c) in enumerate(((0, k), (14, y), (22, b), (128, y), (136, k), (152, y), (158, g))): d.rectangle([m, m, S - m, H - m], fill=c)
    def ros(x, y0, r, c1, c2, n=8):
        for j in range(n): leaf(d, x, y0, j * 2 * math.pi / n, r, r * .24, c1)
        d.ellipse([x - r * .34, y0 - r * .34, x + r * .34, y0 + r * .34], fill=c2)
    nx, ny = 13, 8
    for i in range(nx):
        x = 75 + (S - 150) * i / (nx - 1)
        for yy in (75, H - 75): ros(x, yy, 38, y if i % 2 else g, k)
    for j in range(1, ny):
        yy = 75 + (H - 150) * j / ny
        for x in (75, S - 75): ros(x, yy, 38, y if j % 2 else g, k)
    for i in range(9):
        for j in range(5):
            x, yy = 240 + (S - 480) * i / 8, 235 + (H - 470) * j / 4; ros(x, yy, 26, b, y, 6)
            for a in (.8, 2.35, 3.95, 5.5): leaf(d, x, yy, a, 58, 8, k)
    cx, cy = S / 2, H / 2
    for r, c, n in ((285, k, 16), (270, y, 16), (258, b, 16), (170, y, 12), (160, g, 12), (90, k, 8), (78, y, 8)):
        t = np.linspace(0, 2 * math.pi, 400); rr = r * (1 + .07 * np.cos(n * t)); blob(d, np.c_[cx + rr * np.cos(t) * 1.25, cy + rr * np.sin(t)], c)
    for a in np.linspace(0, 2 * math.pi, 13)[:-1]: ros(cx + 215 * 1.25 * math.cos(a), cy + 215 * math.sin(a), 30, y, k, 6)
    ros(cx, cy, 70, k, b, 8); a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), float); n1 = np.random.default_rng(seed); knot = n1.normal(0, 1, (H, S)); band = nd.gaussian_filter1d(n1.normal(0, 1, H), 3)[:, None] * 9; a += (nd.gaussian_filter(knot, .8) * 13 + band)[..., None]
    h = nd.gaussian_filter(knot, .9) * .5 + np.sin(np.arange(H) * 2 * math.pi / 4)[:, None] * .1; save(name, a * .93, normal(h, 1.2))
def bead(S=512):
    x = (np.arange(S) / S * 8) % 1; p = np.where(x < .14, -np.sqrt(np.clip(1 - ((x - .07) / .07) ** 2, 0, 1)) * .8, 0) + np.exp(-((x - .22) / .045) ** 2) * .5; h = np.tile(nd.gaussian_filter1d(p, 1, mode="wrap"), (S, 1)); save("bead", np.ones((S, S, 3)) * 236 + (np.minimum(h, 0) * 60)[..., None] + (noise(S, 14, 8) * 1.5)[..., None], normal(h, 3))
def leather(S=1024):
    p = np.random.default_rng(9).random((5200, 2)) * S; g = np.zeros((S, S)); g[p[:, 1].astype(int), p[:, 0].astype(int)] = 1; e = nd.distance_transform_edt(np.tile(1 - g, (3, 3)))[S:2 * S, S:2 * S]; h = np.clip(e / 9, 0, 1) ** 1.4 * -1; save("leathergrain", np.ones((S, S, 3)) * 200 + (h * 40 + noise(S, 40, 10) * 7)[..., None], normal(nd.gaussian_filter(h, 1, mode="wrap"), 2.2))
damask(); print_paper(); tin(); linenfold(); bead(); leather(); rug("rug_red", "#6b1c1e", "#1c2747", "#17120f", "#b9934e", 1); rug("rug_blue", "#22314a", "#7a2a24", "#14131a", "#c2a468", 2)
fs = sorted(O.glob("*_col.jpg")); sh = Image.new("RGB", (4 * 380, 2 * 380)); [sh.paste(Image.open(f).convert("RGB").resize((370, 370)), (i % 4 * 380, i // 4 * 380)) for i, f in enumerate(fs)]; import sys; sh.save(sys.argv[1]) if len(sys.argv) > 1 else 0; print([f.stem for f in fs])
