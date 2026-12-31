"""Clothes on museum forms: gowns and uniforms, cut from smooth shapes with real pleats, seams, belts and buttons. Used by props.py. Axes: x right, y up, z to the front."""
import math, numpy as np
from bl import V, unit
PI = math.pi
def spline(p, n=6):                                         # a smooth curve through the points
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1: i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(x) for x in o] + [tuple(p[-1])]
def radius(prof, y): r, h = zip(*prof); return float(np.interp(y, h, r))
def head(B, y, face=True):                                  # a plain linen head on a neck; y is the height of the collar
    B.lathe(spline([(.058, -.05), (.054, .01), (.056, .05), (.064, .075)], 4), (0, y, 0), "linen", 32); B.lathe(spline([(.02, .062), (.044, .068), (.057, .1), (.067, .145), (.0745, .195), (.074, .235), (.062, .272), (.036, .295), (.001, .301)], 5), (0, y, .012), "linen", 48, 1, 1.24)
    if face: B.ball((0, y + .165, .098), (.009, .024, .014), "linen", 14, 10)
def hand(B, w, s, m, k=1.0):                                # a hand at rest beside the thigh: w is the wrist
    w = V(*w); B.ball(w + V(0, -.05 * k, .008), (.018 * k, .052 * k, .04 * k), m, 20, 12)
    for i in range(4): z = .034 - i * .021; l = (.066, .076, .072, .056)[i]; B.tube([w + V(0, -.085 * k, z), w + V(-s * .006, -.085 * k - l * .55, z + .004), w + V(-s * .018, -.085 * k - l, z + .002)], [.0098 * k, .0088 * k, .006 * k], m, 10); B.ball(w + V(-s * .018, -.085 * k - l, z + .002), .006 * k, m, 10, 6)
    B.tube([w + V(-s * .008, -.03 * k, .038), w + V(-s * .016, -.062 * k, .056), w + V(-s * .02, -.092 * k, .054)], [.012 * k, .0105 * k, .007 * k], m, 10); B.ball(w + V(-s * .02, -.092 * k, .054), .007 * k, m, 10, 6)
def shoe(B, x, a, m, y=.1, top=.1, buckle=False):           # a: how far the toe turns out
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); P = lambda u, v, w: V(x + u * c + w * s, y + v, -u * s + w * c); g = []
    for t in np.linspace(0, 1, 15):
        z = -.085 + .275 * t; w = .034 + .017 * math.sin(PI * min(1, t * 1.02)) ** .6 + .007 * math.exp(-((t - .72) / .16) ** 2); w *= max(.12, 1 - max(0, (t - .86) / .14) ** 2.2) if t > .86 else (max(.35, 1 - ((.1 - t) / .1) ** 2 * .6) if t < .1 else 1); h = .075 - .03 * min(1, max(0, (t - .35) / .4)) - .02 * max(0, (t - .8) / .2); g.append([P(w * math.cos(q) * (1 if math.sin(q) > 0 else 1.0), .018 + max(0, math.sin(q)) ** .8 * h, z) for q in np.linspace(-.02, PI + .02, 17)])
    B.grid(g, [[(i * .02, j * .01) for j in range(17)] for i in range(15)], m, flip=True); S = [[P(k * (.036 + .019 * math.sin(PI * min(1, t * 1.02)) ** .6) * (max(.2, 1 - max(0, (t - .84) / .16) ** 2.2)), h, -.09 + .287 * t) for t in np.linspace(0, 1, 15)] for k, h in ((-1.06, .018), (-1.06, .004), (1.06, .004), (1.06, .018))]
    for i, j, f in ((0, 1, False), (2, 3, False)): B.grid([S[i], S[j]], [[(t * .02, e) for t in range(15)] for e in (0, .014)], "t_black", flip=f)
    B.grid([S[0], S[3]], [[(t * .02, e) for t in range(15)] for e in (0, .1)], "t_black", flip=False); B.box(P(0, .012, -.055), (.066, .024, .062), "t_black", a, bev=.003); B.lathe([(.043, .05), (.041, .075), (.042, top)], P(0, 0, -.045), m, 24, 1, 1.15)
    if buckle: B.box(P(0, .082, .052), (.045, .034, .006), "brass", a, bev=.002)
def leg(B, s, pts, m, seg=26): B.tube([(s * x, y, z) for x, y, z, _ in spline(pts, 5)], [r for *_, r in spline(pts, 5)], m, seg)
def sleeve(B, s, m, cuff=None, k=1.0, end=.93):              # returns the wrist
    P = spline([(.125, 1.468, -.004, .055 * k), (.18, 1.447, -.004, .067 * k), (.222, 1.385, -.004, .067 * k), (.254, 1.28, -.006, .063 * k), (.268, 1.17, 0, .057 * k), (.272, 1.08, .022, .053 * k), (.268, 1.0, .046, .049 * k), (.263, end, .064, .046 * k)], 6); crease = lambda t: 1 + .035 * math.sin(t * 34) * math.exp(-((t - .56) / .13) ** 2); n = len(P)
    B.tube([(s * x, y, z) for x, y, z, _ in P], [r * crease(i / (n - 1)) for i, (*_, r) in enumerate(P)], m, 28); e = V(*P[-1][:3]) * (s, 1, 1); d = unit(V(*P[-1][:3]) * (s, 1, 1) - V(*P[-4][:3]) * (s, 1, 1)); r = P[-1][3]
    if cuff: B.tube([e - d * .085, e - d * .08, e, e + d * .002], [r * 1.02, r * 1.13, r * 1.1, r * 1.0], cuff, 28)
    B.tube([e, e + d * .012], [r * .8, r * .72], "linen", 20); return e + d * .012
def strap(B, prof, sz, a0, y0, a1, y1, w, m, off=.006, n=26): # a belt laid over the body from one point to another; a: 0 is the front, positive to the wearer's left
    g = []
    for t in np.linspace(0, 1, n):
        a, y = a0 + (a1 - a0) * t, y0 + (y1 - y0) * t; row = []
        for e in (-.5, -.46, 0, .46, .5): yy = y + e * w; r = radius(prof, yy) + (off if abs(e) < .49 else off * .1); row.append((math.sin(a) * r, yy, math.cos(a) * r * sz))
        g.append(row)
    L = [[(t * .03, e * w) for e in (-.5, -.46, 0, .46, .5)] for t in range(n)]; c = np.cross(V(*g[1][2]) - V(*g[0][2]), V(*g[0][3]) - V(*g[0][1])); B.grid(g, L, m, flip=(c @ V(g[0][2][0], 0, g[0][2][2])) < 0)
def buttons(B, prof, sz, xs, ys, r=.0095, off=.004, m="brass"):
    for y in ys:
        for x in xs: R = radius(prof, y) + off; z = math.sqrt(max(0, 1 - (x / R) ** 2)) * R * sz; B.ball((x, y, z), (r, r, r * .55), m, 14, 8)
TORSO = [(.156, 1.06), (.153, 1.11), (.154, 1.16), (.164, 1.22), (.18, 1.3), (.193, 1.38), (.196, 1.44), (.184, 1.49), (.155, 1.53), (.112, 1.562), (.07, 1.585)]
SZ = .72
def plinth(B, w, d=None): B.box((0, .05, 0), (w, .1, d or w), "plinth", bev=.012)
def body(B, m, prof=TORSO, a0=0, a1=360, k=1.0): B.lathe(spline([(r * k, y) for r, y in prof], 4), (0, 0, 0), m, 72 if a1 - a0 == 360 else 60, 1, SZ, None, a0, a1)
def tails(B, m, hem, flare, a0=0, a1=360, pleat=.05, top=1.075, n=11, back=True):  # the skirt of a coat, inside and outside; pleats at the back
    w = lambda a, y: pleat * ((1.075 - y) / max(.05, 1.075 - hem)) * (.55 * math.sin(a * 9 + .6) * (.35 + .65 * max(0, math.sin(a))) + .3 * math.sin(a * 4 + 1)); P = [(.17 + (flare - .17) * (t ** .8), top + (hem - top) * t) for t in np.linspace(1, 0, n)]
    B.lathe(P, (0, 0, 0), m, 84, 1, SZ, w, a0, a1); q = [(r - .006, y + (.001 if i else 0)) for i, (r, y) in enumerate(P)][::-1]; B.lathe(q, (0, 0, 0), m, 84, 1, SZ, w, a0, a1); B.lathe([(P[0][0] - .006, P[0][1]), (P[0][0], P[0][1])], (0, 0, 0), m, 84, 1, SZ, w, a0, a1)
def collar(B, m, h=.045, r=.072): B.lathe([(r + .004, 1.565), (r + .006, 1.575), (r, 1.575 + h), (r - .006, 1.575 + h + .002), (r - .01, 1.57)], (0, 0, 0), m, 48, 1, .95)
def kepi(B, y, m, band, sky=None):                          # the soft cap of 1861, its crown fallen forward
    g = []; n = 48
    for t in (0, .02, .3, .55, .8, .97, 1.0): g.append([(math.cos(a) * (.088 - .014 * t + (.004 if .5 < t < .9 else 0)), y + .125 * t * (1 - .42 * max(0, math.sin(a)) * t) - .012 * math.sin(a), .010 + math.sin(a) * (.108 - .02 * t) + .03 * t * t) for a in np.linspace(0, 2 * PI, n + 1)])
    B.grid(g, [[(j * .012, t) for j in range(n + 1)] for t in (0, .003, .04, .07, .1, .12, .125)], m, flip=True, wrap=True); c = np.mean([np.array(p) for p in g[-1][:-1]], 0) - (0, .006, 0); B.grid([g[-1], [tuple(c + (np.array(p) - c) * .5) for p in g[-1]], [tuple(c + (np.array(p) - c) * .01) for p in g[-1]]], [[(p[0], p[2]) for p in g[-1]], [(p[0] * .5, p[2] * .5) for p in g[-1]], [(0, 0)] * (n + 1)], m, flip=True, wrap=True)
    b = [[(math.cos(a) * .0895, y + e - .012 * math.sin(a), .010 + math.sin(a) * .1095) for a in np.linspace(0, 2 * PI, n + 1)] for e in (.002, .03)]; B.grid(b, [[(j * .012, e) for j in range(n + 1)] for e in (0, .028)], band, flip=True, wrap=True)
    v = [[(math.cos(a) * (.088 + .002 * k), y + .004 - .012 * math.sin(a) - .02 * k * math.sin(a) ** 2, .010 + math.sin(a) * (.108 + .058 * k * max(0, math.sin(a)) ** .6)) for a in np.linspace(.32, PI - .32, 25)] for k in (0, .35, .7, 1.0)]; U = [[(j * .01, k) for j in range(25)] for k in range(4)]; B.grid(v, U, "t_black"); B.grid([[(p[0], p[1] - .003, p[2]) for p in r] for r in v], U, "t_black", flip=True); [B.ball((e * .088, y + .016, .03), .007, "brass", 10, 6) for e in (-1, 1)]; B.tube([(math.cos(a) * .091, y + .012 - .012 * math.sin(a), .012 + math.sin(a) * .1125) for a in np.linspace(.25, PI - .25, 21)], .004, "leather", 6)
def trousers(B, m, hem=.17, k=1.0): [leg(B, s, [(.058, 1.09, 0, .088 * k), (.074, .98, 0, .092 * k), (.09, .84, .004, .089 * k), (.1, .68, .008, .077 * k), (.107, .5, .004, .068 * k), (.112, .32, -.006, .064 * k), (.115, .22, -.012, .064 * k), (.116, hem, -.012, .063 * k)], m) for s in (-1, 1)]
def breeches(B, m, stock):
    for s in (-1, 1): leg(B, s, [(.058, 1.09, 0, .088), (.074, .97, 0, .092), (.094, .82, .004, .086), (.104, .68, .008, .071), (.108, .6, .008, .064), (.109, .565, .006, .058)], m); leg(B, s, [(.109, .6, .006, .056), (.11, .5, -.004, .056), (.112, .4, -.014, .06), (.114, .3, -.014, .05), (.116, .2, -.014, .04), (.117, .15, -.012, .04)], stock); B.lathe([(.06, 0), (.062, .008), (.06, .022)], (s * .108, .572, .006), m, 26); B.ball((s * .168, .583, .012), .007, "brass", 10, 6)
def belt(B, m, y=1.09, plate=None):
    B.lathe([(.166, -.021), (.177, -.019), (.177, .019), (.158, .021)], (0, y, 0), m, 72, 1, SZ)
    if plate: B.box((0, y, .177 * SZ + .003), (.062, .04, .007), plate, bev=.003)
def gown(B, silk, trim, sleeves="long", hem=.6, back=.12):   # a full skirt in deep pleats over hoops, a fitted bodice
    plinth(B, 2 * hem + .22, 2 * hem + .22 + back); n = 21; top, low = 1.13, .108; ph = lambda a: a * 21 + .7 * math.sin(a * 2 + 1) + .4 * math.sin(a * 5); f = lambda t: (1 - (1 - t) ** 1.9) ** .72; prof = [(.118 + (hem - .118) * f(t), top + (low - top) * t) for t in np.linspace(1, 0, 30)]
    w = lambda a, y: (lambda t: (.012 + .05 * t) * (math.sin(ph(a)) * .8 + .22 * math.sin(2 * ph(a) + 1) + .35 * math.sin(a * 4 + 2) * t) * (1 if t > .02 else 0) + back * max(0, math.sin(a)) ** 2 * t ** 1.5 / hem)((top - y) / (top - low)); B.lathe(prof, (0, 0, 0), silk, 336, 1, 1, w); B.lathe([(r - .006, y) for r, y in prof[:4]][::-1], (0, 0, 0), silk, 168, 1, 1, w)
    for y in (.19, .235): r = radius([(r, y_) for r, y_ in prof], y); B.lathe([(r + .001, y - .009), (r + .006, y - .006), (r + .006, y + .006), (r + .001, y + .009)], (0, 0, 0), trim, 336, 1, 1, w)          # two rows of ribbon above the hem
    BO = [(.119, 1.1), (.121, 1.14), (.134, 1.2), (.153, 1.27), (.167, 1.335), (.169, 1.385), (.158, 1.43), (.133, 1.47), (.097, 1.503), (.062, 1.522)]; B.lathe(spline(BO, 5), (0, 0, 0), silk, 72, 1, .76); B.lathe([(.12, 1.098), (.1255, 1.102), (.1255, 1.128), (.121, 1.134)], (0, 0, 0), trim, 72, 1, .78)
    for s in (-1, 1):
        for x0, x1 in ((.045, .02), (.085, .045)): P = [(s * (x1 + (x0 - x1) * t), 1.13 + .24 * t) for t in np.linspace(0, 1, 12)]; B.tube([(x, y, math.sqrt(max(0, 1 - (x / radius(BO, y)) ** 2)) * radius(BO, y) * .76 + .0005) for x, y in P], .0022, trim, 6)          # seams
        L_ = [(.105, 1.445, 0, .055), (.152, 1.425, 0, .074), (.186, 1.36, 0, .076), (.206, 1.27, .004, .066), (.215, 1.18, .014, .055)] + ([(.213, 1.09, .04, .046), (.2, 1.0, .078, .037), (.188, .935, .104, .031)] if sleeves == "long" else [(.216, 1.14, .02, .053)]); P = spline(L_, 6); B.tube([(s * x, y, z) for x, y, z, _ in P], [r * (1 + .03 * math.sin(i * 1.1) * (sleeves == "long" and 14 < i < 26)) for i, (*_, r) in enumerate(P)], silk, 28); e = V(*P[-1][:3]) * (s, 1, 1)
        if sleeves == "long": B.lathe([(.034, -.012), (.043, -.014), (.041, .012), (.032, .016)], e, trim, 28); hand(B, e + V(0, -.006, .004), s, "linen", .86)
        else:
            for k, (r, d) in enumerate(((.075, .0), (.09, .045))): B.lathe([(r, -.075 - d), (r * .8, -.03 - d * .6), (.05, .012 - d * .3)], e, "linen" if k else silk, 72, 1, 1, lambda a, y: .13 * math.sin(a * 13) * max(0, (.012 - y) / .11)); B.lathe([(.05, .012 - d * .3), (r * .78, -.03 - d * .6), (r * .97, -.074 - d)][::1], e, "linen" if k else silk, 72, 1, 1, lambda a, y: .13 * math.sin(a * 13) * max(0, (.012 - y) / .11))
            B.tube([e, e + V(-s * .012, -.09, .045), e + V(-s * .03, -.17, .09)], [.036, .032, .025], "linen", 20); hand(B, e + V(-s * .03, -.172, .092), s, "linen", .86)
    if sleeves == "long": B.lathe([(.064, 1.515), (.07, 1.52), (.066, 1.548), (.058, 1.55)], (0, 0, 0), "linen", 40, 1, 1, lambda a, y: .03 * math.sin(a * 26)); buttons(B, BO, .76, (0,), [1.15 + i * .037 for i in range(10)], .0072); B.ball((0, 1.525, .068), (.014, .017, .006), "brass", 18, 10)
    else: B.lathe([(.108, 1.497), (.116, 1.487), (.105, 1.512), (.066, 1.527)][::-1], (0, 0, 0), "linen", 60, 1, .82, lambda a, y: .03 * math.sin(a * 20)); g = [(x, y) for y in (1.16, 1.21, 1.26, 1.31, 1.36) for x in (0,)]; [[B.ball((e * .013 * (1 + (y - 1.16) * 2), y, radius(BO, y) * .76 + .004), (.012 * (1 + (y - 1.16) * 2), .008, .006), trim, 12, 8) for e in (-1, 1)] for _, y in g]
    head(B, 1.53)
def union(B, coat="wool_union", trou="wool_sky", trim=None, lea="t_black", kind="us"):
    plinth(B, .78); trousers(B, trou); [shoe(B, s * .116, s * 12, "leather") for s in (-1, 1)]
    if kind == "us": body(B, coat); tails(B, coat, .84, .21, pleat=.03); buttons(B, TORSO, SZ, (0,), (1.17, 1.265, 1.36, 1.455)); B.lathe([(.074, 1.602), (.09, 1.59), (.108, 1.557), (.1, 1.556), (.072, 1.585)][::-1], (0, 0, 0), coat, 48, 1, .95)
    else: body(B, coat); tails(B, coat, .62, .255, pleat=.05); buttons(B, TORSO, SZ, (-.055, .055), (1.15, 1.215, 1.28, 1.345, 1.41, 1.475)); collar(B, trim); [strap(B, TORSO, SZ, -.02 * 0 + .012, 1.13, .012, 1.52, .4, coat) for _ in ()]
    for s in (-1, 1): hand(B, sleeve(B, s, coat, trim), s, "linen")
    belt(B, lea, 1.09, "brass"); strap(B, TORSO, SZ, .62, 1.5, -1.2, 1.12, .048, lea); B.box((-.17, 1.03, .02), (.05, .12, .15), lea, 0, bev=.012); B.tube([(0, 1.13, .12), (0, 1.55, .058)], .0015, lea, 4) if 0 else None; head(B, 1.6); kepi(B, 1.795, coat, trim or coat)
def continental(B):
    plinth(B, .78); breeches(B, "linen", "linen"); [shoe(B, s * .117, s * 12, "t_black", buckle=True) for s in (-1, 1)]; IN = [(r * .965, y) for r, y in TORSO]; body(B, "linen", IN); B.lathe([(.153, 1.0), (.158, 1.05), (.152, 1.075)], (0, 0, 0), "linen", 60, 1, SZ); buttons(B, IN, SZ, (0,), [1.1 + i * .047 for i in range(9)], .0075)
    body(B, "wool_navy", TORSO, -62, 242, 1.02); tails(B, "wool_navy", .5, .27, -52, 232, .06); K = [(r * 1.02, y) for r, y in TORSO]
    for s in (-1, 1):                                       # the red facings, buttoned back
        g = [[(lambda r, a: (s * math.sin(a) * r, y, math.cos(a) * r * SZ))(radius(K, y) + o, math.radians(a)) for a, o in ((27, .001), (28, .009), (40, .01), (52, .009), (53, .001))] for y in np.linspace(1.13, 1.52, 15)]; B.grid(g, [[(j * .02, y) for j in range(5)] for y in np.linspace(0, .39, 15)], "wool_red", flip=s > 0)
        for y in np.linspace(1.16, 1.48, 6): r = radius(K, y) + .012; a = math.radians(48); B.ball((s * math.sin(a) * r, y, math.cos(a) * r * SZ), (.009, .009, .007), "brass", 12, 8)
        hand(B, sleeve(B, s, "wool_navy", "wool_red"), s, "linen"); strap(B, K, SZ, s * .5, 1.52, -s * 1.15, 1.1, .05, "linen", .012 + .003 * (s > 0))
    collar(B, "wool_red", .035, .078); B.lathe([(.066, 1.585), (.07, 1.59), (.068, 1.63), (.06, 1.632)], (0, 0, 0), "linen", 40); B.box((0, 1.27, .152), (.045, .055, .006), "brass", bev=.003); head(B, 1.6)
    y = 1.79; g = []                                        # the cocked hat: a round brim turned up on three sides
    for t in (0, .5, 1): g.append([(lambda c: (math.cos(a) * (.09 + .075 * t * (1 - .75 * c)), y + .008 + .095 * t * c + .012 * t, .010 + math.sin(a) * (.11 + .075 * t * (1 - .75 * c))))((.5 - .5 * math.cos(3 * (a - PI / 2))) ** .7) for a in np.linspace(0, 2 * PI, 73)])
    U = [[(j * .01, t) for j in range(73)] for t in (0, .06, .12)]; B.grid(g, U, "wool_black", flip=True, wrap=True); B.grid([[(p[0] * .985, p[1] + .002, (p[2] - .01) * .985 + .01) for p in r] for r in g], U, "wool_black", wrap=True); B.tube(g[2], .0042, "linen", 6); B.lathe(spline([(.09, 0), (.088, .05), (.075, .085), (.04, .102), (.001, .105)], 4), (0, y, .010), "wool_black", 48, 1, 1.2); B.ball((.088, y + .07, .075), (.006, .026, .026), "t_black", 18, 10)
def wwii(B):
    plinth(B, .78); trousers(B, "wool_drab"); [shoe(B, s * .116, s * 12, "leather") for s in (-1, 1)]
    P = TORSO; body(B, "wool_olive"); B.lathe([(.158, 1.035), (.176, 1.04), (.176, 1.085), (.157, 1.1)], (0, 0, 0), "wool_olive", 72, 1, SZ); buttons(B, P, SZ, (0,), (1.17, 1.24, 1.31, 1.38), .009)
    for s in (-1, 1):
        g = [[(lambda r, x: (s * x, y, math.sqrt(max(0, 1 - (x / r) ** 2)) * r * SZ + o))(radius(P, y), x) for x, o in ((.05, .001), (.052, .006), (.09, .007), (.128, .006), (.13, .001))] for y in np.linspace(1.27, 1.37, 5)]; B.grid(g, [[(j * .02, y) for j in range(5)] for y in range(5)], "wool_olive", flip=s < 0); B.box((s * .09, 1.375, radius(P, 1.375) * SZ * .9 + .004), (.086, .026, .012), "wool_olive", s * 14, bev=.003)
        g = [[(lambda r, x: (s * x, y, math.sqrt(max(0, 1 - (x / r) ** 2)) * r * SZ + o))(radius(P, y), max(.001, x)) for x, o in ((.004 + .05 * t, .003), (.03 + .085 * math.sin(min(1, t * 1.25) * PI / 2) * (1 - .25 * t), .01))] for t, y in zip(np.linspace(0, 1, 9), np.linspace(1.41, 1.555, 9))]; B.grid(g, [[(j * .05, y * .02) for j in range(2)] for y in range(9)], "wool_olive", flip=s < 0)
        hand(B, sleeve(B, s, "wool_olive", "wool_olive"), s, "linen"); B.box((s * .222, 1.44, .06), (.012, .05, .045), "wool_red", s * 40, bev=.004)
    B.lathe([(.078, 1.56), (.083, 1.575), (.071, 1.618), (.064, 1.62)], (0, 0, 0), "wool_drab", 40); B.tube([(0, 1.575, .073), (0, 1.52, .098), (0, 1.42, .142)], [.014, .018, .022], "wool_drab", 14, sq=.4); B.box((.09, 1.425, .128), (.075, .016, .006), "wool_red", 24, bev=.002); head(B, 1.6)
    y = 1.785; H = spline([(.112, -.012), (.114, 0), (.118, .03), (.116, .07), (.1, .115), (.068, .145), (.03, .157), (.001, .159)], 5); B.lathe(H, (0, y, .012), "helmet", 56, 1, 1.16); B.lathe([(r - .006, h) for r, h in H[:12]][::-1], (0, y, .012), "t_black", 56, 1, 1.16); B.lathe([(.1125, -.014), (.1165, -.01), (.1125, -.004)], (0, y, .012), "helmet", 56, 1, 1.18); [B.tube([(s * .108, y, .02), (s * .078, 1.7, .05), (s * .03, 1.655, .092), (0, 1.65, .098)], .004, "wool_drab", 6) for s in (-1, 1)]
def settler(B):
    plinth(B, .78); breeches(B, "wool_brown", "wool_gray"); [shoe(B, s * .117, s * 12, "t_black", buckle=True) for s in (-1, 1)]; body(B, "wool_brown"); tails(B, "wool_brown", .93, .2, pleat=.025); buttons(B, TORSO, SZ, (0,), [1.13 + i * .038 for i in range(11)], .0075, m="fr_darkoak"); belt(B, "leather", 1.09, "brass")
    for s in (-1, 1): hand(B, sleeve(B, s, "wool_brown", "linen"), s, "linen"); B.tube([(s * .15, 1.52, -.01), (s * .205, 1.5, -.01), (s * .24, 1.455, -.01)], [.045, .052, .06], "wool_brown", 20)
    K = [(.205, 1.452), (.19, 1.492), (.158, 1.533), (.115, 1.566), (.076, 1.592)]; B.lathe(spline(K, 4), (0, 0, 0), "linen", 60, 1, SZ + .03, None, -78, 258); B.lathe([(.074, 1.585), (.077, 1.59), (.07, 1.625), (.064, 1.626)], (0, 0, 0), "linen", 40); [B.tube([(s * .004, 1.565, .083), (s * .012, 1.5, .125), (s * .018, 1.455, .142)], .0035, "linen", 6) for s in (-1, 1)]; head(B, 1.6)
    y = 1.79; B.lathe([(.088, .0), (.13, -.002), (.185, .006), (.188, .01), (.185, .014), (.13, .007), (.09, .01), (.087, .05), (.078, .14), (.073, .165), (.066, .172), (.001, .174)], (0, y, .01), "wool_black", 64, 1, 1.15); B.lathe([(.0905, .012), (.0895, .045)], (0, y, .01), "t_black", 64, 1, 1.15); B.box((0, y + .029, .116), (.038, .032, .006), "brass", bev=.002)
