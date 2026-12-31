"""Blender has no PIL: textures of models are written as PNG here, then shrunk to WebP by shrink.py with the normal Python."""
import bpy, json, numpy as np
from pathlib import Path
M = Path(__file__).resolve().parent.parent; T = M / "source/mtex"; T.mkdir(parents=True, exist_ok=True)
def px(im, s=1024):
    im = im.copy(); w, h = im.size
    if max(w, h) > s: im.scale(max(1, w * s // max(w, h)), max(1, h * s // max(w, h)))
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)[::-1]
def save_tex(name, c, n, r, alpha):
    name = "".join(ch if ch.isalnum() or ch == "_" else "_" for ch in name); a = px(c); np.save(T / f"{name}_c.npy", (np.clip(a if alpha else a[..., :3], 0, 1) * 255).astype(np.uint8)); w = a[..., 3] > .5 if alpha else np.ones(a.shape[:2], bool); v = a[..., :3][w] if w.any() else a[..., :3].reshape(-1, 3); lin = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); rec = dict(t=name, b=[round(float(x), 4) for x in lin.mean(0)], r=1, m=0)
    if n: np.save(T / f"{name}_n.npy", (np.clip(px(n)[..., :3], 0, 1) * 255).astype(np.uint8)); rec["n"] = 1
    if r: np.save(T / f"{name}_r.npy", (np.clip(px(r, 512)[..., :3], 0, 1) * 255).astype(np.uint8)); rec["o"] = 1; rec["m"] = 1 if "arm" in r.name.lower() or "arm" in (r.filepath or "").lower() else 0
    if alpha: rec["a"] = 1
    return rec
