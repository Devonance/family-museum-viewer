"""Real things: museum scans and hand-made models under CC0 or CC Attribution (source/costume/in, source/pieces/in), cleaned, set on stands and made small enough for a web page. Used by props.py; each piece is one line in PIECES.
Lengths in metres, y up in at=, z up in Blender. fn(rgb) changes the colours of a picture (0..1, sRGB)."""
import bpy, math, json, re, mathutils, numpy as np
from pathlib import Path
from bl import Build, V
from PIL_ import px, T
import costume
M = Path(__file__).resolve().parent.parent; S = M / "source"; MB = json.load(open(M / "assets/data/mats.json"))
mat = lambda k: dict(k=k, b=MB[k]["b"])
def images(m):
    o = {}; b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.use_nodes else None
    if not b:                                               # scans without light of their own
        t = [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image] if m and m.use_nodes else []
        t = sorted(t, key=lambda n: not re.search("diffuse|basecolor|albedo", n.image.name + n.image.filepath, re.I))
        if t: o["Base Color"] = t[0].image
        q = next((n for n in t if re.search("normal", n.image.name + n.image.filepath, re.I)), None)
        if q: o["Normal"] = q.image
        return None, o
    for s in ("Base Color", "Normal", "Roughness"):
        q = [l.from_node for l in b.inputs[s].links]
        while q:
            n = q.pop()
            if n.type == "TEX_IMAGE" and n.image: o[s] = n.image; break
            q += [l.from_node for i in n.inputs for l in i.links]
    if "Base Color" not in o and not b.inputs["Base Color"].links: q = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and re.search("diffuse", n.image.name + n.image.filepath, re.I)), None); o.update({"Base Color": q.image} if q else {})
    return b, o
def record(name, m, fn=None, size=1024, rough=None):        # the pictures of one material, ready for shrink.py
    b, im = images(m); lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    f = [float(x) for x in b.inputs["Base Color"].default_value[:3]] if b else [.6] * 3; met = float(b.inputs["Metallic"].default_value) if b else 0; ro = float(b.inputs["Roughness"].default_value) if b else .8
    if "Base Color" not in im:
        f = np.array(f)
        if fn: s = np.where(f <= .0031308, f * 12.92, 1.055 * np.maximum(f, 1e-6) ** (1 / 2.4) - .055); f = lin(np.clip(fn(s[None, None, :]), 0, 1))[0, 0]
        return dict(b=[round(float(x), 4) for x in f], r=round(rough or max(.25, ro), 2), m=round(met, 2))
    n = re.sub(r"\W", "_", name); a = px(im["Base Color"], size); al = bool(b and b.inputs["Alpha"].links) and (a[..., 3] < .5).mean() > .01; c = np.clip(fn(a[..., :3].copy()) if fn else a[..., :3], 0, 1); w = a[..., 3] > .5 if al else c.sum(-1) > .02; v = c[w] if w.any() else c.reshape(-1, 3)
    np.save(T / f"{n}_c.npy", (np.concatenate([c, a[..., 3:]], -1) * 255 if al else c * 255).astype(np.uint8)); rec = dict(t=n, b=[round(float(x), 4) for x in lin(v).mean(0)], r=rough or 1, m=0)
    if al: rec["a"] = 1
    if "Normal" in im: np.save(T / f"{n}_n.npy", (np.clip(px(im["Normal"], min(size, 1024))[..., :3], 0, 1) * 255).astype(np.uint8)); rec["n"] = 1
    if "Roughness" in im: r = np.clip(px(im["Roughness"], 512)[..., :3], 0, 1); r[..., 0] = 1; r[..., 1] = np.maximum(r[..., 1], .22); np.save(T / f"{n}_r.npy", (r * 255).astype(np.uint8)); rec.update(o=1, r=1, m=1)
    elif not rough: rec["r"] = .85
    return rec
def load(src, h=None, w=None, yaw=0, tilt=0, roll=0, at=(0, 0, 0), drop=None, keep=None, cut=None, fn=None, tris=14000, size=1024, name="", bend=None, rough=None, centre=True, split=None, isl=None, base=None, k=None):
    """h: height, w: greatest width; yaw/tilt/roll in degrees; drop/keep: words in object or material names; cut(p): which corners to leave out (after scaling); bend(p): moves corners; split(p): second material for these faces, coloured by fn[1]"""
    old = set(bpy.data.objects); d = S / src; g = next(iter(sorted(d.glob("*.gltf")) + sorted(d.glob("*.glb")))); bpy.ops.import_scene.gltf(filepath=str(g)); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in old]; me = {}; import bmesh
    for o in new:
        if o.type != "MESH" or not o.data.polygons: continue
        for i in sorted({p.material_index for p in o.data.polygons}):
            m = o.data.materials[i] if i < len(o.data.materials) else None; tag = f"{o.name} {o.parent.name if o.parent else ''} {m.name if m else ''}"
            if drop and re.search(drop, tag, re.I) or keep and not re.search(keep, tag, re.I): continue
            q = o.data.copy(); b = bmesh.new(); b.from_mesh(q); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index != i], context="FACES"); b.transform(o.matrix_world); b.to_mesh(q); b.free()
            if o.matrix_world.determinant() < 0: q.flip_normals()
            me.setdefault(m.name if m else "none", (m, []))[1].append(q)
    out = []; R = mathutils.Matrix.Rotation(math.radians(yaw), 4, "Z") @ mathutils.Matrix.Rotation(math.radians(tilt), 4, "X") @ mathutils.Matrix.Rotation(math.radians(roll), 4, "Y"); co = lambda q: (lambda a: (q.vertices.foreach_get("co", a), a.reshape(-1, 3))[1])(np.empty(len(q.vertices) * 3, np.float32))
    for m, L in me.values(): [q.transform(R) for q in L]
    P = np.concatenate([co(q) for _, L in me.values() for q in L]); lo, hi = np.percentile(P, .02, 0), np.percentile(P, 99.98, 0); s = k or (h / (hi[2] - lo[2]) if h else w / max(hi[0] - lo[0], hi[1] - lo[1])); c = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) if centre else np.zeros(3); area = {}
    for key, (m, L) in me.items():                          # join the pieces of a scan first, so no cracks open where they meet
        b = bmesh.new()
        U = b.loops.layers.uv.new("uv")
        for q in L:
            if q.uv_layers: q.uv_layers[0].name = "uv"
            b.from_mesh(q)
        j = bpy.data.meshes.new(key); b.to_mesh(j); b.free(); [j.uv_layers.remove(u) for u in list(j.uv_layers)[1:]]; p = (co(j) - c) * s; p += np.array([at[0], -at[2], at[1]], np.float32); p = p.astype(np.float32)
        if bend: p = bend(p).astype(np.float32)
        j.vertices.foreach_set("co", p.ravel()); b = bmesh.new(); b.from_mesh(j); b.verts.ensure_lookup_table()
        if cut is not None: kill = cut(p); bmesh.ops.delete(b, geom=[b.verts[i] for i in np.flatnonzero(kill)], context="VERTS")
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
        if isl and isl[0] in key:                           # whole loose pieces, chosen by the box they fill
            seen = set(); rm = []; b.verts.ensure_lookup_table()
            for v in b.verts:
                if v in seen: continue
                st, c_ = [v], []; seen.add(v)
                while st:
                    x = st.pop(); c_.append(x)
                    for e in x.link_edges:
                        y = e.other_vert(x)
                        if y not in seen: seen.add(y); st.append(y)
                q_ = np.array([x.co[:] for x in c_])
                if isl[1](q_.min(0), q_.max(0)): rm += c_
            bmesh.ops.delete(b, geom=rm, context="VERTS")
        loose = [v for v in b.verts if not v.link_faces]; bmesh.ops.delete(b, geom=loose, context="VERTS"); a = sum(f.calc_area() for f in b.faces); b.to_mesh(j); n = sum(len(f.verts) - 2 for f in b.faces); b.free()
        if n: area[key] = (j, a, n)
    ta = sum(a for _, a, _ in area.values()); tn = sum(n for *_, n in area.values()); W = {q: math.sqrt(a / ta * n / tn) for q, (_, a, n) in area.items()}; tw = sum(W.values())
    for key, (j, a, n) in area.items():
        t = max(60, int(tris * W[key] / tw))
        if n > t: o = bpy.data.objects.new("d", j); bpy.context.scene.collection.objects.link(o); x = o.modifiers.new("d", "DECIMATE"); x.ratio = t / n; x.use_collapse_triangulate = True; j = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
        j.materials.clear(); j.polygons.foreach_set("material_index", np.zeros(len(j.polygons), np.int32)); j.polygons.foreach_set("use_smooth", np.ones(len(j.polygons), bool)); j.set_sharp_from_angle(angle=math.radians(55)); f = fn.get(next((q for q in fn if re.search(q, key, re.I)), "")) if isinstance(fn, dict) else fn; nm = f"r_{name}_{key}"
        if split and split(key) is not None:
            test, f2 = split(key); pc = np.array([q.center[:] for q in j.polygons]); s2 = test(pc)
            for g_, ff, sfx in ((~s2, f, "a"), (s2, f2, "b")):
                q = j.copy(); b = bmesh.new(); b.from_mesh(q); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.flatnonzero(~g_)], context="FACES"); b.to_mesh(q); b.free(); out.append((q, record(nm + sfx, me[key][0], ff, size, rough)))
        else: out.append((j, record(nm, me[key][0], f, size, rough)))
    for i, (q, x) in enumerate(out):
        for w_, y in (base or {}).items():
            if re.search(w_, list(area)[i] if len(out) == len(area) else "", re.I): out[i] = (q, y)
    [bpy.data.objects.remove(o) for o in new]; return out
def arms(p, s, d, ang, r=.15, soft=.1):                     # lower the arms: s shoulder (x, z), d direction of the arm from it (x, z), degrees
    p = p.copy(); d = np.array(d, float); d /= np.linalg.norm(d)
    for e in (-1, 1):
        x = p[:, 0] * e - s[0]; z = p[:, 2] - s[1]; u = x * d[0] + z * d[1]; q = np.hypot(np.abs(-x * d[1] + z * d[0]), np.maximum(0, np.abs(p[:, 1]) - .16)); t = np.clip(u / soft, 0, 1); t = t * t * (3 - 2 * t) * np.clip((r - q) / .03, 0, 1); a = np.radians(ang) * t; p[:, 0] = e * (s[0] + x * np.cos(a) + z * np.sin(a)); p[:, 2] = s[1] - x * np.sin(a) + z * np.cos(a)
    return p
def bench(f, sharp=40): B = Build(); f(B); return [(B.mesh("stand", sharp), [mat(k) for k in B.mats])]
L_ = lambda c: (c * (.3, .59, .11)).sum(-1, keepdims=True)
def tint(rgb, gain=1.0, keep=0.0): rgb = np.array(rgb); return lambda c: np.clip(L_(c) * rgb * gain * (1 - keep) + c * keep, 0, 1)
def tone(sat=1.0, gain=1.0, gamma=1.0): return lambda c: np.clip((L_(c) + (c - L_(c)) * sat), 0, 1) ** gamma * gain
def red_to(rgb, gain=1.0):                                  # only the red cloth changes its colour
    rgb = np.array(rgb)
    def f(c): w = np.clip((c[..., :1] - np.maximum(c[..., 1:2], c[..., 2:3]) * 1.25) * 9, 0, 1); return c * (1 - w) + np.clip(c[..., :1] * rgb * gain, 0, 1) * w
    return f
def blue_to(rgb, gain=1.0):
    rgb = np.array(rgb)
    def f(c): w = np.clip((c[..., 2:3] - c[..., :1] * 1.12) * 9, 0, 1); return c * (1 - w) + np.clip(L_(c) * rgb * gain, 0, 1) * w
    return f
PL = lambda w, d=None, h=.1: lambda B: B.box((0, h / 2, 0), (w, h, d or w), "plinth", bev=.012)
def pole(B, top, foot=.22): B.lathe([(.001, .125), (foot, .125), (foot, .115), (foot * .96, .1)][::-1], (0, 0, 0), "fr_darkoak", 48); B.lathe([(.016, .12), (.016, top)], (0, 0, 0), "brass", 20)
def neck(B, y, r=.052, m="linen"): B.lathe([(r * 1.25, y - .1), (r * 1.02, y - .03), (r, y), (r * .9, y + .018), (.02, y + .026), (.018, y + .05), (.001, y + .052)], (0, 0, 0), m, 36)
import sys
PIECES = {}
def piece(name):
    def d(f): PIECES[name] = f; return f
    return d
# ---- clothes
C = "costume/in/"
@piece("@gown_black")
def _(): return load(C + "terra", h=1.52, at=(0, .1, 0), tris=26000, size=2048, name="terra", fn=tone(1, 1.0, .92)) + bench(PL(1.0))
@piece("@gown_brown")
def _(): return load(C + "bustle", h=1.56, at=(0, .1, 0), tris=26000, name="bustle", size=1024, fn=tone(.72, .95)) + bench(PL(.86))
@piece("@gown_white")
def _(): return load(C + "settlerwed", h=1.6, at=(0, .1, 0), tris=30000, size=2048, name="settlerwed") + bench(PL(1.06))
@piece("@feedsack")
def _():
    def b(B): PL(.62)(B); pole(B, .75); neck(B, 1.56)
    return load(C + "feedsack", h=1.08, at=(0, .42, 0), tris=16000, size=1024, name="feedsack") + bench(b)
@piece("@jacket_wwi")
def _():
    def b(B): PL(.62)(B); pole(B, .95); neck(B, 1.64, .06)
    return load(C + "wwi", h=.77, yaw=180, at=(0, .86, 0), tris=22000, size=2048, name="wwi", fn=tone(.85, .95)) + bench(b)
@piece("@coat_1710")
def _():
    def b(B): PL(.78)(B); costume.head(B, 1.6); [costume.leg(B, s, [(.105, .66, 0, .056), (.108, .5, -.004, .056), (.11, .4, -.014, .058), (.112, .3, -.014, .049), (.114, .2, -.014, .04), (.115, .15, -.012, .04)], "linen") for s in (-1, 1)]; [costume.shoe(B, s * .115, s * 12, "t_black", buckle=True) for s in (-1, 1)]
    return load(C + "men1710", k=.01, centre=False, at=(0, .02, 0), tris=26000, size=1024, name="men1710", bend=lambda p: np.where((p[:, 2] > 1.78)[:, None], p + (0, .0, .035), p), fn=dict(coat=tone(.8, .85))) + bench(b)
@piece("@continental")
def _():
    def b(B): PL(.78)(B); costume.head(B, 1.62); [costume.shoe(B, s * .125, s * 10, "t_black", buckle=True, top=.12) for s in (-1, 1)]
    navy = red_to((.24, .36, .66), 1.0); buff = tint((1.55, 1.42, 1.15), 1.6); return load(C + "frock", k=1, centre=False, at=(0, -.1, 0), tris=30000, size=1024, name="frock", bend=lambda p: arms(p, (.17, 1.5), (.72, -.62), 27), fn={"Waistcoat_buttons|Coat_buttons|Trouser_buttons": None, "Waistcoat": buff, "Cuff_fur": tint((1.5, .3, .25)), ".": navy}) + load(C + "tricorne", keep="cocked_hat", w=.36, at=(0, 1.8, 0), tris=1000, name="tricorne") + bench(b)
@piece("@pikeman")
def _():
    def b(B): PL(.66)(B); pole(B, 1.72); B.box((0, 1.38, 0), (.36, .035, .035), "fr_darkoak", bev=.01); B.lathe([(.05, 1.62), (.07, 1.66), (.066, 1.74), (.03, 1.79), (.001, 1.8)], (0, 0, 0), "fr_darkoak", 32); B.tube([(0, .95, .03), (0, .95, -.03)], .02, "fr_darkoak", 12)
    return load(C + "pikeman", drop="helmet", h=.8, at=(0, .8, 0), tris=16000, size=2048, name="pike", fn=tone(1, 1.5, .8)) + load(C + "pikeman", keep="helmet", h=.235, at=(0, 1.63, 0), tris=7000, name="pikeh", fn=tone(1, 1.5, .8)) + bench(b)
LINEN = dict(b=[.56, .5, .4], r=.85, m=0)
def linen_face(cap):                                        # head and hands become a plain linen figure, as in a museum; straps and buckles keep their colours
    def f(c):
        c = cap(c); h, w = c.shape[:2]; y, x = np.mgrid[0:h, 0:w]; x, y = x / w, y / h; r, b = c[..., 0], c[..., 2]; k = ((x > .165) & (x < .44) & (y < .47)) | ((r > .33) & (r - b > .1) & (b > r * .38) & (x < .62) & (y < .87)); L = c.mean(-1, keepdims=True)
        return np.where(k[..., None], np.array([.78, .74, .66]) * (.94 + .12 * (L - .5)), c)
    return f
def civil(coat, trou, cap, nm):
    hem = lambda p: p[:, 2] < .93
    return load(C + "union", k=.0098, centre=False, at=(0, .11, 0), tris=30000, size=1024, name=nm, isl=("Kit", lambda a, b: a[0] < -.3 and (a[0] + b[0]) / 2 < -.24), bend=lambda p: arms(p, (.17, 1.5), (.75, -.62), 26), fn={"Union": coat, "Head": linen_face(cap), ".": cap}, split=lambda k: (hem, trou) if "Union" in k else None) + bench(PL(.86))
@piece("@union")
def _(): return civil(blue_to((.34, .42, .70)), blue_to((.88, 1.06, 1.34)), blue_to((.36, .44, .72)), "union")
@piece("@confederate")
def _(): return civil(blue_to((1.17, 1.17, 1.15)), blue_to((1.33, 1.06, .74)), blue_to((1.1, 1.08, 1.02)), "confed")
@piece("@wwii")
def _(): return load(C + "wwii", k=.0088, drop="Base1|Grass|new_net", at=(0, .1, 0), tris=44000, size=1024, name="wwii", base={"US_marine|l_hand": LINEN, "laces": dict(b=[.1, .055, .03], r=.8, m=0), "Gun_metal": dict(b=[.045, .045, .05], r=.42, m=.8), "^Metal": dict(b=[.3, .27, .2], r=.45, m=.8)}) + bench(PL(.9))
# ---- things of their time, each on its own stand with a card
G_ = dict(glass=1, b=[.8, .8, .8])
def card(key, c, w=.27, lean=0):                            # the printed card: c the middle in y-up metres, lean in degrees back from upright
    h = w / 2; a = math.radians(lean); U, F = V(0, math.cos(a), -math.sin(a)), V(0, math.sin(a), math.cos(a)); c = V(*c) + F * .0045; f = bpy.data.meshes.new("card"); P = [c + V(x, 0, 0) + U * y for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    f.from_pydata([(q[0], -q[2], q[1]) for q in P], [], [(0, 1, 2, 3)]); u = f.uv_layers.new(name="uv"); u.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); return [(f, dict(t=f"card_{key}", b=[.8, .74, .6], r=.6, m=0))]
def glass(w, h, d, y):                                      # five panes, seen from both sides
    f = bpy.data.meshes.new("glass"); x, z = w / 2, d / 2; C = [(-x, -z), (x, -z), (x, z), (-x, z)]; v = [(a, b, y) for a, b in C] + [(a, b, y + h) for a, b in C]; f.from_pydata(v, [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); return [(f, G_)]
def note(key, h, low): d = S / "pieces/size"; d.mkdir(exist_ok=True); (d / f"{key}.json").write_text(json.dumps(dict(h=h, low=low)))
def column(key, parts, w=.46, d=None, h=.95, cover=0, m="plinth"):      # a tall pedestal, the card on its face, a glass cover over small things
    d = d or w; note(key, h, 0)
    def b(B):
        B.box((0, .04, 0), (w + .05, .08, d + .05), m, bev=.012); B.box((0, h / 2, 0), (w, h - .06, d), m, bev=.006); B.box((0, h - .02, 0), (w + .03, .04, d + .03), m, bev=.012); B.box((0, h - .2, d / 2 + .004), (.295, .16, .008), "brass", bev=.003)
        if cover: t = .012; [B.box((sx * (w / 2 - .02), h + cover / 2, sz * (d / 2 - .02)), (t, cover, t), "brass", bev=.002) for sx in (-1, 1) for sz in (-1, 1)]; [B.box((0, h + cover, sz * (d / 2 - .02)), (w - .028, t, t), "brass", bev=.002) for sz in (-1, 1)]; [B.box((sx * (w / 2 - .02), h + cover, 0), (t, t, d - .028), "brass", bev=.002) for sx in (-1, 1)]
    return parts + card(key, (0, h - .2, d / 2 + .008)) + bench(b) + (glass(w - .042, cover, d - .042, h) if cover else [])
def low(key, parts, w, d, h=.12, m="plinth", at=None):      # a low platform for big things, the card on a slanted stand at its corner
    note(key, h, 1); x = at if at is not None else -w / 2 + .2; z = d / 2 - .07
    def b(B): B.box((0, h / 2, 0), (w, h, d), m, bev=.012); B.lathe([(.055, 0), (.055, .012), (.014, .02), (.011, .03), (.011, .66)], (x, h, z), "brass", 20); a = math.radians(40); B.at((x, h + .68, z), (1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))); B.box((0, 0, 0), (.295, .16, .012), "brass", bev=.003); B.at()
    return parts + card(key, (x, h + .68 + math.sin(math.radians(40)) * .006, z + math.cos(math.radians(40)) * .006), lean=40) + bench(b)
I = "pieces/in/"
def L(name_, **a): return load(I + a.pop("src", name_), name=name_, **{**dict(tris=9000, size=1024), **a})
DK = "fr_darkoak"
def dull(n_, **a): return [(q, r if "t" not in r else {**r, "m": .45}) for q, r in L(n_, **{**dict(fn=lambda c: np.clip(c * 1.5 + .06, 0, 1)), **a})]          # old iron: light enough to see its shape in a dim room
for k_, f_ in dict(
    # the 1900s
    phone30=lambda k: column(k, L(k, w=.34, keep="Object_4 ", at=(0, .95, 0), tris=9000)),
    typewriter=lambda k: column(k, L(k, w=.38, at=(0, .95, 0), tris=15000), w=.54, d=.48),
    radio=lambda k: column(k, L(k, w=.44, at=(0, .95, 0), tris=9000), w=.54, d=.4),
    recordplayer=lambda k: column(k, L(k, k=1, at=(0, .95, 0), tris=12000), w=.66, d=.5),
    kodak=lambda k: column(k, L(k, h=.24, at=(0, .95, 0), tris=14000), w=.4, cover=.34),
    hornplayer=lambda k: column(k, L(k, h=.66, yaw=20, at=(0, .8, 0), tris=16000), w=.56, h=.8),
    peacocklamp=lambda k: column(k, L(k, h=.62, drop="Ground|Flame|Wick|Oil_|Chimney|Knob|Icosphere|Filament|Bulb|Electric", at=(0, .85, 0), tris=11000), w=.46, h=.85),
    raillamp=lambda k: column(k, L(k, h=.39, keep="Object_4 ", at=(0, .95, 0), tris=9000), w=.36),
    singer=lambda k: low(k, L(k, k=1, at=(0, .12, 0), tris=22000), 1.2, .82),
    churn=lambda k: low(k, L(k, h=1.12, at=(.12, .12, 0), tris=6000), .84, .62, at=-.27),
    washboard=lambda k: column(k, L(k, h=.6, keep="Object_4 ", tilt=-8, at=(0, .75, 0), tris=2000), w=.4, d=.3, h=.75),
    milkcan=lambda k: low(k, L(k, h=.62, at=(.12, .12, 0), tris=6000), .84, .62, at=-.27),
    jukebox=lambda k: low(k, L(k, h=1.5, yaw=-90, at=(.1, .1, -.04), tris=16000), 1.35, .98, h=.1, at=-.55),
    # the 1800s
    morsekey=lambda k: column(k, L(k, w=.17, at=(0, 1.0, 0), tris=9000), w=.36, h=1.0, cover=.2),
    mantelclock=lambda k: column(k, L(k, h=.38, keep="Object_7 ", at=(0, .95, 0), tris=7000), w=.42, d=.32),
    giltclock=lambda k: column(k, L(k, h=.52, yaw=-90, drop="glass", at=(0, .92, 0), tris=18000), w=.44, d=.36, h=.92, cover=.62),
    violin=lambda k: column(k, L(k, h=.62, tilt=78, at=(0, .92, 0), tris=16000), w=.46, d=.36, h=.92, cover=.72),
    doll=lambda k: column(k, L(k, h=.42, yaw=-130, at=(0, .92, 0), tris=11000), w=.42, h=.92, cover=.52),
    grinder=lambda k: column(k, L(k, h=.52, at=(0, .9, 0), tris=12000), w=.44, h=.9),
    pocketwatch=lambda k: column(k, L(k, h=.085, tilt=-14, at=(0, 1.13, 0), tris=8000), w=.32, h=1.08, cover=.2) + bench(lambda B: B.box((0, 1.105, 0), (.09, .05, .05), "velvet", bev=.006)),
    windsor=lambda k: low(k, L(k, k=1, keep="Object_4 ", at=(.1, .12, 0), tris=9000), .95, .78, at=-.32),
    springfield=lambda k: column(k, L(k, w=1.42, roll=4.5, at=(0, .925, 0), tris=11000, fn=lambda c: np.where((c.max(-1, keepdims=True) - c.min(-1, keepdims=True) < .09) & (c.min(-1, keepdims=True) > .3), L_(c) * (.36, .37, .39), tone(.9, .72)(c))) + bench(lambda B: [B.box((x, .92, 0), (.03, .07, .08), DK, bev=.006) for x in (-.36, .3)]), w=1.56, d=.36, h=.88, cover=.32),
    saddle=lambda k: low(k, L(k, h=1.0, at=(.1, .34, 0), tris=13000, fn=lambda c: np.where((c.min(-1, keepdims=True) > .72), c * (.52, .36, .22), tone(.62, .55)(c))) + bench(lambda B: [B.box((.1, .62, 0), (.05, 1.0, .05), DK, bev=.006), B.box((.1, 1.1, 0), (.5, .06, .1), DK, bev=.01), B.box((.1, .145, 0), (.5, .05, .4), DK, bev=.01)]), 1.05, .84, at=-.4),
    rockinghorse=lambda k: low(k, L(k, w=.95, at=(.06, .12, -.03), tris=15000), 1.2, .66, at=-.48),
    stove=lambda k: low(k, L(k, k=1.1, yaw=180, drop="Arrow|Bread|Fire|Flame|Smoke|Text|Plane|Loaf", at=(.05, .1, 0), tris=12000), 1.4, .95, h=.1, at=-.6),
    conestoga=lambda k: low(k, L(k, w=1.9, yaw=90, drop="WoodenSign", at=(0, .5, 0), tris=34000), 2.1, .95, h=.5),
    # the 1700s
    powderhorn=lambda k: column(k, L(k, w=.27, at=(0, 1.0, 0), tris=8000), w=.42, h=1.0, cover=.36),
    quill=lambda k: column(k, L(k, h=.26, at=(0, 1.0, 0), tris=7000), w=.4, h=1.0, cover=.34),
    delftbowl=lambda k: column(k, L(k, w=.355, at=(0, 1.0, 0), tris=7000), w=.52, h=1.0, cover=.24),
    jarrose=lambda k: column(k, L(k, h=.27, yaw=-140, at=(0, .98, 0), tris=6000), w=.42, h=.98, cover=.36),
    jarsorrel=lambda k: column(k, L(k, h=.27, yaw=40, at=(0, .98, 0), tris=7000), w=.42, h=.98, cover=.36),
    sextant=lambda k: column(k, L(k, w=.3, tilt=62, at=(0, .97, 0), tris=15000), w=.46, h=.97, cover=.38),
    earthglobe=lambda k: column(k, L(k, h=.62, at=(0, .55, 0), tris=11000), w=.7, h=.55),
    starglobe=lambda k: column(k, L(k, h=.62, at=(0, .55, 0), tris=11000), w=.7, h=.55),
    # the 1600s
    chair17=lambda k: low(k, L(k, h=1.3, at=(.1, .12, 0), tris=12000, base={"tissu": dict(b=[.052, .024, .014], r=.55, m=0)}), 1.05, .86, at=-.4, m=DK),
    astrolabe=lambda k: column(k, L(k, h=.24, tilt=-10, at=(0, .99, 0), tris=11000) + bench(lambda B: B.box((0, .972, 0), (.16, .045, .07), "velvet", bev=.006)), w=.38, cover=.36, m=DK),
    damloper=lambda k: column(k, L(k, h=.82, yaw=-140, at=(0, .8, 0), tris=24000), w=.72, d=.44, h=.8, cover=.9, m=DK),
    hourglass=lambda k: column(k, L(k, h=.26, at=(0, 1.0, 0), tris=10000, base={"2SG": G_}), w=.34, h=1.0, m=DK),
    copperpot=lambda k: low(k, L(k, w=.56, at=(.12, .12, 0), tris=8000), .9, .7, at=-.3, m=DK),
    anchor=lambda k: low(k, L(k, h=1.5, tilt=-12, at=(.05, .1, -.04), tris=9000), 1.5, .8, h=.1, m=DK),
    # the 1500s and before
    ironchest=lambda k: low(k, L(k, w=.92, at=(0, .12, -.03), tris=11000), 1.2, .82, m=DK),
    chalice=lambda k: column(k, L(k, h=.26, at=(0, 1.0, 0), tris=9000), w=.36, h=1.0, cover=.36, m=DK),
    sundial=lambda k: column(k, L(k, h=.12, at=(0, 1.06, 0), tris=8000), w=.32, h=1.06, cover=.22, m=DK),
    crossbow=lambda k: column(k, L(k, w=.74, tilt=22, at=(0, .88, 0), tris=8000) + bench(lambda B: B.box((0, .93, -.05), (.05, .16, .05), DK, bev=.005)), w=.94, d=.6, h=.86, cover=.46, m=DK),
    greenjug=lambda k: column(k, L(k, h=.31, at=(0, .97, 0), tris=7000), w=.4, h=.97, cover=.4, m=DK),
    nasalhelm=lambda k: column(k, dull(k, k=1, fn=lambda c: c * 1.05, at=(0, 1.0, 0), tris=9000, base={"^material$": dict(b=[.25, .16, .09], r=.7, m=0)}), w=.42, h=1.0, cover=.56, m=DK),
    saxonsword=lambda k: column(k, dull(k, w=.92, roll=0, tilt=90, at=(0, .96, 0), tris=11000) + bench(lambda B: [B.box((x, .9, -.02), (.03, .12, .04), DK, bev=.005) for x in (-.24, .24)]), w=1.06, d=.4, h=.86, cover=.5, m=DK)).items(): PIECES["@" + k_] = (lambda f_=f_, k_=k_: f_(k_))
def stand(key, w, h=.1):                                   # a card on its stem, beside a figure
    x, z = -w / 2 - .13, w / 2 - .1; a = math.radians(40); note(key, h, 2)
    def b(B): B.lathe([(.085, 0), (.085, .014), (.016, .024), (.011, .034), (.011, .8)], (x, 0, z), "brass", 24); B.at((x, .82, z), (1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))); B.box((0, 0, 0), (.295, .16, .012), "brass", bev=.003); B.at()
    return bench(b) + card(key, (x, .82 + math.sin(a) * .006, z + math.cos(a) * .006), lean=40)
for k_, w_ in dict(gown_black=1.0, gown_brown=0.86, gown_white=1.06, feedsack=0.62, jacket_wwi=0.62, coat_1710=0.78, continental=0.78, pikeman=0.66, union=0.86, confederate=0.86, wwii=0.9).items(): PIECES["@" + k_] = (lambda f_=PIECES["@" + k_], k_=k_, w_=w_: f_() + stand(k_, w_))
# ---- a picture of each, with its textures
def shot(parts, path):
    sc = bpy.context.scene
    for o in list(sc.collection.objects): bpy.data.objects.remove(o)
    A = []
    for q, r in parts:
        o = bpy.data.objects.new("p", q); ix = np.empty(len(q.polygons), np.int32); q.polygons.foreach_get("material_index", ix); q.materials.clear()
        for x in (r if isinstance(r, list) else [r]):
            m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*x["b"], 1); b.inputs["Roughness"].default_value = .7
            if x.get("glass"): b.inputs["Alpha"].default_value = .12
            if x.get("t") and (T / f"{x['t']}_c.npy").exists():
                a = np.load(T / f"{x['t']}_c.npy")[::-1] / 255.; im = bpy.data.images.new("i", a.shape[1], a.shape[0]); im.pixels.foreach_set(np.concatenate([a[..., :3], np.ones(a.shape[:2] + (1,))], -1).astype(np.float32).ravel()); t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = im; m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
            q.materials.append(m)
        q.polygons.foreach_set("material_index", ix); sc.collection.objects.link(o); A.append(np.array([v.co[:] for v in q.vertices]))
    A = np.concatenate(A); lo, hi = A.min(0), A.max(0); H = max(hi - lo); c = mathutils.Vector(((lo + hi) / 2).tolist()); sc.render.engine = "BLENDER_EEVEE"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.8, .8, .8, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
    L = bpy.data.lights.new("s", "SUN"); L.energy = 2.6; l = bpy.data.objects.new("s", L); l.rotation_euler = (.8, .2, .5); sc.collection.objects.link(l); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = H * 1.06; cam.clip_end = H * 20; k = bpy.data.objects.new("c", cam); sc.collection.objects.link(k); sc.camera = k; sc.render.resolution_x = sc.render.resolution_y = 520; sc.view_settings.view_transform = "Standard"
    for i, a in enumerate((20, 200)): a = math.radians(a); d = mathutils.Vector((math.sin(a), -math.cos(a), .15)); k.location = c + d * H * 4; k.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"{path}_{i}.png"; bpy.ops.render.render(write_still=True)
