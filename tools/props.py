"""Furniture, plants and period pieces -> assets/models/<name>.bin.gz (+ textures) and source/npz/<name>.npz for the light bake.
blender -b --factory-startup --python tools/props.py -- [names]"""
import sys, re, bpy, math, json, mathutils, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from bl import *; from PIL_ import save_tex
S = M / "source"; OUT = M / "assets/models"; NPZ = S / "npz"; NPZ.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(M / "tools")); from mats import MATS
BUD = dict(cannon_01=11000, dutch_ship_medium=16000, spinning_wheel_01=12000, shrub_01=9000, tree_small_02=26000, potted_plant_01=30000, potted_plant_02=26000, shrub_02=20000, pachira_aquatica_01=9000, chess_set=6000, marble_bust_01=9000, horse_statue_01=12000, treasure_chest=8000, Chandelier_01=11000, Chandelier_02=9000, Chandelier_03=12000, vintage_oil_lamp=5000, wooden_candlestick=2500, book_encyclopedia_set_01=5000)
PICK = dict(pachira_aquatica_01="_d$", shrub_02="_a$", fern_02="_b$", wooden_barrels_01="barrel0[12]$", vintage_suitcase="_01_")
TONED = dict(wooden_table_02=(.62, .5), treasure_chest=(.72, .35))          # too orange, too pink: darker and quieter, like old oak
SCALE = dict(WoodenChair_01=.55, shrub_01=1.6, shrub_03=2.6, shrub_04=2.8, horse_statue_01=7, marble_bust_01=1.25)
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def decimate(me, n):
    t = sum(len(p.vertices) - 2 for p in me.polygons)
    if t <= n: return me
    o = bpy.data.objects.new("d", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = n / t; m.use_collapse_triangulate = True; r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return r
def thin(me, n, seed=1):                                    # leaves: keep some whole leaves, a little larger, instead of melting them all
    t = sum(len(p.vertices) - 2 for p in me.polygons)
    if t <= n: return me
    import bmesh; b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); seen = np.zeros(len(b.verts), bool); isl = []
    for v in b.verts:
        if seen[v.index]: continue
        q, c = [v], []; seen[v.index] = True
        while q:
            x = q.pop(); c.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if not seen[y.index]: seen[y.index] = True; q.append(y)
        isl.append(c)
    keep = n / t; rg = np.random.default_rng(seed); rm = []; k = min(3.4, keep ** -.42)
    if len(isl) < 40: b.free(); return decimate(me, n)
    for c in isl:
        if rg.random() > keep: rm += c; continue
        ce = sum((v.co for v in c), c[0].co * 0) / len(c)
        for v in c: v.co = ce + (v.co - ce) * k
    bmesh.ops.delete(b, geom=rm, context="VERTS"); b.to_mesh(me); b.free(); return me
def node_image(mat, sock):
    b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b or not b.inputs[sock].links: return None
    q = [b.inputs[sock].links[0].from_node]
    while q:
        n = q.pop()
        if n.type == "TEX_IMAGE" and n.image: return n.image
        q += [l.from_node for i in n.inputs for l in i.links]
def finish(name, parts, floor=True, recentre=True):         # parts: [(mesh in Blender axes, material record)]
    A = []; 
    for me, r in parts:
        a = arrays(me, (me.uv_layers[0].name,) if me.uv_layers else ()); 
        if not me.uv_layers: a["uv"] = [np.zeros((len(a["p"]), 2), np.float32)]
        A.append(a)
    P = np.concatenate([a["p"] for a in A]); lo, hi = P.min(0), P.max(0); c = V((lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2) if recentre else V(0, 0, 0)
    if name.startswith("Chandelier") or "chandelier" in name: c[1] = hi[1]
    recs, idx = [], {}
    off = 0; T, Mi, N, U = [], [], [], []
    for a, (_, r) in zip(A, parts):
        for i in np.unique(a["m"]): 
            k = json.dumps(r[i] if isinstance(r, list) else r)
            if k not in idx: idx[k] = len(recs); recs.append(json.loads(k))
            a["m"][a["m"] == i] = -1 - idx[k]
        T.append(a["t"] + off); Mi.append(-1 - a["m"]); N.append(a["n"]); U.append(a["uv"][0]); off += len(a["p"])
    B = dict(p=P - c, n=np.concatenate(N), uv=[np.concatenate(U)], t=np.concatenate(T), m=np.concatenate(Mi)); o = np.argsort(B["m"], kind="stable"); B["t"], B["m"] = B["t"][o], B["m"][o]
    h, b = geo(B, ""); h["mats"] = recs; h["size"] = (hi - lo).round(3).tolist(); pack(OUT / f"{name.strip('@')}.bin.gz", h, b)
    np.savez_compressed(NPZ / f"{name.strip('@')}.npz", p=B["p"], n=B["n"], uv=B["uv"][0], t=B["t"], m=B["m"], col=np.array([r["b"] for r in recs]), mask=np.array([bool(r.get("a") or r.get("glass")) for r in recs])); print("MODEL", name, len(B["t"]), "tris", h["size"], len(recs), "materials", flush=True)
def gltf(name):
    clear(); bpy.ops.import_scene.gltf(filepath=str(S / f"models/{name}/{name}.gltf")); parts = {}; tot = 0; objs = [o for o in bpy.data.objects if o.type == "MESH"]; dg = bpy.context.evaluated_depsgraph_get(); objs = [o for o in objs if o.data.materials and re.search(PICK.get(name, "."), o.name)]
    if False: [setattr(o, "location", (dx, dy, o.location[2])) for o, dx, dy in ((next(q for q in objs if "barrel01" in q.name), .0, .0), (next(q for q in objs if "barrel02" in q.name), .66, .42))]; bpy.context.view_layer.update()
    if name == "wooden_barrels_01":
        for o in objs: c = sum((o.matrix_world @ mathutils.Vector(v) for v in o.bound_box), mathutils.Vector()) / 8; t = (0, 0) if "barrel01" in o.name else (.66, .45); o.matrix_world = mathutils.Matrix.Translation((t[0] - c.x, t[1] - c.y, 0)) @ o.matrix_world
        bpy.context.view_layer.update()
    
    for o in objs:
        me = o.data.copy(); me.transform(mathutils.Matrix.Scale(SCALE.get(name, 1), 4) @ o.matrix_world); b = bpy.data.objects.new("x", me); bpy.context.scene.collection.objects.link(b); used = {p.material_index for p in me.polygons}
        for i in used:
            q = me.copy()
            if len(used) > 1:
                import bmesh; bm = bmesh.new(); bm.from_mesh(q); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context="FACES"); bm.to_mesh(q); bm.free()
            mt = me.materials[i]; parts.setdefault(mt.name.split(".")[0], []).append((q, mt))
    n = {k: sum(len(p.vertices) - 2 for m, _ in v for p in m.polygons) for k, v in parts.items()}; tot = sum(n.values()); bud = BUD.get(name, 7000); out = []
    for k, v in parts.items():
        mt = v[0][1]; im = node_image(mt, "Base Color"); alpha = bool(next(x for x in mt.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Alpha"].links); leaf = alpha and "street" not in name and any(w in name for w in ("plant", "shrub", "tree", "fern", "grass", "calathea", "anthurium")) or "leaves" in k; glass = ("glass" in k) and not leaf; glow = any(w in k for w in ("flame", "bulb", "lamp_", "lamps_", "_lamp")) and "oil_lamp" not in k or "flame" in k
        rec = dict(b=[.7, .7, .7], r=1, m=0)
        if "chandelier" in k.lower() and k.endswith("_lamp") or k.startswith("lamps_") or k.endswith("bulb") or k.endswith("flame"): rec = dict(glow=1, b=[1, .8, .5])
        elif glass: rec = dict(glass=1, b=[.8, .8, .8])
        elif im: rec.update(save_tex(f"m_{k}", im, node_image(mt, "Normal"), node_image(mt, "Roughness"), leaf or alpha))
        if name in TONED and im: F_ = M / ("source/mtex/" + rec["t"] + "_c.npy"); a = np.load(F_).astype(np.float32) / 255; g_, s_ = TONED[name]; l = (a[..., :3] * (.3, .59, .11)).sum(-1, keepdims=True); a[..., :3] = np.clip((l * (1.05, .98, .88) * (1 - s_) + a[..., :3] * s_) * g_, 0, 1); np.save(F_, (a * 255).astype(np.uint8)); rec["b"] = [round(float(x), 4) for x in (a[..., :3].reshape(-1, 3) ** 2.2).mean(0)]
        for q, _ in v:
            plant = any(any(w in j for w in ("leaves", "shrub", "fern")) for j in parts) and tot > bud; lt = sum(c for j, c in n.items() if any(w in j for w in ("leaves", "shrub", "fern"))) or 1; mine = sum(len(p.vertices) - 2 for p in q.polygons); share = max(24, int(bud * (.72 * mine / lt if leaf else .28 * mine / max(1, tot - lt)))) if plant else max(24, int(bud * (sum(len(p.vertices) - 2 for p in q.polygons)) / tot ** 1)) if tot > bud else 10 ** 9; share = share if not (leaf and "tree" in name) else int(share * 1.0)
            out.append((thin(q, share) if leaf else decimate(q, share), rec))
    finish(name, out)
mat = lambda k, **a: dict(k=k, b=json.load(open(M / "assets/data/mats.json"))[k]["b"], **a)
def built(name, B, sharp=40, recentre=False): finish(name, [(B.mesh(name, sharp), [mat(k) for k in B.mats])], recentre=recentre)
# ---- cloth figures on museum stands
SOL = M.parent / "documentary/home-again/people3d/dress/idle1_soldier.blend"
def garments(want):                                         # {object: (surface, triangles)} from the film's soldier, frozen in one pose
    clear()
    with bpy.data.libraries.load(str(SOL)) as (a, b): b.objects = [o for o in a.objects if o in want]
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.frame_set(60); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in b.objects:
        o.hide_viewport = False; e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world); k, n = want[o.name]; me.materials.clear(); me = decimate(me, n); uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="uv")
        l = np.empty(len(me.loops) * 3); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[vi]; uv.data.foreach_set("uv", np.stack([co[:, 0] * .8 + co[:, 1] * .6, co[:, 2]], 1).astype(np.float32).ravel())
        me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.name = o.name; me["src"] = o.name; out.append((me, [mat(k)]))
    return out
def stand(B, x, z, h, head=True, y0=0):                     # linen form and an iron post on a low plinth
    B.box((x, .05, z), (.78, .10, .78), "plinth", bev=.012); 
    if head: B.lathe([(.001, h - .26), (.058, h - .25), (.055, h - .19), (.066, h - .16), (.082, h - .1), (.083, h - .03), (.066, h + .03), (.03, h + .06), (.001, h + .065)], (x, 0, z), "linen", 20, 1, 1.18)
def soldier(name, want, extra):
    parts = garments(want); C = np.concatenate([np.array([v.co[:] for v in m.vertices]) for m, _ in parts]); lo, hi = C.min(0), C.max(0); body = np.concatenate([np.array([v.co[:] for v in m.vertices]) for m, _ in parts if "coat" in m["src"]]); cx, cy = (body.min(0) + body.max(0))[:2] / 2
    import mathutils
    for m, _ in parts: m.transform(mathutils.Matrix.Translation((-cx, -cy, .10 - lo[2])))
    top = body.max(0)[2] - lo[2] + .1; B = Build(); print("collar height", round(top, 3), "size", (hi - lo).round(2)); extra(B, top); finish(name, parts + [(B.mesh(name), [mat(k) for k in B.mats])], recentre=False)
def gown(name, silk, trim, w=.62, train=0, sleeve="long", neck="linen"):
    clear(); B = Build(); stand(B, 0, 0, 1.62); f = lambda a, y: .075 * max(0, 1 - (y - .1) / .92) * math.sin(a * 17 + .6 * math.sin(a * 3)) + (.22 * train * max(0, -math.sin(a) * -1) * max(0, 1 - (y - .1) / .7) if train else 0)
    d = np.load(S / f"cloth/skirt_{'wide' if w > .55 else 'slim'}.npz"); k = np.round(np.linspace(0, d["ny"] - 1, 46)).astype(int); a = np.arange(0, d["na"], 2); q = d["p"].reshape(d["ny"], d["na"], 3)[k][:, np.append(a, 0)] * (w / (.62 if w > .55 else .46), 1, w / (.62 if w > .55 else .46)) + (0, .1, 0); L_ = d["ln"][k]      # the skirt as the cloth simulation let it fall
    if train: q[..., 2] -= .25 * train * np.maximum(0, -q[..., 2] / w) * np.maximum(0, 1 - q[..., 1] / .8) ** 1.5
    B.grid(q, [[(2 * w * math.pi * j / len(a), l) for j in range(len(a) + 1)] for l in L_], silk, wrap=True); B.lathe([(.128, 1.11), (.136, 1.18), (.165, 1.27), (.185, 1.36), (.18, 1.42), (.13, 1.475), (.06, 1.5)], (0, 0, 0), silk, 40, 1, .68); B.lathe([(.132, 1.095), (.137, 1.11), (.137, 1.13), (.131, 1.145)], (0, 0, 0), trim, 40, 1, .75); B.lathe([(.075, 1.47), (.062, 1.5), (.058, 1.53)], (0, 0, 0), trim, 24, 1, 1)
    for s in (-1, 1):
        e = 1.0 if sleeve == "long" else 1.13; B.tube([(s * .15, 1.425, 0), (s * .2, 1.38, 0), (s * .235, 1.28, .01), (s * .255, 1.15, .03), (s * .262, 1.08, .05), (s * .25, .98, .1), (s * .235, .9, .15)][: 7 if sleeve == "long" else 5], [.05, .078, .082, .066, .056, .048, .04][: 7 if sleeve == "long" else 5], silk, 16)
        if sleeve != "long": B.lathe([(.12, 0), (.105, .04), (.06, .1)], (s * .262, 1.02, .05), trim, 24, 1, 1, lambda a, y: .1 * math.sin(a * 9))
        else: B.lathe([(.05, 0), (.045, .03)], (s * .235, .87, .15), trim, 16)
    for i in range(9): B.ball((0, 1.16 + i * .036, .118 + min(i, 5) * .0025), .008, "brass", 8, 5)
    built(name, B, 60)
def hat(B, y, brim, crown, h, m, tri=False):
    if tri: B.lathe([(brim, y + .015), (brim * .8, y - .004), (crown, y)], (0, 0, 0), m, 48, 1, 1.1, None); P = []; B.lathe([(brim * .99, y + .012), (brim * .86, y + .07), (crown * 1.05, y + .10)], (0, 0, 0), m, 48, 1, 1.1, lambda a, yy: -.14 + .26 * abs(math.cos(1.5 * (a + math.pi / 2)))); B.lathe([(crown, y), (crown * .98, y + h * .7), (crown * .7, y + h), (.001, y + h * 1.05)], (0, 0, 0), m, 32, 1, 1.12)
    else: B.lathe([(crown, y), (brim * .8, y - .008), (brim, y + .004), (brim, y + .010), (brim * .8, y), (crown, y + .008), (crown * .97, y + .04), (crown * .82, y + h * .95), (crown * .76, y + h), (.001, y + h + .004)], (0, 0, 0), m, 40, 1, 1.12); B.lathe([(crown * 1.012, y + .01), (crown * .985, y + .045)], (0, 0, 0), "t_black", 40, 1, 1.12)
G = lambda coat, skirt, trou, extra: {"idle1_coat": (coat, 15000), "idle1_collar": (coat, 700), "idle1_buttons": ("brass", 1100), "idle1_trousers": (trou, 8000), "idle1_shoes": ("leather", 1500), **({"idle1_skirt": (skirt, 9000)} if skirt else {}), **extra}
def armour():
    clear(); S_ = "steel"; B = Build(); B.box((0, .05, 0), (.8, .1, .8), "plinth", bev=.012); y = .1
    B.lathe([(.14, .92), (.155, .98), (.165, 1.04), (.185, 1.12), (.212, 1.24), (.215, 1.33), (.19, 1.42), (.13, 1.48), (.085, 1.5)], (0, y, 0), S_, 48, 1, .82, lambda a, yy: .05 * max(0, math.sin(-a)) ** 6 if False else .045 * max(0, math.cos(a + math.pi / 2)) ** 8); B.lathe([(.092, 1.47), (.088, 1.53), (.094, 1.56)], (0, y, 0), S_, 32)
    for i in range(4): B.lathe([(.198 + i * .017, .80 - i * .052 + .055), (.206 + i * .017, .80 - i * .052)], (0, y + .09, 0), S_, 48, 1, .86); B.lathe([(.206 + i * .017, 0), (.2 + i * .017, .004)], (0, y + .89 - i * .052, 0), "brass", 48, 1, .86)
    for s in (-1, 1):
        x = s * .115
        for i in range(3): B.ball((s * (.215 + i * .014), y + 1.40 - i * .045, 0), (.092 - i * .004, .085, .1), S_, 28, 10, -8, 90)
        B.ball((s * .205, y + 1.35, .0), (.1, .1, .108), S_, 28, 14); el = (s * .285, y + 1.09, .02); wr = (s * .275, y + .86, .12); B.tube([(s * .235, y + 1.33, 0), (s * .265, y + 1.22, .005), el], [.062, .058, .05], S_, 20); B.ball(el, (.062, .058, .066), S_, 20, 12); B.tube([(el[0] + s * .04, el[1], el[2]), (el[0] + s * .055, el[1], el[2])], [.05, .001], S_, 20); B.tube([el, (s * .284, y + .98, .07), wr], [.05, .053, .038], S_, 20)
        B.tube([(s * .278, y + .93, .09), wr, (s * .272, y + .83, .135)], [.066, .044, .046], S_, 20); B.tube([(s * .272, y + .84, .13), (s * .268, y + .78, .15), (s * .262, y + .73, .15)], [.045, .048, .034], S_, 16, sq=.6)
        for k in range(4): B.tube([(s * .262 + (k - 1.5) * .018, y + .74, .152), (s * .26 + (k - 1.5) * .017, y + .69, .15), (s * .258 + (k - 1.5) * .015, y + .65, .135)], [.0115, .011, .008], S_, 8)
        B.tube([(x * .95, y + .86, 0), (x, y + .7, .012), (x * 1.04, y + .52, .01)], [.098, .09, .066], S_, 26); B.ball((x * 1.04, y + .5, .018), (.066, .068, .072), S_, 24, 12); B.tube([(x * 1.04 + s * .06, y + .5, .01), (x * 1.04 + s * .085, y + .5, .01)], [.05, .003], S_, 18); B.tube([(x * 1.04, y + .47, .005), (x * 1.06, y + .34, -.012), (x * 1.05, y + .2, -.002), (x * 1.05, y + .09, .0)], [.062, .069, .052, .046], S_, 24)
        for t in np.linspace(0, 1, 7): B.ball((x * 1.07, y + .035 + .03 * (1 - t), .0 + .2 * t), (.047 - .012 * t * t, .036 - .012 * t, .036), S_, 16, 8, -30, 90)
        B.tube([(s * .2, y + .72, .06), (s * .19, y + .62, .1)], [.075, .055], S_, 18, sq=.35)
    B.tube([(0, .1, -.05), (0, 1.55, -.03)], .014, "iron", 8); parts = [(B.mesh("armour", 50), [mat(k) for k in B.mats])]
    with bpy.data.libraries.load(str(S / "bk/salet/salet.blend")) as (a, b): b.objects = a.objects
    obs = [o for o in b.objects if o and o.type == "MESH"]
    for o in obs: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); print("salet parts", [(o.name, tuple(round(v, 2) for v in o.dimensions), tuple(round(v, 2) for v in o.matrix_world.translation)) for o in obs]); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; me = o.data.copy(); me.transform(o.matrix_world); C = np.array([v.co[:] for v in me.vertices]); lo, hi = C.min(0), C.max(0); k = .235 / (hi - lo)[0]
    import mathutils; me.transform(mathutils.Matrix.Translation((0, .02, y + 1.52)) @ mathutils.Matrix.Scale(k, 4) @ mathutils.Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); me.materials.clear(); me = decimate(me, 5000); me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32)); parts.append((me, [mat(S_)])); finish("@armour", parts, recentre=False)
def blendprop(name, files, place, n=6000, k=None):          # own or CC0 .blend objects, joined
    clear(); parts = []; B = Build()
    for f in files:
        with bpy.data.libraries.load(str(f)) as (a, b): b.objects = a.objects
        for o in [o for o in b.objects if o and o.type in ("MESH", "CURVE")]: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ob = [o for o in bpy.context.scene.objects if o.type in ("MESH", "CURVE")]; me = [(bpy.data.meshes.new_from_object(o.evaluated_get(dg)), o) for o in ob]; tot = sum(len(p.vertices) - 2 for m, _ in me for p in m.polygons)
    for m, o in me:
        if not len(m.polygons): continue
        m.transform(o.matrix_world); recs = []
        for i, mt in enumerate(m.materials or [None]):
            im = node_image(mt, "Base Color") if mt and mt.use_nodes else None; b = next((x for x in mt.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None) if mt and mt.use_nodes else None; c = list(b.inputs["Base Color"].default_value)[:3] if b else [.4, .3, .2]
            nm = (mt.name if mt else "").lower(); g = "steel" if any(w in nm for w in ("steel", "iron", "metal", "barrel")) else "brass" if "brass" in nm else "fr_walnut" if any(w in nm for w in ("wood", "stock", "walnut")) else None
            recs.append(k(nm) if k else save_tex(f"m_{name.strip('@')}_{i}", im, node_image(mt, "Normal"), node_image(mt, "Roughness"), False) if im else mat(g) if g else dict(b=c, c=c, r=b.inputs["Roughness"].default_value if b else .7, m=b.inputs["Metallic"].default_value if b else 0))
        parts.append((decimate(m, max(30, int(n * sum(len(p.vertices) - 2 for p in m.polygons) / tot))), recs))
    return parts
def upright(parts, h=None, up=None, move=(0, 0, 0), ry=0):  # stand a piece on end and give it a height
    import mathutils; C = np.concatenate([np.array([v.co[:] for v in m.vertices]) for m, _ in parts]); d = C.max(0) - C.min(0); a = int(np.argmax(d)); R = mathutils.Matrix.Identity(4) if a == 2 or up is False else mathutils.Matrix.Rotation(math.radians(90 if up != -1 else -90), 4, "Y" if a == 0 else "X"); k = h / d[a] if h else 1
    for m, _ in parts: m.transform(mathutils.Matrix.Rotation(math.radians(ry), 4, "Z") @ mathutils.Matrix.Scale(k, 4) @ R)
    C = np.concatenate([np.array([v.co[:] for v in m.vertices]) for m, _ in parts]); lo, hi = C.min(0), C.max(0)
    for m, _ in parts: m.transform(mathutils.Matrix.Translation((move[0] - (lo[0] + hi[0]) / 2, -move[2] - (lo[1] + hi[1]) / 2, move[1] - lo[2])))
    return parts
def more(parts, B, name): return parts + [(B.mesh(name), [mat(k) for k in B.mats])]
HA = M.parent / "documentary/home-again/assets/props"
def musket():
    p = []; B = Build(); B.box((0, .05, 0), (1.0, .1, .5), "plinth", bev=.012); B.box((0, .75, -.18), (.95, 1.3, .035), "fr_walnut", bev=.006)
    import copy; P = upright(blendprop("@musket", [HA / "musket_bayonet.blend"], None, 7000), 1.55, None, (-.18, .12, -.08))
    for i, y in enumerate((.42, 1.12)): B.box((-.18, y, -.13), (.13, .03, .1), "iron")
    B.box((.22, .92, -.155), (.42, .3, .012), "mat"); finish("@musket", more(P, B, "musketstand"), recentre=False)
def pedestal(name, src, h, top, w=.62, turn=None, n=8000, k=None):
    P = upright(src, h, False, (0, top, 0)) if turn is None else upright(src, h, turn, (0, top, 0)); B = Build(); B.box((0, top / 2, 0), (w, top, w), "plinth", bev=.012); finish(name, more(P, B, "ped"), recentre=False)
def halberds():
    P = upright(blendprop("@halberds", [S / "bk/halberd/halberd.blend"], None, 5000), 2.15, None, (-.2, .1, 0)); B = Build(); B.box((0, .05, 0), (.9, .1, .5), "fr_darkoak", bev=.012); B.box((0, 1.25, -.06), (.8, .05, .05), "fr_darkoak"); [B.box((x, .7, -.06), (.05, 1.25, .05), "fr_darkoak") for x in (-.38, .38)]; B.tube([(.2, .1, .0), (.2, 2.0, 0)], .016, "fr_darkoak", 10); B.lathe([(.018, 0), (.03, .05), (.036, .1), (.02, .2), (.001, .36)], (.2, 2.0, 0), "steel", 10, 1, .35); finish("@halberds", more(P, B, "hal"), recentre=False)
def ponder(name, src, scale, top, w, d, y=0, shape="plinth", ry=0):  # a Poly Haven piece on its own stand
    n = np.load(NPZ / f"{src}.npz"); import gzip as gz, struct as st; raw = gz.decompress(open(OUT / f"{src}.bin.gz", "rb").read()); k = st.unpack("<I", raw[:4])[0]; recs = json.loads(raw[4:4 + k])["mats"]; me = bpy.data.meshes.new(src); a = math.radians(ry); p = n["p"] * scale; p = np.stack([p[:, 0] * math.cos(a) + p[:, 2] * math.sin(a), p[:, 1] + top + y, -p[:, 0] * math.sin(a) + p[:, 2] * math.cos(a)], 1)
    me.from_pydata(np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1).tolist(), [], n["t"].tolist()); u = me.uv_layers.new(name="uv"); u.data.foreach_set("uv", n["uv"][n["t"].ravel()].astype(np.float32).ravel()); me.polygons.foreach_set("material_index", n["m"].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(n["t"]), bool)); q = n["n"]; q = np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1); me.normals_split_custom_set_from_vertices(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1).tolist())
    B = Build(); B.box((0, top / 2, 0), (w, top, d), shape, bev=.012); B.box((0, top - .02, 0), (w + .06, .04, d + .06), shape, bev=.01); finish(name, [(me, recs), (B.mesh(name), [mat(k) for k in B.mats])], recentre=False)
def boxwood(name, shape):                                   # clipped box: a dark core, and hundreds of sprigs standing on its skin
    rg = np.random.default_rng(4); P, N, U, T = [], [], [], []
    if shape == "ball": n = 1150; q = rg.normal(0, 1, (n, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); q = q[q[:, 1] > -.62]; p = q * (.62, .6, .62) + (0, .52, 0); nn = q; B = Build(); B.ball((0, .52, 0), (.56, .54, .56), "hedge", 22, 14)
    else:
        W, H, D = 2.0, 1.1, .62; f = [(W * H, 0), (W * H, 1), (W * D, 2), (D * H, 3), (D * H, 4)]; A = sum(a for a, _ in f); p, nn = [], []; B = Build(); B.box((0, H / 2 - .04, 0), (W - .06, H - .1, D - .12), "hedge", seg=.3, bev=.03)
        for a, k in f:
            m = int(1500 * a / A); u, v = rg.random(m) - .5, rg.random(m); o = np.zeros(m); s_ = [np.stack([u * W, v * H, o + D / 2], 1), np.stack([u * W, v * H, o - D / 2], 1), np.stack([u * W, o + H, (v - .5) * D], 1), np.stack([o + W / 2, v * H, u * D], 1), np.stack([o - W / 2, v * H, u * D], 1)][k]; e = np.array([(0, .1, 1), (0, .1, -1), (0, 1, 0), (1, .1, 0), (-1, .1, 0)][k], float); p.append(s_); nn.append(np.tile(e, (m, 1)))
        p, nn = np.concatenate(p), np.concatenate(nn); p = p + nn * (.018 * np.sin(p[:, :1] * 7 + p[:, 2:] * 5 + 2) * np.cos(p[:, 1:2] * 6))
    for c, w in zip(p, nn):
        w = unit(w); t = unit(w + rg.normal(0, .42, 3)); x = unit(np.cross(t, rg.normal(0, 1, 3))); y = np.cross(t, x); s = rg.uniform(.075, .115); c = c + w * rg.uniform(-.05, .012); i = len(P); a, b = rg.integers(0, 2, 2) * .5
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = c + (x * sx + y * sy) * s; P.append((v[0], max(v[1], .005), v[2])); N.append(unit(w * 1.0 + t * .5 + (x * sx + y * sy) * .25)); U.append((a + .25 + .24 * sx, b + .25 + .24 * sy))
        T += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
    k = arrays(B.mesh(name)); n = len(k["p"]); A = dict(p=np.concatenate([k["p"], np.array(P, np.float32)]), n=np.concatenate([k["n"], np.array(N, np.float32)]), uv=[np.concatenate([k["uv"][0], np.array(U, np.float32)])], t=np.concatenate([k["t"], np.array(T, np.int64) + n]), m=np.concatenate([np.zeros(len(k["t"]), np.int32), np.ones(len(T), np.int32)])); recs = [mat("hedge"), dict(t="box", b=[.047, .106, .017], r=1, m=0, n=1, a=1)]
    lo, hi = A["p"].min(0), A["p"].max(0); h, b = geo(A, ""); h["mats"] = recs; h["size"] = (hi - lo).round(3).tolist(); pack(OUT / f"{name}.bin.gz", h, b); np.savez_compressed(NPZ / f"{name}.npz", p=A["p"], n=A["n"], uv=A["uv"][0], t=A["t"], m=A["m"], col=np.array([r["b"] for r in recs]), mask=np.array([False, True])); print("MODEL", name, len(A["t"]), "tris", h["size"])
import costume
def wear(name, f): clear(); B = Build(); f(B); built(name, B, 50)
JOBS = {"boxball": lambda: boxwood("boxball", "ball"), "boxhedge": lambda: boxwood("boxhedge", "hedge"), "@union": lambda: wear("@union", costume.union), "@confederate": lambda: wear("@confederate", lambda B: costume.union(B, "wool_gray", "wool_butternut", "wool_sky", "leather", "cs")), "@continental": lambda: wear("@continental", costume.continental), "@wwii": lambda: wear("@wwii", costume.wwii), "@settler": lambda: wear("@settler", costume.settler),
 "@gown_black": lambda: wear("@gown_black", lambda B: costume.gown(B, "silk_black", "t_black", "long", .58, .16)), "@gown_white": lambda: wear("@gown_white", lambda B: costume.gown(B, "silk_cream", "silk_blue", "long", .44, .05)), "@gown_blue": lambda: wear("@gown_blue", lambda B: costume.gown(B, "silk_blue", "silk_cream", "elbow", .56, .06)), "@armour": armour, "@musket": musket, "@shipmodel": lambda: ponder("@shipmodel", "dutch_ship_medium", .085, .72, 2.1, .7, .0, "fr_darkoak"), "@teaset": lambda: ponder("@teaset", "tea_set_01", .8, .78, .84, .5, 0, "fr_walnut"), "@shield": lambda: ponder("@shield", "kite_shield", 1, .12, .7, .4, .0, "fr_darkoak"), "@halberds": halberds,
 "@wheel": lambda: finish("@wheel", upright(blendprop("@wheel", [S / "bk/wheel/wheel.blend"], None, 7000), 1.15, False)), "@dulcimer": lambda: pedestal("@dulcimer", blendprop("@dulcimer", [S / "bk/dulcimer/dulcimer.blend"], None, 7000), .85, .8, .7, False)}
def onped(name, src, scale, top, w, d=None):                # Poly Haven piece on a plinth: only the plinth is new, the model is placed on it by the layout
    pass
NEW = {"steel": ("", 1, "b9bcc0", .3, 1, 0)}
import real
def reality(n):
    clear(); q = real.PIECES[n](); finish(n, q, recentre=False); (S / "look").mkdir(exist_ok=True); real.shot(q, str(S / "look" / f"p_{n.strip('@')}"))
if (S / "pieces/more_pieces.py").exists(): sys.path.insert(0, str(S / "pieces")); import more_pieces; real.PIECES.update(more_pieces.PIECES)          # the second set of pieces
JOBS.update({n: (lambda n=n: reality(n)) for n in real.PIECES})
names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
need = ["dutch_ship_medium", "tea_set_01", "kite_shield", "wooden_lantern_01", "ornate_mirror_01"] + sorted({p["m"] for p in json.load(open(M / "assets/data/layout.json", encoding="utf-8"))["props"]} | {h["m"] for h in json.load(open(M / "assets/data/layout.json", encoding="utf-8"))["hung"]}); ALIAS = {"@spinning": "spinning_wheel_01", "@cannon": "cannon_01"}
for n in names or need:
    n = ALIAS.get(n, n)
    if not names and (NPZ / f"{n.strip('@')}.npz").exists(): continue
    try: JOBS[n]() if n in JOBS else gltf(n)
    except Exception as e: import traceback; traceback.print_exc(); print("FAILED", n, repr(e)[:200], flush=True)
