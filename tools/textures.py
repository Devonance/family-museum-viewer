"""Web-sized textures: source/tex and the drawn patterns -> assets/tex/<name>_{c,n,r}.webp, and assets/data/mats.json with every surface's mean colour (for the bounce light)."""
import json, sys, numpy as np, concurrent.futures as cf
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent)); from mats import MATS
M = Path(__file__).resolve().parent.parent; O = M / "assets/tex"; O.mkdir(exist_ok=True)
def delft(S=1024):                                          # small blue ships, tulips and houses on white tiles, as drawn by a child of 1660
    im = Image.new("RGB", (S, S), (203, 205, 198)); d = ImageDraw.Draw(im); n = 6; s = S / n; B = (52, 82, 142); rg = np.random.default_rng(3)
    for i in range(n):
        for j in range(n):
            x, y = i * s, j * s; v = int(rg.integers(-6, 7)); d.rectangle([x + 2, y + 2, x + s - 3, y + s - 3], fill=(228 + v, 229 + v, 220 + v)); c = (x + s / 2, y + s / 2); L = lambda *p, w=3: d.line([(c[0] + a * s, c[1] + b * s) for a, b in p], fill=B, width=w)
            for a in (-1, 1):
                for b in (-1, 1): L((a * .46, b * .30), (a * .38, b * .38), (a * .30, b * .46)); L((a * .44, b * .44), (a * .34, b * .34))
            k = (i * 5 + j * 3) % 4
            if k == 0: L((-.2, .1), (-.14, .18), (.14, .18), (.2, .1), (-.2, .1)); L((0, .1), (0, -.2)); d.polygon([(c[0] + a * s, c[1] + b * s) for a, b in ((.02, -.18), (.16, .06), (.02, .06))], fill=B); L((-.3, .22), (-.1, .24), (.1, .21), (.3, .24), w=2)
            elif k == 1: L((0, .22), (0, -.04)); d.polygon([(c[0] + a * s, c[1] + b * s) for a, b in ((-.09, -.04), (-.1, -.2), (-.04, -.12), (0, -.22), (.04, -.12), (.1, -.2), (.09, -.04))], fill=B); L((0, .16), (-.12, .04)); L((0, .16), (.12, .04))
            elif k == 2: L((-.16, .16), (-.16, -.02), (0, -.16), (.16, -.02), (.16, .16), (-.16, .16)); d.rectangle([c[0] - .04 * s, c[1] + .04 * s, c[0] + .04 * s, c[1] + .16 * s], fill=B); L((-.3, .18), (.3, .18), w=2)
            else: L((-.02, .2), (-.02, .02)); L((.1, .2), (.1, .02)); L((-.12, -.02), (.2, -.02), w=9); L((.18, -.02), (.24, -.14), w=6); L((-.2, .2), (.28, .2), w=2)
    im.save(O / "delft_col.jpg", quality=94); g = np.asarray(im.convert("L"), float); x = np.arange(S) % s; e = np.minimum(x, s - x); h = np.clip(np.minimum(e[None], e[:, None]) / 5, 0, 1); gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); nn = np.dstack([-gx, gy, np.ones_like(h)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); Image.fromarray(((nn * .5 + .5) * 255).astype("uint8")).save(O / "delft_nor.jpg", quality=95)
if not (O / "delft_col.jpg").exists(): delft()
def wn(n, s, seed): from scipy import ndimage as nd; g = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((n, n)), s, mode="wrap"); return (g - g.min()) / np.ptp(g)
def height(nor):                                            # height from a tiling normal map (Fourier integration)
    n = nor.astype(float) / 127.5 - 1; z = np.maximum(n[..., 2], .2); p, q = -n[..., 0] / z, n[..., 1] / z; h, w = p.shape; u, v = np.meshgrid(np.fft.fftfreq(w) * 2 * np.pi, np.fft.fftfreq(h) * 2 * np.pi); d = u * u + v * v; d[0, 0] = 1; F = (-1j * u * np.fft.fft2(p) - 1j * v * np.fft.fft2(q)) / d; F[0, 0] = 0; H = np.real(np.fft.ifft2(F)); lo, hi = np.percentile(H, [.5, 99.5]); return np.clip((H - lo) / (hi - lo + 1e-9), 0, 1)
def metal(name, S=1024, seed=1, scratch=1.0, wear=.0, under=(0, 0, 0), pits=.0, grain=0):  # worn metals and lacquers: fine scratches, finger marks, rubbed edges showing what is underneath
    from scipy import ndimage as nd; rg = np.random.default_rng(seed); sc = Image.new("L", (S * 2, S * 2)); d = ImageDraw.Draw(sc)
    for _ in range(int(900 * scratch)): x, y, a, l = *rg.random(2) * S * 2, rg.random() * 6.3, rg.exponential(90); [d.line([x + i, y + j, x + i + np.cos(a) * l, y + j + np.sin(a) * l], fill=int(rg.integers(40, 200)), width=1) for i in (0, -2 * S) for j in (0, -2 * S)]
    sc = np.asarray(sc.resize((S, S), Image.LANCZOS), float) / 255; cl, fi = wn(S, 40, seed + 1), wn(S, 3, seed + 2); g = nd.gaussian_filter(rg.standard_normal((S, S)), (.6, 26), mode="wrap") if grain else 0; g = g / (np.std(g) or 1) if grain else 0
    w = np.clip((wn(S, 14, seed + 3) * .7 + fi * .3 - (1 - wear)) * 9, 0, 1) if wear else np.zeros((S, S)); pt = np.clip((wn(S, 1.6, seed + 4) - (1 - pits)) * 9, 0, 1) if pits else np.zeros((S, S)); h = .5 + (cl - .5) * .12 - sc * .25 - w * .35 - pt * .5 + (g * .02 if grain else 0)
    c = np.ones((S, S, 3)) * 255 * (.93 + .07 * cl[..., None]) * (1 - .35 * pt[..., None]); c = c * (1 - w[..., None]) + np.array(under, float) * w[..., None]; Image.fromarray(np.clip(c, 0, 255).astype("uint8")).save(O / f"{name}_col.jpg", quality=94)
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.6, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.6; n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).astype("uint8")).save(O / f"{name}_nor.jpg", quality=95)
    ro = np.clip(.62 + (cl - .5) * .5 + sc * .35 + w * .5 + pt * .4 + (g * .03 if grain else 0), 0, 1); Image.fromarray((np.dstack([1 - .5 * pt - .2 * w, ro, 1 - w]) * 255).astype("uint8")).save(O / f"{name}_arm.jpg", quality=92); np.save(O / f"{name}_h.npy", (np.clip(h, 0, 1) * 255).astype(np.uint8))
if not (O / "enamel_h.npy").exists(): metal("enamel", seed=71, scratch=.10, pits=.05)
if not (O / "steelw_h.npy").exists(): metal("gilt", seed=11, scratch=.4, wear=.30, under=(150, 62, 40)); metal("steelw", seed=21, scratch=1.4, pits=.22, grain=1); metal("brassw", seed=31, scratch=1.1, pits=.14); metal("ironw", seed=41, scratch=.3, pits=.42); metal("lacquer", seed=51, scratch=.7, wear=.18, under=(110, 80, 60))
# a photograph of a surface has its own colour and shade. Here: how light it should be on average (0 to 255) and how much of its colour stays, so that the tint in mats.py gives the true colour
TONE = dict(velour_velvet=(205, 0), beige_wall_001=(218, 0), plastered_wall_04=(226, .1), clay_plaster=(214, .1), plaster001=(230, .3), plaster003=(226, .3), cotton_jersey=(214, 0), marble_01=(222, .35), stone_fine=(None, .8), white_planks_clean=(226, .3), wood_floor_worn=(132, .55), old_wooden_floor_02=(88, .55), herringbone_parquet=(140, .6), oak_veneer_01=(148, .62), black_walnut_veneer_01=(None, .75), dark_wooden_planks=(98, .6), rough_wood=(128, .7), woodfloor064=(118, .5), woodfloor070=(100, .55), woodfloor025=(88, .7), woodfloor014=(92, .8), planks033a=(138, .65), planks037a=(98, .75), planks023a=(118, .8), wood_planks=(124, .55), old_planks_02=(116, .8), brown_floor_tiles=(None, .7), checkered_pavement_tiles=(118, .5), red_brick_03=(None, .8), brick_wall_006=(None, .55), bricks097=(112, .9), floor_tiles_02=(150, .8), floor_tiles_04=(170, .3), tiles131=(None, .8), tiles013=(None, .7))
ROWS = dict(wood_planks=[0, 280, 512, 760, 969, 1179, 1426, 1634, 1844, 2048])          # boards whose ends all lie in one line: every row is shifted along, so that the joints are staggered (rows out of 2048)
def rows(n, im):
    if n not in ROWS: return im
    a = np.asarray(im).copy(); q = im.height / 2048; g = np.random.default_rng(3)
    for y0, y1 in zip(ROWS[n], ROWS[n][1:]): k = int(g.uniform(.08, .92) * im.width); a[round(y0 * q):round(y1 * q)] = np.roll(a[round(y0 * q):round(y1 * q)], k, 1)
    return Image.fromarray(a)
def tone(im, m, sat):
    a = np.asarray(im, float) / 255; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); l = (a @ np.array([.2126, .7152, .0722]))[..., None]; a = np.maximum(l + (a - l) * sat, 0)
    if m: v = m / 255; a *= ((v + .055) / 1.055) ** 2.4 / l.mean()
    a = np.where(a > .8, .8 + .2 * np.tanh((a - .8) / .2), a); return Image.fromarray((np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055) * 255 + .5).clip(0, 255).astype("uint8"))
BIG = {MATS[k][0] for k in MATS if k.startswith(("fl_", "cobble", "paving", "flag", "ext_brick"))} - {"tiles013", "tiles012", "tiles055"}; NEW = set(sys.argv[1:]) - {"--force"}          # name textures to make only those again
def one(t):
    drawn = t[0] == "@"; n = t.lstrip("@"); s = 2048 if t in BIG and not drawn else 1024; D = O if drawn else M / "source/tex" / n; f = lambda a: D / (f"{n}_{a}.jpg" if drawn else f"{a}.jpg"); im = rows(n, Image.open(f("col")).convert("RGB")); sz = min(s, im.width)
    if im.width > sz: im = im.resize((sz, sz * im.height // im.width), Image.LANCZOS)
    if n in TONE: im = tone(im, *TONE[n])
    a = np.asarray(im.resize((64, 64)), float) / 255; mean = (np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)).mean((0, 1)).tolist(); out = [O / f"{n}_{k}.webp" for k in "cnr"]
    if all(o.exists() for o in out) and "--force" not in sys.argv and n not in NEW: return t, mean, True
    im.save(out[0], quality=80, method=5); N = rows(n, Image.open(f("nor")).convert("RGB")).resize((1024, 1024 * im.height // im.width), Image.LANCZOS); N = np.asarray(N); hf = f("hgt")
    H = np.load(O / f"{n}_h.npy").astype(float) / 255 if (O / f"{n}_h.npy").exists() else np.asarray(rows(n, Image.open(hf).convert("L")).resize((N.shape[1], N.shape[0]), Image.LANCZOS), float) / 255 if hf.exists() else height(N); lo, hi = np.percentile(H, [.5, 99.5]); H = np.clip((H - lo) / (hi - lo + 1e-6), 0, 1)
    if H.shape != N.shape[:2]: H = np.asarray(Image.fromarray((H * 255).astype("uint8")).resize((N.shape[1], N.shape[0])), float) / 255
    Image.fromarray(np.dstack([N[..., 0], N[..., 1], (H * 255).astype("uint8")])).save(out[1], quality=88, method=5)
    if f("arm").exists(): R = rows(n, Image.open(f("arm")).convert("RGB")).resize((512, 512 * im.height // im.width), Image.LANCZOS)
    else:
        from scipy import ndimage as nd; ao = np.clip(1 - 2.2 * np.maximum(0, nd.gaussian_filter(H, 9, mode="wrap") - H), .3, 1); l = np.asarray(im.convert("L").resize((N.shape[1], N.shape[0])), float) / 255; ro = np.clip(.82 - .25 * (nd.gaussian_filter(l, 2) - l.mean()) + .12 * (1 - H), .3, 1); R = Image.fromarray((np.dstack([ao, ro, ao * 0]) * 255).astype("uint8")).resize((512, 512), Image.LANCZOS)
    R.save(out[2], quality=76, method=5); return t, mean, True
names = sorted({v[0] for v in MATS.values() if v[0] and not v[0].startswith("@rug_")})          # the carpets are made by rugs.py
with cf.ThreadPoolExecutor(10) as ex: info = {t: (m, r) for t, m, r in ex.map(one, names)}
info.update({f"@rug_{k}": (v["b"], True) for k, v in json.loads((M / "source/rugs/rugs.json").read_text()).items()}); lin = lambda h: [(lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
out = {}
for k, (t, tile, tint, rough, metal_, rel) in MATS.items(): m, r = info.get(t, ([1, 1, 1], False)); out[k] = dict(t=t.lstrip("@"), s=tile, c="#" + tint, r=rough, m=metal_, n=rel, a=int(r), b=[round(min(.9, a * b), 4) for a, b in zip(m, lin(tint))])
json.dump(out, open(M / "assets/data/mats.json", "w"), separators=(",", ":")); print(len(out), "surfaces,", len(names), "textures,", round(sum(f.stat().st_size for f in O.glob("*.webp")) / 1e6, 1), "MB")
