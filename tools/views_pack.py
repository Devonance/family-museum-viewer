"""Layers of the window views -> assets/views/<id>_{mid,near}.webp (and small ones), views.json, a sheet to look at. usage: python tools/views_pack.py"""
import json, cv2, numpy as np; from pathlib import Path
M = Path(__file__).resolve().parent.parent; O, W = M / "assets/views", M / "source/views"; D, T = {}, []
def save(n, a, q): cv2.imwrite(str(O / f"{n}.webp"), a, [1 if 0 else cv2.IMWRITE_WEBP_QUALITY, q]); cv2.imwrite(str(O / f"s/{n}.webp"), cv2.resize(a, (min(1024, a.shape[1]), min(1024, a.shape[1]) * a.shape[0] // a.shape[1]), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, q - 2])
if (W / "sea_far.png").exists(): save("sea_far", cv2.imread(str(W / "sea_far.png")), 82)
for k in [*json.loads((W / "far.json").read_text()), "clouds"]:
    far = cv2.imread(str(O / f"{k}_far.webp"))
    if far is None: print("no far layer", k); continue
    if far.mean() < 80: f = far.astype(np.float32) / 255; y = f.mean(2, keepdims=True); far = (np.clip(f * (y ** .5 * 1.12 / np.maximum(y, .01)) ** .75, 0, 1) * 255).astype(np.uint8); save(f"{k}_far", far, 84)
    c = far.astype(np.float32); ok = True; ex = json.loads((W / "far.json").read_text()).get(k, {}).get("ex", 1)
    for n in ("mid", "near"):
        f = W / f"{k}_{n}.png"; a = cv2.imread(str(f), cv2.IMREAD_UNCHANGED) if f.exists() else None
        if a is None: a = np.zeros((64, 128, 4), np.uint8); ok = k == "clouds"
        else:
            if ex < 1:                                      # an exposure under 1 also thins the clear parts; put that right
                w = a[..., 3:].astype(np.float32) / 255; t = np.clip(1 - (1 - w) / ex, 0, 1); t[t < .02] = 0; l = (a[..., :3].astype(np.float32) / 255) ** 2.2 * w / np.maximum(t, .02); a = np.dstack([np.clip(l, 0, 1) ** (1 / 2.2) * 255, t * 255]).astype(np.uint8)
                                                       # colour bleeds outwards under the clear parts, so edges stay clean when shrunk
            al = a[..., 3:].astype(np.float32) / 255; b = a[..., :3].astype(np.float32); w = (al > .5).astype(np.float32)
            for r in (5, 22): g = cv2.GaussianBlur(w, (0, 0), r)[..., None]; e = cv2.GaussianBlur(b * w.reshape(*w.shape[:2], 1), (0, 0), r) / np.maximum(g, 1e-3); z = (w.reshape(g.shape) < .5) & (al < .02) & (g > 1e-3); b = np.where(z, e, b)
            a = np.dstack([b, a[..., 3:]]).clip(0, 255).astype(np.uint8); al = cv2.resize(al, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_AREA)[..., None]; c = c * (1 - al) + cv2.resize(a[..., :3], (c.shape[1], c.shape[0]), interpolation=cv2.INTER_AREA) * al
        save(f"{k}_{n}", a, 80)
    if ok: D[k] = {"gain": 2}
    T.append(cv2.resize(c.astype(np.uint8), (900, 450)))
json.dump(D, open(O / "views.json", "w")); T += [T[0] * 0] * (-len(T) % 3); cv2.imwrite(str(W / "sheet.jpg"), np.vstack([np.hstack(T[i:i + 3]) for i in range(0, len(T), 3)])); print(list(D), round(sum(f.stat().st_size for f in O.glob("*.webp")) / 1e6, 1), "MB")
