"""Does anything stand inside anything else, or in front of a picture? usage: python tools/clear.py"""
import json, math, sys, numpy as np; from pathlib import Path
M = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(M / "tools")); from exhibits import BOX
L = json.load(open(M / "assets/data/layout.json", encoding="utf-8")); ALIAS = {"@spinning": "spinning_wheel_01", "@cannon": "cannon_01"}; HT = dict(fan=.95, globe=1.4, train=1.1, gramophone=1.6, phone=1.15, wheel=1.5, clock=2.2, press=1.95, helm=1.65, tv=1.0, lantern=1.9, piano=1.1, telegraph=1.0, quiz=1.75, hive=1.6, book=1.2, cradle=.8, vitrine=1.35, guest=1.1, tablet=1.1, planter=2.2); sz = {}
def foot(m):
    n = ALIAS.get(m, m).strip("@")
    if n not in sz: p = np.load(M / f"source/npz/{n}.npz")["p"]; sz[n] = (p.min(0), p.max(0))
    return sz[n]
def corners(x, z, a, u0, v0, u1, v1): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([(x + u * c + v * s, z - u * s + v * c) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
def meet(A, B):                                             # how deep two turned rectangles stand in each other (0: apart)
    d = 9
    for P in (A, B):
        for i in range(2): e = P[i + 1] - P[i]; n = np.array([-e[1], e[0]]) / (np.linalg.norm(e) + 1e-9); a, b = A @ n, B @ n; d = min(d, a.max() - b.min(), b.max() - a.min())
    return max(0, d)
hit = blocked = 0
for r in L["rooms"]:
    i = r["id"]; O = []; x0, z0, x1, z1 = r["rect"]; at = r["kind"] == "atrium"
    for p in L["props"] + r.get("own", []):
        if p["room"] != i or p["y"] > .3 or p.get("hang"): continue
        lo, hi = foot(p["m"]); s = p["s"]; k = .55 if "plant" in p["m"] or "pachira" in p["m"] else .98; O.append((p["m"], corners(p["x"], p["z"], p["a"], lo[0] * s * k, lo[2] * s * k, hi[0] * s * k, hi[2] * s * k), p["y"] + hi[1] * s))
    for e in [q for q in L["exhibits"] if q["k"] != "piece"]: b = BOX[e["k"]]; O.append((e["id"], corners(e["x"], e["z"], e["a"], -b[0], -b[1], b[0], b[1]), HT.get(e["k"], 1.2))) if e["room"] == i else 0
    [O.append(("bench", corners(b["x"], b["z"], b["a"], -b["len"] / 2, -.24, b["len"] / 2, .24), b["y"] + .9)) for b in L["benches"] if b["room"] == i and not b["y"]]; [O.append(("post", corners(v["x"], v["z"], 0, -.2, -.2, .2, .2), 1.2)) for v in L["voices"] if v["room"] == i]
    if i == "mark0": [O.append(("column", corners(x, z, 0, -.4, -.4, .4, .4), 6)) for x, z in L["rotunda"]]
    for p in r["parts"]: a, b = p["a"], p["b"]; O.append(("screen", np.array([(min(a[0], b[0]) - .08, min(a[1], b[1]) - .08), (max(a[0], b[0]) + .08, min(a[1], b[1]) - .08), (max(a[0], b[0]) + .08, max(a[1], b[1]) + .08), (min(a[0], b[0]) - .08, max(a[1], b[1]) + .08)]), 3))
    for a in range(len(O)):
        for b in range(a):
            if O[a][0] == O[b][0] == "pew": continue
            d = meet(O[a][1], O[b][1])
            if d > .03: hit += 1; print(f"TOUCH {i}: {O[a][0]} and {O[b][0]} by {d:.2f} m at {O[a][1].mean(0).round(2).tolist()}")
        if O[a][0] != "screen":
            q = O[a][1]; o = max(x0 - q[:, 0].min(), q[:, 0].max() - x1, z0 - q[:, 1].min(), q[:, 1].max() - z1)
            if o > .02: hit += 1; print(f"WALL  {i}: {O[a][0]} goes {o:.2f} m into the wall at {q.mean(0).round(2).tolist()}")
    for h in r.get("hang", []):
        if h["t"] in ("blank",): continue
        n = np.array(h["n"]); c = np.array([h["x"], h["z"]]); d = max(1.15, min(2.2, max(h["h"], h["w"] / 1.5) * 1.25)); bad = 0
        for off in (-.25, 0, .25):
            e = c + n * d + np.array([-n[1], n[0]]) * off
            for nm, q, ht in O:
                if nm == "screen" or ht < h["y"] - h["h"] / 2 - .05: continue
                g = np.linspace(.08, .96, 14)[:, None]; pt = c + (e - c) * g; hh = h["y"] - h["h"] * .3 + (1.62 - h["y"] + h["h"] * .3) * g[:, 0]; ins = np.ones(14, bool)
                for k in range(4): a, b = q[k], q[(k + 1) % 4]; m = q.mean(0); nn = np.array([-(b - a)[1], (b - a)[0]]); nn = nn if (m - a) @ nn > 0 else -nn; ins &= (pt - a) @ nn > 0
                if (ins & (hh < ht)).any(): bad += 1; who = nm; break
        if bad >= 2: blocked += 1; print(f"HIDES {i}: {who} stands before {h['t']} {h['p']} at {h['x']:.2f},{h['z']:.2f}")
print(hit, "things touch;", blocked, "pictures hidden")
