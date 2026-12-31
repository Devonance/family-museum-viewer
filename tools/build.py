"""Builds one room at a time from layout.json, bakes its light in Cycles and writes assets/rooms/<id>.bin.gz + <id>.png (lightmap; pack.py turns it into WebP).
blender -b --factory-startup --python tools/build.py -- [--samples 192] [--shot] room room ..."""
import sys, bpy, math, json, time, zlib, numpy as np, mathutils
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from bl import *
arg = sys.argv[sys.argv.index("--") + 1:]; opt = lambda k, d: int(arg[arg.index(k) + 1]) if k in arg else d; SAMP = opt("--samples", 192); SIZE = opt("--size", 2048); SHOT = "--shot" in arg; ROOMS = [a for i, a in enumerate(arg) if a[0] != "-" and (i == 0 or arg[i - 1] not in ("--samples", "--size"))]
L = json.load(open(M / "assets/data/layout.json", encoding="utf-8")); MATS = json.load(open(M / "assets/data/mats.json")); RM = {r["id"]: r for r in L["rooms"]}; WR, FL = L["well"], L["floor"]
OUT = M / "assets/rooms"; OUT.mkdir(exist_ok=True); (M / "source/lm").mkdir(exist_ok=True)
# ---- styles: wall, dado (height, surface, kind), trim, floor, ceiling (surface, kind), skirting and crown size, colour of the lamps, casing width
S_ = lambda w, dado, t, f, c, ck="flat", sk=.16, cr=.12, k=(1, .86, .70), cs=.12, **x: dict(w=w, dado=dado, t=t, f=f, c=c, ck=ck, sk=sk, cr=cr, k=k, cs=cs, **x)
WHITE, WARM, GAS, CAND = (1, .94, .86), (1, .87, .72), (1, .82, .62), (1, .76, .54)
ST = dict(gallery=S_("w_ivory", None, "t_white", "fl_herring", "ceil", "laylight", .18, .10, WHITE, .10), gallery2=S_("w_green", None, "t_white", "fl_herring", "ceil", "laylight", .18, .10, WHITE, .10), gallery3=S_("w_navy", None, "t_white", "fl_herring", "ceil", "laylight", .18, .10, WHITE, .10), gallery4=S_("w_teal", None, "t_white", "fl_herring", "ceil", "laylight", .18, .10, WHITE, .10),
 scarlet=S_("w_scarlet", (0.74, "t_white", "panel"), "t_white", "fl_marble", "ceil", "rotunda", .24, .22, WHITE, .16), craftsman=S_("w_ochre", (0.74, "fr_oak", "board"), "fr_oak", "fl_plank_oak", "ceil", "boxbeam", .18, .09, WARM, .14), craftsman2=S_("w_print", (0.74, "fr_oak", "board"), "fr_oak", "fl_plank_oak", "ceil", "boxbeam", .18, .09, WARM, .14), farmhouse=S_("w_warm", (0.74, "t_bead", "plain"), "t_white", "fl_pine", "ceil_tin", "flat", .15, .09, WARM, .11), farmhouse2=S_("w_rose", (0.74, "t_bead", "plain"), "t_cream", "fl_pine", "ceil_tin", "flat", .15, .09, WARM, .11),
 victorian=S_("w_damask", (0.74, "fr_walnut", "panel"), "fr_walnut", "fl_parquet", "ceil", "coffer", .26, .24, GAS, .17), victorian2=S_("w_greenpaper", (0.74, "t_oak", "panel"), "t_oak", "fl_parquet", "ceil", "coffer", .26, .24, GAS, .17), parlour=S_("w_gold", (0.74, "t_cream", "panel"), "t_cream", "fl_parquet", "ceil", "flat", .24, .22, GAS, .16), federal=S_("w_bluegrey", (0.74, "t_white", "panel"), "t_white", "fl_plank_oak", "ceil", "flat", .2, .18, GAS, .13),
 georgian=S_("w_prussian", (0.74, "t_prussian", "panel"), "t_prussian", "fl_wide", "ceil", "flat", .18, .19, CAND, .14), georgian2=S_("w_green", (0.74, "t_sage", "panel"), "t_sage", "fl_wide", "ceil", "flat", .18, .19, CAND, .14), hessian=S_("w_lime", (0.74, "t_red", "board"), "t_red", "fl_board", "ceil_lime", "beams", .14, .05, CAND, .12, bs=(.19, .2, 1.15)), tidewater=S_("w_verdigris", (0.74, "t_verdigris", "panel"), "t_verdigris", "fl_wide", "ceil", "flat", .18, .19, CAND, .14),
 firstperiod=S_("w_lime2", (0.74, "t_darkoak", "board"), "beam", "fl_old", "fl_old", "beams", .0, 0, CAND, .13, bs=(.17, .2, .62), summer=1), firstperiod2=S_("w_lime", (0.74, "t_ochre", "board"), "beam", "fl_old", "fl_old", "beams", .0, 0, CAND, .13, bs=(.17, .2, .62), summer=1), fachwerk=S_("w_lime", None, "beam", "fl_flag", "fl_old", "beams", 0, 0, CAND, .13, bs=(.17, .2, .7), timber=1), frisian=S_("w_lime2", (0.74, "delft", "tile"), "t_verdigris", "fl_diag", "fl_old", "beams", .1, 0, CAND, .12, bs=(.16, .22, .85)),
 tudor=S_("w_lime", (2.05, "t_linen", "plain"), "t_darkoak", "fl_flag", "ceil_lime", "beams", .12, .06, CAND, .16, bs=(.26, .3, 1.9), summer=1), tudor2=S_("w_ochre", (1.5, "t_darkoak", "panel"), "t_darkoak", "fl_flag", "ceil_lime", "beams", .12, .06, CAND, .16, bs=(.26, .3, 1.9), summer=1),
 library=S_("w_library", (0.74, "fr_walnut", "panel"), "fr_walnut", "fl_herring", "ceil", "coffer", .2, .2, WARM, .14), rotunda=S_("w_plum", (0.74, "t_cream", "panel"), "t_cream", "fl_marble", "ceil", "laylight", .24, .24, GAS, .15), court=S_("w_slate", (1.5, "fr_walnut", "panel"), "fr_walnut", "fl_plank_oak", "ceil_tin", "flat", .24, .22, GAS, .16), armoury=S_("ext_brown", None, "beam", "fl_flag", "fl_old", "beams", 0, 0, GAS, .16, bs=(.24, .28, 1.7)),
 kitchen=S_("w_lime2", None, "beam", "fl_flag", "fl_old", "beams", 0, 0, CAND, .13, bs=(.18, .2, .75)), counting=S_("w_ochre", (0.74, "t_black", "board"), "t_black", "fl_board", "ceil_lime", "beams", .14, 0, CAND, .12, bs=(.16, .16, 1.2)), quiet=S_("w_quiet", None, "beam", "fl_old", "ceil_lime", "flat", 0, 0, WARM, .10), ship=S_("hull", None, "beam", "fl_old", "fl_old", "beams", 0, 0, CAND, .12, bs=(.24, .22, 1.2)), meeting=S_("w_lime", (0.74, "t_ochre", "board"), "t_ochre", "fl_board", "ceil_lime", "beams", .14, .05, CAND, .13, bs=(.26, .3, 3.4)),
 greathall=S_("limestone", (2.5, "t_linen", "plain"), "t_darkoak", "fl_flag", "fl_old", "truss", .14, .1, CAND, .2), unwritten=S_("w_quiet", None, "t_darkoak", "fl_old", "ceil_lime", "flat", .12, .05, WARM, .12), garden=S_("gardenbrick", None, "limestone", "gravel", "ceil", "open", 0, 0, GAS, .16), street=S_("ext_brick", None, "ext_trim", "cobble", "ceil", "open", 0, 0, GAS, .16),
 atr0=S_("w_ivory", None, "t_white", "fl_marble", "ceil", "well", .2, .2, WHITE, .14, rail="brass"), atr1=S_("w_warm", (1.0, "fr_oak", "board"), "fr_oak", "fl_marble", "ceil", "well", .2, .16, WARM, .14, rail="iron"), atr2=S_("w_plum", (1.0, "t_cream", "panel"), "t_cream", "fl_marble", "ceil", "well", .26, .28, GAS, .17, rail="iron"), atr3=S_("w_verdigris", (1.0, "t_white", "panel"), "t_white", "fl_diag", "ceil", "well", .2, .22, CAND, .15, rail="turned"), atr4=S_("w_lime2", (1.05, "t_darkoak", "board"), "beam", "fl_flag", "fl_old", "well", 0, 0, CAND, .16, rail="timber"), atr5=S_("limestone", None, "limestone", "fl_flag", "ceil_lime", "well", .12, .12, CAND, .2, rail="stone"), dig=S_("ext_stock", None, "beam", "fl_board", "w_earth", "open", 0, 0, WARM, .16, rail="timber"))
# ---- the parts that get a lightmap: quads and flat polygons on rectangular charts
class Shell:
    def __init__(s): s.ch, s.q, s.pg = [], [], []           # charts (w, h, density); quads (o, a, b, mat, uv0, chart, rect in chart); polygons
    def chart(s, w, h, d): s.ch.append([w, h, d]); return len(s.ch) - 1
    def quad(s, o, a, b, mat, uv, c, r): s.q.append((V(*o), V(*a), V(*b), mat, uv, c, r))
    def pack(s, size):                                      # shelf packing at the largest scale that fits
        o = sorted(range(len(s.ch)), key=lambda i: -s.ch[i][1] * s.ch[i][2]); lo, hi = .05, 3.0; pad = 4
        def go(k):
            pos, x, y, row = {}, pad, pad, 0
            for i in o:
                w, h, d = s.ch[i]; pw, ph = max(3, math.ceil(w * d * k)), max(3, math.ceil(h * d * k))
                if pw + 2 * pad > size: return None
                if x + pw + pad > size: x, y, row = pad, y + row + pad * 2, 0
                if y + ph + pad > size: return None
                pos[i] = (x, y, pw, ph); x += pw + pad * 2; row = max(row, ph)
            return pos
        for _ in range(18): m = (lo + hi) / 2; lo, hi = (m, hi) if go(m) else (lo, m)
        s.k = lo; s.pos = go(lo); s.size = size
    def lm(s, c, u, v): x, y, w, h = s.pos[c]; W, H, _ = s.ch[c]; return ((x + .5 + (w - 1) * u / W) / s.size, (y + .5 + (h - 1) * v / H) / s.size)
def rects(w, h, holes, ys=()):                              # rectangle with rectangular holes -> list of rectangles
    X = sorted({0, w, *[min(w, max(0, v)) for a, b, _, _ in holes for v in (a, b)]}); Y = sorted({0, h, *ys, *[min(h, max(0, v)) for _, _, a, b in holes for v in (a, b)]}); out = []
    for y0, y1 in zip(Y, Y[1:]):
        run = None
        for x0, x1 in zip(X, X[1:]):
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; solid = not any(a < cx < b and c < cy < d for a, b, c, d in holes)
            if solid: run = (run[0], x1) if run else (x0, x1)
            if run and (not solid or x1 == X[-1]): out.append((run[0], run[1], y0, y1)); run = None
    return out
def smooth(p, k=4):                                        # a flowing line through the points (Catmull-Rom), for turned things
    p = [p[0]] + list(p) + [p[-1]]; o = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.arange(k) / k: o.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return o + [tuple(p[-1])]
def prof(kind, w, h):                                       # drawn with the outside on the left hand
    if kind == "skirt": return [(0, h), (w * .35, h - .006), (w * .55, h * .93), (w * .6, h * .86), (w, h * .8), (w, 0)] if h > .17 else [(0, h), (w * .7, h), (w, h - .012), (w, 0)]
    if kind == "crown": t = np.linspace(0, 1, 6); return [(w, 0), (w, -h * .1), (w * .93, -h * .13)] + [(w * (.93 - .55 * k), -h * (.13 + .42 * math.sin(k * math.pi / 2))) for k in t[1:]] + [(w * .38, -h * .62), (w * .3, -h * .66)] + [(w * (.3 * (1 - k) ** 1.6 + .08 * (1 - k)), -h * (.66 + .28 * k)) for k in t[1:]] + [(0, -h)]
    if kind == "rail": return [(0, h / 2), (w * .5, h / 2), (w, h * .3), (w, h * .02), (w * .6, -h * .15), (w * .45, -h * .5), (0, -h / 2)]
    if kind == "case": return [(0, 0), (0, h * .75), (w * .06, h), (w * .2, h), (w * .28, h * .7), (w * .72, h * .6), (w * .8, h * .75), (w * .94, h * .5), (w, h * .35), (w, 0)]
    if kind == "timber": return [(0, 0), (0, h * .8), (w * .06, h), (w * .94, h), (w, h * .8), (w, 0)]
    if kind == "bead": return [(0, 0), (w * .15, h), (w * .4, h * .8), (w * .7, h * .35), (w, 0)]
FRP = dict(ornate=[(0, 0), (0, .5), (.05, .66), (.13, .92), (.24, 1), (.34, .9), (.41, .66), (.5, .52), (.62, .5), (.72, .6), (.8, .66), (.87, .52), (.91, .34), (.95, .4), (.98, .3), (1, .0)], flat=[(0, 0), (0, .85), (.07, 1), (.84, 1), (.92, .82), (1, .74), (1, 0)], step=[(0, 0), (0, .55), (.27, .6), (.32, .92), (.42, 1), (.58, .96), (.64, .52), (.9, .42), (.94, .5), (1, .34), (1, 0)])
FRS = dict(gold=("ornate", "fr_gold", None), oldgold=("ornate", "fr_oldgold", None), black=("flat", "fr_black", None), oak=("step", "fr_oak", None), walnut=("step", "fr_walnut", None), walnutgold=("step", "fr_walnut", "fr_gold"), blackgold=("step", "fr_black", "fr_gold"), darkoak=("flat", "fr_darkoak", None), ebony=("step", "fr_ebony", None))
R_KIND = {r["id"]: "dig" if r["style"] == "dig" else r["kind"] for r in L["rooms"]}
class Room:
    def __init__(s, i):
        s.r = RM[i]; s.id = i; s.st = dict(ST[s.r["style"]]); s.S, s.B = Shell(), Build(); s.x0, s.z0, s.x1, s.z1 = s.r["rect"]; s.h = s.r["h"]; s.lights, s.glow, s.views, s.mv = [], [], [], []; s.face, s.pic = {}, {}; s.kind = s.r["kind"]; s.lv = s.r["lv"]
        if s.lv == 1 and s.kind == "stair" or s.id == "n0": s.st.update(ck="flat")
        if s.kind == "stair" and s.lv < 6: s.st["ck"] = "stairwell"
        s.floor(); s.ceiling()
        for k, f in enumerate(s.r["faces"]): s.wall(k, f)
        for p in s.r["parts"]: s.part(p)
        s.frames(); s.lamps(); s.bench(); s.posts(); getattr(s, "x_" + s.r["style"], lambda: None)(); getattr(s, "k_" + s.kind, lambda: None)(); s.exhibits()
    # -- flat things
    def flat(s, y, x0, z0, x1, z1, mat, holes=(), up=True, dens=38, chart=None, extra=()):  # horizontal surface with holes
        c = chart if chart is not None else s.S.chart(x1 - x0, z1 - z0, dens); w, d = x1 - x0, z1 - z0
        for u0, u1, v0, v1 in rects(w, d, [(a - x0, b - x0, e - z0, f - z0) for a, e, b, f in holes]):
            if up: s.S.quad((x0 + u0, y, z0 + v1), (u1 - u0, 0, 0), (0, 0, v0 - v1), mat, (x0 + u0, -(z0 + v1), x0 + u1, -(z0 + v0)), c, (u0, v1, u1, v0))
            else: s.S.quad((x0 + u0, y, z0 + v0), (u1 - u0, 0, 0), (0, 0, v1 - v0), mat, (x0 + u0, z0 + v0, x0 + u1, z0 + v1), c, (u0, v0, u1, v1))
        return c
    def poly(s, y, x0, z0, x1, z1, mat, circle=None, box=None, up=True, dens=38):  # square floor with a round well and the lift shaft
        c = s.S.chart(x1 - x0, z1 - z0, dens); P = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; E = [(0, 1), (1, 2), (2, 3), (3, 0)]
        for t in np.arange(x0 + 1.5, x1 - 1, 1.5):
            for q in np.arange(z0 + 1.5, z1 - 1, 1.5):
                if (not circle or math.hypot(t, q) > circle + .4) and not (box and box[0] - .3 < t < box[2] + .3 and box[1] - .3 < q < box[3] + .3): P.append((t, q))
        if circle: n = len(P); P += [(circle * math.cos(a), circle * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 97)[:-1]]; E += [(n + i, n + (i + 1) % 96) for i in range(96)]
        if box: n = len(P); P += [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]; E += [(n + i, n + (i + 1) % 4) for i in range(4)]
        v, _, f, *_ = mathutils.geometry.delaunay_2d_cdt([mathutils.Vector(p) for p in P], E, [], 0, 1e-5); v = np.array([tuple(p) for p in v]); T = []
        for t in f:
            g = v[list(t)].mean(0)
            if circle and np.hypot(*v[list(t)].T).mean() < circle + 1e-3 and np.hypot(*g) < circle: continue
            if box and box[0] < g[0] < box[2] and box[1] < g[1] < box[3]: continue
            a = v[list(t)]; o = np.cross(np.append(a[1] - a[0], 0), np.append(a[2] - a[0], 0))[2]; t = list(t) if (o < 0) == up else list(t)[::-1]; T.append(t)
        s.S.pg.append((np.stack([v[:, 0], np.full(len(v), y), v[:, 1]], 1), T, mat, np.stack([v[:, 0], -v[:, 1]], 1), c, np.stack([v[:, 0] - x0, v[:, 1] - z0], 1))); return c
    def floor(s):
        lift = L["lift"]; b = (lift["x"] - .95, lift["z"] - .95, lift["x"] + .95, lift["z"] + .95); f = s.st["f"]
        if s.kind == "atrium" and s.lv: s.poly(0, s.x0, s.z0, s.x1, s.z1, f, WR, b if s.lv < 3 else None)
        elif s.kind == "stair" and s.lv: s.flat(0, s.x0, s.z0, s.x1, s.z1, f, [(-3, -17.8, -.3, -12)])
        elif s.kind == "garden": s.garden_floor()
        elif s.kind == "street": s.street_floor()
        else: s.flat(0, s.x0, s.z0, s.x1, s.z1, f, dens=40)
        for d in s.r["doors"]:                              # the bit of floor inside each doorway
            w = d["w"] / 2; x, z = d["x"], d["z"]; a = (x - w, z - .25, x + w, z + .25) if d["ax"] == "x" else (x - .25, z - w, x + .25, z + w); s.flat(0, *a, f, dens=30)
    def ceiling(s):
        k, c, h = s.st["ck"], s.st["c"], s.h; x0, z0, x1, z1 = s.x0, s.z0, s.x1, s.z1; w, d = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; B = s.B; lift = L["lift"]
        if k == "open" or k == "truss": return
        if k == "well":
            s.poly(h, x0, z0, x1, z1, c, WR, (lift["x"] - .95, lift["z"] - .95, lift["x"] + .95, lift["z"] + .95) if s.lv < 2 else None, up=False, dens=22)
            B.lathe([(WR, h), (WR, FL)], mat=s.st["t"], seg=72, sx=1); B.lathe([(WR + .16, h), (WR + .15, h - .05), (WR + .07, h - .09), (WR + .02, h - .06), (WR, h - .02), (WR, h)][::-1], mat=s.st["t"], seg=72); 
            if s.lv < 4:
                m_ = "t_white" if s.lv != 1 else "fr_oak"; [B.lathe([(r_ - .09, h), (r_ - .075, h - .03), (r_ - .03, h - .05), (r_ + .03, h - .05), (r_ + .075, h - .03), (r_ + .09, h)], mat=m_, seg=96) for r_ in (WR + 1.1, 8.3)]
                for i in range(16): a = 2 * math.pi * (i + .5) / 16; c_, s_ = math.cos(a), math.sin(a); B.box(((WR + 1.1 + 8.3) / 2 * c_, h - .022, (WR + 1.1 + 8.3) / 2 * s_), (8.3 - WR - 1.1 - .16, .044, .13), m_, ry=-math.degrees(a), skip="tew", seg=.9)
            elif s.lv == 4:
                for i in range(16): a = 2 * math.pi * i / 16; c_, s_ = math.cos(a), math.sin(a); e_ = 8.75 / max(abs(c_), abs(s_)); B.box(((WR + .1 + e_) / 2 * c_, h - .11, (WR + .1 + e_) / 2 * s_), (e_ - WR - .1, .22, .22), "beam", ry=-math.degrees(a), skip="tew", bev=.02)
            if s.lv < 2:
                x_, z_, q_ = lift["x"], lift["z"], .95
                for o_, a_ in (((x_ - q_, h, z_ - q_), (2 * q_, 0, 0)), ((x_ + q_, h, z_ - q_), (0, 0, 2 * q_)), ((x_ + q_, h, z_ + q_), (-2 * q_, 0, 0)), ((x_ - q_, h, z_ + q_), (0, 0, -2 * q_))): B.quad(o_, a_, (0, FL - h, 0), "ceil", nu=3, nv=2)
                for o_, d_, a_ in (((x_ - q_, h, z_ - q_), (1, 0, 0), (0, 0, -1)), ((x_ + q_, h, z_ - q_), (0, 0, 1), (1, 0, 0)), ((x_ + q_, h, z_ + q_), (-1, 0, 0), (0, 0, 1)), ((x_ - q_, h, z_ + q_), (0, 0, -1), (-1, 0, 0))): B.rail(o_, d_, a_, (0, 1, 0), 2 * q_, [(.13, 0), (.12, -.03), (.02, -.05), (0, -.05), (0, 0)], "brass" if s.lv == 0 else "iron", -1, -1)
            s.lights.append(("AREA", (0, FL, 0), (0, -1, 0), 900 if s.lv == 5 else 520, (.9, .95, 1) if s.lv == 5 else WHITE, 7.5))
            return
        if k == "stairwell": s.flat(h, x0, z0, x1, z1, c, [(-3, -17.8, -.3, -12)], up=False, dens=20); return
        if k == "rotunda": s.domehall(cx, cz, h); return
        if k == "laylight":
            n = max(1, round(w / 9)); m = max(1, round(d / 9)); hs = []; gw, gd = w / n, d / m
            for i in range(n):
                for j in range(m): hs.append((x0 + gw * (i + .5) - gw * .27, z0 + gd * (j + .5) - gd * .27, x0 + gw * (i + .5) + gw * .27, z0 + gd * (j + .5) + gd * .27))
            s.flat(h, x0, z0, x1, z1, c, hs, up=False, dens=20)
            for a, b, e, f in hs:
                H = h + .55
                for o, D, l, A in (((a, h, b), (1, 0, 0), e - a, (0, 0, 1)), ((e, h, b), (0, 0, 1), f - b, (-1, 0, 0)), ((e, h, f), (-1, 0, 0), e - a, (0, 0, -1)), ((a, h, f), (0, 0, -1), f - b, (1, 0, 0))): B.quad(o, V(*D) * l, (0, .55, 0), s.st["t"], nu=max(1, int(l / .6))); B.rail((o[0], h, o[2]), D, V(*A) * -1, (0, 1, 0), l, [(0, 0), (.02, -.035), (.07, -.045), (.11, -.02), (.12, 0)][::-1], s.st["t"], -1, -1)
                B.quad((a, H, b), (e - a, 0, 0), (0, 0, f - b), "laylight", nu=1, nv=1); nx, nz = max(2, round((e - a) / .9)), max(2, round((f - b) / .9)); [B.box((a + (e - a) * i / nx, H - .04, (b + f) / 2), (.045, .07, f - b), "iron", skip="t") for i in range(1, nx)]; [B.box(((a + e) / 2, H - .04, b + (f - b) * j / nz), (e - a, .06, .04), "iron", skip="t") for j in range(1, nz)]
                s.lights.append(("AREA", ((a + e) / 2, H - .1, (b + f) / 2), (0, -1, 0), (e - a) * (f - b) * 20, (.9, .95, 1), (e - a, f - b)))
            return
        s.flat(h, x0, z0, x1, z1, c, up=False, dens=20); t = s.st["t"]
        if k in ("beams", "boxbeam"):
            bw, bh, gap = s.st.get("bs", (.16, .17, 2.2)); m = "beam" if k == "beams" else t; alongx = w <= d or s.r["style"] == "ship"; n = max(1, round((d if alongx else w) / gap))
            for i in range(1, n) if k == "boxbeam" else range(n): 
                q = (i + (.5 if k == "beams" else 0)) / n; B.box((cx, h - bh / 2, z0 + d * q) if alongx else (x0 + w * q, h - bh / 2, cz), (w, bh, bw) if alongx else (bw, bh, d), m, skip="t" + ("ew" if alongx else "ns"), bev=.012)
            if s.st.get("summer"): [B.box((cx, h - bh - .13, z0 + d * q) if not alongx else (x0 + w * q, h - bh - .13, cz), (w, .27, .3) if not alongx else (.3, .27, d), m, bev=.03) for q in ((.5,) if min(w, d) < 14 else (.33, .67))]
            if k == "boxbeam": [B.box((x0 + w * q, h - bh / 2, cz), (bw, bh * .98, d), m, skip="t", bev=.01) for q in ((.33, .67) if w > 9 else (.5,))]
        if k == "coffer":
            n, m_ = max(2, round(w / 2.6)), max(2, round(d / 2.6)); [B.box((x0 + w * i / n, h - .1, cz), (.2, .2, d), "t_white" if s.r["style"] != "library" else t, skip="tns", bev=.02) for i in range(1, n)]; [B.box((cx, h - .1, z0 + d * j / m_), (w, .199, .2), "t_white" if s.r["style"] != "library" else t, skip="tew", bev=.02) for j in range(1, m_)]
        if s.r["style"] in ("parlour", "federal", "georgian", "georgian2", "tidewater"):
            for q in ((.25, .75) if w > 15 else (.5,)): B.lathe([(.66, h), (.7, h - .02), (.76, h - .026), (.8, h - .014), (.84, h)], (x0 + w * q, 0, cz), "t_white", 48); B.lathe([(.0, h - .03), (.12, h - .05), (.2, h - .02), (.34, h - .045), (.46, h - .012), (.56, h - .03), (.62, h)], (x0 + w * q, 0, cz), "t_white", 48, 1, 1, lambda a, y: .035 * math.cos(16 * a))
        if (s.r["style"] in ("parlour", "federal", "georgian", "georgian2", "tidewater", "farmhouse", "farmhouse2") or s.r["style"][:7] == "gallery" and 0) and s.kind == "wing":   # plaster borders, clear of any partition that reaches the ceiling
            hi_ = [(min(p["a"][0], p["b"][0]) - .2, min(p["a"][1], p["b"][1]) - .2, max(p["a"][0], p["b"][0]) + .2, max(p["a"][1], p["b"][1]) + .2) for p in s.r["parts"] if p["h"] > h - .3]
            for ins, pf in ((1.0, [(0, 0), (.02, -.03), (.07, -.045), (.12, -.03), (.14, 0)]), (1.28, [(0, 0), (.012, -.016), (.035, -.016), (.047, 0)])):
                a, b, c_, d_ = x0 + ins, z0 + ins, x1 - ins, z1 - ins
                if any(p[0] < c_ and p[2] > a and p[1] < d_ and p[3] > b and not (p[0] > a and p[2] < c_ and p[1] > b and p[3] < d_) for p in hi_): continue
                for o, D, A_, l_ in (((a, h, b), (1, 0, 0), (0, 0, 1), c_ - a), ((c_, h, b), (0, 0, 1), (-1, 0, 0), d_ - b), ((c_, h, d_), (-1, 0, 0), (0, 0, -1), c_ - a), ((a, h, d_), (0, 0, -1), (1, 0, 0), d_ - b)): B.rail(o, D, A_, (0, 1, 0), l_, pf[::-1], "t_white" if t != "t_cream" else t, 1, 1, seg=1)
    def domehall(s, cx, cz, h):                              # Billie's hall: a coffered dome in her red, with a round skylight, on eight red granite columns
        B = s.B; R, Q, top = 5.0, 1.35, 4.4; tr, gi = "t_white", "gildletter"; A = sorted(set(list(np.linspace(0, 2 * math.pi, 97)) + [math.atan2(sz * (s.z1 - cz), sx * (s.x1 - cx)) % (2 * math.pi) for sx in (-1, 1) for sz in (-1, 1)])); C = "ceil"
        P, U = [], []
        for t in A: c, q = math.cos(t), math.sin(t); m = min((s.x1 - cx) / max(abs(c), 1e-6), (s.z1 - cz) / max(abs(q), 1e-6)); P.append([(cx + c * (R + (m - R) * k / 6), h, cz + q * (R + (m - R) * k / 6)) for k in range(7)]); U.append([(p[0], p[2]) for p in P[-1]])
        B.grid(P, U, C); B.lathe([(R, h + .62), (R, h - .02), (R + .16, h - .1), (R + .34, h - .02), (R + .36, h)], (cx, 0, cz), tr, 96); B.lathe([(R - .02, h + .98), (R - .3, h + .92), (R - .36, h + .84), (R - .3, h + .74), (R - .1, h + .66), (R, h + .55)], (cx, 0, cz), tr, 96); B.lathe([(R - .33, h + .865), (R - .345, h + .84), (R - .33, h + .815)], (cx, 0, cz), gi, 96)
        r0 = R - .06; T = math.acos(Q / r0); f = lambda t, o=0: ((r0 - o) * math.cos(t), h + .95 + (top - o) * math.sin(t)); n = 16; rows = [T * k / 5 for k in range(6)]
        B.lathe([f(t) for t in np.linspace(T, 0, 26)], (cx, 0, cz), "t_scarlet", 128)
        for k in range(n):                                  # ribs, narrowing as they rise
            a = 2 * math.pi * (k + .5) / n; g = []
            for t in np.linspace(0, T, 18):
                (r, y), (ri, yi) = f(t), f(t, .13); w = .15 * r / r0 + .02; e = lambda rr, yy, d: (cx + rr * math.cos(a) - d * math.sin(a), yy, cz + rr * math.sin(a) + d * math.cos(a)); g.append([e(r, y, -w), e(ri, yi, -w * .82), e(ri, yi, w * .82), e(r, y, w)])
            B.grid(g, [[(i * .3, j * .12) for j in range(4)] for i in range(18)], tr, flip=False)
        for j, t in enumerate(rows): w = .042 if j else .0; B.lathe([f(min(T, t + w + .012)), f(min(T, t + w), .125), f(max(0, t - w), .125), f(max(0, t - w - .012))], (cx, 0, cz), tr, 128)
        for j in range(5):                                  # a gilded flower in every coffer
            t = (rows[j] + rows[j + 1]) / 2; (r, y), (r2, y2) = f(t, .02), f(t, .08); k = .19 * r / r0 + .03
            for i in range(n): a = 2 * math.pi * i / n; O = V(cx + r * math.cos(a), y, cz + r * math.sin(a)); N = unit(V(-math.cos(a) * math.cos(t), -math.sin(t), -math.sin(a) * math.cos(t))); X = V(-math.sin(a), 0, math.cos(a)); Y = np.cross(N, X); B.at(O, X, Y, N); m = 12; ring = lambda q, z: [((q * k * (1 + (.28 if u % 2 else -.12))) * math.cos(u * math.pi / 6), (q * k * (1 + (.28 if u % 2 else -.12))) * math.sin(u * math.pi / 6), z) for u in range(m + 1)]; B.grid([ring(1, 0), ring(.8, .035), ring(.35, .02), ring(.25, .055), [(0, 0, .065)] * (m + 1)], [[(u * .05, v * .05) for u in range(m + 1)] for v in range(5)], gi)
        B.at(); y = f(T)[1]; B.lathe([(Q - .05, y + .5), (Q - .05, y), (Q - .1, y - .1), (Q + .02, y - .16), (Q + .2, y - .1)], (cx, 0, cz), gi, 64); q = [(cx + Q * math.cos(t), y + .5, cz + Q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 49)[:-1]]; B.add(q, [list(range(48))], [[(p[0], p[2]) for p in q]], "laylight")
        for i in range(8): a = i * math.pi / 8; B.box((cx, y + .42, cz), (2 * Q, .06, .035), "iron", ry=math.degrees(a))
        s.lights.append(("AREA", (cx, y + .3, cz), (0, -1, 0), 1150, (.95, .97, 1), (2.2, 2.2)))
        for i in range(16): a = 2 * math.pi * (i + .5) / 16; s.lights.append(("POINT", (cx + (R - .42) * math.cos(a), h + 1.12, cz + (R - .42) * math.sin(a)), None, 26, (1, .86, .66), .08))
        s.lights.append(("AREA", (cx, 2.2, cz), (0, 1, 0), 260, (1, .9, .78), (8, 7)))
        for x, z in L["rotunda"]:
            r = .3; B.box((x, .11, z), (r * 2.7, .22, r * 2.7), "bufftrim", bev=.012); B.lathe([(r * 1.3, .22), (r * 1.36, .28), (r * 1.3, .36), (r * 1.13, .4), (r * 1.1, .45), (r * 1.18, .5), (r * 1.14, .56), (r, .6)], (x, 0, z), "bufftrim", 32); B.lathe([(r * (1 - .14 * (k / 12) ** 1.6), .6 + (h - 1.2) * k / 12) for k in range(13)], (x, 0, z), "rosegranite", 36); B.lathe([(r * .86, h - .62), (r * .94, h - .6), (r * .94, h - .55), (r * .87, h - .53), (r * .9, h - .4), (r * 1.2, h - .2), (r * 1.32, h - .13)], (x, 0, z), gi, 28); B.box((x, h - .065, z), (r * 2.9, .13, r * 2.9), "bufftrim", bev=.012)
        for t, yy, sz, fo, wd in (("WILDA ANN DENHAM", 5.02, .52, "Caslon-Bold", 7.4), ("Billie  ·  1937 – 2007", 4.42, .4, "Caslon-Italic", 5.0)): B.at((0, 0, s.z1), (-1, 0, 0), (0, 1, 0), (0, 0, -1)); B.text(t, (0, yy, .012), sz, gi if wd > 6 else "goldpaint", font=fo, depth=.035, bev=.006, res=4, track=1.05, wide=wd); B.at()
        s.lights.append(("SPOT", (0, h - .3, s.z1 - 2.6), unit(V(0, -.55, 1)), 260, (1, .9, .74), 1.3)); s.bee(V(0, 5.95, s.z1 - .09), V(-1, 0, 0), V(0, 0, -1), .52, 24); B.at()
    # -- walls
    def wall(s, k, f):
        st = s.st; p, d, n, l, h = f["p"], f["d"], f["n"], f["len"], f["h"]; D, N = V(d[0], 0, d[1]), V(n[0], 0, n[1]); P = V(p[0], 0, p[1]); B = s.B; t = st["t"]; dado = st["dado"]; w = "w_feature" if s.id == "entrance" and f["side"] == "P" else st["w"]; H = [(q["u0"], q["u1"], q["y0"], q["y1"]) for q in f["holes"]]
        if s.kind == "street": return s.street_wall(k, f)
        if s.r["style"] == "greathall": h = f["h"] = 4.6
        c = s.S.chart(l, h, 54); s.face[k] = c; sty = s.r["style"]; fm = dict(gallery="ceil", gallery2="ceil", gallery3="ceil", gallery4="ceil", victorian="ceil_tin", victorian2="ceil_tin", parlour="ceil_tin", federal="ceil", library="ceil_tin", rotunda="ceil_tin", court="ceil_tin", atr0="ceil", atr1="ceil", atr2="ceil_tin", atr3="ceil", atr4="ceil_lime").get(sty) if f["side"] != "P" else None
        fy = max([h - (1.0 if s.kind in ("atrium", "stair") else .62)] + [q["y1"] + cs_ + .06 for q in f["holes"] for cs_ in (st["cs"] + (.3 if q["k"] == "door" and s.lv in (0, 2, 3) else 0),)]) if fm else 9; fy = max(fy, 5.95) if s.kind == "stair" else fy; fy = fy if fy < h - .34 else 9
        for u0, u1, y0, y1 in rects(l, h, H, ([dado[0]] if dado else []) + ([fy] if fy < 9 else [])):
            m = dado[1] if dado and y1 <= dado[0] + 1e-6 else fm if y0 >= fy - 1e-6 else w; s.S.quad(P + D * u0 + V(0, y0, 0), D * (u1 - u0), (0, y1 - y0, 0), m, (u0, y0, u1, y1), c, (u0, y0, u1, y1))
        B.at(P, D, (0, 1, 0), N); end = 0 if f["side"] == "P" else 1; doors = sorted((q["u0"], q["u1"]) for q in f["holes"] if q["y0"] < .01); cw = st["cs"]; tim = st["t"] == "beam"; fire = f.get("fire")
        def segs(y, pad=0):                                 # free lengths of wall at height y
            cut = sorted((q["u0"] - cw - pad, q["u1"] + cw + pad) for q in f["holes"] if q["y0"] - (.1 if q["k"] == "win" else 0) < y < q["y1"] + cw); cut += [(fire["u"] - fire["w"] / 2 - .02, fire["u"] + fire["w"] / 2 + .02)] if fire else []; cut += [(q["u"] - q["w"] / 2, q["u"] + q["w"] / 2) for q in f.get("cases", []) if y < 2.7]; x, o = 0, []
            for a, b in sorted(cut): o += [(x, a)] if a > x + .04 else []; x = max(x, b)
            return o + ([(x, l)] if l > x + .04 else [])
        X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
        if st["sk"]: [B.rail((a, 0, 0), X, Z, Y, b - a, prof("skirt", .022 if st["sk"] < .2 else .034, st["sk"]), t if t != "limestone" else "limestone", end if a == 0 else 0, end if b == l else 0) for a, b in segs(.05)]
        if st["cr"] and f["side"] != "P" and s.kind != "garden": B.rail((0, h, 0), X, Z, Y, l, prof("crown", st["cr"], st["cr"]), t if s.r["style"] not in ("victorian", "victorian2", "rotunda", "atr2") else "t_white", 1, 1)
        if fy < 9: B.rail((0, fy, 0), X, Z, Y, l, prof("rail", .04, .075), t if t != "beam" else "beam", 1, 1, seg=.8)
        if st["cr"] >= .18 and f["side"] != "P" and s.kind != "garden" and s.lv in (2, 3): m_ = t if sty not in ("victorian", "victorian2", "rotunda", "atr2") else "t_white"; n_ = int((l - .3) / .19); [B.box((l / 2 + (i - (n_ - 1) / 2) * .19, h - st["cr"] - .035, .022), (.095, .07, .044), m_, skip="nt", seg=2) for i in range(n_)]
        if (s.kind in ("atrium", "stair") and s.lv < 4 or s.id == "entrance") and f["side"] != "P":   # tall plaster panels on the great bare walls
            lo = (dado[0] if dado else st["sk"]) + .22; mid = FL / 2 if s.kind == "stair" else 9; hi = min(fy if fy < 9 else h - st["cr"], 9) - .2; zones = [(lo, min(hi, mid - .42))] + ([(mid + 1.12, hi)] if s.kind == "stair" else [])
            if s.kind == "stair" and f["side"] != "N": a_, b_ = (0, l) if f["side"] == "S" else (2.98, l) if f["side"] == "E" else (0, l - 2.98); B.rail((a_, mid, 0), X, Z, Y, b_ - a_, prof("rail", .05, .1), t, 1 if a_ == 0 else 0, 1 if b_ == l else 0, seg=.8)
            for y0, y1 in zones:
                if f["side"] == "N" and s.kind == "stair": continue
                cut = sorted((q["u0"] - cw - .06, q["u1"] + cw + .06) for q in f["holes"] if q["y1"] + cw + .3 > y0); x, free = 0, []
                for a, b in cut + [(l, l)]: free += [(x, a)] if a > x + .7 else []; x = max(x, b)
                if s.kind == "stair" and y0 < mid: free = [(max(a, 2.98), b) if f["side"] == "E" else (a, min(b, l - 2.98)) if f["side"] == "W" else (a, b) for a, b in free]
                for a, b in free:
                    q = 1 if f["side"] == "N" else max(1, round((b - a) / 2.3)); W = (b - a - .2) / q
                    for i in range(q): s.ring(a + .2 + W * i, y0, W - .2, y1 - y0, .05, .022, t if sty != "atr1" else "fr_oak"); s.ring(a + .3 + W * i, y0 + .1, W - .4, y1 - y0 - .2, .018, .01, t if sty != "atr1" else "fr_oak")
        if dado:
            y = dado[0]
            for a, b in segs(y): B.rail((a, y, 0), X, Z, Y, b - a, prof("rail", .035, .07), t if dado[2] != "tile" else "t_verdigris", end if a == 0 else 0, end if b == l else 0)
            for a, b in segs(y / 2):
                if dado[2] == "panel":
                    q = max(1, round((b - a) / .72)); g = .09; W = (b - a - g) / q; lo, hi = max(st["sk"], .1) + .07, y - .11
                    
                    for i in range(q):
                        h_ = min([hi] + [w_["y0"] - .24 for w_ in f["holes"] if w_["k"] != "door" and w_["u0"] - .18 < a + g + W * (i + 1) and a + W * i < w_["u1"] + .18])
                        if h_ - lo > .14: s.ring(a + g + W * i, lo, W - g, h_ - lo, .035, .016, dado[1])
                if dado[2] == "plain" and s.lv == 5: tl = f.get("title"); c_ = [(tl["u"] - tl["w"] / 2 - .02, tl["u"] + tl["w"] / 2 + .02)] if tl else []; [B.box(((x + y_) / 2, 1.25, .012), (y_ - x, .2, .024), "t_darkoak", skip="n", bev=.006) for x, y_ in ([(a, min(b, c_[0][0])), (max(a, c_[0][1]), b)] if c_ else [(a, b)]) if y_ - x > .05]
                if dado[2] == "board" and b - a > .3: q = max(1, round((b - a) / .42)); [(lambda x: (lambda tp, lo_: B.box((x, (tp + lo_) / 2, .009), (.05, tp - lo_, .018), dado[1], seg=.22, skip="n") if tp - lo_ > .06 else None)(*(lambda v: (v - .066 if v == y else v, max(st["sk"], .02)))(min([y] + [w_["y0"] - .16 for w_ in f["holes"] if w_["k"] != "door" and w_["u0"] - .16 < x < w_["u1"] + .16]))))(a + (b - a) * i / q) for i in range(q + 1)]
        if sty == "atr4" and (s.kind == "atrium" and f["side"] != "N" or s.kind == "stair" and f["side"] in "EWS"):
            a_, b_ = (0, l) if s.kind == "atrium" or f["side"] == "S" else (2.98, l) if f["side"] == "E" else (0, l - 2.98); y0_ = dado[0] + .035; n_ = max(2, round((b_ - a_) / 2.05)); zz = 3.45; tops = fy - .04
            for i in range(n_ + 1):
                u = a_ + .1 + (b_ - a_ - .2) * i / n_
                if any(q["u0"] - cw - .12 < u < q["u1"] + cw + .12 for q in f["holes"]): yb_ = max(q["y1"] for q in f["holes"] if q["u0"] - cw - .12 < u < q["u1"] + cw + .12) + cw + .32
                else: yb_ = y0_
                if tops - yb_ > .3: B.box((u, (yb_ + tops) / 2, .016), (.19, tops - yb_, .032), "beam", skip="n", bev=.008)
            B.box(((a_ + b_) / 2, 3.72 if s.kind == "atrium" else zz, .014), (b_ - a_, .17, .028), "beam", skip="n", bev=.008)
        if sty == "atr5" and f["side"] != "P":              # a blind arcade in cut stone on the rough walls
            a_, b_ = (0, l) if s.kind == "atrium" or f["side"] in "SN" else (2.98, l) if f["side"] == "E" else (0, l - 2.98); n_ = round((b_ - a_) / 2.2); w_ = (b_ - a_ - .4) / n_; y_ = 3.86; tr = "stonetrim"; ysp = 4.4; R2 = w_ * .72
            if s.kind == "stair" and f["side"] == "N": n_ = 0
            else: B.rail((a_, y_, 0), X, Z, Y, b_ - a_, [(0, .1), (.1, .07), (.13, .0), (.06, -.05), (.03, -.1), (0, -.12)], tr, 1 if a_ == 0 else 0, 1 if b_ == l else 0, seg=.8)
            for i in range(n_ + 1 if n_ else 0):
                u = a_ + .2 + w_ * i; B.lathe([(.1, y_ + .1), (.1, y_ + .16), (.07, y_ + .2), (.06, ysp - .16), (.075, ysp - .13), (.07, ysp - .1), (.12, ysp), (.12, ysp + .03)], (u, 0, .05), tr, 14)
                if i < n_:                                  # two arcs that meet in a point
                    for e in (-1, 1):
                        c_ = u + w_ / 2 + e * (w_ / 2 - R2) * -1; th = math.acos((R2 - w_ / 2) / R2); pts = [(u + w_ / 2 - e * (R2 - w_ / 2) + e * R2 * math.cos(k), ysp + .03 + R2 * math.sin(k), .05) for k in np.linspace(0, th, 11)]; B.tube(pts, .06, tr, 8)
                    B.ball((u + w_ / 2, ysp + .1 + math.sqrt(max(0, R2 ** 2 - (R2 - w_ / 2) ** 2)), .06), .085, tr, 10, 8)
            for u in (.14, l - .14):
                if s.kind == "atrium" or f["side"] == "S": B.box((u, y_ / 2, .06), (.3, y_, .12), tr, skip="n", bev=.02, seg=.8)
        if st.get("timber"):                                # half-timbering on the walls
            for a, b in segs(1.5):
                q = max(1, round((b - a) / 1.35)); tl = f.get("title"); [B.box((u_, h_ / 2, .011), (.17, h_, .022), "beam", skip="n", bev=.008) for u_, h_ in ((u, 1.1 if tl and abs(u - tl["u"]) < tl["w"] / 2 + .15 else h) for u in (a + (b - a) * i / q for i in range(q + 1)))]
            [B.box((l / 2, yy, .013), (l, .17, .026), "beam", skip="n", bev=.008) for yy in (h - .09,)]; [B.box(((a + b) / 2, .95, .012), (b - a, .15, .024), "beam", skip="n", bev=.008) for a, b in segs(.95)]
        for q in f["holes"]:
            u0, u1, y0, y1 = q["u0"], q["u1"], q["y0"], q["y1"]; W, Hh = u1 - u0, y1 - y0
            if q["k"] == "door":
                B.box((u0 + W / 2, .004, -.125), (W, .018, .252), "fr_darkoak" if t not in ("limestone",) else "limestone", skip="b"); dp = .25; lin = t if t != "limestone" else "limestone"; [B.quad(*a, lin, nv=6) for a in (((u0, 0, 0), (0, 0, -dp), (0, y1, 0)), ((u1, 0, -dp), (0, 0, dp), (0, y1, 0)))]; B.quad((u0, y1, 0), (0, 0, -dp), (W, 0, 0), lin, nv=4); pr = prof("timber" if tim else "case", cw, .045 if tim else .03)
                B.rail((u0 - cw, 0, 0), Y, X, Z, y1 + cw, pr, t, 0, 1); B.rail((u1 + cw, 0, 0), Y, (-1, 0, 0), Z, y1 + cw, pr, t, 0, 1); B.rail((u0 - cw, y1 + cw, 0), X, (0, -1, 0), Z, W + 2 * cw, pr, t, 1, 1)
                if s.lv in (0, 2, 3) and not tim and s.kind != "garden": B.box((u0 + W / 2, y1 + cw + .07, .028), (W + 2 * cw + .02, .14, .056), t, skip="n"); B.rail((u0 - cw - .05, y1 + cw + .22, 0), X, Z, Y, W + 2 * cw + .1, prof("crown", .1, .09), t, caps=True)
                if W < 5 and s.kind != "dig" and s.lv < 6 and R_KIND[q["to"]] != "dig": s.door(P, D, N, u0, u1, y1, q["to"])
                if q["to"] != "street": o = P + D * (u0 + W / 2) - N * .3 + V(0, y1 / 2, 0); s.lights.append(("AREA", o, N, W * y1 * 7, s.st["k"], (W, y1)))
            else: s.window(q, P, D, N, cw, t, tim)
        if fire: s.fireplace(f, fire)
        for q in f.get("cases", []): s.case(q)
        B.at()
        if f["side"] == "P" and not k % 2 == 0: pass
    def ring(s, x, y, w, h, r, d, mat, b0=0):               # a raised moulding round a panel (local wall axes)
        P = prof("bead", r, d); B = s.B
        for O, D, A, l in (((x, y + h, b0), (1, 0, 0), (0, -1, 0), w), ((x + w, y + h, b0), (0, -1, 0), (-1, 0, 0), h), ((x + w, y, b0), (-1, 0, 0), (0, 1, 0), w), ((x, y, b0), (0, 1, 0), (1, 0, 0), h)): B.rail(O, D, A, (0, 0, 1), l, P, mat, 1, 1, seg=.8)
    def window(s, q, P, D, N, cw, t, tim):
        B = s.B; u0, u1, y0, y1 = q["u0"], q["u1"], q["y0"], q["y1"]; W, H = u1 - u0, y1 - y0; dp = .24 if s.st["w"] not in ("limestone", "w_lime2", "w_quiet") else .24; lin = t if t not in ("beam",) else "fr_darkoak"
        B.quad((u0, y0, 0), (0, 0, -dp), (0, H, 0), lin, nv=3); B.quad((u1, y0, -dp), (0, 0, dp), (0, H, 0), lin, nv=3); B.quad((u0, y1, 0), (0, 0, -dp), (W, 0, 0), lin, nv=max(2, int(W / .5))); B.quad((u0, y0, -dp), (0, 0, dp), (W, 0, 0), lin, nv=max(2, int(W / .5)))
        pr = prof("timber" if tim else "case", cw, .045 if tim else .03); X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); B.rail((u0 - cw, y0, 0), Y, X, Z, H + cw, pr, t, 0, 1); B.rail((u1 + cw, y0, 0), Y, (-1, 0, 0), Z, H + cw, pr, t, 0, 1); B.rail((u0 - cw, y1 + cw, 0), X, (0, -1, 0), Z, W + 2 * cw, pr, t, 1, 1); B.box((u0 + W / 2, y0 - .025, .035), (W + 2 * cw + .06, .05, .11), t, bev=.008)
        fr = t if t not in ("limestone", "beam") else "fr_darkoak"; z = -dp + .05; big = W > 5; n = max(2, round(W / (1.15 if big else .5))) if s.lv < 3 or big else max(2, round(W / .3)); post = .07 if big else .028
        for a in ((u0 + .025, .05, y0 + H / 2, H), (u1 - .025, .05, y0 + H / 2, H)): B.box((a[0], a[2], z), (a[1], a[3], .06), fr, skip="n")
        for y in (y0 + .025, y1 - .025): B.box((u0 + W / 2, y, z), (W, .05, .06), fr, skip="n")
        if big:                                             # the lookout: posts, and small panes only in the upper lights
            for i in range(1, n): B.box((u0 + W * i / n, y0 + H / 2, z), (post, H, .09), fr, skip="n", bev=.01)
            if s.lv: B.box((u0 + W / 2, y0 + H * .74, z), (W, .055, .08), fr, skip="n", bev=.008)
            if s.lv > 1: [B.box((u0 + W * (i + .5) / n, y0 + H * .87, z + .005), (.02, H * .26, .03), fr if s.lv < 4 else "lead", skip="n") for i in range(n)]
        elif s.lv >= 4:                                     # leaded diamonds
            B.box((u0 + W / 2, y0 + H / 2, z), (.07, H, .07), fr, skip="n", bev=.01); a = .105; b = .15
            for sg in (1, -1):
                for k in range(-int(W / a) - 2, int((W + H * a / b) / a) + 2):
                    pts = []                                # clip one slanting lead to the opening
                    for yy in np.linspace(0, H, 2): pts.append((k * a + (yy * a / b if sg > 0 else (H - yy) * a / b) - H * a / b * 0, yy))
                    (xa, ya), (xb, yb) = pts; f = lambda t: (xa + (xb - xa) * t, ya + (yb - ya) * t); t0, t1 = sorted(((0 - xa) / (xb - xa), (W - xa) / (xb - xa))); t0, t1 = max(0, t0), min(1, t1)
                    if t1 - t0 > .02: pa, pb = f(t0), f(t1); B.tube([(u0 + pa[0], y0 + pa[1], z), (u0 + pb[0], y0 + pb[1], z)], .0045, "lead", 4)
        else:
            m = max(2, round(H / (.42 if s.lv > 1 else H / 2 * .999))); [B.box((u0 + W * i / n, y0 + H / 2, z), (post, H, .04), fr, skip="n") for i in range(1, n)]; [B.box((u0 + W / 2, y0 + H * j / m, z + (.012 if j == m // 2 else 0)), (W, .06 if j == m // 2 else post, .045), fr, skip="n") for j in range(1, m)]
        o = P + D * (u0 + W / 2) - N * (dp - .01) + V(0, y0 + H / 2, 0); s.views.append(dict(o=[round(float(v), 4) for v in o], n=[round(float(N[0]), 3), round(float(N[2]), 3)], w=round(W, 3), h=round(H, 3), v=q["to"])); dusk = q["to"] == "city"; s.lights.append(("AREA", o + N * .03, N, W * H * (10 if dusk else 42), (.55, .66, 1) if dusk else (.93, .96, 1), (W, H)))
    def fireplace(s, f, q):                                 # chimney breast in front of the wall, in wall axes
        B = s.B; u, w = q["u"], q["w"]; h = f["h"]; big = s.lv >= 4 or s.id == "kitchen3"; dp = .38; ow, oh = w * (.72 if big else .5), 1.5 if big else .86 if s.lv > 1 else .74; m = "stonefire" if s.lv >= 4 else "firebrick"; t = s.st["t"]; X0, X1 = u - w / 2, u + w / 2; o0, o1 = u - ow / 2, u + ow / 2; body = m if big or s.lv == 1 else s.st["w"]
        for a, b in ((X0, o0), (o1, X1)): B.box(((a + b) / 2, (oh + .3) / 2, dp / 2), (b - a, oh + .3, dp), m if big or s.lv < 3 else "marble", seg=.3, skip="n")
        B.box((u, oh + (.3 if not big else .17), dp / 2), (ow, .0 + (.6 if not big else .34), dp), "beam" if big else (m if s.lv < 3 else "marble"), seg=.3, skip="n") if big else B.box((u, oh + .15, dp / 2), (ow, .3, dp), m if s.lv < 3 else "marble", seg=.3, skip="n")
        top = oh + (.34 if big else .3); B.box((u, (top + h) / 2, dp / 2 - .02), (w - .04, h - top, dp - .04), body, seg=.4, skip="n" + "b"); B.box((u, top + .04, dp / 2 + .06), (w + .16, .08, dp + .16), "beam" if big else t if t != "limestone" else "limestone", bev=.015)
        for a, b, z in ((o0, 1, 0), (o1, -1, 0)): B.quad((a, 0, .012 if b > 0 else dp), (0, 0, (dp - .012) * b), (0, oh, 0), "firesoot", nv=4)
        B.quad((o0, 0, .014), (ow, 0, 0), (0, oh, 0), "firesoot", nu=5, nv=4); B.box((u, .025, dp / 2 + .28), (w + .1, .05, dp + .56), "hearthstone" if s.lv >= 4 else "firebrick", bev=.01)
        for i, (dx, y, zz, r, a) in enumerate(((-.16, .14, .16, .055, 4), (.13, .13, .2, .06, -6), (0, .24, .17, .05, 9), (-.05, .12, .28, .045, -3))): k = ow * .32; B.tube([(u + dx - k, y, zz + a * .004), (u + dx + k, y + a * .003, zz - a * .004)], r, "log", 9)
        [B.box((u + sx * ow * .27, .13, .2), (.025, .16, .3), "iron") for sx in (-1, 1)]; P = V(f["p"][0], 0, f["p"][1]) + V(f["d"][0], 0, f["d"][1]) * u + V(f["n"][0], 0, f["n"][1]) * .2; s.glow.append(dict(k="fire", o=[round(float(P[0]), 3), .2, round(float(P[2]), 3)], n=f["n"], w=round(ow * .6, 2), h=round(oh * .55, 2))); s.lights.append(("POINT", P + V(f["n"][0], 0, f["n"][1]) * .18 + V(0, .38, 0), None, 55 if big else 34, (1, .5, .2), .12))
        if not big and s.lv: s.r.setdefault("mantel", []).append((float(P[0] + f["n"][0] * .02), top + .08, float(P[2] + f["n"][1] * .02), f["n"]))
    def case(s, q):                                         # bookcase with its books
        B = s.B; u, w = q["u"], q["w"]; H, dp = 2.6, .34; m = "fr_walnut"; rg = np.random.default_rng(zlib.crc32(f"{s.id}{u:.2f}".encode())); B.box((u, H + .05, dp / 2), (w + .08, .1, dp + .06), m, bev=.02); B.box((u, .06, dp / 2), (w, .12, dp), m); B.quad((u - w / 2, 0, .012), (w, 0, 0), (0, H, 0), m, nu=5, nv=4); bays = 3
        for i in range(bays + 1): B.box((u - w / 2 + w * i / bays, H / 2, dp / 2), (.045, H, dp), m, skip="n")
        for j in range(7): B.box((u, .12 + (H - .12) * j / 6.0 - (.0 if j else 0), dp / 2), (w, .03, dp - .02), m, skip="n")
        C = ["leather", "wool_red", "wool_navy", "t_sage", "wool_brown", "t_black", "leather", "wool_olive", "leather", "fr_oldgold"]
        for i in range(bays):
            for j in range(6):
                x, e = u - w / 2 + w * i / bays + .035, u - w / 2 + w * (i + 1) / bays - .035; y = .135 + (H - .12) * j / 6
                while x < e - .05:
                    if rg.random() < .035: x += rg.uniform(.05, .22); continue
                    c = C[int(rg.integers(len(C) - 1))]; 
                    for _ in range(int(rg.integers(1, 6))):
                        bw, bh, bd = rg.uniform(.022, .055), rg.uniform(.2, .32), rg.uniform(.17, .24)
                        if x + bw > e: break
                        B.box((x + bw / 2, y + bh / 2, bd / 2 + .03), (bw - .002, bh, bd), c, seg=2, skip="nb"); x += bw
    def part(s, p):                                         # caps of a free-standing panel
        (ax, az), (bx, bz), t, h = p["a"], p["b"], p["t"], p["h"]; l = math.hypot(bx - ax, bz - az); m = s.st["t"] if s.st["t"] != "limestone" else "t_darkoak"; a = math.degrees(math.atan2(-(bz - az), bx - ax)); s.B.turn((ax + bx) / 2, (az + bz) / 2, a); s.B.box((0, h + .02, 0), (l + .06, .04, t * 2 + .06), m, bev=.008); [s.B.box((sg * (l / 2 + .015), h / 2, 0), (.03, h, t * 2 + .02), m, skip="b") for sg in (-1, 1)]; s.B.at()
    # -- pictures: the frame is geometry, the picture only a place in the lightmap
    def frames(s):
        B = s.B; up = 0
        for q in s.r["hang"]:
            w, h, t = q["w"], q["h"], q["t"]; X, Y, Z = q["x"], q["y"], q["z"]; n = V(q["n"][0], 0, q["n"][1]); d = V(*[s.r["faces"][q["f"]]["d"][0], 0, s.r["faces"][q["f"]]["d"][1]]); da = s.r.get("dado"); pro = .058 if da and Y - h / 2 - .07 < da + .04 and Y + h / 2 + .07 > da - .07 else 0; pro = max(pro, .115 if s.id == "ship4" else .032 if s.st.get("timber") or da and s.lv == 5 or s.kind == "stair" else 0); X, Y, Z = V(X, Y, Z) + n * pro; B.at((X, Y, Z), d, (0, 1, 0), n); B.box((0, 0, -pro / 2 + .001), (w + .03, h + .03, pro), "fr_darkoak", skip="n") if pro else None; big = q["big"]; k = q["st"]
            if t == "story": fw, dp, (pf, m, m2) = (.016, .018, ("flat", "fr_black" if s.lv < 3 else "fr_darkoak", None))
            elif t in ("future", "board"): fw, dp, (pf, m, m2) = .06, .05, ("flat", "crate" if t == "future" else s.st["t"] if s.st["t"] != "limestone" else "fr_darkoak", None)
            else: fw, dp, (pf, m, m2) = (.062 if big else .036), (.042 if big else .028), FRS[k]; fw *= 1.25 if pf == "ornate" and big else 1
            P = [(a * fw, b * dp) for a, b in FRP[pf]]; g = .003; W, H = w + 2 * fw - 2 * g, h + 2 * fw - 2 * g; cut = next((i for i, (a, _) in enumerate(FRP[pf]) if a > .6), 0) if m2 else 0
            for O, D, A, l in (((-W / 2, H / 2, 0), (1, 0, 0), (0, -1, 0), W), ((W / 2, H / 2, 0), (0, -1, 0), (-1, 0, 0), H), ((W / 2, -H / 2, 0), (-1, 0, 0), (0, 1, 0), W), ((-W / 2, -H / 2, 0), (0, 1, 0), (1, 0, 0), H)):
                if cut: B.rail(O, D, A, (0, 0, 1), l, P[: cut + 1], m, 1, 1, seg=.45); B.rail(O, D, A, (0, 0, 1), l, P[cut:], m2, 1, 1, seg=.45)
                else: B.rail(O, D, A, (0, 0, 1), l, P, m, 1, 1, seg=.45)
            c = s.S.chart(w, h, 40 if big else 34); o = V(X, Y, Z) - d * w / 2 - V(0, h / 2, 0) + n * dp * .3; s.S.quad(o, d * w, (0, h, 0), "~pic", (0, 0, 1, 1), c, (0, 0, w, h)); s.pic[q["id"]] = c; q["b"] = round(dp * .3 + pro, 4)
        B.at()
    def lamps(s):
        B = s.B; k = s.st["k"]; hw = min(s.h - .06, 3.35) if s.st["ck"] not in ("truss",) else 3.5; bw = s.st.get("bs", (0, .0))[1]; hw = min(hw, s.h - .1 - bw * .6) if bw else hw; tr = "brass" if s.lv in (0, 2) else "iron"
        if s.kind in ("atrium", "stair"): hw = 3.5 if s.kind == "atrium" else hw
        def head(o, aim, W, a): s.lights.append(("SPOT", o + aim * .08, aim, W, k, a)); B.tube([o - aim * .1, o - aim * .09, o + aim * .05, o + aim * .07], [.026, .034, .036, .041], tr, 12); s.disc(o + aim * .0725, aim, .034, "lamp")
        for q in L.get("exhibits", []):                     # every period piece stands in a pool of light of its own
            if q["room"] != s.id or q["k"] != "piece" or s.kind in ("garden", "street"): continue          # the sun is lamp enough in the open
            t = math.radians(q["a"]); hp = L["pieces"].get(q["m"], {}).get("h", 1.4); y = min(s.h - bw - .14, 3.3); y = max(y, min(hp + .5, s.h - bw - .1)); F_ = V(math.sin(t), 0, math.cos(t)); o = V(q["x"], y, q["z"]) + F_ * 1.15; c = V(q["x"], hp * .62, q["z"]); d_ = float(np.linalg.norm(c - o)); head(o, unit(c - o), 105 * (d_ / 2) ** 2, 2 * math.atan((max(.45, hp * .42) + .12) / d_)); top = 4.6 + (8.75 - abs(float(o[0]))) * .434 if s.r["style"] == "greathall" else s.h - (bw if s.st["ck"] not in ("coffer",) else 0)
            if s.kind not in ("atrium", "stair", "garden", "street"): B.tube([o, o + V(0, .05, 0), V(o[0], top, o[2])], .008, tr, 6); B.lathe([(.05, top - .02), (.05, top)][::1], (o[0], 0, o[2]), tr, 14); B.lathe([(.001, top - .021), (.05, top - .02)], (o[0], 0, o[2]), tr, 14)
        G = {}
        if s.kind not in ("atrium", "stair"):
            for q in s.r["lamps"]:
                if s.id == "mark0" and q["z"] > 57 and q["n"][1] < 0: continue       # nothing may hang in front of the dedication
                n = V(q["n"][0], 0, q["n"][1]); G.setdefault((round(float(n[0]), 2), round(float(n[2]), 2), round(float(q["x"] * n[0] + q["z"] * n[2]), 1)), []).append(q)
        for (nx, nz, c_), Q in G.items():
            n = V(nx, 0, nz); T = V(-nz, 0, nx); t_ = lambda q: float(q["x"] * T[0] + q["z"] * T[2]); Q.sort(key=t_); runs = [[Q[0]]]
            for q in Q[1:]: runs[-1].append(q) if t_(q) - t_(runs[-1][-1]) < 2.7 else runs.append([q])
            if s.id == "mark0":
                for q in Q:
                    w_ = n * (c_ - 1.25) + T * t_(q); m = max(1, round(q["w"] / 1.5))
                    for i in range(m): d_ = T * ((i - (m - 1) / 2) * q["w"] / m); o = w_ + n * .66 + V(0, 2.92, 0) + d_; head(o, unit(V(0, 1.5 - 2.92, 0) - n * .62), 74, 1.75); B.tube([w_ + d_ + V(0, *p_[:1], 0) + n * p_[1] for p_ in smooth([(2.72, .0), (2.74, .12), (2.95, .3), (3.1, .5), (3.02, .64), (2.95, .66)], 4)], .011, tr, 7); B.at(w_ + d_ + V(0, 2.72, 0), T, (0, 1, 0), n); B.ball((0, 0, .004), (.045, .06, .02), tr, 14, 6); B.at()
                continue
            for r_ in runs:
                a, b = t_(r_[0]), t_(r_[-1]); m = max(1, math.ceil((b - a) / 1.75 + .01)); hs = [(a + (b - a) * (i + .5) / m) for i in range(m)] if len(r_) > 1 else [a]; low = s.h - bw - hw < .4; y = (s.h - bw - .02 if bw else s.h - .02) if low else hw + .09; e = .22; pt = lambda t, y_: n * c_ + T * t + V(0, y_, 0)
                if s.r["style"] == "greathall": low = False
                c = pt((a + b) / 2, y); B.box(c, (b - a + 2 * e, .03, .036), tr, ry=math.degrees(math.atan2(-T[2], T[0])), seg=.8, bev=.004)
                if not low: [B.tube([pt(t, y), pt(t, 4.6 + (8.75 - abs(float(pt(t, 0)[0]))) * .434 if s.r["style"] == "greathall" else s.h - bw)], .006, tr, 6) for t in ([a - e + .08, b + e - .08] if b - a < 3.4 else [a - e + .08 + (b - a + 2 * e - .16) * i / max(2, round((b - a) / 2.6)) for i in range(max(2, round((b - a) / 2.6)) + 1)])]
                for t in hs: near = [q for q in r_ if abs(t_(q) - t) < (b - a) / m / 2 + .01] or r_; o = pt(t, y - .1); aim = unit(-n * 1.27 + V(0, 1.5 - o[1], 0)); head(o, aim, 165 * min(2.1, max(1, sum(q["w"] for q in near) / 1.5)) * ((o[1]) / 3.0) ** 2, 1.45); B.tube([pt(t, y), o], .009, tr, 6)
        for q in s.r["lamps"] if s.kind in ("atrium", "stair") else []:
            y = hw + (q["up"] - .35 if q["up"] else 0); n = V(q["n"][0], 0, q["n"][1]); o = V(q["x"], y, q["z"]); aim = unit(-n * 1.27 + V(0, 1.5 + q["up"] - y, 0)); s.lights.append(("SPOT", o + aim * .08, aim, (150 if q["w"] < 1.3 else 185) * ((y - q["up"]) / 3.0) ** 2, k, 1.2)); a = o - aim * .1; b = o + aim * .07; B.tube([a, b], .04, tr, 10); s.disc(b + aim * .002, aim, .034, "lamp"); top = s.h if s.st["ck"] != "truss" else y + .6; B.tube([o - aim * .06, (o[0], y + .07, o[2])], .008, tr, 5); B.tube([(o[0], y + .06, o[2]), (o[0], min(top, y + 2.4), o[2])], .008, tr, 5) if top - y > .12 else None
    def disc(s, c, n, r, mat): a = unit(np.cross(n, V(.3, 1, .2))); b = np.cross(n, a); s.B.add([c + (a * math.cos(t) + b * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, 11)[:-1]], [list(range(10))], [[(0, 0)] * 10], mat)
    # -- benches, listening posts
    def bench(s):
        for q in L["benches"]:
            if q["room"] != s.id: continue
            B = s.B.turn(q["x"], q["z"], q["a"], q["y"]); l, k = q["len"], q["kind"]; X = l / 2
            if k in ("leather", "velvet", "silk"):
                m = k; w = .52; leg = "iron" if s.lv < 2 else "fr_walnut"; B.box((0, .36, 0), (l, .05, w), "fr_walnut" if k != "leather" else "fr_oak", bev=.008); n = max(2, round(l / .6))
                for i in range(n):                          # soft cushions
                    c = -X + l * (i + .5) / n; a = l / n / 2 - .004; g = [[(c + a * math.copysign(abs(u) ** .45, u) , .385 + .085 * (1 - abs(u) ** 6) ** .5 * (1 - abs(v) ** 6) ** .5 + .012 * math.cos(u * 1.5) * math.cos(v * 1.5), w / 2 * math.copysign(abs(v) ** .45, v)) for v in np.linspace(1, -1, 9)] for u in np.linspace(-1, 1, 9)]; B.grid(g, [[(p[0], p[2]) for p in r] for r in g], m, flip=True)
                for x in (-X + .12, X - .12):
                    for z in (-.18, .18): B.lathe([(.018, 0), (.024, .03), (.016, .06), (.022, .2), (.03, .3), (.03, .34)], (x, 0, z), leg, 10)
            elif k in ("slat", "park"):
                for i in range(5): B.box((0, .44, -.2 + i * .1), (l, .032, .082), "fr_oak" if k == "slat" else "t_verdigris", bev=.006)
                for i in range(4): B.box((0, .60 + i * .115, -.265 - i * .024), (l, .074, .026), "fr_oak" if k == "slat" else "t_verdigris", bev=.006)
                for x in (-X + .15, X - .15): m = "fr_oak" if k == "slat" else "iron"; B.box((x, .21, .2), (.05, .42, .05), m); B.box((x, .48, -.27), (.05, .96, .05), m); B.box((x, .405, -.03), (.045, .04, .46), m); B.box((x, .64, -.02), (.05, .035, .46), m); B.box((x, .53, .19), (.04, .2, .04), m)
            elif k == "pew":
                B.box((0, .43, 0), (l, .035, .38), "t_ochre", bev=.006); B.box((0, .72, -.2), (l, .6, .03), "t_ochre", bev=.006); B.box((0, 1.035, -.2), (l - .03, .045, .075), "fr_oak", bev=.012); B.box((0, .87, -.262), (l - .06, .02, .095), "fr_oak", bev=.006); B.box((0, .2, -.17), (l - .04, .4, .02), "t_ochre"); n_ = max(2, round(l / .62)); w_ = (l - .1) / n_
                for i in range(n_):
                    for z_, sg in ((-.216, -1), (-.184, 1)):
                        for (ox, oy), (dx, dy), (ax, ay), l_ in (((-w_ / 2 + .05, .8), (1, 0), (0, -1), w_ - .1), ((w_ / 2 - .05, .8), (0, -1), (-1, 0), .3), ((w_ / 2 - .05, .5), (-1, 0), (0, 1), w_ - .1), ((-w_ / 2 + .05, .5), (0, 1), (1, 0), .3)): B.rail((-X + .05 + w_ * (i + .5) + ox, oy, z_), (dx, dy, 0), (ax, ay, 0), (0, 0, sg), l_, prof("bead", .03, .012)[::1 if sg > 0 else -1] if 0 else prof("bead", .03, .012), "t_ochre", 1, 1, seg=2)
                for x in (-X, X):
                    P_ = [(-.245, 0), (.2, 0), (.2, .5), (.17, .6), (.1, .66), (.02, .72), (-.05, .86), (-.1, 1.02), (-.13, 1.09), (-.19, 1.12), (-.245, 1.09)]; k_ = len(P_)
                    for e in (-1, 1): p_ = [(x + e * .021, y, z) for z, y in P_]; B.add(p_ if e < 0 else p_[::-1], [list(range(k_))], [[(q[2], q[1]) for q in (p_ if e < 0 else p_[::-1])]], "t_ochre")
                    for i in range(1, k_): (za, ya), (zb, yb) = P_[i], P_[(i + 1) % k_]; m_ = "fr_oak" if 1 < i < k_ - 1 else "t_ochre"; B.add([(x - .021, ya, za), (x + .021, ya, za), (x + .021, yb, zb), (x - .021, yb, zb)], [[3, 2, 1, 0]], [[(0, 0), (0, .04), (.2, .04), (.2, 0)]], m_)
            elif k == "stone": B.box((0, .42, 0), (l, .12, .5), "stonetrim", bev=.02); [B.box((x, .18, 0), (.22, .36, .42), "stonetrim", bev=.015) for x in (-X + .3, X - .3)]
            else:
                B.box((0, .44, 0), (l, .05, .36), "fr_darkoak", bev=.012); [B.box((x, .21, 0), (.05, .42, .3), "fr_darkoak", bev=.008) for x in (-X + .16, X - .16)]; B.box((0, .36, 0), (l - .3, .09, .03), "fr_darkoak")
            B.at()
    def posts(s):
        for q in L["voices"]:
            if q["room"] != s.id: continue
            B = s.B; x, z = q["x"], q["z"]; m = "brass" if s.lv < 3 else "iron"; B.lathe([(.19, 0), (.19, .015), (.15, .03), (.05, .06), (.026, .1), (.024, .5), (.034, .56), (.024, .62), (.024, .98), (.04, 1.0)], (x, 0, z), m, 24); a = math.degrees(math.atan2(-x + (s.x0 + s.x1) / 2, -z + (s.z0 + s.z1) / 2)); q["a"] = round(a, 1); s.r["voice"] = dict(x=x, z=z, a=q["a"])
            B.turn(x, z, a); c, i = math.cos(.6), math.sin(.6); O = V(0, 1.03, 0)
            P = lambda u, v, w: O + V(u, v * i + w * c, -v * c + w * i); [B.quad(P(-.17, -.12, .012), P(.17, -.12, .012) - P(-.17, -.12, .012), P(-.17, .12, .012) - P(-.17, -.12, .012), "~plate" if 0 else "mat", nu=1), B.quad(P(-.17, .12, -.012), P(.17, .12, -.012) - P(-.17, .12, -.012), P(0, -.12, 0) - P(0, .12, 0), m)]
            for a_, b_ in (((-.17, -.12), (.17, -.12)), ((.17, -.12), (.17, .12)), ((.17, .12), (-.17, .12)), ((-.17, .12), (-.17, -.12))): B.quad(P(*a_, -.012), P(*b_, -.012) - P(*a_, -.012), P(*a_, .012) - P(*a_, -.012), m)
            h = [(.012, 0), (.013, .06), (.017, .12), (.026, .18), (.044, .235), (.075, .275), (.105, .292)]; T = unit(V(0, .55, .83)); A = V(1, 0, 0); C = np.cross(T, A); o = V(0, 1.10, -.10); g = [[o + T * y + (A * math.cos(t) + C * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, 21)] for r, y in h]; U = [[(t * .1, y) for t in range(21)] for _, y in h]; B.grid(g, U, "brass", wrap=True); B.grid([[p - T * .0015 for p in r] for r in g], U, "brass", flip=True, wrap=True); B.tube([(0, 1.0, -.03), (0, 1.06, -.09), o], .011, "brass", 8); B.at()
    # -- balustrades
    def balus(s, pts, h=1.0, y=0, closed=False, kind=None):
        B = s.B; k = kind or s.st.get("rail", "iron"); pts = [V(*p) if len(p) == 3 else V(p[0], y, p[1]) for p in pts]; seg = list(zip(pts, pts[1:])); T = "fr_walnut" if k in ("brass", "iron", "turned") else "beam" if k == "timber" else "stonetrim"; up = lambda q, a: [p + V(0, a, 0) for p in q]
        if k in ("brass", "iron", "turned"): B.tube(up(pts, h), .034, T, 10, sq=.8)
        elif k == "timber": [B.rail(a + V(0, h, 0) + unit(np.cross(b - a, V(0, 1, 0))) * .05, b - a, -unit(np.cross(b - a, V(0, 1, 0))), (0, 1, 0), np.linalg.norm(b - a), [(0, -.09), (0, 0), (.1, 0), (.1, -.09), (0, -.09)], T) for a, b in seg]
        for a, b in seg:
            l = np.linalg.norm(b - a); n = max(1, round(l / {"brass": .125, "iron": .125, "turned": .15, "timber": .34, "stone": .3}[k]))
            if k in ("brass", "iron"): B.tube([a + V(0, .1, 0), b + V(0, .1, 0)], .012, k, 6); B.tube([a + V(0, h - .13, 0), b + V(0, h - .13, 0)], .010, k, 6)
            if k == "stone": d = unit(b - a); nn = unit(np.cross(d, V(0, 1, 0))); [B.rail(a + V(0, yy, 0) + nn * .11, d, -nn, (0, 1, 0), l, [(0, -.12), (0, 0), (.22, 0), (.22, -.12), (0, -.12)], T) for yy in (h, .14)]
            for i in range(n):
                p = a + (b - a) * ((i + .5) / n)
                if k in ("brass", "iron"): B.tube([p + V(0, .1, 0), p + V(0, h - .02, 0)], .007, k, 5); (i % 2 == 0 and B.ball(p + V(0, h - .075, 0), (.022, .034, .022), k if k == "brass" else "brass", 6, 4))
                elif k == "turned": B.lathe([(.022, 0), (.022, .12), (.014, .15), (.032, .26), (.036, .34), (.015, .52), (.02, .56), (.014, .6), (.02, .8), (.022, .84), (.022, h - .03)], p, "t_white", 8)
                elif k == "timber": B.box(p + V(0, h / 2 - .04, 0), (.09, h - .08, .022), T, ry=math.degrees(math.atan2(-(b - a)[2], (b - a)[0])), skip="tb")
                else: B.lathe([(.06, .14), (.05, .2), (.085, .36), (.05, .56), (.045, .66), (.065, .74), (.065, h - .12)], p, T, 10)
    def newel(s, x, z, y=0, h=1.15):
        k = s.st.get("rail", "iron"); B = s.B
        if k in ("brass", "iron", "turned"): m = "fr_walnut" if k != "turned" else "t_white"; B.box((x, y + .14, z), (.13, .28, .13), m, bev=.008); B.lathe([(.05, .28), (.062, .34), (.04, .5), (.034, .86), (.05, .92), (.06, h - .05), (.045, h), (.02, h + .015)], (x, y, z), m, 14); B.ball((x, y + h + .06, z), .06, "brass" if k != "turned" else m, 14, 8)
        else: m = "beam" if k == "timber" else "stonetrim"; B.box((x, y + h / 2, z), (.18, h, .18), m, bev=.014); B.box((x, y + h + .03, z), (.23, .06, .23), m, bev=.018)
    def k_atrium(s):
        B = s.B; r = WR + .1; t = s.st["t"]; lift = L["lift"]
        if s.lv: s.balus([(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)], 1.02); [s.newel(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1] + math.pi / 8]; B.lathe([(WR, -.0), (WR, .05), (WR + .2, .05), (WR + .22, .0)][::-1], mat="stonetrim" if s.lv > 3 else "marble", seg=72)
        for fam, sx, sz in ((4, -1, -1), (5, -1, 1), (6, 1, -1), (7, 1, 1)):  # a line of the family's colour from the well to its door
            z = 4.6 * sz; x = math.sqrt(max(0, (WR + .3) ** 2 - 0)) * .72 * sx; zz = math.sqrt((WR + .3) ** 2 - x * x) * sz; pts = [(x, zz), (6.3 * sx, z), (8.75 * sx, z)] if s.lv else [(2.2 * sx, -1.2 + (.12 if sz > 0 else -.12)), (5.2 * sx, -4.6 + (.12 if sz > 0 else -.12)), (8.75 * sx, -4.6 + (.12 if sz > 0 else -.12))]
            if s.lv > 5 or (s.lv == 5 and fam > 5): continue
            for a, b in zip(pts, pts[1:]): a, b = V(a[0], .004, a[1]), V(b[0], .004, b[1]); d = unit(b - a); nn = np.cross(V(0, 1, 0), d) * .045; B.quad(a - nn, b - a, nn * 2, f"fam_{fam}", nu=max(1, int(np.linalg.norm(b - a) / .4)))
        if s.lv < 3:                                        # birdcage of the lift
            x0, z0, x1, z1 = lift["x"] - .98, lift["z"] - .98, lift["x"] + .98, lift["z"] + .98; H = s.h if s.lv < 2 else 3.0; m = "brass" if s.lv == 0 else "iron"
            for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)): B.tube([(a, 0, b), (a, H, b)], .035, m, 8)
            for (a, b), (c, d) in (((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z0), (x0, z1))):
                for y in (.12, 1.05, 2.25, H - .05): B.tube([(a, y, b), (c, y, d)], .014, m, 6)
                for i in range(1, 14): B.tube([(a + (c - a) * i / 14, .12, b + (d - b) * i / 14), (a + (c - a) * i / 14, H - .05, b + (d - b) * i / 14)], .006, m, 4)
            B.tube([(x0, 2.25, z0), (x1, 2.25, z0)], .02, m, 6); [B.tube([(x0 + (x1 - x0) * i / 14, 2.25, z0), (x0 + (x1 - x0) * i / 14, H - .05, z0)], .006, m, 4) for i in range(1, 14)]; [B.tube([(lift["x"] + .28 * math.cos(a) * 1, 2.6 + .28 * math.sin(a), z0 - .01) for a in np.linspace(0, 2 * math.pi, 25)], .012, "brass", 6)]
            if s.lv == 2: B.box((lift["x"], H + .11, lift["z"]), (2.1, .22, 2.1), "fr_walnut", bev=.03, seg=.5); B.box((lift["x"], H + .02, lift["z"]), (2.2, .05, 2.2), "brass", bev=.01, seg=.6); B.lathe([(.9, H + .22), (.86, H + .3), (.5, H + .42), (.12, H + .52), (.1, H + .62), (.02, H + .7)], (lift["x"], 0, lift["z"]), "brass", 24)
            s.lights.append(("POINT", (lift["x"], min(2.7, H - .3), lift["z"]), None, 30, s.st["k"], .15))
        if s.lv == 0:                                       # the tree grows out of the ground floor
            B.lathe([(2.3, 0), (2.3, .12), (2.15, .16), (2.1, .1)], mat="limestone", seg=64); B.lathe([(2.12, .1), (0.01, .22)], mat="soil", seg=40)
        n = 10
        for i in range(n): a = 2 * math.pi * (i + .5) / n; x, z = 7.0 * math.cos(a), 7.0 * math.sin(a); s.lights.append(("SPOT", (x, min(s.h - .2, 5.4), z), (0, -1, 0), 230 if s.lv < 6 else 0, s.st["k"], 2.1))
        if s.lv < 6: [s.lights.append(("AREA", (x, .04, z), (0, 1, 0), 60 if s.lv != 4 else 130, (1, .95, .88) if s.lv == 0 else s.st["k"], 3)) for x in (-6.2, 6.2) for z in (-6.2, 6.2)]   # the ceiling gets light of its own
        if s.lv < 6: [s.lights.append(("AREA", (x, s.h - .15, z), (0, -1, 0), 260, s.st["k"], 3)) for x in (-6.7, 6.7) for z in (-6.7, 6.7)]
        for x in (-8.6, 8.6):                               # light the title of the level
            pass
    def k_stair(s):
        B = s.B; st = s.st; t = st["t"]; rk = st.get("rail", "iron"); step = {0: "marble", 1: "fr_oak", 2: "marble", 3: "fl_wide", 4: "beam", 5: "stonetrim", 6: "crate"}[s.lv]; ris = {0: "marble", 1: "t_cream", 2: "marble", 3: "t_white", 4: "beam", 5: "stonetrim", 6: "crate"}[s.lv]
        if s.lv:                                            # edge of the hole the stairs come up through
            hs = [((-3, -12.0), (-3, -17.8)), ((-3, -17.8), (-.3, -17.8)), ((-.3, -17.8), (-.3, -12.0))]; nk = None
            for a, b in hs: s.balus([(a[0] - (.06 if a[0] == b[0] == -3 else -.06 if a[0] == b[0] else 0), a[1] - (0 if a[0] == b[0] else .06)), (b[0] - (.06 if a[0] == b[0] == -3 else -.06 if a[0] == b[0] else 0), b[1] - (0 if a[0] == b[0] else .06))], .98)
            [s.newel(x, z) for x, z in ((-3.06, -11.95), (-.24, -11.95), (-3.06, -17.86), (-.24, -17.86))]
        if s.lv < 6:
            H = FL / 2; n = 20; run, rise = 5.8 / n, H / n
            for (x0, x1, y0, sg, z0) in ((.3, 3, 0, -1, -12), (-3, -.3, H, 1, -17.8)):  # B: up from this floor to the landing; A: from the landing to the floor above
                xc, w = (x0 + x1) / 2, x1 - x0
                for i in range(n):
                    z = z0 + sg * run * (i + .5); y = y0 + rise * (i + 1); solid = s.lv >= 5 or s.lv in (0, 2)
                    B.box((xc, y - .02, z - sg * .015), (w - .05, .04, run + .03), step, seg=.7, skip="", bev=.006); B.box((xc, y - rise / 2 - .02, z - sg * run / 2 + sg * .012), (w - .05, rise - .04, .02), ris, seg=.9, skip="tb" + ("n" if sg < 0 else "s"))
                a0, a1 = V(0, y0 - .06, z0), V(0, y0 + H - .06, z0 + sg * 5.8)
                for x in (x0 + .03, x1 - .03):              # strings and soffit
                    D = a1 - a0; B.at(); q = [V(x, y0 - .22, z0), V(x, y0 + H - .22, z0 + sg * 5.8), V(x, y0 + H + .24, z0 + sg * 5.8), V(x, y0 + .24, z0)]
                    for e in (-.03, .03): p = [v + V(e, 0, 0) for v in q]; fl = (e > 0) == (sg < 0); g = [[p[0] + (p[1] - p[0]) * k / 12, p[3] + (p[2] - p[3]) * k / 12] for k in range(13)]; B.grid(g, [[(k * .55, 0), (k * .55, .46)] for k in range(13)], t if s.lv != 5 else "stonetrim", flip=fl)
                    for lo_, hi_, fl in ((q[3], q[2], sg > 0), (q[0], q[1], sg < 0)): g = [[lo_ + (hi_ - lo_) * k / 12 + V(e, 0, 0) for e in (-.03, .03)] for k in range(13)]; B.grid(g, [[(k * .55, 0), (k * .55, .06)] for k in range(13)], t if s.lv != 5 else "stonetrim", flip=fl)
                    for a_, b_, fl in ((q[0], q[3], sg > 0), (q[1], q[2], sg < 0)): p = [a_ + V(-.03, 0, 0), a_ + V(.03, 0, 0), b_ + V(.03, 0, 0), b_ + V(-.03, 0, 0)]; B.add(p, [[0, 1, 2, 3] if not fl else [3, 2, 1, 0]], [[(0, 0), (.06, 0), (.06, .46), (0, .46)][::1 if not fl else -1]], t if s.lv != 5 else "stonetrim")
                so = [[V(x, y0 - .22 + H * k / 12, z0 + sg * 5.8 * k / 12) for x in (x0 + .03, x1 - .03)] for k in range(13)]; B.grid(so, [[(k * .55, 0), (k * .55, w)] for k in range(13)], "ceil" if s.lv < 4 else "fl_old" if s.lv == 4 else "ceil_lime", flip=sg < 0)
                for x in (x0 + .05, x1 - .05): s.balus([(x, y0 + .24, z0 + sg * .1), (x, y0 + H + .24, z0 + sg * 5.7)], .84)
                [s.newel(x, z0 - sg * .02, y0) for x in (x0 + .05, x1 - .05)]
            s.lights.append(("AREA", (-1.65, FL + 1.6, -14.2), (0, -1, 0), 330, (.95, .97, 1) if s.lv == 5 else st["k"], (2.6, 5.6)))
            f = st["f"] if s.lv not in (0, 1, 2) else "fl_marble"; s.flat(H, s.x0, s.z0, s.x1, -17.8, f, dens=34); s.flat(H - .22, s.x0, s.z0, s.x1, -17.8, "ceil" if s.lv < 4 else "fl_old", up=False, dens=16); B.box(((s.x0 + s.x1) / 2, H - .11, -17.79), (s.x1 - s.x0, .22, .03), t, skip="n"); B.rail((s.x0, H - .02, -17.775), (1, 0, 0), (0, 0, 1), (0, 1, 0), s.x1 - s.x0, prof("rail", .04, .06), t)
            s.balus([(s.x0, H, -17.74), (-3.05, H, -17.74)], .98); s.balus([(3.05, H, -17.74), (s.x1, H, -17.74)], .98); [s.newel(x, -17.74, H) for x in (-3.05, 3.05, -6, 6)]; B.box((0, H + .5, -17.74), (.56, 1.0, .1), t, bev=.01)
            for x in (-6, 6):
                B.box((x, (H - .22) / 2, -17.9), (.22, H - .22, .22), t if s.lv < 5 else "stonetrim", bev=.02)
            o = [((-3, 0), (-3, 1)), ((-.3, 0), (-.3, 1))]
            for x, sg in ((-3, 1), (-.3, -1)): B.quad((x, s.h, -12 if sg < 0 else -17.8), (0, 0, 5.8 * (-1 if sg < 0 else 1)), (0, FL - s.h, 0), t, nu=10) if sg > 0 else B.quad((x, s.h, -12), (0, 0, -5.8), (0, FL - s.h, 0), t, nu=10)
            B.quad((-.3, s.h, -12), (-2.7, 0, 0), (0, FL - s.h, 0), t, nu=5); B.quad((-3, s.h, -17.8), (2.7, 0, 0), (0, FL - s.h, 0), t, nu=5)
        if s.lv == 6: s.sky(); return
        for x in (-7, -4, 4, 7): s.lights.append(("SPOT", (x, min(s.h - .1, 6), -10.6), (0, -1, 0), 120, st["k"], 2.0))
        for x in (-6.6, -2.2, 2.2, 6.6): s.lights.append(("POINT", (x, 2.95, -19.2), None, 9 if s.lv < 6 else 0, st["k"], .1))
        [s.lights.append(("AREA", (x, 4.0, z), (0, 1, 0), e, (1, .95, .88) if s.lv == 0 else st["k"], (dx, dz))) for x, z, e, dx, dz in ((5.6, -13.4, 95, 5, 7), (-5.6, -13.4, 95, 4, 7))]; s.lights.append(("AREA", (0, 1.2, -19.2), (0, 1, 0), 45, st["k"], (15, 2)))
        e_ = 400 if s.lv == 0 else 330; s.lights.append(("AREA", (4.6, s.h - .1, -14.5), (0, -1, 0), e_, st["k"], (7, 7))); s.lights.append(("AREA", (-6, s.h - .1, -14.5), (0, -1, 0), e_, st["k"], (5, 7)))
    def exhibits(s):
        import exhibits as X; s.mats = MATS
        for r in L.get("rugs", []): X.rug(s, r["x"], r["z"], r["w"], r["d"], r["m"], r["a"]) if r["room"] == s.id else None
        s.r["ex"] = [q for q in L.get("exhibits", []) if q["room"] == s.id]; w = {0: "fr_oak", 1: "fr_oak", 2: "fr_walnut", 3: "fr_walnut"}.get(s.lv, "fr_darkoak")
        for q in s.r["ex"]: getattr(X, q["k"])(s, q, w)
    def mover(s, id, p, **k): b = Build(); s.mv.append(dict(id=id, B=b, p=[round(float(v), 4) for v in p], **k)); return b
    def door(s, P, D, N, u0, u1, h, to):                    # two leaves that slide into the wall; every room has its own face of them, in its own style
        lv = s.lv; W = (u1 - u0) / 2; t = s.st["t"] if s.kind != "street" else ""; look = "bronze" if lv == 0 else "glazed" if lv == 1 else "panel" if lv < 4 else "plank"; m = "bronze" if lv == 0 else "fr_darkoak" if lv > 3 or t in ("beam", "limestone", "plinth", "") else t; c = P + D * ((u0 + u1) / 2)
        for sg in (-1, 1):
            B = s.mover("door", c, to=to, d=[round(float(D[0] * sg), 4), round(float(D[2] * sg), 4)], w=round(W, 3), n=[round(float(N[0]), 4), round(float(N[2]), 4)], solid=int(look not in ("bronze", "glazed"))); B.at(P + D * ((u0 + u1) / 2) - N * .245, D, (0, 1, 0), N); a, b = (.003, W + .03) if sg > 0 else (-W - .03, -.003); w = b - a; H = h - .012; bx = lambda x, y, dx, dy, z=.02, dz=.04, mm=None, bev=.004: B.box((a + x + dx / 2 if sg > 0 else b - x - dx / 2, y + dy / 2, z), (dx, dy, dz), mm or m, seg=.5, bev=bev)   # x is measured from the meeting edge
            if look in ("bronze", "glazed"):
                st = .075 if look == "bronze" else .11; low = .28 if look == "bronze" else H * .36; [bx(0, 0, st, H), bx(w - st - .03, 0, st + .03, H), bx(st, H - st, w - 2 * st, st), bx(st, .01, w - 2 * st, .2 if look == "bronze" else .22)]
                if look == "glazed":
                    bx(st, low, w - 2 * st, .1); bx(st, .23, w - 2 * st, low - .23, .008, .016); bx(st + .06, .29, w - 2 * st - .15, low - .35, .018, .02, bev=.009); n = 2; [bx(st + (w - 2 * st) * i / n - .012, low + .1, .024, H - st - low - .1, .02, .026) for i in range(1, n)]; [bx(st, low + .1 + (H - st - low - .1) * i / 3 - .012, w - 2 * st, .024, .02, .026) for i in (1, 2)]; bx(.02, .98, .07, .3, .043, .006, "brass"); f = B.ball; f((a + .055 if sg > 0 else b - .055, 1.02, .075), (.028, .028, .024), "brass", 14, 8)
                else: [bx(st, y, w - 2 * st, .03, .02, .03) for y in (H * .72,)]; X = a + .13 if sg > 0 else b - .13; B.tube([(X, .75, .045), (X, .78, .075), (X, 1.5, .075), (X, 1.53, .045)], .013, "brass", 8); bx(st, .2, w - 2 * st, .1, .02, .036)
                B.quad((a + (st if sg > 0 else st + .0), .2, .014), (w - 2 * st, 0, 0), (0, H - st - .2, 0), "pane", nu=1, nv=2)
            elif look == "panel":
                bx(0, 0, w, H, .012, .024, bev=0); st = .1; ys = [.2, .2 + (H - .2) * .36, H * .86, H]; [bx(0, 0, st, H, .03, .014), bx(w - st - .03, 0, st + .03, H, .03, .014)]; [bx(st, y - e, w - 2 * st - .03, q, .03, .014) for y, e, q in ((0, 0, .2), (ys[1], 0, .13), (ys[2], 0, .09), (H - .1, 0, .1))]
                for y0, y1 in ((.2, ys[1]), (ys[1] + .13, ys[2]), (ys[2] + .09, H - .1)): bx(st + .045, y0 + .045, w - 2 * st - .12, y1 - y0 - .09, .028, .012, bev=.011)
                B.ball((a + .05 if sg > 0 else b - .05, 1.0, .078), (.027, .027, .022), "brass", 14, 8); B.lathe([(.03, 0), (.028, .006)], (a + .05 if sg > 0 else b - .05, 1.0, .037), "brass", 12); bx(.022, .86, .056, .28, .0375, .004, "brass", 0)
            else:
                n = max(3, round(w / .2)); [bx(w * i / n + .002, 0, w / n - .004, H, .015 + .002 * (i % 2), .03, bev=.005) for i in range(n)]; [bx(.0, y, w, .13, .037, .016, bev=.006) for y in (.22, H - .42)] if lv == 4 else None
                for y in (.3, H - .34): bx(.08, y - .025, w - .08, .05, .05 if lv == 4 else .036, .009, "iron", .003); [B.ball((a + .12 + (w - .2) * i / 4 if sg > 0 else b - .12 - (w - .2) * i / 4, y, .056 if lv == 4 else .042), (.012, .012, .008), "iron", 8, 4) for i in range(5)]
                X = a + .09 if sg > 0 else b - .09; B.tube([(X + .055 * math.sin(q), 1.0 + .055 * math.cos(q) - .05, .05) for q in np.linspace(0, 2 * math.pi, 19)], .008, "iron", 7); B.ball((X, 1.01, .042), (.02, .02, .014), "iron", 10, 6)
                if lv == 5: [B.ball((a + w * (i + .5) / n, y, .032), (.013, .013, .01), "iron", 8, 4) for i in range(n) for y in np.arange(.62, H - .5, .24)]
            B.at()
    def soft(s):
        a = (s.x1 - s.x0) * (s.z1 - s.z0); bh_ = s.st.get("bs", (0, 0))[1] or (.2 if s.st["ck"] == "coffer" else .17 if s.st["ck"] == "boxbeam" else 0); fx = dict(ship=5.2).get(s.r["style"], (3.4, 3.4, 3.0, 2.7, 2.7, 2.7, 2.7)[s.lv]); s.lights.append(("AREA", ((s.x0 + s.x1) / 2, (4.55 if s.st["ck"] == "truss" else s.h - bh_ - .03), (s.z0 + s.z1) / 2), (0, -1, 0), a * (1.6 if s.st["ck"] == "laylight" else fx), s.st["k"], (s.x1 - s.x0 - 2, s.z1 - s.z0 - 2)))
        if s.st["ck"] != "rotunda": s.lights.append(("AREA", ((s.x0 + s.x1) / 2, .04, (s.z0 + s.z1) / 2), (0, 1, 0), a * (3.4 if s.st["c"] == "fl_old" else 1.0 if s.lv > 2 else 1.5), tuple(.7 * c + .3 for c in s.st["k"]) if s.lv else (1, .97, .93), (s.x1 - s.x0 - 2, s.z1 - s.z0 - 2)))
    k_wing = k_great = k_entrance = k_mark = soft
    def sky(s): s.world = ("kloofendal_misty_morning_puresky", 1.0); s.lights.append(("SUN", (0, 9, 0), (-.45, -.62, -.52), 2.4, (1, .86, .66), .12))
    # -- rooms with their own character
    def x_greathall(s):
        B = s.B; x0, x1, z0, z1 = s.x0, s.x1, s.z0, s.z1; e, r = 4.6, 8.4; n = 5; m = "beam"; w = x1 - x0; c = s.S.chart(math.hypot(w / 2, r - e), z1 - z0, 18); c2 = s.S.chart(math.hypot(w / 2, r - e), z1 - z0, 18); q = math.hypot(w / 2, r - e)
        s.S.quad((x0, e, z1), (0, 0, z0 - z1), (w / 2, r - e, 0), "fl_old", (0, 0, z1 - z0, q), c, None); s.S.quad((x1, e, z0), (0, 0, z1 - z0), (-w / 2, r - e, 0), "fl_old", (0, 0, z1 - z0, q), c2, None)
        for zz, sg in ((z0, 1), (z1, -1)): g = s.S.chart(w, r - e, 18); s.S.pg.append((np.array([(x0, e, zz), (x1, e, zz), (0, r, zz)]), [[0, 1, 2]] if sg > 0 else [[1, 0, 2]], "limestone", np.array([(0, 0), (w, 0), (w / 2, r - e)]), g, np.array([(0, 0), (w, 0), (w / 2, r - e)])))
        for i in range(n):
            z = z0 + (z1 - z0) * (i + .5) / n; b = .26
            for sg in (-1, 1):
                X = lambda x: sg * x; W = w / 2; bar = lambda p, q_, th=.24: B.tube([p, q_], th * .62, m, 4); bar((X(W), e - .0, z), (X(0), r, z), .3); bar((X(W), e + .02, z), (X(W * .56), e + .02, z), .26); bar((X(W * .56), e - .05, z), (X(W * .56), e + (r - e) * .43, z), .22); bar((X(W * .56), e + (r - e) * .43, z), (0, e + (r - e) * .43, z), .2)
                B.tube([(X(W), e - 1.5, z), (X(W - .25), e - .75, z), (X(W * .8), e - .25, z), (X(W * .56), e, z)], .11, m, 4); B.tube([(X(W * .56), e + .1, z), (X(W * .47), e + .8, z), (X(W * .28), e + 1.35, z), (0, e + 1.62, z)], .1, m, 4); B.ball((X(W * .56), e - .14, z), (.13, .13, .13), "fr_oldgold", 10, 6)
        for k in (.3, .62): [B.box((sg * w / 2 * (1 - k), e + (r - e) * k - .12, (z0 + z1) / 2), (.18, .2, z1 - z0), m) for sg in (-1, 1)]
        for i, (x, z) in enumerate(((x0 + .1, 13.6), (x0 + .1, 18.2), (x1 - .1, 13.6), (x1 - .1, 18.2))): s.cloth(x, 4.35, z, 1.1, 1.55, 1 if x < 0 else -1, "banner" if i % 2 else "banner2")
        B.box((0, .12, 29.6), (12, .24, 3.6), "fl_old", bev=.02) if 0 else None
        [s.lights.append(("POINT", (sg * (w / 2 - .5), 3.4, z0 + (z1 - z0) * k), None, 26, CAND, .08)) for sg in (-1, 1) for k in (.2, .5, .8)]; s.lights.append(("AREA", (0, 7.4, (z0 + z1) / 2), (0, -1, 0), 700, CAND, (6, 18)))
    def cloth(s, x, y, z, w, h, sg, m):
        g = [[(x + sg * (.03 + .035 * (1 + math.sin(u * w * 9 + v * 1.4)) * v), y - v * h - (.18 * (1 - abs(2 * u - 1)) if v == 1 else 0), z + (u - .5) * w) for u in np.linspace(0, 1, 19)] for v in np.linspace(0, 1, 9)]; U = [[(u * w, v * h) for u in np.linspace(0, 1, 19)] for v in np.linspace(0, 1, 9)]; s.B.grid(g, U, m, flip=sg < 0); s.B.tube([(x + sg * .04, y + .01, z - w / 2 - .06), (x + sg * .04, y + .01, z + w / 2 + .06)], .016, "fr_darkoak", 8)
    def x_ship(s):
        B = s.B; x0, x1, z0, z1, h = s.x0, s.x1, s.z0, s.z1, s.h; n = 20
        gap = [(sg, (o["u0"] + o["u1"]) / 2, (o["u1"] - o["u0"]) / 2 + .2, f_) for f_ in s.r["faces"] for sg in [1 if f_["n"][0] < 0 else -1] if f_["n"][0] for o in f_["holes"] if o["k"] == "win"]; free = lambda sg, z: not any(sg == g and abs(f_["p"][1] + f_["d"][1] * c - z) < w_ for g, c, w_, f_ in gap)          # no rib across a window
        for i in range(n): z = z0 + (z1 - z0) * (i + .5) / n; [B.tube([(sg * (x1 - .02), 0, z), (sg * (x1 - .05), 1.2, z), (sg * (x1 - .02), h, z)], .055, "beam", 4) for sg in (-1, 1) if not (sg > 0 and 18.4 < z < 20.8) and free(sg, z)]; (i % 2 == 0 and [B.tube([(sg * x1, h - .75, z), (sg * (x1 - .22), h - .38, z), (sg * (x1 - .75), h - .2, z)], [.1, .11, .06], "beam", 6) for sg in (-1, 1)])
        for z in (12.6, 24.2, 29.4): B.lathe([(.2, 0), (.2, h)], (0, 0, z), "beam", 14) if z == 12.6 else [B.lathe([(.09, 0), (.09, h)], (sx, 0, z), "beam", 10) for sx in (-1.2, 1.2)]
        for z0_, sg in ((12.2, -1), (28.4, 1)):             # berths against the side
            for y in (.35, 1.2): B.box((sg * (x1 - .55), y, z0_), (.95, .06, 1.85), "crate", bev=.01); B.box((sg * (x1 - 1.02), y + .1, z0_), (.04, .22, 1.85), "crate"); g = [[(sg * (x1 - .55) + (u - .5) * .86, y + .1 + .05 * math.sin(u * 9 + v * 4) * math.sin(v * 6) + .05, z0_ + (v - .5) * 1.7) for v in np.linspace(0, 1, 11)] for u in np.linspace(0, 1, 7)]; B.grid(g, [[(u, v) for v in np.linspace(0, 1.7, 11)] for u in np.linspace(0, .9, 7)], "wool_gray" if y < 1 else "linen", flip=False)
            [B.box((sg * (x1 - 1.02), h / 2, z0_ + q), (.08, h, .08), "beam") for q in (-.95, .95)]
        for z, x in ((14.4, 1.6), (22.6, -1.7), (27.4, 1.5)): s.r.setdefault("lantern", []).append((x, h - .62, z)); s.lights.append(("POINT", (x, h - .5, z), None, 95, CAND, .1)); s.B.tube([(x, h - .1, z), (x, h - .34, z)], .006, "iron", 4)
        [B.tube([(x, h - .3, 18.2), (x, h - .85, 18.6 + .5), (x, h - .95, 19.5), (x, h - .85, 20.2), (x, h - .3, 20.9)], .012, "rope", 5) for x in ()]
    def x_meeting(s):
        B = s.B; m = "t_ochre"; cx = 14.6; z = s.z0 + .75; B.box((cx, .7, z), (1.5, 1.4, 1.1), m, bev=.012); B.box((cx, 1.43, z), (1.62, .07, 1.22), "fr_oak", bev=.015); [s.panel3(cx - .5 + i * .5, .25, z + .552, .38, .95, m) for i in range(3)]; B.box((cx, 1.5, z + .5), (.6, .05, .34), "fr_oak", ry=0, bev=.01); [B.box((cx + 1.05 + i * .24, .7 - i * .23 - .12, z), (.24, .24, .7), m) for i in range(0)]; B.lathe([(1.02, 3.0), (1.05, 3.06), (.95, 3.2), (.5, 3.32), (.05, 3.6)], (cx, 0, z + .1), m, 8); B.box((cx, 2.3, z - .66), (1.1, 1.9, .06), m, bev=.012); [B.tube([(cx + e * .5, 3.1, z - .62), (cx + e * .62, 3.32, z - .1), (cx + e * .3, 3.42, z + .1)], .028, "fr_oak", 8) for e in (-1, 1)]; B.tube([(cx, 3.5, z + .1), (cx, s.h, z + .1)], .016, "iron", 8)
    def panel3(s, x, y, z, w, h, m): s.B.at((x, y, z)); s.ring(-w / 2, 0, w, h, .03, .014, m); s.B.at()
    def x_court(s):
        B = s.B; m = "fr_walnut"; cx, z = -18.0, s.z0 + 1.35; B.box((cx, .15, z), (6.2, .3, 2.1), m, bev=.01); B.box((cx, .95, z + .55), (4.6, 1.3, .12), m, bev=.012); B.box((cx, 1.63, z + .5), (4.9, .07, .5), m, bev=.015); [s.panel3(cx - 1.8 + i * .9, .45, z + .612, .74, 1.0, m) for i in range(5)]; [B.box((cx + sg * 2.36, .95, z + .1), (.12, 1.3, 1.0), m, bev=.012) for sg in (-1, 1)]
        for sg in (-1, 1):                                  # panels on the sides and on the platform too, so it is no plain block from the corner
            B.at((cx + sg * 2.422, 0, z + .1), (0, 0, -sg), (0, 1, 0), (sg, 0, 0)); s.ring(-.42, .45, .84, 1.0, .03, .014, m); B.at(); B.at((cx + sg * 3.102, 0, z), (0, 0, -sg), (0, 1, 0), (sg, 0, 0)); [s.ring(-.98 + i * .67, .05, .6, .2, .022, .01, m) for i in range(3)]; B.at()
        [s.panel3(cx - 2.72 + i * .68, .05, z + 1.052, .6, .2, m) for i in range(9)]
        s.balus([(-22.4, 19.0), (-19.0, 19.0)], .9, kind="turned"); s.balus([(-17.0, 19.0), (-13.6, 19.0)], .9, kind="turned"); [s.newel(x, 19.0, 0, .95) for x in (-22.4, -19, -17, -13.6)]
    def x_kitchen(s):
        B = s.B; [B.tube([(x, s.h - .22, 13.2), (x, s.h - .5, 13.2)], .004, "iron", 4) for x in (-2.4, -1.8, -1.2)]
        for i, x in enumerate((-2.4, -1.8, -1.2)): [B.tube([(x + math.cos(a) * .02, s.h - .48, 13.2 + math.sin(a) * .02), (x + math.cos(a) * .06, s.h - .85, 13.2 + math.sin(a) * .06)], [.012, .02], ("t_sage", "wool_olive", "thatch")[i], 5) for a in np.linspace(0, 6.28, 9)[:-1]]
        z = s.z1 - .3; B.tube([(-.9, 1.42, z), (.9, 1.42, z)], .014, "iron", 6); B.tube([(-.1, 1.42, z), (-.1, .92, z)], .008, "iron", 5); B.lathe([(.04, .42), (.17, .46), (.21, .56), (.2, .68), (.17, .74), (.19, .77), (.17, .77), (.15, .7)], (-.1, 0, z), "iron", 22); B.tube([(-.28, .76, z), (-.2, .92, z), (-.1, .96, z), (0, .92, z), (.08, .76, z)], .007, "iron", 5)
        for i, (x, r) in enumerate(((-7.9, .12), (-7.6, .1), (-7.35, .08))): pass
        B.box((-8.55, 2.52, 16.4), (.3, .03, 2.2), "fr_oak", bev=.006); [B.box((-8.66, 2.42, z_), (.16, .16, .04), "fr_oak", bev=.006) for z_ in (15.5, 17.3)]; [B.lathe([(.05, 0), (.075, .03), (.08, .1), (.06, .16), (.05, .19), (.055, .2)], (-8.55, 2.535, 15.6 + i * .3), ("brass", "stonefire", "linen")[i % 3], 14) for i in range(6)]
    def x_quiet(s):
        B = s.B; B.box((15, .15, 27.4), (2.4, .3, .5), "limestone", bev=.02); [(B.lathe([(.028, 0), (.03, .1), (.026, .11), (.004, .112)], (14.0 + i * .22, .3, 27.4), "linen", 10), s.glow.append(dict(k="flame", o=[round(14.0 + i * .22, 3), .425, 27.4], w=.03, h=.06, n=[0, -1]))) for i in range(10)]; s.lights.append(("AREA", (15, .5, 27.4), (0, 1, 0), 14, (1, .6, .3), (2.2, .3)))
    def x_unwritten(s):
        B = s.B; B.box((21.6, .37, -3.2), (1.5, .05, .75), "fr_darkoak", bev=.01); [B.box((21.6 + a * .66, .18, -3.2 + b * .3), (.06, .36, .06), "fr_darkoak") for a in (-1, 1) for b in (-1, 1)]
        for i in range(5): B.box((21.2 + i * .2, .42 + i * .004, -3.2 + (i % 2) * .1), (.3, .012, .22), "paper", ry=i * 23)
    def x_dig(s):                                           # the floor being built, open to the clouds
        B = s.B; rg = np.random.default_rng(5); atr = s.kind == "atrium"; x0, x1, z0, z1 = s.x0, s.x1, s.z0, s.z1; T = .3
        for f in s.r["faces"]:                              # stepped, unfinished tops of the brick walls
            P, D, N = V(f["p"][0], 0, f["p"][1]), V(f["d"][0], 0, f["d"][1]), V(f["n"][0], 0, f["n"][1]); B.at(P, D, (0, 1, 0), N); l = f["len"]; B.quad((0, s.h, 0), (l, 0, 0), (0, 0, -T), "limestone", nu=int(l)); u = 0
            while u < l - .2:
                w = min(l - u, rg.choice([.45, .7, .9, 1.4])); k = int(rg.integers(0, 5))
                if k: B.box((u + w / 2, s.h + k * .075, -T / 2), (w, k * .15, T), "ext_stock", seg=.5, skip="b")
                u += w
            B.at()
        for x in np.arange(x0 + .5, x1, 4.15): B.box((x, 2.35, z0 + .16), (.2, 4.7, .2), "beam", bev=.015) if abs(x) > 1.6 else None
        for x in (x0 + .16, x1 - .16):
            for z in (z0 + 2.8, (z0 + z1) / 2 + 1, z1 - 2.6): B.box((x, 2.35, z), (.2, 4.7, .2), "beam", bev=.015)
            B.box((x, 4.78, (z0 + z1) / 2), (.22, .2, z1 - z0), "beam", bev=.015)
        if not atr: s.sky(); return
        B.box((0, 4.35, z0 + .3), (8.4, 1.7, .06), "crate", bev=.006, seg=.7); [B.box((x, 2.6, z0 + .24), (.14, 5.2, .1), "beam") for x in (-3.9, 3.9)]; s.r["board"] = [0, 4.35, round(z0 + .336, 3)]
        c = (6.5, -6.4)                                     # scaffold in one corner, stone in the other
        for a in (-1.2, 1.2):
            for b in (-.9, .9): B.tube([(c[0] + a, 0, c[1] + b), (c[0] + a, 6.3, c[1] + b)], .024, "steel", 8)
        for y in (1.9, 3.8, 5.6):
            for k in range(6): B.box((c[0], y, c[1] - .8 + k * .32), (2.7, .045, .29), "crate", ry=float(rg.uniform(-.6, .6)))
            [B.tube([(c[0] - 1.3, y - .06, c[1] + b), (c[0] + 1.3, y - .06, c[1] + b)], .02, "steel", 6) for b in (-.9, .9)]; [B.tube([(c[0] + a, y - .1, c[1] - 1), (c[0] + a, y - .1, c[1] + 1)], .02, "steel", 6) for a in (-1.2, 1.2)]
        [B.tube([(c[0] - 1.2, .1 + 1.9 * k, c[1] + .9), (c[0] + 1.2, 1.8 + 1.9 * k, c[1] + .9)], .018, "steel", 6) for k in range(3)]; [B.tube([(c[0] - 1.32, 0, c[1] + e), (c[0] - 1.24, 4.4, c[1] + e)], .02, "crate", 6) for e in (-.2, .2)]; [B.tube([(c[0] - 1.32 + .018 * k, .3 * k + .3, c[1] - .2), (c[0] - 1.32 + .018 * k, .3 * k + .3, c[1] + .2)], .014, "crate", 6) for k in range(14)]
        for i in range(5):
            for j in range(4 - i % 2):
                for k in range(3): 
                    if rg.random() < .93 - i * .13: B.box((5.5 + j * .52 + (i % 2) * .26, .12 + i * .235, 5.6 + k * .36), (.49, .225, .33), "limestone", ry=float(rg.uniform(-2, 2)), bev=.012)
        for i in range(7): B.box((5.9 + rg.uniform(-.06, .06), .05 + .09 * (i // 3), 7.6 + .24 * (i % 3)), (3.1, .08, .21), "crate", ry=float(rg.uniform(-1.5, 1.5)), seg=.6)
        s.sky()
    def x_library(s): pass
    def x_armoury(s): s.cloth(17.5, 0, 0, 0, 0, 1, "banner") if 0 else None
    # -- outside
    def garden_floor(s):
        x0, x1, z0, z1 = s.x0, s.x1, s.z0, s.z1; cx, cz = -19, 11.5; c = s.S.chart(x1 - x0, z1 - z0, 34); q = 3.4; beds = [(x0 + 1.6, z0 + 1.6, cx - 1.3, cz - 1.3), (cx + 1.3, z0 + 1.6, x1 - 1.6, cz - 1.3), (x0 + 1.6, cz + 1.3, cx - 1.3, z1 - 1.6), (cx + 1.3, cz + 1.3, x1 - 1.6, z1 - 1.6)]
        s.flat(0, x0, z0, x1, z1, "gravel", beds, chart=c)
        for a, b, e, f in beds: s.S.quad((a, .0, f), (e - a, 0, 0), (0, 0, b - f), "grass", (a, -f, e, -b), c, (a - x0, f - z0, e - x0, b - z0)); [s.B.box(*k, "limestone", skip="b", bev=.01) for k in (((a, .04, (b + f) / 2), (.1, .1, f - b)), ((e, .04, (b + f) / 2), (.1, .1, f - b)), (((a + e) / 2, .04, b), (e - a, .1, .1)), (((a + e) / 2, .04, f), (e - a, .1, .1)))]
    def k_garden(s):
        B = s.B; cx, cz = -19, 11.5; B.lathe([(1.95, 0), (1.95, .42), (2.02, .46), (2.02, .52), (1.72, .52), (1.72, .1)], (cx, 0, cz), "limestone", 56); B.lathe([(1.73, .4), (.02, .4)][::-1], (cx, 0, cz), "water", 40); B.lathe([(.3, .1), (.28, .3), (.14, .5), (.12, .9), (.2, 1.0), (.62, 1.1), (.72, 1.2), (.66, 1.21), (.1, 1.12), (.08, 1.5), (.14, 1.55), (.3, 1.62), (.34, 1.68), (.05, 1.64), (.03, 1.8)], (cx, 0, cz), "limestone", 32); s.glow.append(dict(k="water", o=[cx, .405, cz], w=1.72, h=0, n=[0, 1]))
        for f in s.r["faces"]:
            P, D, N = V(f["p"][0], 0, f["p"][1]), V(f["d"][0], 0, f["d"][1]), V(f["n"][0], 0, f["n"][1]); B.at(P, D, (0, 1, 0), N); B.rail((0, f["h"], -.05), (1, 0, 0), (0, 0, 1), (0, 1, 0), f["len"], [(-.2, .17), (.13, .15), (.17, .11), (.17, .02), (.1, 0), (0, -.02)], "limestone", 1, 1); B.at(P, D, (0, 1, 0), N)
            n_ = max(1, round(f["len"] / 4.2)); ho = [(q["u0"] - .5, q["u1"] + .5) for q in f["holes"]]
            for u in [f["len"] * i / n_ for i in range(1, n_)]:      # piers, so the long walls have a rhythm
                if any(a < u < b for a, b in ho): continue
                B.box((u, f["h"] / 2, .07), (.56, f["h"], .14), "gardenbrick", skip="nb", seg=.5); B.box((u, .16, .09), (.66, .32, .18), "limestone", skip="nb", bev=.015); B.box((u, f["h"] + .1, .06), (.74, .2, .46), "limestone", bev=.03); B.ball((u, f["h"] + .37, .06), .19, "limestone", 20, 12)
            B.at()
        for f in s.r["faces"]:                               # what stands behind the garden wall: the side of the museum, and the backs of the street
            if f["side"] not in "ES": continue
            D, N = V(f["d"][0], 0, f["d"][1]), V(f["n"][0], 0, f["n"][1]); l = f["len"] + 16; E = f["side"] == "E"; H_ = 17.6 if E else 11.2; P = V(f["p"][0], 0, f["p"][1]) - N * .3 - D * 8
            s.houses(P, D, N, [(0, l)], H_, "travertine" if E else "ext_brown", np.random.default_rng(3), s.S.chart(l, H_ - 3.3, 14), l, 3.3, ((8.2, 3.1), (13.2, 2.9)) if E else ((3.75, 1.9), (7.1, 1.7)))
        for (x0, z0, x1, z1) in ((-28.3, .75, -27.6, 22.2), (-26.5, .5, -10.4, 1.1), (-26.5, 21.9, -10.4, 22.5)): lx = x1 - x0 > z1 - z0; l = max(x1 - x0, z1 - z0); n = round(l / 2); s.r.setdefault("own", []).extend(dict(room=s.id, m="boxhedge", x=round(x0 + l * (i + .5) / n if lx else (x0 + x1) / 2, 3), z=round((z0 + z1) / 2 if lx else z0 + l * (i + .5) / n, 3), a=(0 if lx else 90) + 180 * (i % 2), s=1, y=0, r=0) for i in range(n))
        near = [(q["x"], q["z"]) for q in L["props"] + L["benches"] + L["exhibits"] + L["voices"] if q["room"] == s.id]
        for sx in (-1, 1):                                  # clipped box balls at the corners of the four lawns
            for sz in (-1, 1):
                X0, X1, Z0, Z1 = (s.x0 + 1.6, cx - 1.3, s.z0 + 1.6, cz - 1.3) if sx < 0 and sz < 0 else (cx + 1.3, s.x1 - 1.6, s.z0 + 1.6, cz - 1.3) if sz < 0 else (s.x0 + 1.6, cx - 1.3, cz + 1.3, s.z1 - 1.6) if sx < 0 else (cx + 1.3, s.x1 - 1.6, cz + 1.3, s.z1 - 1.6)
                for x in (X0 + .7, X1 - .7):
                    for z in (Z0 + .7, Z1 - .7):
                        if math.hypot(x - cx, z - cz) < 2.9 or any(math.hypot(x - a, z - b) < 1.35 for a, b in near): continue
                        s.r.setdefault("own", []).append(dict(room=s.id, m="boxball", x=round(x, 3), z=round(z, 3), a=round(x * 40 + z * 70) % 360, s=.8, y=-.05, r=0))
        for p in (q for q in L["props"] if q["room"] == s.id and q["m"].startswith("street_lamp")): s.lights.append(("POINT", (p["x"], 3.25, p["z"]), None, 160, GAS, .12))
        s.world = ("kloofendal_misty_morning_puresky", 1.0); s.lights.append(("SUN", (0, 9, 0), (.5, -.62, .42), 3.4, (1, .86, .66), .12))
    def street_floor(s):
        F = L["front"]; x0, x1, z0, z1 = s.x0, s.x1, s.z0, s.z1; lo, hw, K = F["low"], F["half"], F["mark"]; c = s.S.chart(x1 - x0, z1 - z0, 40)
        def pad(y, a, b, e, f, m): s.S.quad((a, y, f), (e - a, 0, 0), (0, 0, b - f), m, (a, -f, e, -b), c, (a - x0, f - z0, e - x0, b - z0))
        pad(0, -hw, z0, hw, F["top"], "fl_marble"); pad(lo, x0, z0, -hw, F["foot"], "paving"); pad(lo, hw, z0, x1, F["foot"], "paving"); pad(lo, x0, F["foot"], x1, 34.1, "paving"); pad(lo - .1, x0, 34.1, x1, 42.4, "cobble"); pad(lo, x0, 42.4, x1, K["edge"] if 0 else K["foot"], "paving"); pad(lo, x0, K["foot"], -K["half"], z1, "paving"); pad(lo, K["half"], K["foot"], x1, z1, "paving"); pad(0, -K["half"], K["edge"], K["half"], z1, "fl_diagstone"); pad(lo, -K["half"], K["foot"], -K["step"], K["edge"], "paving"); pad(lo, K["step"], K["foot"], K["half"], K["edge"], "paving")
        B = s.B
        for z, w in ((34.1, 1), (42.4, -1)): B.box((0, lo - .03, z - .09 * w), (x1 - x0, .14, .2), "stonetrim", seg=.9, bev=.02)
        for z in (37.4, 38.84): B.box((0, lo - .092, z), (x1 - x0, .03, .07), "railsteel", seg=2, skip="b"); B.box((0, lo - .099, z + (.09 if z < 38 else -.09)), (x1 - x0, .012, .05), "soot", seg=3, skip="b")
        n = 5; r, d = -lo / n, (F["foot"] - F["top"]) / n   # steps of the portico
        for i in range(n): B.box((0, (lo - r * i) / 2, F["top"] + d * (i + .5) - .01), (2 * hw + .0, -lo - r * i, d + .02), "travertine", seg=.8, skip="b" + "n", bev=.012)          # solid down to the pavement
        for sg in (-1, 1): B.box((sg * (hw + .26), lo / 2 + .02, (z0 + F["top"]) / 2 + .55), (.52, -lo + .04, F["top"] - z0 + 1.1), "travertine", seg=.8, skip="b", bev=.02)
        n = 4; r, d = -lo / n, (K["edge"] - K["foot"]) / n  # steps and edge of the depot's platform
        for i in range(n): B.box((0, (lo - r * (n - i - 1)) / 2, K["foot"] + d * (i + .5) + .01), (2 * K["step"], -lo - r * (n - i - 1), d + .02), "bufftrim", seg=.7, skip="b", bev=.01)
        for sg in (-1, 1): a, b = sg * K["step"], sg * K["half"]; B.box(((a + b) / 2, lo / 2, K["edge"] - .06), (abs(b - a), -lo, .12), "buff", seg=.6, skip="b"); B.box(((a + b) / 2, -.035, K["edge"] + .1), (abs(b - a), .075, .42), "bufftrim", seg=.8, bev=.01); B.box((b - sg * .06, lo / 2, (K["edge"] + z1) / 2), (.12, -lo, z1 - K["edge"]), "buff", seg=.6, skip="b"); B.box((b - sg * .1, -.035, (K["edge"] + z1) / 2), (.42, .075, z1 - K["edge"]), "bufftrim", seg=.8, bev=.01); B.box((a + sg * .17, lo / 2 + .03, (K["foot"] + K["edge"]) / 2 - .05), (.34, -lo + .06, K["edge"] - K["foot"] + .14), "bufftrim", seg=.6, skip="b", bev=.02); B.box((sg * 1.67, -.025, z1 + .28), (.98, .05, .6), "bufftrim", seg=.3, skip="b")
    def houses(s, P, D, N, spans, h, m, rg, c, W_, base, rows=((.35, 2.0), (3.75, 1.9), (7.1, 1.7))):  # brick terraces that fade into the fog
        B = s.B; holes = []
        for a, b in spans:
            n = max(1, int((b - a) / 2.7)); holes += [(a + (b - a) * (i + .5) / n - .52, a + (b - a) * (i + .5) / n + .52, y, y + t) for i in range(n) for y, t in rows]
        for a, b in spans:
            for u0, u1, y0, y1 in rects(b - a, h - base, [(q[0] - a, q[1] - a, q[2] - base, q[3] - base) for q in holes if a < q[0] < b]): s.S.quad(P + D * (a + u0) + V(0, base + y0, 0), D * (u1 - u0), (0, y1 - y0, 0), m, (a + u0, y0, a + u1, y1), c, (a + u0, y0, a + u1, y1))
        B.at(P, D, (0, 1, 0), N)
        for u0, u1, y0, y1 in holes:
            sd, fl = 6 * int(rg.integers(0, 12)), y0 - .72; B.quad((u0, y0, -.14), (u1 - u0, 0, 0), (0, y1 - y0, 0), "winpane", uv=(sd - (u1 - u0) / 2, y0 - fl, sd + (u1 - u0) / 2, y1 - fl)); [B.quad(*q, "ext_trim") for q in (((u0, y0, 0), (0, 0, -.14), (0, y1 - y0, 0)), ((u1, y0, -.14), (0, 0, .14), (0, y1 - y0, 0)), ((u0, y1, 0), (0, 0, -.14), (u1 - u0, 0, 0)), ((u0, y0, 0), (u1 - u0, 0, 0), (0, 0, -.14)))]; B.box(((u0 + u1) / 2, y0 - .05, .04), (u1 - u0 + .2, .1, .18), "stonetrim", bev=.01); B.box(((u0 + u1) / 2, y1 + .11, .02), (u1 - u0 + .24, .22, .08), "stonetrim", bev=.01); B.box(((u0 + u1) / 2, (y0 + y1) / 2, -.11), (.035, y1 - y0, .04), "ext_trim"); [B.box(((u0 + u1) / 2, y0 + (y1 - y0) * k, -.105), (u1 - u0, w, .05), "ext_trim") for k, w in ((.5, .055), (.25, .025), (.75, .025))]
        for a, b in spans: B.rail((a, h, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), b - a, prof("crown", .38, .42), "stonetrim", caps=True, seg=1); B.rail((a, 3.2, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), b - a, prof("rail", .08, .14), "stonetrim", seg=1); B.box(((a + b) / 2, base + .3, .03), (b - a, .6, .07), "stonetrim", seg=1, skip="nb"); B.quad((a, h, 0), (b - a, 0, 0), (0, 2.6, -3.4), "slate", nu=int(b - a), nv=3)
        B.at()
    def leaf(s, c, a, r0, y0, h, out, w, m):                # one acanthus leaf of a capital
        O = V(math.cos(a), 0, math.sin(a)); T = V(-math.sin(a), 0, math.cos(a)); g = []
        for i in range(7):
            t = i / 6; r = r0 + out * (t ** 2.6); y = y0 + h * (t if t < .84 else .84 + (t - .84) * -.35); ww = w * (1 - .55 * t ** 3) * (1 if i % 2 == 0 else .8); g.append([V(*c) + O * (r - .22 * w * abs(k) ** 1.5) + T * ww * k + V(0, y, 0) for k in (-1, -.5, 0, .5, 1)])
        s.B.grid(g, [[(.2 * j, t_ * .12) for j in range(5)] for t_ in range(7)], m, flip=True)
    def column(s, x, z, h=9.6, r=.6):
        B = s.B; m = "stonetrim"; B.box((x, .11, z), (r * 2.7, .22, r * 2.7), m, bev=.012); B.lathe([(r * 1.27, .22), (r * 1.31, .29), (r * 1.27, .37), (r * 1.12, .4), (r * 1.08, .46), (r * 1.15, .52), (r * 1.14, .58), (r * 1.04, .61), (r * 1.0, .66)], (x, 0, z), m, 32)
        H = h - 1.35; B.lathe([(r * (1 - .13 * (k / 14) ** 1.7), .64 + (H - .64) * k / 14) for k in range(15)] + [(r * .93, H + .02), (r * .93, H + .08), (r * .87, H + .1)], (x, 0, z), "granite", 32)
        c = (x, 0, z); B.lathe([(r * .86, H + .08), (r * .84, H + .5), (r * .92, H + .85), (r * 1.0, H + 1.12), (r * 1.03, H + 1.16)], c, m, 24)
        for i in range(8): s.leaf(c, i * math.pi / 4, r * .845, H + .1, .5, .12, .24, m); s.leaf(c, (i + .5) * math.pi / 4, r * .83, H + .1, .86, .13, .22, m)
        for i in range(4):                                  # the corner scrolls
            a = math.pi / 4 + i * math.pi / 2; O = V(math.cos(a), 0, math.sin(a)); p = lambda q, y: V(x, y, z) + O * q; B.tube([p(r * .85, H + .72), p(r * .95, H + .98), p(r * 1.08, H + 1.1)] + [p(r * 1.14 + .085 * math.cos(t), H + 1.03 + .085 * math.sin(t)) for t in np.linspace(1.9, -3.6, 9)], [.05, .05, .055, .055, .05, .048, .045, .042, .04, .036, .03, .02], m, 6)
        B.box((x, h - .09, z), (r * 2.1, .18, r * 2.1), m, bev=.025)
    def street_wall(s, k, f):
        F = L["front"]; side = f["side"]; P, D, N = V(f["p"][0], 0, f["p"][1]), V(f["d"][0], 0, f["d"][1]), V(f["n"][0], 0, f["n"][1]); l, h = f["len"], f["h"]; B = s.B; lo = F["low"] - .02; rg = np.random.default_rng(ord(side)); H = [(q["u0"], q["u1"], q["y0"], q["y1"]) for q in f["holes"]]
        if side in "EW": return
        c = s.S.chart(l, h - lo, 40); s.face[k] = c; uc = (H[0][0] + H[0][1]) / 2; half = 14.0 if side == "N" else F["mark"]["half"]
        [s.door(P, D, N, q["u0"], q["u1"], q["y1"], q["to"]) for q in f["holes"]]
        s.houses(P, D, N, [(0, uc - half - .6), (uc + half + .6, l)], 11.2, "ext_brick" if side == "N" else "ext_brown", rg, c, l, lo)
        (s.pantheon if side == "N" else s.station)(P, D, N, f, c, uc, half, H[0], lo)
    def pantheon(s, P, D, N, f, c, uc, half, door, lo):
        F = L["front"]; B = s.B; tr = "stonetrim"; h = f["h"]; z0 = float(P[2]); u0, u1, _, y1 = door; hw = F["half"]; cy = 9.6
        for a, b, y0, yy in rects(2 * half, h - lo, [(u0 - uc + half, u1 - uc + half, -lo, y1 - lo), (half - 1.3, half + 1.3, y1 + .55 - lo, 6.4 - lo)] + [(half + e - .78, half + e + .78, 1.01 - lo, 5.18 - lo) for e in (-5.8, 5.8)]): s.S.quad(P + D * (uc - half + a) + V(0, lo + y0, 0), D * (b - a), (0, yy - y0, 0), "travertine", (a, y0, b, yy), c, (uc - half + a, y0, uc - half + b, yy))
        for sg in (-1, 1): B.quad((sg * half, lo, z0), (0, 0, -4), (0, h - lo, 0), "travertine", nu=4, nv=12) if sg > 0 else B.quad((-half, lo, z0 - 4), (0, 0, 4), (0, h - lo, 0), "travertine", nu=4, nv=12)
        B.at(P, D, (0, 1, 0), N); X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); [B.box((uc + sg * (half + .3), (lo + 11.2) / 2 - .05, -.12), (.66, 11.3 - lo, .36), tr, seg=.7, bev=.02) for sg in (-1, 1)]
        for y, w, q in ((h, .6, .6), (12.2, .3, .34)): B.rail((uc - half, y, 0), X, Z, Y, 2 * half, prof("crown", w, q), tr, caps=True, seg=1)
        for i in range(8):                                  # flat pilasters behind the columns
            u = uc + (i - 3.5) * 2.9
            if abs(u - uc) > 2: B.box((u, cy / 2 - .5, .07), (1.0, cy - 1.0, .14), tr, seg=.8, bev=.012); B.box((u, .2, .1), (1.16, .4, .22), tr, bev=.015); B.box((u, cy - .55, .12), (1.1, .9, .24), tr, bev=.03); B.box((u, cy - .07, .16), (1.24, .14, .34), tr, bev=.02)
        # the great doorway, a bronze grille over it, bronze leaves folded back
        W = 1.3; pr = prof("case", .55, .16); top = 6.4; B.rail((uc - W - .55, 0, 0), Y, X, Z, top + .55, pr, tr, 0, 1); B.rail((uc + W + .55, 0, 0), Y, (-1, 0, 0), Z, top + .55, pr, tr, 0, 1); B.rail((uc - W - .55, top + .55, 0), X, (0, -1, 0), Z, 2 * W + 1.1, pr, tr, 1, 1); B.box((uc, top + .8, .2), (2 * W + 1.5, .5, .4), tr, bev=.02); B.rail((uc - W - .85, top + 1.35, 0), X, Z, Y, 2 * W + 1.7, prof("crown", .6, .34), tr, caps=True)
        [B.box((uc + sg * (W + .42), top + .55, .22), (.24, .75, .34), tr, bev=.05) for sg in (-1, 1)]
        for sg in (-1, 1): B.quad((uc + sg * W, 0, 0), (0, 0, -.25), (0, top, 0), "bronze", nv=10) if sg < 0 else B.quad((uc + W, 0, -.25), (0, 0, .25), (0, top, 0), "bronze", nv=10)
        B.quad((uc - W, top, 0), (0, 0, -.25), (2 * W, 0, 0), "bronze", nv=4); B.box((uc, y1 + .28, -.06), (2 * W, .54, .3), "bronze", seg=.4, bev=.02); B.quad((uc - W, y1 + .5, -.24), (2 * W, 0, 0), (0, top - y1 - .5, 0), "glow", nu=6, nv=6)
        for i in range(9): B.box((uc - W + 2 * W * i / 8, (y1 + .55 + top) / 2, -.12), (.045, top - y1 - .5, .06), "bronze")
        for j in range(8): B.box((uc, y1 + .55 + (top - y1 - .55) * j / 7, -.115), (2 * W, .04, .05), "bronze"); [B.ball((uc - W + 2 * W * i / 8, y1 + .55 + (top - y1 - .55) * j / 7, -.08), .04, "bronze", 8, 5) for i in range(9)] if j % 2 else None
        for u in (uc - 5.8, uc + 5.8):                      # tall niches with an urn
            [B.rail((u + e * 1.0, 1.0, 0), Y, (-e, 0, 0), Z, 3.4, prof("case", .22, .1), tr, 1, 0) for e in (-1, 1)]; B.box((u, .93, .2), (2.3, .16, .52), tr, bev=.025); B.box((u, .81, .15), (2.1, .09, .36), tr, bev=.02); [B.box((u + e, .58, .11), (.22, .4, .24), tr, bev=.03) for e in (-.76, .76)]
            B.tube([(u + .89 * math.cos(a), 4.4 + .89 * math.sin(a), .05) for a in np.linspace(math.pi, 0, 25)], .1, tr, 10); s.niche(u, 1.01, 4.4, .78, .6, "stonetrim", "travertine"); s.urn(u, 1.01, .0, 1.4)
        B.at()
        # portico: columns, beams, ceiling, pediment, roof
        [s.column(*q, h=cy) for q in F["cols"]]; zf = F["cols"][0][1]; bw = 1.34
        def beam(x, z, w, d):
            B.box((x, cy + .42, z), (w, .84, d), tr, seg=1, skip="t"); B.box((x, cy + 1.3, z), (w - .06, .94, d - .06), tr, seg=1, skip="tb")
        beam(0, zf, 2 * 10.15 + bw, bw); [beam(x, (zf + z0) / 2 - bw / 4, bw, zf - z0 - bw / 2) for x in (-10.15, 10.15, -4.35, 4.35)]
        for i in range(3): B.rail((-10.15 - bw / 2, cy + .3 * i + .01, zf + bw / 2 + .012 * i), (1, 0, 0), (0, 0, 1), (0, 1, 0), 20.3 + bw, [(0, .28), (.03, .28), (.03, 0), (0, 0)], tr, seg=1)
        s.flat(cy + 1.6, -10.1, z0, 10.1, zf, "ceil", up=False, dens=24); [B.box((x, cy + 1.5, (zf + z0) / 2), (.22, .2, zf - z0), tr, skip="tns", bev=.02) for x in np.arange(-8.7, 9, 1.45)]; [B.box((0, cy + 1.5, z), (20.2, .19, .22), tr, skip="tew", bev=.02) for z in np.arange(z0 + 1.2, zf - .6, 1.3)]
        ey = cy + 1.77; ex = 10.15 + bw / 2; ow_ = ex + .55; ez = zf + bw / 2; B.rail((-ex, ey + .46, ez), (1, 0, 0), (0, 0, 1), (0, 1, 0), 2 * ex, prof("crown", .55, .5), tr, -1, -1, seg=1); [B.box((x, ey - .02, ez + .2), (.16, .15, .38), tr) for x in np.arange(-ex + .2, ex, .52)]; B.box((0, ey - .05, ez - .03), (2 * ex + .02, .14, .16), tr, seg=1); [B.box((sg * (ex - .03), ey - .05, (ez + z0) / 2), (.16, .14, ez - z0), tr, seg=1) for sg in (-1, 1)]
        for sg in (-1, 1): B.rail((sg * ex, ey + .46, ez if sg > 0 else z0), (0, 0, -1 if sg > 0 else 1), (sg, 0, 0), (0, 1, 0), ez - z0, prof("crown", .55, .5), tr, -1 if sg > 0 else 0, 0 if sg > 0 else -1, seg=1); B.box((sg * (ow_ - .05), ey + .67, (z0 + ez + .5) / 2 - .2), (.1, .46, ez + .5 - z0 + .4), tr, seg=.8)
        b0 = ey + .46; ap = 4.7; ow = ex + .55; g = [[V(-ex + 2 * ex * i / 24, b0 + (ap - .25) * max(0, 1 - abs(i / 12 - 1)) * j / 6, ez - .12) for i in range(25)] for j in range(7)]; B.grid(g, [[(2 * ex * i / 24, g[j][i][1]) for i in range(25)] for j in range(7)], "travertine", flip=False)
        pf = [(p[0] * 1.15, p[1] + .42) for p in prof("crown", .55, .5)]; qf = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(pf, pf[1:])])])          # the sloping cornices, cut to meet exactly at the peak
        L_ = math.hypot(ow, ap)
        for sg in (-1, 1):
            d = unit(V(-sg * ow, ap, 0)); up = unit(V(sg * ap, ow, 0)); O = V(sg * ow, b0 - .02, ez - .1); e = [-(O[0] + up[0] * b) / d[0] for _, b in pf]; f0 = [b * ap / ow for _, b in pf]; pt = lambda k, t: O + V(0, 0, pf[k][0]) + up * pf[k][1] + d * (f0[k] + (e[k] - f0[k]) * t / 14); B.grid([[pt(k, t) for k in range(len(pf))] for t in range(15)], [[(f0[k] + (e[k] - f0[k]) * t / 14, qf[k]) for k in range(len(pf))] for t in range(15)], tr, flip=np.dot(np.cross(d, V(0, 0, 1)), up) > 0); q = [pt(k, 0) for k in range(len(pf))]; q = [q[0] * (1, 1, 0) + V(0, 0, z0 + .2)] + q + [q[-1] * (1, 1, 0) + V(0, 0, z0 + .2)]; w = np.cross(q[2] - q[1], q[-3] - q[1])[0] * sg; q = q if w > 0 else q[::-1]; B.add(q, [list(range(len(q)))], [[(p[2], p[1]) for p in q]], tr)
            n_ = 21; [B.box(V(sg * ow, b0, ez + .1) + d * L_ * (i + .5) / n_ - up * .16, (.16, .15, .34), tr) for i in range(1, n_)]
            a, b = V(sg * ow, b0 + .42, ez + .5), V(0, b0 + ap + .42, ez + .5); g = [[a + (b - a) * j / 8 + V(0, 0, -(ez + .5 - z0 + 3) * i / 8) for i in range(9)] for j in range(9)]; B.grid(g, [[(i * 1.1, L_ * j / 8) for i in range(9)] for j in range(9)], "slate", flip=sg > 0)
        # bronze family tree in the pediment, in a wreath
        cx, cyy, zz = 0, b0 + 1.62, ez - .02; B.tube([(cx + 1.3 * math.cos(a), cyy + 1.3 * math.sin(a), zz) for a in np.linspace(0, 2 * math.pi, 49)], .06, "bronze", 8); rg = np.random.default_rng(3)
        for i in range(60): a = 2 * math.pi * i / 60; r = 1.3 + (.1 if i % 2 else -.1); B.ball((cx + r * math.cos(a), cyy + r * math.sin(a), zz + .03), (.085, .085, .03), "bronze", 7, 4)
        def grow(p, a, l, r, k):
            q = (p[0] + l * math.cos(a), p[1] + l * math.sin(a), zz + .02); B.tube([p, ((p[0] + q[0]) / 2 + .03 * math.sin(a * 7), (p[1] + q[1]) / 2, zz + .03), q], [r, r * .85, r * .7], "bronze", 6)
            if k == 0: B.ball(q, (.07, .07, .03), "bronze", 7, 4); return
            [grow(q, a + e + float(rg.uniform(-.1, .1)), l * .76, r * .68, k - 1) for e in (-.42, .42)]
        grow((cx, cyy - 1.12, zz + .02), math.pi / 2, .72, .11, 4)
        s.r["sign"] = dict(o=[0, cy + 1.3, ez - .02], n=[0, 1], w=17.0, h=.8, style="cut")
        s.rotunda(z0)
        for x, z in ((-7.25, 26.2), (0, 26.2), (7.25, 26.2)): B.tube([(x, cy + 1.5, z), (x, 6.3, z)], .014, "bronze", 5); s.lamp6(x, 5.2, z)
        s.lights.append(("AREA", (0, 1.5, z0 - .3), (0, 0, 1), 60, (1, .84, .62), (2.4, 2.7)))
    def lamp6(s, x, y, z):                                  # a six-sided bronze lantern, lit: clear panes, and a frosted glass with a bright mantle inside
        B = s.B; c = (x, y, z); B.lathe([(.012, -.3), (.05, -.25), (.03, -.2), (.09, -.15), (.2, -.09), (.36, -.05), (.38, 0), (.36, .03), (.02, .03)], c, "bronze", 6); B.lathe([(.36, .86), (.42, .89), (.42, .94), (.35, .98), (.2, 1.16), (.12, 1.22), (.13, 1.27), (.07, 1.32), (.05, 1.4), (.015, 1.42)], c, "bronze", 6); B.lathe([(.02, .86), (.36, .86)], c, "bronze", 6)
        p = [(x + .34 * math.cos(a), z + .34 * math.sin(a)) for a in np.arange(6) * math.pi / 3]; [B.tube([(u, y + .02, w), (u, y + .87, w)], .017, "bronze", 6) for u, w in p]
        for (u0, w0), (u1, w1) in zip(p, p[1:] + p[:1]): [B.tube([(u0, y + h_, w0), (u1, y + h_, w1)], .011, "bronze", 5) for h_ in (.06, .62, .82)]; B.quad((u0, y + .04, w0), (u1 - u0, 0, w1 - w0), (0, .82, 0), "pane"); B.quad((u1, y + .04, w1), (u0 - u1, 0, w0 - w1), (0, .82, 0), "pane")
        B.lathe([(.05, .03), (.05, .12), (.13, .18), (.17, .32), (.165, .5), (.11, .66), (.07, .74), (.001, .75)], c, "glow", 24); B.lathe([(.055, .2), (.18, .3), (.18, .38), (.055, .48)], c, "lamp", 16); s.lights.append(("POINT", (x, y + .4, z), None, 900, GAS, .3))
    def niche(s, u, y0, ys, w, dep, m, wall):               # a round-backed recess with a half dome, open to the front
        B = s.B; T = np.linspace(0, math.pi, 21); B.grid([[(u + w * math.cos(t), y, -dep * math.sin(t)) for y in np.linspace(y0, ys, 13)] for t in T], [[(w * t, y) for y in np.linspace(y0, ys, 13)] for t in T], m); E = np.linspace(0, math.pi / 2, 9)
        B.grid([[(u + w * math.cos(t) * math.cos(e), ys + w * math.sin(e), -dep * math.sin(t) * math.cos(e)) for e in E] for t in T], [[(w * t, ys + w * e) for e in E] for t in T], m); B.grid([[(u + r * w * math.cos(t), y0, -r * dep * math.sin(t)) for r in np.linspace(0, 1, 5)] for t in T], [[(r * t, r) for r in np.linspace(0, 1, 5)] for t in T], m)
        B.grid([[(u + w * math.cos(t), ys + w * math.sin(t) * (1 - k) + w * k, 0) for k in np.linspace(0, 1, 3)] for t in T], [[(u + w * math.cos(t), ys + w * math.sin(t) * (1 - k) + w * k) for k in np.linspace(0, 1, 3)] for t in T], wall)
    def urn(s, u, y, z, k=1):                               # a bronze garden urn with two handles
        B = s.B; B.box((u, y + .035, z), (.46 * k, .07, .46 * k), "bufftrim" if s.B is None else "stonetrim", bev=.012); y += .07; B.lathe([(r * k, h * k) for r, h in smooth([(.165, 0), (.175, .03), (.16, .055), (.07, .13), (.062, .2), (.1, .25), (.23, .42), (.29, .64), (.285, .8), (.21, .93), (.17, .98), (.165, 1.02), (.215, 1.1), (.25, 1.13), (.25, 1.15), (.22, 1.15), (.15, 1.04)], 3)], (u, y, z), "bronze", 40); [B.tube([(u + sg * a * k, y + b * k, z) for a, b in smooth([(.2, .96), (.3, 1.0), (.36, .92), (.35, .8), (.285, .72)], 4)], .017 * k, "bronze", 8) for sg in (-1, 1)]
    def rotunda(s, z0):                                     # one storey for every century, going up into the cloud
        B = s.B; tr = "stonetrim"; R_, cz = 17.2, z0 - 15.6; a0, a1 = 188, 352; base = 12.0; n = 5          # lathe turns the other way round, so this is the half that faces the street
        for k in range(n):
            y = base + 7 * k - 5; r = R_ - .55 * k; top = y + 7; B.lathe([(r, max(y, 9) + 7 * j / 5 * (1 if k else .56)) for j in range(6)], (0, 0, cz), "travertine", 72, 1, 1, None, a0, a1); q = prof("crown", .7, .6)[::-1]; B.lathe([(r + a, top + b) for a, b in q] + [(r - .6, top)], (0, 0, cz), tr, 72, 1, 1, None, a0, a1); B.lathe([(r, top - 1.1), (r + .12, top - 1.05), (r + .12, top - .9), (r, top - .85)], (0, 0, cz), tr, 72, 1, 1, None, a0, a1)
            if not k: continue
            for a in np.arange(20, 161, 10.0):
                t = math.radians(a); o = V(r * math.cos(t), y, cz + r * math.sin(t)); O = V(math.cos(t), 0, math.sin(t)); T = V(math.sin(t), 0, -math.cos(t)); B.at(o, T, (0, 1, 0), O); w, hh = (1.5, 3.1) if k < 3 else (1.25, 2.9) if k == 3 else (1.0, 3.2); yb = 1.6; lit = (int(a) // 10 + k * 3) % 5 < 3; sd = 6 * ((int(a) // 10 * 5 + k * 3) % 12); B.quad((-w / 2, yb, .035), (w, 0, 0), (0, hh, 0), "winpane", uv=(sd - w / 2, yb, sd + w / 2, yb + hh)); [B.box((x, yb + hh / 2, .1), (.2, hh + .2, .22), tr) for x in (-w / 2 - .1, w / 2 + .1)]; B.box((0, yb - .12, .16), (w + .7, .22, .36), tr); [B.box((x, yb + hh / 2, .06), (.05, hh, .05), "bronze") for x in ((0,) if k < 4 else (-w / 6, w / 6))]; [B.box((0, yb + hh * j / 4, .06), (w, .045, .05), "bronze") for j in range(1, 4)]
                if k % 2: p = [(w / 2 * math.cos(x), yb + hh + w / 2 * math.sin(x), .05) for x in np.linspace(0, math.pi, 11)]; B.add([(q_[0], q_[1], .035) for q_ in p], [list(range(11))], [[(q_[0] + sd, q_[1]) for q_ in p]], "winpane"); B.tube([((w / 2 + .1) * math.cos(x), yb + hh + (w / 2 + .1) * math.sin(x), .08) for x in np.linspace(0, math.pi, 13)], .13, tr, 6)
                else: B.box((0, yb + hh + .2, .14), (w + .6, .3, .3), tr); [B.rail((x0_, yb + hh + .35, .02), unit(V(dx, .42, 0)), (0, 0, 1), unit(V(-.42 * (1 if dx > 0 else -1), 1, 0)), (w / 2 + .42) * 1.085, [(0, .16), (.34, .16), (.3, 0), (0, 0)] if dx > 0 else [(0, .16), (.34, .16), (.3, 0), (0, 0)], tr) for x0_, dx in ((-w / 2 - .42, 1),)]; B.box((0, yb + hh + .42, .12), (w * .7, .16, .2), tr)
                B.at()
            for a in np.arange(15, 166, 10.0):              # half columns between the windows
                t = math.radians(a); x, z = (r + .08) * math.cos(t), cz + (r + .08) * math.sin(t); B.lathe([(.4, y + .05), (.4, y + .3), (.32, y + .36), (.29, y + 5.4), (.33, y + 5.5), (.42, y + 5.8), (.42, y + 5.95)], (x, 0, z), tr, 10)
    def station(s, P, D, N, f, c, uc, half, door, lo):      # Mark's museum: a great domed Roman station, for a family of railway people
        K = L["front"]["mark"]; B = s.B; st, tr, br = "buff", "bufftrim", "bronze"; u0, u1, _, y1 = door; H = 12.4; r = 2.1; sp = 5.2; ar = [uc - 6.6, uc, uc + 6.6]; X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); top = sp + r
        holes = [(a - r - uc + half, a + r - uc + half, (1.1 if a != uc else 0) - lo, top - lo) for a in ar] + [(half + e - .62, half + e + .62, 1.6 - lo, 5.22 - lo) for e in (-12.45, 12.45)]
        for a, b, y0, yy in rects(2 * half, H - lo, holes): s.S.quad(P + D * (uc - half + a) + V(0, lo + y0, 0), D * (b - a), (0, yy - y0, 0), st, (a, y0, b, yy), c, (uc - half + a, y0, uc - half + b, yy))
        for sg in (-1, 1): B.quad((-half, 4.6, 47), (0, 0, 5), (0, H - 4.6, 0), st, nu=4, nv=8) if sg > 0 else B.quad((half, 4.6, 52), (0, 0, -5), (0, H - 4.6, 0), st, nu=4, nv=8)
        B.at(P, D, (0, 1, 0), N); [B.box((uc + sg * (half + .3), (lo + 11.2) / 2 - .05, -.12), (.66, 11.3 - lo, .36), tr, seg=.7, bev=.02) for sg in (-1, 1)]
        for a in ar:
            mid = a == uc; T = np.linspace(0, math.pi, 25); arc = [(a + r * math.cos(t), sp + r * math.sin(t)) for t in T]; out = [(a + max(-r, min(r, 3 * r * math.cos(t))) , top if abs(math.cos(t)) < 1 / 1.0001 and math.sin(t) * 3 * r > r else sp + 3 * r * math.sin(t)) for t in T]
            for i in range(24): p = (arc[i], out[i], out[i + 1], arc[i + 1]); B.add([(*q, 0) for q in p], [[0, 1, 2, 3]], [[tuple(q) for q in p]], st)
            for i in range(24): B.quad((*arc[i], 0), np.subtract((*arc[i + 1], 0), (*arc[i], 0)), (0, 0, -.48), tr)
            y0 = 0 if mid else 1.1; B.quad((a - r, y0, 0), (0, 0, -.48), (0, sp - y0, 0), tr, nv=6); B.quad((a + r, y0, -.48), (0, 0, .48), (0, sp - y0, 0), tr, nv=6)
            for q0, q1, z in ((r, r + .16, .1), (r + .16, r + .34, .15), (r + .34, r + .48, .21)):       # mouldings round the arch
                g = [[(a + q * math.cos(t), sp + q * math.sin(t), e) for q, e in ((q0, 0), (q0, z), (q1, z), (q1, 0))] for t in T]; B.grid(g, [[(i * .3, .1 * j) for j in range(4)] for i in range(25)], tr); [B.box((a + sg * (q0 + q1) / 2, (y0 + sp) / 2, z / 2), (q1 - q0, sp - y0, z), tr, seg=.8, skip="n") for sg in (-1, 1)]
            B.box((a, top + .22, .2), (.52, .95, .42), tr, bev=.04); [B.box((a + sg * (r + .24), sp, .13), (.62, .24, .36), tr, bev=.02) for sg in (-1, 1)]
            yb = y1 + .35 if mid else .9; q = [(a - r, yb), (a + r, yb), (a + r, sp)] + arc[1:-1] + [(a - r, sp)]; ce = [(a, 3.6 if not mid else 4.4)]; m = len(q); B.add([(*k, -.47) for k in q + ce], [[i, (i + 1) % m, m] for i in range(m)], [[q[i], q[(i + 1) % m], ce[0]] for i in range(m)], "litpane")
            for k in range(1, 6): x = -r + 2 * r * k / 6; B.box((a + x, (yb + sp + math.sqrt(r * r - x * x)) / 2, -.42), (.07 if k in (2, 4) else .04, sp + math.sqrt(r * r - x * x) - yb, .09), br)
            for y in np.arange(yb + .02, sp + .1, .82): B.box((a, y, -.42), (2 * r, .05, .08), br)
            B.tube([(a + r * .55 * math.cos(t), sp + r * .55 * math.sin(t), -.42) for t in T], .035, br, 5); B.box((a, sp, -.4), (2 * r, .12, .14), br)
            if not mid: B.box((a, 1.02, .1), (2 * r + .9, .18, .5), tr, bev=.02); B.box((a, .98, -.26), (2 * r, .24, .42), tr, seg=.8); B.box((a, .5, .02), (2 * r, .84, .1), st, seg=.8); s.ring(a - 1.8, .24, 3.6, .56, .05, .03, tr, .07)
            else:
                [B.box((a + sg * (r + u1 - uc) / 2, yb / 2, -.34), (r - (u1 - uc), yb, .26), br, seg=.3, bev=.02) for sg in (-1, 1)]; B.box((a, y1 + .18, -.33), (2 * r, .36, .28), br, seg=.2, bev=.02); [s.ring(a + sg * (r + u1 - uc) / 2 - .3, .3 + k * 1.25, .6, 1.1, .035, .02, br, -.212) for sg in (-1, 1) for k in range(2)]
        # paired fluted columns, each pair with its own piece of entablature, and a bronze globe on top
        ch = 8.3
        for x in (-9.94, -3.3, 3.3, 9.94):
            u = uc - x if 0 else uc + x; zc = 1.4
            B.box((u, .32, zc), (2.35, .64, 1.2), tr, seg=.8, bev=.02); [(B.box((u + e, ch / 2, .08), (.8, ch, .16), tr, seg=.6, bev=.015), B.box((u + e, .3, .11), (.96, .6, .24), tr, seg=.5, bev=.02)) for e in (-.58, .58)]
            for e in (-.58, .58): s.ionic(u + e, zc, .64, ch, .41, N, P, D)
            for y, hh, w, d in ((ch + .2, .4, 2.2, 2.0), (ch + .68, .56, 2.12, 1.94)): B.box((u, y, d / 2), (w, hh, d), tr, seg=.8, bev=.012)
            for sd in range(3): o, dr, ou, l = (((u - 1.1, ch + 1.42, 1.97), X, Z, 2.2), ((u + 1.1, ch + 1.42, 1.97), (0, 0, -1), X, 1.97), ((u - 1.1, ch + 1.42, 0), Z, (-1, 0, 0), 1.97))[sd]; B.rail(o, dr, ou, Y, l, prof("crown", .42, .46), tr, (0 if x == 3.3 else -1) if sd == 0 else -1 if sd == 1 else 0, (0 if x == -3.3 else -1) if sd == 0 else -1 if sd == 2 else 0, seg=.8) if not (sd == 1 and x == -3.3 or sd == 2 and x == 3.3) else None
            B.quad((u - 1.5, ch + 1.42, 2.38), (3.0, 0, 0), (0, 0, -2.38), tr, nu=2, nv=2); B.box((u, ch + 1.85, 1.05), (1.5, .86, 1.3), tr, seg=.6, bev=.02); B.lathe([(.3, 0), (.34, .06), (.16, .16), (.13, .3), (.2, .36)], (u, ch + 2.28, 1.05), br, 20); B.ball((u, ch + 3.0, 1.05), .44, br, 24, 14); [B.tube([(u + .47 * math.cos(t) * math.cos(q), ch + 3.0 + .47 * math.sin(t), 1.05 + .47 * math.cos(t) * math.sin(q)) for t in np.linspace(-1.5, 1.5, 13)], .018, br, 5) for q in np.arange(0, 6.28, math.pi / 4)]
        B.box((uc, ch + .68, .1), (2 * half, .56, .2), tr, seg=1, skip="n"); B.box((uc, ch + .2, .13), (2 * half, .36, .26), tr, seg=1, skip="n"); B.rail((uc - half, ch + 1.42, 0), X, Z, Y, 2 * half, prof("crown", .42, .46), tr, seg=1, caps=True); B.rail((uc - half, H, 0), X, Z, Y, 2 * half, prof("crown", .5, .5), tr, seg=1, caps=True)
        for a, b in ((-8.7, -4.6), (4.6, 8.7)): s.ring(uc + a, ch + 1.72, b - a, 1.7, .08, .05, tr); s.wheel((uc + (a + b) / 2, ch + 2.55, .06), .62)
        s.nameboard(P, D, N, uc, ch, tr, br); n_ = int(2 * half / .3); [B.box((uc - half + .15 + i * .3, ch + .9, .28), (.15, .13, .17), tr, seg=2, skip="nt") for i in range(n_) if not any(abs(-half + .15 + i * .3 - x) < 1.2 for x in (-9.94, -3.3, 3.3, 9.94)) and abs(-half + .15 + i * .3) > 2.2]; [B.box((uc - half + .15 + i * .3, H - .55, .1), (.15, .13, .2), tr, seg=2, skip="nt") for i in range(n_)]
        for x in (-9.94, -3.3, 3.3, 9.94): [B.box((uc + x - 1.0 + i * .286, ch + .9, 2.02), (.14, .13, .17), tr, seg=2, skip="nt") for i in range(8)]
        for i in range(15): B.box((uc - 2.1 + i * .3, ch + .9, 2.04), (.14, .13, .17), tr, seg=2, skip="nt")
        # attic with the clock
        A = 3.9; B.box((uc, H + A / 2, -.6), (7.6, A, 1.6), st, seg=.3, skip="b"); [B.box((uc + sg * 3.35, H + A / 2, .26), (.8, A, .2), tr, seg=.35, bev=.02) for sg in (-1, 1)]; B.rail((uc - 3.8, H + A + .1, .2), X, Z, Y, 7.6, prof("crown", .45, .4), tr, caps=True); a0 = math.asin(3.9 / 5.6); g = [[(uc + 5.6 * math.sin(t), H + A + .1 - 5.6 * math.cos(a0) + 5.6 * math.cos(t) + e, z) for e, z in ((0, .2), (.05, .62), (.32, .66), (.34, -1.2))] for t in np.linspace(-a0, a0, 21)]; B.grid(g, [[(i * .4, j * .3) for j in range(4)] for i in range(21)], tr); q = [(uc + 5.6 * math.sin(t), H + A + .1 - 5.6 * math.cos(a0) + 5.6 * math.cos(t), .19) for t in np.linspace(a0, -a0, 21)]; B.add(q, [list(range(21))], [[(k[0], k[1]) for k in q]], st)
        o = (uc, H + 1.95, .24); R_ = 1.42; B.tube([(o[0] + R_ * math.cos(t), o[1] + R_ * math.sin(t), o[2] + .08) for t in np.linspace(0, 2 * math.pi, 49)], .13, br, 8); q = [(o[0] + R_ * math.cos(t), o[1] + R_ * math.sin(t), o[2] + .04) for t in np.linspace(0, 2 * math.pi, 41)[:-1]]; B.add(q, [list(range(40))], [[(k[0], k[1]) for k in q]], "clockface")
        for i in range(12): t = i * math.pi / 6; B.box((o[0] + 1.02 * math.sin(t), o[1] + 1.02 * math.cos(t), o[2] + .06), (.07 if i % 3 else .1, .07 if i % 3 else .1, .03), "fr_black")
        for t, l, w in ((-.98, .62, .08), (1.05, .92, .055)): d = V(math.sin(t), math.cos(t), 0); B.tube([V(*o) - d * .18 + V(0, 0, .09), V(*o) + d * l + V(0, 0, .09)], [w, w * .35], "fr_black", 6, sq=.4)
        for sg in (-1, 1):                                  # the scrolls beside the clock: solid, leaning on its wall and resting on the cornice
            p = [(uc + sg * (4.95 + 1.15 * math.cos(t)), H + 2.95 + 2.45 * math.sin(t)) for t in np.linspace(math.pi, 1.5 * math.pi, 17)]; q = p + [(uc + sg * 5.2, H + .5), (uc + sg * 5.2, H), (uc + sg * 3.8, H)]; q = q if sg > 0 else q[::-1]; k_ = len(q); ar_ = sum(q[i][0] * q[(i + 1) % k_][1] - q[(i + 1) % k_][0] * q[i][1] for i in range(k_)); q = q if ar_ > 0 else q[::-1]; B.add([(*a_, .12) for a_ in q], [list(range(k_))], [[tuple(a_) for a_ in q]], tr); B.tube([(*a_, .06) for a_ in p] + [(uc + sg * (5.0 + (.34 - .013 * i) * math.sin(i * .42)), H + .5 - (.34 - .013 * i) * (math.cos(i * .42) - 1) - .34 + (.34 if 0 else 0) + .34, .1 + .004 * i) for i in range(1, 24)], [.12] * 17 + [.1 - .003 * i for i in range(1, 24)], tr, 10); B.ball((uc + sg * 5.0, H + .84, .2), (.1, .1, .08), tr, 14, 8)
        for a, b in ((-half + .3, -5.3), (5.3, half - .3)):   # balustrade along the roof
            n = int((b - a) / .42); B.box((uc + (a + b) / 2, H + .1, -.3), (b - a, .2, .36), tr, seg=1); B.box((uc + (a + b) / 2, H + 1.0, -.3), (b - a, .16, .36), tr, seg=1, bev=.02); [B.lathe([(.09, .2), (.07, .28), (.13, .46), (.06, .72), (.09, .8), (.09, .92)], (uc + a + (b - a) * (i + .5) / n, H, -.3), tr, 8) for i in range(n)]; [B.box((uc + x, H + .58, -.3), (.42, 1.16, .46), tr, bev=.02) for x in (a, (a + b) / 2, b)]
        for sg in (-1, 1):                                  # end pavilions: a niche with an urn
            u = uc + sg * 12.45; B.box((u, .5, .07), (2.0, 1.0, .14), st, seg=.8, bev=.02); w = .62; pts = [(u + w * math.cos(t), 4.6 + w * math.sin(t), .05) for t in np.linspace(0, math.pi, 15)]; B.tube(pts, .09, tr, 7); [B.box((u + e * w, 3.1, .05), (.17, 3.0, .12), tr) for e in (-1, 1)]; s.niche(u, 1.6, 4.6, w, .52, "bufftrim", st); B.box((u, 1.5, .18), (1.6, .2, .44), tr, bev=.02); s.urn(u, 1.6, .02, 1.12)
        B.at()
        # the stepped dome, in red enamelled metal
        cz, R0 = 47 + 11.6, 8.4; C0 = (0, 0, cz); a0, a1 = -8, 188; yb = H + 3.4; B.quad((9.4, H - .2, 49.4), (-18.8, 0, 0), (0, 3.7, 0), st, nu=16, nv=4); B.quad((9.4, H - .2, 60), (0, 0, -10.6), (0, 3.7, 0), st, nu=8, nv=4); B.quad((-9.4, H - .2, 49.4), (0, 0, 10.6), (0, 3.7, 0), st, nu=8, nv=4); B.rail((9.4, H + 3.5, 49.4), (-1, 0, 0), (0, 0, -1), (0, 1, 0), 18.8, prof("crown", .5, .5), tr, seg=1, caps=True); B.quad((9.4, H + 3.5, 49.4), (0, 0, 10.6), (-18.8, 0, 0), tr, nu=6, nv=8); B.lathe([(R0 + .5, yb), (R0 + .5, yb + 1.3), (R0 + .2, yb + 1.4), (R0, yb + 1.45)] + [(R0, yb + 1.45 + 4.6 * k / 5) for k in range(1, 6)], C0, st, 72, a0=a0, a1=a1); y = yb + 6.05; B.lathe([(R0 + a, y + .6 + b) for a, b in prof("crown", .7, .6)[::-1]] + [(R0 - .3, y + .62)], C0, tr, 72, a0=a0, a1=a1)
        for k in range(19):
            t = math.radians(180 + k * 10); O = V(math.cos(t), 0, math.sin(t)); T_ = V(-math.sin(t), 0, math.cos(t)) * -1; B.at(V(0, yb + 1.45, cz) + O * R0, T_, (0, 1, 0), O)
            if k % 2 == 0: B.lathe([(.36, .0), (.36, .2), (.3, .26), (.26, 3.9), (.31, 4.0), (.38, 4.3), (.38, 4.6)], (0, 0, .16), tr, 10)
            else: w = .62; pts = [(w * math.cos(x), 3.0 + w * math.sin(x)) for x in np.linspace(0, math.pi, 13)]; q = [(-w, .7), (w, .7)] + pts; B.add([(*z, .02) for z in q], [list(range(len(q)))], [q], "litpane"); B.tube([(*z, .05) for z in pts], .1, tr, 6); [B.box((e * (w + .06), 1.85, .05), (.18, 2.3, .14), tr) for e in (-1, 1)]; B.box((0, .62, .1), (1.7, .16, .26), tr); B.box((0, 2.1, .05), (.05, 2.9, .05), br); [B.box((0, z, .05), (1.24, .04, .05), br) for z in (1.4, 2.1, 2.8)]
        B.at(); y += .62; q = []
        for k in range(6): q += [(R0 - .15 - .42 * k, y + .42 * k), (R0 - .15 - .42 * k, y + .42 * (k + 1))]        # the rings of steps the Pantheon has
        B.lathe(q, C0, "domered", 72, a0=a0, a1=a1); R1, y = R0 - .15 - 2.1, y + 2.52; B.lathe([(R1 * math.cos(t), y + 4.4 * math.sin(t)) for t in np.linspace(0, 1.34, 14)], C0, "domered", 72, a0=a0, a1=a1); [B.tube([(R1 * 1.004 * math.cos(t) * math.cos(a), y + 4.42 * math.sin(t), cz + R1 * 1.004 * math.cos(t) * math.sin(a)) for t in np.linspace(0, 1.34, 12)], .05, "domered", 5) for a in np.radians(np.arange(180, 361, 11.25))]
        y += 4.4 * math.sin(1.34); B.lathe([(1.6, 0), (1.6, .3), (1.2, .4), (1.2, .5)], (0, y, cz), tr, 24); [B.lathe([(.14, 0), (.1, .1), (.1, 1.6), (.16, 1.7)], (1.0 * math.cos(a), y + .5, cz + 1.0 * math.sin(a)), tr, 8) for a in np.arange(0, 6.28, math.pi / 4)]; B.lathe([(.62, 0), (.62, 1.7)], (0, y + .5, cz), "glow", 16); B.lathe([(1.35, 0), (1.35, .22), (1.1, .3), (.95, .75), (.5, 1.2), (.1, 1.45), (.06, 2.4), (.01, 2.9)], (0, y + 2.2, cz), "domered", 24)
        for sg in (-1, 1):                                  # the wall that joins the museum to its neighbours
            x = sg * half; B.at((x, lo, 48.0), (-1, 0, 0), (0, 1, 0), (0, 0, -1)); w = sg * -2.4; B.quad((min(0, w), 0, 0), (2.4, 0, 0), (0, 10.4 - lo, 0), "ext_brick", nu=3, nv=9); B.box((w / 2, 10.45 - lo, .0), (2.5, .26, .4), "stonetrim", bev=.02); B.at()
        for x in (-6.6, 6.6, 0): s.lights.append(("AREA", P + D * (uc + x) + N * .1 + V(0, 4.2, 0), N, 170, (1, .82, .56), (3.8, 4.6)))
        B.tube([(0, ch, 45.7), (0, 6.75, 45.7)], .018, br, 6); s.lamp6(0, 5.32, 45.7); w_ = 1.35; B.box((0, .006, (K["edge"] + 46.95) / 2), (2 * w_, .012, 46.95 - K["edge"]), "curtain", seg=.5, skip="b"); r_, d_ = .1875, (K["edge"] - K["foot"]) / 4
        for i in range(4): B.box((0, -r_ * (4 - i) + r_ + .006 - r_ * 0, K["foot"] + d_ * (i + .5)), (2 * w_, .014, d_ + .03), "curtain", seg=.5, skip="b"); B.box((0, -r_ * (4 - i) + r_ / 2, K["foot"] + d_ * i - .006), (2 * w_, r_, .014), "curtain", seg=.5, skip="sb" if 0 else "b"); B.tube([(-w_ - .07, -r_ * (4 - i) + r_ + .02 - r_, K["foot"] + d_ * i - .026), (w_ + .07, -r_ * (4 - i) + r_ + .02 - r_, K["foot"] + d_ * i - .026)], .012, "brass", 8)
        for x in (-7.55, 7.55): B.lathe([(r__ * .8, h__ * .8) for r__, h__ in smooth([(.4, 0), (.42, .05), (.36, .1), (.26, .16), (.24, .26), (.36, .4), (.52, .62), (.58, .84), (.56, .9), (.6, .93), (.6, .99), (.54, 1.0), (.5, .93)], 3)], (x, 0, 44.35), tr, 40); B.lathe([(.001, .73), (.42, .72)][::-1], (x, 0, 44.35), "soil", 20); s.r.setdefault("own", []).append(dict(room=s.id, m="boxball", x=x, z=44.35, a=70 if x > 0 else 10, s=.78, y=.6, r=0))
        for x in (-8.7, 8.7):                               # bronze standards at the foot of the steps
            z = K["edge"] + .45; B.box((x, .25, z), (.62, .5, .62), tr, bev=.03); B.lathe([(.2, .5), (.24, .56), (.1, .7), (.06, .9), (.055, 2.9), (.09, 3.0), (.06, 3.1)], (x, 0, z), br, 14); [B.tube([(x + q * math.cos(a), y_, z + q * math.sin(a)) for q, y_ in smooth([(0, 2.72), (.16, 2.6), (.36, 2.62), (.49, 2.76), (.5, 2.96)], 5)], .024, br, 10) for a in (0, 2.09, 4.19)]; [B.ball((x + dx, yy, z + dz), .15, "glow", 14, 10) for dx, dz, yy in ((0, 0, 3.28), (.5, 0, 3.1), (-.25, .433, 3.1), (-.25, -.433, 3.1))]; s.lights.append(("POINT", (x, 3.7, z), None, 240, GAS, .3))
        s.lights.append(("AREA", (0, 1.5, 47.3), (0, 0, -1), 60, (1, .84, .62), (2.2, 2.6)))
    def nameboard(s, P, D, N, uc, ch, tr, br):              # the middle bay steps forward: gilded letters on red enamel, and the dedication in bronze above
        B = s.B; X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); q = next(r for r in L["rooms"] if r["id"] == "mark0"); B.box((uc, ch + .2, .97), (4.4, .4, 1.94), tr, seg=.6); B.box((uc, ch + .9, .98), (4.4, 1.0, 1.96), tr, seg=.8, skip="b"); B.rail((uc - 2.2, ch + 1.42, 1.97), X, Z, Y, 4.4, prof("crown", .42, .46), tr, seg=.6); B.quad((uc - 2.2, ch + 1.42, 2.38), (4.4, 0, 0), (0, 0, -2.38), tr, nu=4, nv=2)
        w, h, y, z = 8.6, 1.06, ch + .42, 1.99; B.box((uc, y, z + .04), (w, h, .12), "signred", seg=.085, bev=.012); s.ring(uc - w / 2, y - h / 2, w, h, .075, .055, "gildletter", z + .1); s.ring(uc - w / 2 + .13, y - h / 2 + .13, w - .26, h - .26, .018, .012, "gildletter", z + .1)
        a, b = " ".join(q["title"].split()[:-1]).upper(), q["title"].split()[-1].upper(); k = .8; gap = 1.25; T = Build(); T.text(a, (0, 0, 0), k, "x", depth=.07, bev=.01, res=3, track=1.05); T.text(b, (0, 0, 0), k, "x", depth=.07, bev=.01, res=3, track=1.05); W1, W2 = (float(np.ptp(v[:, 0])) for v in T.v); cap = float(np.ptp(T.v[1][:, 1])); f = min(1, (w - .62) / (W1 + gap + W2)); x0 = uc - (W1 + gap + W2) * f / 2; yb = y - cap * f / 2
        B.text(a, (x0 + W1 * f / 2, yb, z + .115), k * f, "gildletter", depth=.075, bev=.012, res=3, track=1.05); B.text(b, (x0 + (W1 + gap + W2 / 2) * f, yb, z + .115), k * f, "gildletter", depth=.075, bev=.012, res=3, track=1.05); s.bee(P + D * (x0 + (W1 + gap / 2) * f) + N * (z + .2) + V(0, y + .02, 0), D, N, .62 * f, 24); B.at(P, D, (0, 1, 0), N)
        B.box((uc, ch + 1.99, 1.73), (5.0, 1.14, 1.2), tr, seg=.4, bev=.015); B.box((uc, ch + 2.6, 1.73), (5.16, .12, 1.32), tr, seg=.6, bev=.02); s.ring(uc - 2.36, ch + 1.57, 4.72, .92, .05, .03, tr, 2.33)          # at the front edge of the cornice, so nothing hides it from the street
        for t, yy, sz, fo in ((q["ded"][0], ch + 2.12, .30, "Caslon-Bold"), (q["ded"][1], ch + 1.77, .25, "Caslon-Bold")): B.text(t, (uc, yy, 2.335), sz, "bronzeletter", font=fo, depth=.03, bev=.004, res=1, track=1.04, wide=4.4)
        for x in (-2.7, 0, 2.7) if 0 else (-2.6, 2.6): s.lights.append(("AREA", P + D * (uc + x * .8) + N * 4.2 + V(0, ch - 1.2, 0), unit(N * -1 + V(0, .85, 0)), 60, (1, .9, .74), (1.6, .4)))
    def tablet(s, x, z, a):                                 # a cast bronze tablet on a stone pier, at reading height; the words are drawn by the viewer
        B = s.B.turn(x, z, a); tr = "bufftrim"; B.box((0, .09, 0), (1.12, .18, .62), tr, bev=.02); B.box((0, .5, -.02), (.96, .7, .46), tr, seg=.5, bev=.012); t = .55; O = V(x, .98, z); c, i = math.cos(math.radians(a)), math.sin(math.radians(a)); X, Zz = V(c, 0, -i), V(i, 0, c); U = V(0, math.cos(t), 0) * 1 + Zz * math.sin(t); F = Zz * math.cos(t) - V(0, math.sin(t), 0); B.at(O, X, U, F); B.box((0, -.05, 0), (1.12, .12, .84), tr, bev=.02); B.box((0, .022, 0), (1.02, .026, .74), "bronze", bev=.006); B.at(); s.r["tablet"] = dict(o=[float(v) for v in O + U * .0365], x=X.tolist(), u=U.tolist(), f=F.tolist(), w=.98, h=.70)
    def bee(s, o, D, N, k, lean):                           # a fat little bumblebee seen from above, on the wing
        B = s.B; t = math.radians(lean); up = V(0, 1, 0); y = up * math.cos(t) + D * math.sin(t); x = D * math.cos(t) - up * math.sin(t); f = lambda px=0, py=0, pz=0, a=0: B.at(o + (x * px + y * py + N * pz) * k, (x * math.cos(a) + y * math.sin(a)) * k, (y * math.cos(a) - x * math.sin(a)) * k, N * k); f(0, -.3)
        for a, b, m in ((-90, -48, "beewhite"), (-48, -20, "beeblack"), (-20, 12, "beegold"), (12, 42, "beeblack"), (42, 90, "beegold")): B.ball((0, 0, 0), (.27, .4, .24), m, 26, 6, a, b)
        f(0, .17); B.ball((0, 0, 0), (.225, .2, .21), "beegold", 24, 10); B.ball((0, .02, .1), (.12, .11, .13), "beeblack", 16, 8); f(0, .42); B.ball((0, 0, 0), (.15, .12, .14), "beeblack", 18, 9); [B.ball((e * .11, .02, .06), (.045, .06, .05), "beegold", 10, 6) for e in (-1, 1)]; [B.tube([(e * .05, .1, .03), (e * .1, .24, .08), (e * .2, .32, .06)], [.016, .013, .02], "beeblack", 6) for e in (-1, 1)]
        for e in (-1, 1):
            for px, py, a, l, w in ((.42, .3, .42, .43, .16), (.33, .02, -.12, .31, .12)): f(e * px, py, .16, e * a); B.ball((0, 0, 0), (l, w, .012), "beewing", 26, 10); [B.tube([(-e * l * .92, 0, .014), (0, w * q * .5, .018), (e * l * .8, w * q, .012)], .007, "beegold", 5) for q in (-.45, 0, .55)]
            f(); [B.tube([(e * .15, py, 0), (e * .32, py + d * .5, .03), (e * .4, py + d, -.06)], [.03, .024, .012], "beeblack", 6) for py, d in ((.27, .16), (.1, -.03), (-.05, -.2))]
        B.at()
    def wheel(s, o, r):                                     # a bronze winged wheel, the old sign of the railways
        B = s.B; B.tube([(o[0] + r * math.cos(t), o[1] + r * math.sin(t), o[2]) for t in np.linspace(0, 2 * math.pi, 33)], .07, "bronze", 7); B.ball(o, (.13, .13, .07), "bronze", 12, 6); [B.tube([(o[0] + .1 * math.cos(t), o[1] + .1 * math.sin(t), o[2]), (o[0] + r * math.cos(t), o[1] + r * math.sin(t), o[2])], .028, "bronze", 5) for t in np.arange(0, 6.28, math.pi / 5)]
        for sg in (-1, 1): [B.tube([(o[0] + sg * r * .3, o[1] + .02 + .05 * k, o[2] + .04), (o[0] + sg * (r * 1.1 + .1 * k), o[1] + .12 + .1 * k, o[2] + .05), (o[0] + sg * (1.0 + .16 * k), o[1] - .1 + .17 * k, o[2] + .02)], [.05, .06, .012], "bronze", 5) for k in range(5)]
    def ionic(s, u, z, y0, h, r, N, P, D):                  # a fluted column with scrolls (local wall axes)
        B = s.B; m = "rosegranite"; tr = "bufftrim"; B.lathe([(r * 1.32, 0), (r * 1.36, .07), (r * 1.3, .15), (r * 1.14, .18), (r * 1.1, .24), (r * 1.17, .3), (r * 1.14, .36), (r * 1.0, .4)], (u, y0, z), tr, 28); H = h - y0 - .42; ys = [.4, .5, .56] + list(np.linspace(.62, H - .28, 9)) + [H - .22, H - .15, H]; w = lambda a, y: -.03 * (.5 + .5 * math.cos(18 * a)) if .6 < y < H - .25 else 0
        B.lathe([(r * (1 - .14 * ((y - .4) / (H - .4)) ** 1.6), y) for y in ys], (u, y0, z), m, 108, 1, 1, w)
        y = y0 + H; B.lathe([(r * .86, 0), (r * .94, .04), (r * .88, .08), (r * 1.08, .2), (r * 1.1, .24)], (u, y, z), tr, 28); B.box((u, y + .3, z), (r * 2.45, .13, r * 2.3), tr, bev=.02); B.box((u, y + .38, z), (r * 2.55, .08, r * 2.4), tr, bev=.015)
        for sx in (-1, 1):
            for zz in (-r * .92, r * .92): B.tube([(u + sx * (r * 1.12 + .17 * (1 - k / 22) * math.cos(sx * 0 + 1.57 - k * .5)) , y + .12 + .17 * (1 - k / 22) * math.sin(1.57 - k * .5), z + zz) for k in range(20)], [.045 * (1 - k / 30) for k in range(20)], tr, 5)
            B.at(P + D * (u + sx * r * 1.12) + N * z + V(0, y + .12, 0), N, (0, 1, 0), D * -1); B.lathe([(.1, 0)], mat=tr) if 0 else None; B.at(P, D, (0, 1, 0), N); B.tube([(u + sx * r * 1.12, y + .12, z - r * .9), (u + sx * r * 1.12, y + .12, z), (u + sx * r * 1.12, y + .12, z + r * .9)], [.15, .09, .15], tr, 10)
    def k_street(s):
        lo = L["front"]["low"]
        s.r.setdefault("own", [])
        for x, z in ((-13.4, 33.3), (13.4, 33.3), (-11.9, 43.2), (11.9, 43.2), (-22, 33.3), (22, 33.3), (-20, 43.2), (20, 43.2)): s.r.setdefault("own", []).append(dict(room=s.id, m="street_lamp_01", x=x, z=z, a=0 if z < 38 else 180, s=1, y=lo, r=.3)); s.lights.append(("POINT", (x, 3.3 + lo, z), None, 260, GAS, .12))
        s.r["own"] += [dict(room=s.id, m="vintage_suitcase", x=11.2, z=46.3, a=200, s=1, y=0, r=.3)]
        for x in (-12.9, 12.9): s.B.lathe([(.55, 0), (.62, .06), (.5, .16), (.42, .3), (.62, .7), (.74, .95), (.78, 1.02), (.7, 1.04), (.62, .96), (.05, .94)], (x, lo, 31.2), "stonetrim", 28); s.r["own"].append(dict(room=s.id, m="boxball", x=x, z=31.2, a=40 if x > 0 else 0, s=1, y=round(lo + .86, 3), r=0)); s.B.lathe([(.001, .97), (.66, .96)][::-1], (x, lo, 31.2), "soil", 20)
        s.sky(); s.lights.append(("AREA", (0, 17, 31), (0, -.42, .9), 5200, (1, .93, .82), (30, 11)))
# ---- Blender: scene, bake, export
def material(name, col, em=0, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = .7
    if em: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = em
    if alpha: b.inputs["Alpha"].default_value = .55
    return m
def seep(lm, S, things):
    from mathutils.bvhtree import BVHTree; near = [(P, T[(P[T][:, :, 1].min(1) < .12)]) for P, T in things]; near = [(P, T) for P, T in near if len(T)]
    if not near: return lm
    of = np.cumsum([0] + [len(P) for P, _ in near[:-1]]); tree = BVHTree.FromPolygons(np.concatenate([P for P, _ in near]).tolist(), np.concatenate([T + k for (_, T), k in zip(near, of)]).tolist()); lm = lm.copy()
    fl = {}
    for o, a, b, m, uv, c, r in S.q:
        if r is not None and abs(o[1]) < 1e-6 and abs(a[1]) + abs(b[1]) < 1e-6: fl[c] = (o[0] - r[0], o[2] - r[1])
    for P, T, m, uv, c, q in S.pg:
        if abs(P[:, 1]).max() < 1e-6: fl[c] = (P[0][0] - q[0][0], P[0][2] - q[0][1])
    for c, (x0, z0) in fl.items():
        x, y, w, h = S.pos[c]; W, H, _ = S.ch[c]; A = lm[y:y + h, x:x + w]; g = A.max(-1); dark = g < .55 * np.median(g); cov = np.zeros((h, w), bool)
        for j, i in zip(*np.nonzero(dark)):
            hit = tree.ray_cast((x0 + W * i / max(1, w - 1), .0005, z0 + H * j / max(1, h - 1)), (0, 1, 0), .07); cov[j, i] = hit[0] is not None
        if not cov.any() or cov.all(): continue
        ring = cov.copy()                                   # and one texel round it, which is half under
        for d in ((0, 1), (0, -1), (1, 1), (1, -1)): ring |= np.roll(cov, d[1], d[0]) & (g < .4 * np.median(g))
        left = ring; A = A.copy(); n = 0
        while left.any() and n < 160:
            ok = ~left; sm = np.zeros_like(A); k = np.zeros((h, w)); 
            for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): o_ = np.roll(ok, sh, ax); sm += np.roll(A * ok[..., None], sh, ax); k += o_
            new = left & (k > 0); A[new] = sm[new] / k[new][:, None]; left = left & ~new; n += 1
        lm[y:y + h, x:x + w] = A
    return lm
def bounce(m):                                              # colour a surface throws back into the room: a good part greyer than itself, so an oak floor does not paint a white ceiling brown
    b = np.array(m["b"]); g = float(b @ V(.3, .6, .1)); return [float(min(.85, c)) for c in (b * .45 + g * .55) * (.55 if m["m"] > .5 else 1.08)]
def relight(pv, P, parts):                                  # a corner buried in its neighbour is baked black, and the black would run along the whole edge: let it take most of the light of the other end
    T = np.concatenate([t + o for t, o in parts]); E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); a, b = E[:, 0], E[:, 1]; g = np.clip(.3 + 1.5 * np.linalg.norm(P[a] - P[b], axis=1), .3, .72)[:, None]; pv = pv.copy(); _, k = np.unique(np.round(P * 2000).astype(np.int64), axis=0, return_inverse=True); k = k.ravel(); mx = np.zeros((k.max() + 1, pv.shape[1])); np.maximum.at(mx, k, pv); mx = mx[k]; pv = np.where(pv.sum(1, keepdims=True) < .07 * mx.sum(1, keepdims=True), mx * .6, pv).astype(np.float32)
    for _ in range(5): q = pv.copy(); np.maximum.at(q, a, pv[b] * g); np.maximum.at(q, b, pv[a] * g); pv = q
    return pv
EM = dict(lamp=6, laylight=1.6, glow=1.6, clockface=.9)
def obj(name, me): o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def build(i):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = Room(i); S, B = R.S, R.B; S.pack(SIZE); lib = {}
    def mt(k):
        if k == "pane" and k not in lib: lib[k] = material(k, (.8, .85, .85), 0, True)          # light passes through glass
        if k not in lib: lib[k] = material(k, (.75, .72, .66) if k == "~pic" else bounce(MATS.get(f"{k}@{R.r['style']}", MATS[k])), EM.get(k, 0))
        return lib[k]
    # shell
    v, f, u0, u1, mi, names = [], [], [], [], [], []
    def idx(k): names.append(k) if k not in names else None; return names.index(k)
    order = sorted(S.q, key=lambda q: q[3] == "~pic")
    for o, a, b, m, uv, c, r in order:
        n = len(v); v += [o, o + a, o + a + b, o + b]; f.append([n, n + 1, n + 2, n + 3]); u0 += [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]; mi.append(idx(m))
        if r is None: W, H, _ = S.ch[c]; u1 += [S.lm(c, 0, 0), S.lm(c, 0, H), S.lm(c, W, H), S.lm(c, W, 0)] if abs(np.linalg.norm(a) - H) < 1e-6 else [S.lm(c, 0, 0), S.lm(c, W, 0), S.lm(c, W, H), S.lm(c, 0, H)]
        else: u1 += [S.lm(c, r[0], r[1]), S.lm(c, r[2], r[1]), S.lm(c, r[2], r[3]), S.lm(c, r[0], r[3])]
    npic = sum(q[3] == "~pic" for q in S.q); nq = len(f) - npic
    for P, T, m, uv, c, q in S.pg:
        for t in T: n = len(v); v += [P[k] for k in t]; f.append([n, n + 1, n + 2]); u0 += [tuple(uv[k]) for k in t]; u1 += [S.lm(c, *q[k]) for k in t]; mi.append(idx(m))
    def mk(name, sel):
        me = bpy.data.meshes.new(name); vv = np.array(v); used = sorted({x for k in sel for x in f[k]}); rm = {x: j for j, x in enumerate(used)}; me.from_pydata([(vv[x][0], -vv[x][2], vv[x][1]) for x in used], [], [[rm[x] for x in f[k]] for k in sel]); lp = [x for k in sel for x in f[k]]
        for nme, U in (("uv", u0), ("lm", u1)): l = me.uv_layers.new(name=nme); l.data.foreach_set("uv", np.array([U[x] for x in lp], np.float32).ravel())
        for k in names: me.materials.append(mt(k))
        me.polygons.foreach_set("material_index", np.array([mi[k] for k in sel], np.int32)); return me
    pic0 = nq; sel_out = [k for k in range(len(f)) if not (nq <= k < nq + npic)]; shell = obj("shell", mk("shell", range(len(f)))); export = mk("export", sel_out)
    dm = B.mesh("detail"); [dm.materials.append(mt(k)) for k in B.mats]; detail = obj("detail", dm); D = arrays(dm)
    # props
    pr = [dict(p) for p in L["props"] if p["room"] == i] + R.r.get("own", []); pr += [dict(room=i, m=h["m"], x=h["x"], z=h["z"], a=0, s=1, y=round(R.h - .02, 3), hang=1) for h in L["hung"] if h["room"] == i] + [dict(room=i, m="wooden_lantern_01", x=x, z=z, a=30, s=.9, y=y - .12) for x, y, z in R.r.get("lantern", [])]; inst = []; ALI = {"@spinning": "spinning_wheel_01", "@cannon": "cannon_01"}
    for p in pr:
        n = ALI.get(p["m"], p["m"]).strip("@"); q = np.load(M / f"source/npz/{n}.npz"); a = math.radians(p["a"]); s = p["s"]; y = p["y"]
        if p.get("hang"): y = R.h if R.st["ck"] != "truss" else 5.0
        if p["m"].startswith("Chandelier") or "chandelier" in p["m"]:
            s = 1.35; drop = y - next(h["y"] for h in L["hung"] if h["room"] == i) - .55; B2 = Build(); B2.tube([(p["x"], y + (.4 if R.st["ck"] == "truss" else 0), p["z"]), (p["x"], y - drop, p["z"])], .009, "iron", 5); o = B2.mesh("chain"); [o.materials.append(mt(k)) for k in B2.mats]; R.lights.append(("POINT", (p["x"], y - drop - .5, p["z"]), None, 150, R.st["k"], .3)); y -= drop; D2 = arrays(o); D2["m"] += len(B.mats); D = dict(p=np.concatenate([D["p"], D2["p"]]), n=np.concatenate([D["n"], D2["n"]]), uv=[np.concatenate([D["uv"][0], D2["uv"][0]])], t=np.concatenate([D["t"], D2["t"] + len(D["p"])]), m=np.concatenate([D["m"], D2["m"]])); B.mats += B2.mats
        ped = 0 < y and p.get("r") and p["m"] in ("Camera_01", "fern_02", "marble_bust_01", "pachira_aquatica_01")
        if ped: B3 = Build(); w = .42; B3.turn(p["x"], p["z"], p["a"]); m = "marble" if "bust" in p["m"] else "fr_walnut" if R.lv < 4 else "fr_darkoak"
        if ped and "pachira" in p["m"]: B3.lathe([(.001, 0), (.2, 0), (.215, .012), (.235, .12), (.27, .3), (.295, y + .03), (.312, y + .045), (.316, y + .07), (.306, y + .082), (.285, y + .07), (.278, y)], (0, 0, 0), "t_white" if R.lv == 0 else "t_verdigris", 48); B3.lathe([(.001, y + .012), (.28, y + .002)][::-1], (0, 0, 0), "soil", 32)
        elif ped: B3.box((0, y / 2, 0), (w - .06, y - .06, w - .06), m, bev=.01); B3.box((0, y - .025, 0), (w, .05, w), m, bev=.012); B3.box((0, .04, 0), (w, .08, w), m, bev=.012); B3.at(); o = B3.mesh("ped"); [o.materials.append(mt(k)) for k in B3.mats]; obj("ped", o); D2 = arrays(o); D2["m"] += len(B.mats); D = dict(p=np.concatenate([D["p"], D2["p"]]), n=np.concatenate([D["n"], D2["n"]]), uv=[np.concatenate([D["uv"][0], D2["uv"][0]])], t=np.concatenate([D["t"], D2["t"] + len(D["p"])]), m=np.concatenate([D["m"], D2["m"]])); B.mats += B3.mats
        c, si = math.cos(a), math.sin(a); rot = lambda w: np.stack([w[:, 0] * c + w[:, 2] * si, w[:, 1], -w[:, 0] * si + w[:, 2] * c], 1); P = rot(q["p"]) * s + [p["x"], y, p["z"]]; N = rot(q["n"]); me = bpy.data.meshes.new(n); me.from_pydata(np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).tolist(), [], q["t"].tolist())
        for j, cc in enumerate(q["col"]): me.materials.append(material(f"{n}{j}", [min(.85, float(x)) for x in cc], 0, bool(q["mask"][j])))
        me.polygons.foreach_set("material_index", q["m"].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); obj(n, me); inst.append(dict(m=n, p=[p["x"], round(y, 3), p["z"]], a=p["a"], s=s, n=len(P), P=P, N=N, T=q["t"]))
    # things that move: one mesh each, shown at rest while the light is baked
    MV = []; mm = []
    for k, q in enumerate(R.mv):
        me = q["B"].mesh("mv", 34); [me.materials.append(material("pane", (.8, .85, .85), 0, True) if c == "pane" else mt(c)) for c in q["B"].mats]; obj("mv", me); a = arrays(me); ids = [mm.index(c) if c in mm else (mm.append(c), len(mm) - 1)[1] for c in q["B"].mats]; MV.append(dict(p=a["p"], n=a["n"], uv=a["uv"][0], t=a["t"], m=np.array(ids, np.int32)[a["m"]] + 64 * k))
    if MV: o_ = np.cumsum([0] + [len(a["p"]) for a in MV[:-1]]); MV = dict(p=np.concatenate([a["p"] for a in MV]), n=np.concatenate([a["n"] for a in MV]), uv=[np.concatenate([a["uv"] for a in MV])], t=np.concatenate([a["t"] + k for a, k in zip(MV, o_)]), m=np.concatenate([a["m"] for a in MV])); o_ = np.argsort(MV["m"], kind="stable"); MV["t"], MV["m"] = MV["t"][o_], MV["m"][o_]; inst_mv = [dict(P=MV["p"], N=MV["n"], T=MV["t"])]
    else: inst_mv = []
    # lights
    k_ = 1.0
    for kd, o, dr, W, col, size in R.lights:
        l = bpy.data.lights.new("l", kd); l.energy = float(W) * k_; l.color = col; ob = bpy.data.objects.new("l", l); sc.collection.objects.link(ob); ob.location = (o[0], -o[2], o[1])
        if dr is not None: ob.rotation_euler = mathutils.Vector((dr[0], -dr[2], dr[1])).to_track_quat("-Z", "Y").to_euler()
        if kd == "SUN": l.angle = size
        elif kd == "SPOT": l.spot_size = size; l.spot_blend = .75; l.shadow_soft_size = .05
        elif kd == "POINT": l.shadow_soft_size = size
        else:
            if hasattr(size, "__len__"): l.shape = "RECTANGLE"; l.size, l.size_y = (float(size[0]), float(size[1]))
            else: l.shape = "DISK"; l.size = size
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[1].default_value = 0
    if hasattr(R, "world"): e = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(M / f"source/hdri/{R.world[0]}.hdr")); w.node_tree.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = R.world[1]
    sc.render.engine = "CYCLES"; cy = sc.cycles; cy.samples = SAMP; cy.max_bounces = 6; cy.diffuse_bounces = 5; cy.sample_clamp_indirect = 6; cy.use_denoising = True; pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pf.devices]; cy.device = "GPU"; sc.render.bake.margin = 3; sc.render.bake.use_clear = True
    # one tiny quad per vertex of everything that has no lightmap, so its light can be baked at that exact place (a little off the surface)
    ia = inst + inst_mv; P = [D["p"]] + [q["P"] for q in ia]; N = [D["n"]] + [q["N"] for q in ia]; cen = []
    for p, t in [(D["p"], D["t"])] + [(q["P"], q["T"]) for q in ia]: c = p[t].mean(1); s = np.zeros_like(p); k = np.zeros(len(p)); [(np.add.at(s, t[:, j], c), np.add.at(k, t[:, j], 1)) for j in range(3)]; cen.append(np.where(k[:, None] > 0, s / np.maximum(k, 1)[:, None], p))
    P, N, C = map(np.concatenate, (P, N, cen)); d = C - P; dl = np.linalg.norm(d, axis=1, keepdims=True); Q = P + d * np.minimum(.34, .07 / np.maximum(dl, 1e-6)) + N * .004; nn = len(Q); G = math.ceil(math.sqrt(nn)); A = np.cross(N, np.where(abs(N[:, 1:2]) < .9, [[0, 1, 0]], [[1, 0, 0]])); A /= np.maximum(np.linalg.norm(A, axis=1, keepdims=True), 1e-6); Bn = np.cross(N, A); e = .0012
    vv = np.stack([Q - A * e - Bn * e, Q + A * e - Bn * e, Q + A * e + Bn * e, Q - A * e + Bn * e], 1).reshape(-1, 3); pm = bpy.data.meshes.new("probe"); pm.vertices.add(nn * 4); pm.vertices.foreach_set("co", np.stack([vv[:, 0], -vv[:, 2], vv[:, 1]], 1).astype(np.float32).ravel()); pm.loops.add(nn * 4); pm.loops.foreach_set("vertex_index", np.arange(nn * 4, dtype=np.int32)); pm.polygons.add(nn); pm.polygons.foreach_set("loop_start", np.arange(nn, dtype=np.int32) * 4); pm.update(calc_edges=True)
    gx, gy = np.arange(nn) % G, np.arange(nn) // G; ul = pm.uv_layers.new(name="lm"); ul.data.foreach_set("uv", (np.stack([gx, gy, gx + 1, gy, gx + 1, gy + 1, gx, gy + 1], 1) / G).astype(np.float32).ravel()); po = obj("probe", pm); po.visible_camera = po.visible_diffuse = po.visible_glossy = po.visible_transmission = po.visible_shadow = False; pm.materials.append(material("probe", (.5, .5, .5)))
    def bake(o, size, samples, denoise):
        im = bpy.data.images.new("b", size, size, float_buffer=True); im.colorspace_settings.name = "Non-Color"
        for m in o.data.materials: n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im; m.node_tree.nodes.active = n; n.select = True
        o.data.uv_layers.active = o.data.uv_layers["lm"]; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; cy.samples = samples; cy.use_denoising = denoise; sc.render.bake.margin = 3 if denoise else 0; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=3 if denoise else 0); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(size, size, 4)[..., :3]
    lm = bake(shell, SIZE, SAMP, True); lm = seep(lm, S, [(D["p"], D["t"])] + [(q["P"], q["T"]) for q in inst]); t1 = time.time(); pv = bake(po, G, max(256, SAMP), False).reshape(-1, 3)[:nn]; np.save(M / f"source/lm/{i}.npy", lm.astype(np.float16)); pv = light8(relight(pv, P, [(D["t"], 0)] + [(q["T"], o) for q, o in zip(ia, np.cumsum([len(D["p"])] + [len(q["P"]) for q in ia])[:-1])]))
    # export
    E = arrays(export, ("uv", "lm")); h1, b1 = geo(E, "s"); h2, b2 = geo(D, "d"); b2["dc"] = pv[: len(D["p"])]; off = len(D["p"]); pl = []; cols = []
    for q in inst: pl.append(dict(m=q["m"], p=[round(float(x), 3) for x in q["p"]], a=q["a"], s=q["s"], c=[off - len(D["p"]), q["n"]])); cols.append(pv[off: off + q["n"]]); off += q["n"]
    if cols: b2["pc"] = np.concatenate(cols)
    mvh = None
    if MV: h3, b3 = geo(MV, "k"); b2.update(b3); b2["kc"] = pv[off: off + len(MV["p"])]; mvh = dict(h3, mats=mm, q=[{a: c for a, c in q.items() if a != "B"} for q in R.mv])
    rc = lambda c: [round(x, 5) for x in (*S.lm(c, 0, 0), *S.lm(c, S.ch[c][0], S.ch[c][1]))]
    head = dict(id=i, range=RANGE, shell=dict(h1, mats=names), detail=dict(h2, mats=B.mats), place=pl, faces={str(k): rc(c) for k, c in R.face.items()}, pics={str(k): [*rc(c), next(q["b"] for q in R.r["hang"] if q["id"] == k)] for k, c in R.pic.items()}, views=R.views, glow=R.glow, voice=R.r.get("voice"), sign=R.r.get("sign"), sign2=R.r.get("sign2"), board=R.r.get("board"), tablet=R.r.get("tablet"), mv=mvh, ex=R.r.get("ex"), k=round(S.k, 3)); pack(OUT / f"{i}.bin.gz", head, {**b1, **b2})
    pk = np.concatenate([lm[y0:y1, x0:x1].reshape(-1, 3) for x, y, w, h in S.pos.values() for x0, x1, y0, y1 in [(x, x + w, y, y + h)]]); print(f"ROOM {i}: {len(E['t'])} shell + {len(D['t'])} detail tris, {len(pl)} props, {len(R.lights)} lights, texel scale {S.k:.2f}, light mean {pk.mean():.2f} p95 {np.percentile(pk, 95):.2f} max {pk.max():.1f}, probes black {float((pv.max(1) < 3).mean()):.3f}, {t1 - t0:.0f} + {time.time() - t1:.0f} s, {(OUT / f'{i}.bin.gz').stat().st_size / 1e3:.0f} kB", flush=True)
for r in ROOMS:
    try: build(r)
    except Exception: import traceback; traceback.print_exc(); print("FAILED", r, flush=True)
