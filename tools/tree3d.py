"""The bronze family tree that grows through every floor: four trunks (one for each grandparent) wound into one, and a leaf for every person. usage: blender -b --factory-startup --python tools/tree3d.py"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); from bl import *
C_ = json.load(open(M / "assets/data/content.json", encoding="utf-8")); L = json.load(open(M / "assets/data/layout.json", encoding="utf-8")); rg = np.random.default_rng(11); B = Build(); FL = 7.0; TOP = 6
where = {}; [where.setdefault(h["p"], r["lv"]) for r in L["rooms"] for h in sorted(r["hang"], key=lambda h: -h["big"]) if h["t"] in ("pic", "sheet")]
ANG = {4: -.75 * math.pi, 5: .75 * math.pi, 6: -.25 * math.pi, 7: .25 * math.pi}      # north-west, south-west, north-east, south-east
def fam(p):
    n = p["n"] or 0
    while n > 7: n //= 2
    return n if n > 3 else 0
TW = Build(); SK = []                                        # twigs as plain tubes; the skeleton of everything thicker, for the fused trunk
nz = lambda a, b, s: math.sin(a * 1.7 + s) * math.cos(b * 1.3 + s * 2.1) + .5 * math.sin(a * 3.9 + b * 2.7 + s * 3.3)
def strand(k, y): a = math.pi / 4 + k * math.pi / 2 + y * .11 + .28 * math.sin(y * .5 + k * 1.7) + .1 * math.sin(y * 1.7 + k); r = (.30 + .07 * math.sin(y * .6 + k * 2.3) + .03 * math.sin(y * 2.1 + k)) * (1 - y / 95) + .5 * max(0, 1 - y / 1.5) ** 2.2; return V(r * math.cos(a) + .10 * math.sin(y * .23), y, r * math.sin(a) + .10 * math.cos(y * .19 + 1))
rad = lambda y, k=0: (.36 * (1 - y / 60) + .04 * math.sin(y * 1.1 + k * 2)) + .16 * max(0, 1 - y / 1.1) ** 1.5
def thick(pts, R): SK.append((np.array(pts), np.array(R)))
for k in range(4): ys = np.concatenate([np.linspace(-.25, 1.6, 12), np.linspace(1.85, 43.6, 168)]); thick([strand(k, y) for y in ys], [rad(max(0, y), k) for y in ys])
for i in range(11):                                         # roots that grip the ground
    a = 2 * math.pi * i / 11 + rg.uniform(-.18, .18); l = rg.uniform(1.15, 1.75); w = rg.uniform(-.5, .5); T = np.linspace(0, 1, 14); p = [V((.42 + l * t) * math.cos(a + w * t * t + .12 * math.sin(t * 7 + i)), .95 * (1 - t) ** 3.2 + .13 - .10 * t + .03 * math.sin(t * 9 + i * 2), (.42 + l * t) * math.sin(a + w * t * t + .12 * math.sin(t * 7 + i))) for t in T]; R = [.24 * (1 - t) ** .75 + .035 for t in T]; thick(p, R)
    if i % 2: b = 7; q = p[b]; a2 = a + rg.choice([-1, 1]) * rg.uniform(.5, .9); thick([q + V(math.cos(a2) * .75 * t, -.03 * t, math.sin(a2) * .75 * t) for t in np.linspace(0, 1, 7)], [.1 * (1 - t) + .02 for t in np.linspace(0, 1, 7)])
def bark(B, pts, R, seg):                                    # a tube whose bark runs along it
    P0, U0 = [], []; d = 0; a = None
    for i in range(len(pts)):
        t = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); a = unit(np.cross(t, V(0, 1, 0) if abs(t[1]) < .9 else V(1, 0, 0))) if a is None else unit(a - t * (a @ t)); b = np.cross(t, a); d += np.linalg.norm(pts[i] - pts[i - 1]) if i else 0; P0.append([pts[i] + (a * math.cos(q) + b * math.sin(q)) * R[i] for q in np.linspace(0, 2 * math.pi, seg + 1)]); U0.append([(j / seg * max(.2, round(2 * math.pi * R[0] / .35) * .35), d) for j in range(seg + 1)])
    B.grid(P0, U0, "bark", wrap=True)
tw = {}; FO = []
def branch(p, d, l, r, dep, key, lim, up):                  # grows outward, wanders, bends upward, stays inside the well
    n = 10 if dep == 0 else 7 if dep == 1 else 5; pts = [np.array(p)]; d = unit(d); b = rg.uniform(-.35, .35)
    for i in range(n):
        d = unit(d + V(-d[2] * b * .35, up * (1.2 if i > n / 2 else .5), d[0] * b * .35) * .26 + rg.normal(0, .15 if dep < 2 else .1, 3)); q = pts[-1] + d * l / n; h = math.hypot(q[0], q[2])
        if h > lim: q[0] *= lim / h; q[2] *= lim / h
        pts.append(q)
    R = [r * (1 - .62 * (i / n) ** .8) for i in range(n + 1)]
    if dep == 0: thick(pts, [q + r * .9 * max(0, 1 - i / 2.2) for i, q in enumerate(R)])
    else: bark(TW, pts, R, 8 if dep == 1 else 5)
    if dep >= 1:
        for i in range(2 if dep == 1 else 1, n + 1):
            for _ in range(1 if dep == 1 else 2): FO.append([*(pts[i] + rg.normal(0, .02, 3)), rg.uniform(0, 6.28), rg.uniform(-.5, 1.15), rg.uniform(.30, .50)])
    if dep == 2: tw.setdefault(key, []).append(pts); return
    for j in range(5 if dep == 0 else 3):
        t = [.3, .48, .66, .84, 1.0][j] if dep == 0 else [.4, .72, 1.0][j]; i = min(n - 1, int(t * n)); o = pts[i] + (pts[i + 1] - pts[i]) * (t * n - i); a = math.atan2(d[2], d[0]) + rg.uniform(.45, 1.0) * (1 if j % 2 else -1); branch(o, V(math.cos(a), rg.uniform(-.1, .55), math.sin(a)), l * rg.uniform(.42, .6), R[i] * .62 + .004, dep + 1, key, lim, up)
for lv in range(TOP + 1):
    for k, f in enumerate((7, 5, 4, 6)):
        for j, h in enumerate((2.6, 3.7, 4.9) if lv < TOP else (1.2, 1.8, 2.4)):
            y = lv * FL + h + .33 * k * (lv < TOP) + rg.uniform(-.2, .2); y = min(y, 43.5) if lv == TOP else y; a = ANG[f] + (j - 1) * .55 + rg.uniform(-.2, .2); p = strand(k, y); branch(p, V(math.cos(a), .45 if lv < TOP else .95, math.sin(a)), rg.uniform(2.7, 3.3) if lv < TOP else rg.uniform(4.6, 6.2), (.125 if j else .16) * (1 - lv / 16) + (.03 if lv == TOP else 0), 0, (lv, f), 3.6 if lv < TOP else 9, .42 if lv < TOP else .5)
ids, X = [], []
ppl = [(where.get(p["id"], 1), fam(p), p["id"]) for p in C_["people"]]; use = {}
for lv, f, i in ppl:
    if not f: f = (4, 5, 6, 7)[len(ids) % 4]
    T = tw[lv, f]; n = use[lv, f] = use.get((lv, f), -1) + 1; pts = T[(n * 7) % len(T)]; k = n // len(T); t = max(.12, 1 - .19 * k - rg.uniform(0, .08)) * (len(pts) - 1); j = min(len(pts) - 2, int(t)); p = pts[j] + (pts[j + 1] - pts[j]) * (t - j); d = pts[j + 1] - pts[j]; ids.append(i); X.append([*p, math.atan2(d[0], d[2]) + rg.choice([-1, 1]) * rg.uniform(.3, 1.3), rg.uniform(-.2, .9), rg.uniform(.85, 1.25)])
nb = 0
for k in ("4", "5", "6", "7"):                              # buds at the top: people nobody has found yet
    for pts in tw[TOP, int(k)][::2]: X.append([*pts[-1], rg.uniform(0, 6), rg.uniform(0, 1), .7]); nb += 1
# the trunk: every thick limb melted into one skin, with ribs, then given bark that follows the nearest limb
import mathutils
for pts, R in SK: B.tube(pts, list(R), "bark", 12)
me = B.mesh("t0"); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .042; m = o.modifiers.new("s", "SMOOTH"); m.iterations = 5; m.factor = .5; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); nv = len(me.vertices); co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); no = np.empty(nv * 3, np.float32); me.vertex_normals.foreach_get("vector", no); no = no.reshape(-1, 3)
sg = [(a, b, ra, rb, k, d) for k, (P_, R_) in enumerate(SK) for d, (a, b, ra, rb) in zip(np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(P_, P_[1:])]), zip(P_, P_[1:], R_, R_[1:]))]; kd = mathutils.kdtree.KDTree(len(sg)); [kd.insert((a + b) / 2, i) for i, (a, b, *_) in enumerate(sg)]; kd.balance()
def near(p):
    best = None
    for _, i, _ in kd.find_n(p, 9): a, b, ra, rb, k, d = sg[i]; ab = b - a; t = min(1, max(0, (p - a) @ ab / (ab @ ab))); q = np.linalg.norm(p - a - ab * t) - (ra + (rb - ra) * t); best = min(best, (q, i, t), key=lambda x: x[0]) if best else (q, i, t)
    return best[1], best[2]
w = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1); ang = np.arctan2(w[:, 2], w[:, 0]); rr = np.hypot(w[:, 0], w[:, 2]); body = np.clip((1.15 - rr) / .3, 0, 1); rib = np.sin(ang * 9 + np.sin(w[:, 1] * .8) * 2.2 + w[:, 1] * .5) * .5 + np.sin(ang * 17 + w[:, 1] * 1.3 + np.sin(w[:, 1] * 2.3)) * .3 + np.sin(w[:, 1] * 5 + ang * 3) * .15; co += no * (rib * .022 * body)[:, None]; me.vertices.foreach_set("co", co.ravel()); me.update()
o2 = bpy.data.objects.new("t2", me); bpy.context.scene.collection.objects.link(o2); m = o2.modifiers.new("d", "DECIMATE"); nt = sum(len(p.vertices) - 2 for p in me.polygons); m.ratio = min(1, 72000 / nt); m.use_collapse_triangulate = True; me = bpy.data.meshes.new_from_object(o2.evaluated_get(bpy.context.evaluated_depsgraph_get())); uv = me.uv_layers.new(name="uv"); W = lambda v: V(v[0], v[2], -v[1]); fr = {}
def basis(i): a, b = sg[i][:2]; t = unit(b - a); x = V(1, 0, 0) if abs(t[0]) < .9 else V(0, 0, 1); x = unit(x - t * (x @ t)); return a, t, x, np.cross(t, x)
for p in me.polygons:
    c = W(p.center); i, _ = near(c); a, t, x, y = fr.setdefault(i, basis(i)); r_ = np.hypot((c - a) @ x, (c - a) @ y); circ = max(1, round(2 * math.pi * r_ / 1.2)) * 1.2 if r_ > .28 else max(1, round(2 * math.pi * r_ / .4)) * .4; c0 = math.atan2((c - a) @ y, (c - a) @ x)
    for l in p.loop_indices: q = W(me.vertices[me.loops[l].vertex_index].co) - a; h_ = math.atan2(q @ y, q @ x); h_ += 2 * math.pi * round((c0 - h_) / (2 * math.pi)); uv.data[l].uv = (h_ / (2 * math.pi) * circ, sg[i][5] + q @ t)
me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); A = arrays(me); A2 = arrays(TW.mesh("tw")); A = dict(p=np.concatenate([A["p"], A2["p"]]), n=np.concatenate([A["n"], A2["n"]]), uv=[np.concatenate([A["uv"][0], A2["uv"][0]])], t=np.concatenate([A["t"], A2["t"] + len(A["p"])]), m=np.zeros(len(A["t"]) + len(A2["t"]), np.int32)); b_fo = np.array(FO, np.float32)
h, b = geo(A, ""); b["lf"] = np.array(X, np.float32).ravel(); b["fo"] = b_fo.ravel(); h["mats"] = [dict(k="bark")]; h["ids"] = ids; h["buds"] = nb; pack(M / "assets/models/tree.bin.gz", h, b); print("TREE", nt, "->", len(A["t"]), "triangles,", len(FO), "twigs of leaves,", len(ids), "people,", nb, "buds,", (M / "assets/models/tree.bin.gz").stat().st_size // 1000, "kB; most on one branch system", max(use.values()))
