"""Does any real shape go through another? Builds every room without light and tests triangle against triangle.
usage: bash tools/clip.sh [room ...]   -> one line per clash, and source/look/clip.json"""
import sys, re, json, math, runpy, io, contextlib, numpy as np; from pathlib import Path
a = sys.argv[sys.argv.index("--") + 1:]; sys.argv = [sys.argv[0], "--"]; T = Path(__file__).resolve().parent; M = T.parent; sys.path.insert(0, str(T))
from mathutils.bvhtree import BVHTree; import bl, exhibits as X; G = runpy.run_path(str(T / "build.py"), run_name="clip"); Room, L = G["Room"], G["L"]; cur = ["arch"]; TOL = .008
class Each(list):                                           # whatever is built while an item of this list is in hand belongs to that item
    def __init__(s, l, nm): super().__init__(l); s.nm = nm
    def __iter__(s):
        for q in list.__iter__(s): cur[0] = s.nm(q); yield q
def tagged(fn, name):
    def f(*k, **w):
        old = cur[0]; cur[0] = name if isinstance(name, str) else name(*k); r = fn(*k, **w); cur[0] = old; return r
    return f
add0 = bl.Build.add
def add(s, *k, **w): n = len(s.f); r = add0(s, *k, **w); s.tg = getattr(s, "tg", []); s.tg += [cur[0]] * (len(s.f) - len(s.tg)); return r
bl.Build.add = add; G["Build"].add = add
for m in dir(Room):
    if m in ("lamps",) or m[:2] in ("x_", "k_"): setattr(Room, m, tagged(getattr(Room, m), "lamp" if m == "lamps" else "fittings"))
L["benches"] = Each(L["benches"], lambda b: f"bench {b['x']:.1f},{b['z']:.1f}"); L["voices"] = Each(L["voices"], lambda b: f"listening post {b['x']:.1f},{b['z']:.1f}")
for k in {e["k"] for e in L["exhibits"]}: setattr(X, k, tagged(getattr(X, k), lambda s, q, m: q["id"])) if k != "piece" else None
X.rug = tagged(X.rug, lambda s, x, z, *k: f"rug {x:.1f},{z:.1f}")
for r in L["rooms"]: r["hang"] = Each(r["hang"], lambda h: f"frame {h['id']} ({h['t']} {h['p']})")
npz = {}
def prop(p):
    n = p["m"].strip("@"); alias = {"spinning": "spinning_wheel_01", "cannon": "cannon_01"}
    if n not in npz:
        f = M / f"source/npz/{n}.npz"; f = f if f.exists() else M / f"source/npz/{alias.get(n, n)}.npz"; z = np.load(f); npz[n] = (z["p"], z["t"])
    P, t = npz[n]; s = p["s"]; c, i = math.cos(math.radians(p["a"])), math.sin(math.radians(p["a"])); return np.stack([p["x"] + (P[:, 0] * c + P[:, 2] * i) * s, p["y"] + P[:, 1] * s, p["z"] + (P[:, 2] * c - P[:, 0] * i) * s], 1), t
def cross(A, B, sh):                                        # do they still meet when A is nudged this way
    return BVHTree.FromPolygons((A[0] + sh).tolist(), A[1].tolist()).overlap(B[2])
def cut(A, B):
    lo, hi = np.maximum(A[3], B[3]), np.minimum(A[4], B[4])
    if (hi - lo < TOL).any(): return None
    def near(q): c = q[0][q[1]]; k = (c.min(1) <= hi + .02).all(1) & (c.max(1) >= lo - .02).all(1); return q[1][k]
    a, b = near(A), near(B)
    if not len(a) or not len(b): return None
    B = (B[0], b, BVHTree.FromPolygons(B[0].tolist(), b.tolist())); o = None
    for sh in ((0, 0, 0), (0, TOL, 0), (TOL, 0, 0), (-TOL, 0, 0), (0, 0, TOL), (0, 0, -TOL), (0, -TOL, 0)):
        o_ = cross((A[0], a), B, np.array(sh))
        if not o_: return None
        o = o or o_
    q = np.array([A[0][a[i]].mean(0) for i, _ in o]); return q.mean(0), len(o), np.ptp(q, axis=0).max()
OUT = []; SKIP = lambda a, b: a.startswith("rug") or b.startswith("rug") or a == b or {a, b} <= {"arch", "fittings", "lamp"} or re.search("planter|_pot", a + b) and "pachira" in a + b   # a tree stands in its tub
for r in L["rooms"]:
    if a and r["id"] not in a: continue
    cur[0] = "arch"
    try: R = Room(r["id"])
    except Exception as e: print("FAILED", r["id"], e, flush=True); continue
    B = R.B; V = np.concatenate(B.v) if B.v else np.zeros((0, 3)); D = {}
    for f, t in zip(B.f, B.tg): D.setdefault(t, []).extend([(f[0], f[j], f[j + 1]) for j in range(1, len(f) - 1)])
    S = [("~", *q) for q in R.S.q if q[3] != "~pic"]; n = len(V)
    if S: v = np.concatenate([np.stack([q[1], q[1] + q[2], q[1] + q[2] + q[3], q[1] + q[3]]) for q in S]); V = np.concatenate([V, v]); D.setdefault("arch", []).extend([(n + 4 * i, n + 4 * i + j, n + 4 * i + j + 1) for i in range(len(S)) for j in (1, 2)])
    O = {}
    for h in list.__iter__(r["hang"]):                                     # the backing board behind a frame is meant to swallow the battens; what counts is the frame itself
        k = f"frame {h['id']} ({h['t']} {h['p']})"; dp = .018 if h["t"] == "story" else .05 if h["t"] in ("future", "board") else .042 if h["big"] else .028; pro = h.get("b", 0) - dp * .3
        if pro > .004 and k in D: f = r["faces"][h["f"]]; t = np.array(D[k]); d = (V[t][..., 0] - f["p"][0]) * h["n"][0] + (V[t][..., 2] - f["p"][1]) * h["n"][1]; D[k] = t[(d > pro - .001).all(1)] if (d > pro - .001).all(1).any() else t
    for k, t in D.items(): t = np.array(t); u, i = np.unique(t, return_inverse=True); P = V[u]; O[k] = [P, i.reshape(t.shape), None, P.min(0), P.max(0)]
    for j, p in enumerate(L["props"]):
        if p["room"] == r["id"]: P, t = prop(p); O[f"{p['m']} {p['x']:.1f},{p['z']:.1f} #{j}"] = [P, t, None, P.min(0), P.max(0)]
    ks = list(O); c0 = len(OUT)
    for i, x in enumerate(ks):
        for y in ks[:i]:
            if SKIP(x, y): continue
            p, q = (x, y) if len(O[x][1]) < len(O[y][1]) else (y, x); h = cut(O[p], O[q])
            if h: OUT.append(dict(room=r["id"], a=p, b=q, at=[round(float(v), 2) for v in h[0]], n=h[1], size=round(float(h[2]), 3))); print(f"CLIP {r['id']}: {p} goes into {q} at {OUT[-1]['at']} ({h[1]} faces, {h[2] * 100:.0f} cm)", flush=True)
    rg = [k for k in ks if k.startswith("rug")]
    for i, x in enumerate(rg):
        for y in rg[:i]:
            if (np.minimum(O[x][4], O[y][4]) - np.maximum(O[x][3], O[y][3]))[[0, 2]].min() > .01: OUT.append(dict(room=r["id"], a=x, b=y)); print(f"CLIP {r['id']}: {x} overlaps {y}", flush=True)
    print(f"ok {r['id']}: {len(ks)} things, {len(OUT) - c0} clashes", flush=True)
json.dump(OUT, open(M / "source/look/clip.json", "w"), indent=0); print(len(OUT), "things clip")
