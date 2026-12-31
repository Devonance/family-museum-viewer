"""Far layer of the window views: half of a real photographed panorama (Poly Haven, CC0), and the same panorama turned for lighting the nearer layers. usage: python tools/views_far.py"""
import json, sys, urllib.request, numpy as np, cv2, concurrent.futures as cf; from pathlib import Path
M = Path(__file__).resolve().parent.parent; H = M / "source/hdri"; O = M / "assets/views"; (O / "s").mkdir(parents=True, exist_ok=True); W = M / "source/views"; W.mkdir(exist_ok=True)
VIEW = dict(city=("noon_grass", None), plains=("horn-koppe_spring", None), kansas=("approaching_storm", None), prairie=("grasslands_sunset", None), hesse=("lilienstein", None), virginia=("evening_meadow", None), newengland=("tiergarten", None), massbay=("lakeside", None), frisia=("cloud_layers", .18), england=("meadow_2", None), sea=("kloofendal_48d_partly_cloudy_puresky", None))
def get(n):
    f = H / f"{n}_8k.hdr"
    if not f.exists(): u = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{n}", headers={"User-Agent": "museum-builder"})).read())["hdri"]["8k"]["hdr"]["url"]; f.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "museum-builder"})).read())
    return f
def one(a):
    k, (n, uc) = a; I = cv2.imread(str(get(n)), cv2.IMREAD_UNCHANGED)[..., :3]; h, w = I.shape[:2]; L = I.mean(2)
    if uc is None: s = np.argmax(cv2.GaussianBlur(L[: h // 2], (0, 0), 20).max(0)) / w; uc = (s + .42) % 1
    J = np.roll(I, int((.75 - uc) * w), 1); cv2.imwrite(str(W / f"{k}.hdr"), cv2.resize(np.minimum(J, 400), (1024, 512), interpolation=cv2.INTER_AREA)); c = J[:, w // 2:]; el = lambda e: int((90 - e) / 180 * h); c = c[el(50): el(-40)]; g = float(np.median(L[int(h * .55): int(h * .8)])); sky = float(np.percentile(c[: len(c) // 2].mean(2), 70)); ex = min(.17 / max(g, 1e-4), 1.0 / sky) * dict(kansas=2.6, prairie=1.15, virginia=1.2).get(k, 1) if k != "sea" else .8 / sky
    if k == "massbay":                                      # the photograph shows bare hills; the Bay's were wooded
        H_, W_ = c.shape[:2]; f = np.float32(c); br = (f[..., 2] > f[..., 0] * 1.05); y = np.arange(H_)[:, None] / H_; x = np.arange(W_)[None] / W_; m = br & (y > .44) & (y < .5565) & (x < .875); m = cv2.GaussianBlur(np.float32(cv2.morphologyEx(np.uint8(m), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))), (0, 0), 1.6)[..., None]; rg = np.random.default_rng(2); nz = sum(cv2.resize(rg.random((max(2, H_ // q), max(2, W_ // q)), np.float32), (W_, H_), interpolation=cv2.INTER_CUBIC) * w for q, w in ((7, .5), (16, .32), (60, .18))); l = f.mean(2, keepdims=True) * (.38 + .5 * nz[..., None]); c = f * (1 - m) + l * np.float32([.62, .92, .66]) * m
    c = c * ex / 2.2; c = np.where(c > .7, .7 + .3 * np.tanh((c - .7) / .3), c); s = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); s = (np.clip(s, 0, 1) * 255 + .5).astype(np.uint8); s = cv2.resize(s, (4096, 2048), interpolation=cv2.INTER_AREA); cv2.imwrite(str(O / f"{k}_far.webp"), s, [cv2.IMWRITE_WEBP_QUALITY, 82]); cv2.imwrite(str(O / f"s/{k}_far.webp"), cv2.resize(s, (1024, 512), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 80]); return k, dict(ex=ex / 2.2, uc=round(float(uc), 3), src=n)
if __name__ == "__main__":
    V = {k: v for k, v in VIEW.items() if len(sys.argv) < 2 or k in sys.argv}
    with cf.ThreadPoolExecutor(4) as ex: r = dict(ex.map(one, V.items()))
    f = W / "far.json"; o = json.loads(f.read_text()) if f.exists() else {}; o.update(r); f.write_text(json.dumps(o, indent=1)); print(r); T = [cv2.resize(cv2.imread(str(O / f"{k}_far.webp")), (800, 400)) for k in V]; T += [T[0] * 0] * (-len(T) % 2); cv2.imwrite(str(W / "sheet.jpg"), np.vstack([np.hstack(T[i:i + 2]) for i in range(0, len(T), 2)]))
