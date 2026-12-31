"""Shared by props.py and build.py (both run inside Blender): a small mesh builder in museum axes (x east, y up, z south, metres) and the web container format."""
import bpy, gzip, json, math, struct, numpy as np
from pathlib import Path
M = Path(__file__).resolve().parent.parent
RANGE = 4.0                                                 # brightest baked light that fits in a byte
V = lambda *a: np.array(a, float)
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) or 1)
class Build:
    def __init__(s): s.xf = None; s.v, s.f, s.uv, s.m, s.mats, s.n = [], [], [], [], [], 0
    def mat(s, k):
        if k not in s.mats: s.mats.append(k)
        return s.mats.index(k)
    def add(s, verts, faces, uvs, mat):                     # uvs: one list per face
        v = np.asarray(verts, float).reshape(-1, 3); s.v.append(v if s.xf is None else v @ s.xf[0] + s.xf[1]); k = s.mat(mat)
        for f, u in zip(faces, uvs): s.f.append([i + s.n for i in f]); s.uv.append(u); s.m.append(k)
        s.n += len(s.v[-1])
    def at(s, o=None, x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1)): s.xf = None if o is None else (np.array([x, y, z], float), V(*o)); return s   # local axes for what follows
    def turn(s, x, z, a, y=0): c, i = math.cos(math.radians(a)), math.sin(math.radians(a)); return s.at((x, y, z), (c, 0, -i), (0, 1, 0), (i, 0, c))
    def grid(s, P, U, mat, flip=False, wrap=False):         # P[i][j] points, U[i][j] uv
        P = np.asarray(P, float); U = np.asarray(U, float); a, b = P.shape[:2]; F, W = [], []
        for i in range(a - 1):
            for j in range(b - 1):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; q = q[::-1] if flip else q
                F.append([x * b + (y % (b - 1) if wrap else y) for x, y in q]); W.append([tuple(U[x, y]) for x, y in q])
        s.add(P.reshape(-1, 3), F, W, mat)
    def quad(s, o, a, b, mat, uv=None, nu=1, nv=1):         # corner, two edge vectors; faces a x b
        o, a, b = map(np.asarray, (o, a, b)); la, lb = np.linalg.norm(a), np.linalg.norm(b); u0, v0, u1, v1 = uv or (0, 0, la, lb)
        P = [[o + a * i / nu + b * j / nv for j in range(nv + 1)] for i in range(nu + 1)]; U = [[(u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv) for j in range(nv + 1)] for i in range(nu + 1)]; s.grid(P, U, mat, flip=True)
    def box(s, c, d, mat, ry=0, seg=.6, skip="", bev=.0):   # centre, size
        c, d = V(*c), V(*d) / 2; co, si = math.cos(math.radians(ry)), math.sin(math.radians(ry)); X, Y, Z = V(co, 0, -si), V(0, 1, 0), V(si, 0, co)
        for n, h, a, ha, b, hb, k in ((X, d[0], -Z, d[2], Y, d[1], "e"), (-X, d[0], Z, d[2], Y, d[1], "w"), (Z, d[2], X, d[0], Y, d[1], "s"), (-Z, d[2], -X, d[0], Y, d[1], "n"), (Y, d[1], X, d[0], -Z, d[2], "t"), (-Y, d[1], X, d[0], Z, d[2], "b")):
            if k in skip: continue
            L = max(ha, hb) == ha or (mat in COURSED and k in "nsew")   # grain runs along the long side; bricks always lie flat
            nu, nv = max(1, round(2 * ha / seg)), max(1, round(2 * hb / seg)); o = c + n * h - a * (ha - bev) - b * (hb - bev); A, B = a * 2 * (ha - bev), b * 2 * (hb - bev)
            P = [[o + A * i / nu + B * j / nv for j in range(nv + 1)] for i in range(nu + 1)]; q = float(c @ V(.37, .71, .53)); U = [[((2 * ha * i / nu + q, 2 * hb * j / nv + q) if L else (2 * hb * j / nv + q, 2 * ha * i / nu + q)) for j in range(nv + 1)] for i in range(nu + 1)]; s.grid(P, U, mat, flip=True)
        if bev:                                             # chamfers on the twelve edges
            ax = (X, Y, Z)
            for i in range(3):
                j, k = (i + 1) % 3, (i + 2) % 3
                for sj in (-1, 1):
                    for sk in (-1, 1):
                        e = ax[i] * 2 * (d[i] - bev); p = c - ax[i] * (d[i] - bev); p1 = p + ax[j] * sj * d[j] + ax[k] * sk * (d[k] - bev); p2 = p + ax[j] * sj * (d[j] - bev) + ax[k] * sk * d[k]
                        if sj * sk < 0: p1, p2 = p2, p1
                        n = max(1, round(2 * d[i] / seg)); s.grid([[p1 + e * t / n, p2 + e * t / n] for t in range(n + 1)], [[(2 * d[i] * t / n, 0), (2 * d[i] * t / n, bev * 1.4)] for t in range(n + 1)], mat)
            for sx in (-1, 1):                              # and the little triangles at the eight corners
                for sy in (-1, 1):
                    for sz in (-1, 1): e = X * sx * (d[0] - bev) + Y * sy * (d[1] - bev) + Z * sz * (d[2] - bev); q = [c + e + X * sx * bev, c + e + Y * sy * bev, c + e + Z * sz * bev]; s.add(q if sx * sy * sz > 0 else q[::-1], [[0, 1, 2]], [[(0, 0), (bev, 0), (0, bev)]], mat)
    def rail(s, O, D, A, B, L, prof, mat, m0=0, m1=0, seg=.5, caps=False):  # profile (a, b) swept along D; ends mitred by m * a
        O, D, A, B = V(*O), unit(D), unit(A), unit(B); n = max(1, round(L / seg)); q = np.concatenate([[0], np.cumsum([math.dist(p, r) for p, r in zip(prof, prof[1:])])]); P, U = [], []
        for i in range(n + 1): t = i / n; P.append([O + D * ((m0 * a) * (1 - t) + (L - m1 * a) * t) + A * a + B * b for a, b in prof]); U.append([(L * t + O[0] * .3 + O[2] * .7, w) for w in q])
        h = np.dot(np.cross(D, A), B) > 0; s.grid(P, U, mat, flip=h)   # the outside is on the left of the way the profile is drawn
        if caps:
            for t, e in ((0, False), (n, True)): f = list(range(len(prof))); f = f if h == e else f[::-1]; s.add(P[t], [f], [[prof[i] for i in f]], mat)
    def lathe(s, prof, c=(0, 0, 0), mat="brass", seg=24, sx=1, sz=1, wob=None, a0=0, a1=360, cap=False):  # (r, y) from bottom to top
        P, U = [], []; q = np.concatenate([[0], np.cumsum([math.dist(p, r) for p, r in zip(prof, prof[1:])])]); rm = max(r for r, _ in prof)
        for (r, y), w in zip(prof, q):
            row, ur = [], []
            for j in range(seg + 1): a = math.radians(a0 + (a1 - a0) * j / seg); k = r * (1 + (wob(a, y) if wob else 0)); row.append((c[0] + math.cos(a) * k * sx, c[1] + y, c[2] - math.sin(a) * k * sz)); ur.append((rm * math.radians(a1 - a0) * j / seg, w))
            P.append(row); U.append(ur)
        s.grid(P, U, mat, wrap=a1 - a0 == 360)
        if cap: s.add(P[-1][:-1], [list(range(seg))], [[(p[0], p[2]) for p in P[-1][:-1]]], mat)
    def tube(s, pts, r, mat, seg=10, close=False, sq=1):    # round bar along points; r a number or a list
        pts = [V(*p) for p in pts]; n = len(pts); R = r if hasattr(r, "__len__") else [r] * n; T = [unit(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]) for i in range(n)]; a = unit(np.cross(T[0], V(0, 1, 0) if abs(T[0][1]) < .9 else V(1, 0, 0))); P, U, d = [], [], 0
        for i in range(n):
            a = unit(a - T[i] * (a @ T[i])); b = np.cross(T[i], a); d += np.linalg.norm(pts[i] - pts[i - 1]) if i else 0
            P.append([pts[i] + (a * math.cos(t) + b * math.sin(t) * sq) * R[i] for t in np.linspace(0, 2 * math.pi, seg + 1)]); U.append([(d, max(R) * t) for t in np.linspace(0, 2 * math.pi, seg + 1)])
        s.grid(P, U, mat, wrap=True)
        for k, fl in ((0, True), (n - 1, False)):
            if R[k] > .004: f = list(range(seg)); f = f[::-1] if fl else f; s.add(P[k][:-1], [f], [[(P[k][i] @ V(1, 0, .3), P[k][i] @ V(0, 1, .3)) for i in f]], mat)
    def text(s, t, o, size, mat, font="Caslon-Bold", depth=.03, bev=.005, res=5, track=1.0, align="CENTER", wide=None):   # real letters, standing on the local x-y plane; returns their width
        c = bpy.data.curves.new("t", "FONT"); c.body = t; p = str(Path(__file__).resolve().parent.parent / "source/fonts" / f"{font}.ttf"); c.font = bpy.data.fonts.load(p, check_existing=True); c.size = size; c.extrude = max(0, depth / 2 - bev); c.bevel_depth = bev; c.bevel_resolution = 1; c.resolution_u = res; c.space_character = track; c.align_x = align; ob = bpy.data.objects.new("t", c); m = ob.to_mesh(); v = np.array([q.co for q in m.vertices]); w = float(np.ptp(v[:, 0]))
        if wide and w > wide: v[:, :2] *= wide / w; w = wide
        v = v + V(*o) + V(0, 0, depth / 2); f = [list(q.vertices) for q in m.polygons]; s.add(v, f, [[(float(v[i][0]), float(v[i][1] + v[i][2])) for i in q] for q in f], mat); ob.to_mesh_clear(); bpy.data.objects.remove(ob); return w
    def ball(s, c, r, mat, seg=18, rings=10, lo=-90, hi=90): r = V(*r) if hasattr(r, "__len__") else V(r, r, r); s.lathe([(r[0] * math.cos(math.radians(t)) + 1e-4, r[1] * math.sin(math.radians(t))) for t in np.linspace(lo, hi, rings + 1)], c, mat, seg, 1, r[2] / r[0])
    def mesh(s, name, sharp=38):
        me = bpy.data.meshes.new(name); v = np.concatenate(s.v); me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], s.f); uv = me.uv_layers.new(name="uv"); uv.data.foreach_set("uv", np.array([c for f in s.uv for c in f], np.float32).ravel())
        me.polygons.foreach_set("material_index", np.array(s.m, np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(s.f), bool)); weld(me); me.set_sharp_from_angle(angle=math.radians(sharp)); return me
COURSED = {"firebrick", "stonefire", "ext_brick", "buff", "travertine", "gardenbrick", "limestone"}
def weld(me, d=1e-5):
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=d); b.to_mesh(me); b.free()
def arrays(me, uvs=("uv",)):                                # unique corners in museum axes: position, normal, uv..., triangles, material of each triangle
    me.calc_loop_triangles(); nl = len(me.loops); g = lambda c, k, n, t=np.float32: (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t)); vi = g(me.loops, "vertex_index", nl, np.int32); p = g(me.vertices, "co", len(me.vertices) * 3).reshape(-1, 3)[vi]; n = g(me.corner_normals, "vector", nl * 3).reshape(-1, 3)
    T = g(me.loop_triangles, "loops", len(me.loop_triangles) * 3, np.int32).reshape(-1, 3); mt = g(me.loop_triangles, "material_index", len(me.loop_triangles), np.int32); us = [g(me.uv_layers[u].data, "uv", nl * 2).reshape(-1, 2) for u in uvs]
    p = p[:, [0, 2, 1]] * [1, 1, -1]; n = n[:, [0, 2, 1]] * [1, 1, -1]; key = np.concatenate([np.round(p * 5000), np.round(n * 60), *[np.round(u * 4000) for u in us]], 1).astype(np.int64); _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); T = inv[T]
    ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); T, mt = T[ok], mt[ok]; o = np.argsort(mt, kind="stable"); return dict(p=p[i], n=n[i], uv=[u[i] for u in us], t=T[o], m=mt[o])
def pack(path, head, bufs):                                 # json header + buffers (each 4-byte aligned), gzipped
    out, off = [], 0
    for k, a in bufs.items(): b = np.ascontiguousarray(a).tobytes(); head.setdefault("b", {})[k] = [off, a.size, a.dtype.str[1:]]; b += b"\0" * (-len(b) % 4); out.append(b); off += len(b)
    h = json.dumps(head, separators=(",", ":")).encode(); h += b" " * (-len(h) % 4); Path(path).parent.mkdir(parents=True, exist_ok=True); open(path, "wb").write(gzip.compress(struct.pack("<I", len(h)) + h + b"".join(out), 9, mtime=0))
def geo(A, pre, lm=None):                                   # quantised buffers of one mesh, and the numbers that undo it
    lo, hi = A["p"].min(0), A["p"].max(0); k = float((hi - lo).max()) / 65535 or 1; ul, uh = A["uv"][0].min(0), A["uv"][0].max(0); uk = float((uh - ul).max()) / 65535 or 1; m = A["m"]; e = np.flatnonzero(np.diff(m)) + 1; st = [0, *e.tolist()]; en = [*e.tolist(), len(m)]
    b = {pre + "p": np.round((A["p"] - lo) / k).astype(np.uint16), pre + "n": np.round(A["n"] * 127).astype(np.int8), pre + "u": np.round((A["uv"][0] - ul) / uk).astype(np.uint16), pre + "i": A["t"].astype(np.uint32 if len(A["p"]) > 65535 else np.uint16)}
    if len(A["uv"]) > 1: b[pre + "l"] = np.round(np.clip(A["uv"][1], 0, 1) * 65535).astype(np.uint16)
    return dict(o=lo.tolist(), k=k, uo=ul.tolist(), uk=uk, g=[[int(m[a]), a * 3, (c - a) * 3] for a, c in zip(st, en) if c > a]), b
def light8(c): return np.round(np.sqrt(np.clip(c / RANGE, 0, 1)) * 255).astype(np.uint8)
