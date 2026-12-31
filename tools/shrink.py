"""Model textures (source/mtex/*.npy) -> assets/tex/<name>_{c,n,r}.webp, and half-size copies of every texture for phones in assets/tex/s/."""
import numpy as np, concurrent.futures as cf; from pathlib import Path; from PIL import Image
M = Path(__file__).resolve().parent.parent; O = M / "assets/tex"; (O / "s").mkdir(exist_ok=True)
def a(f):
    o = O / (f.stem + ".webp")
    if not o.exists() or o.stat().st_mtime < f.stat().st_mtime: Image.fromarray(np.load(f)).save(o, quality=82, method=5)
def b(f):
    o = O / "s" / f.name
    if not o.exists() or o.stat().st_mtime < f.stat().st_mtime: im = Image.open(f); im.resize((max(1, min(512, im.width // 2)), max(1, min(512, im.width // 2) * im.height // im.width)), Image.LANCZOS).save(o, quality=78, method=5)
with cf.ThreadPoolExecutor(10) as ex: list(ex.map(a, (M / "source/mtex").glob("*.npy"))); list(ex.map(b, O.glob("*.webp")))
print(len(list(O.glob("*.webp"))), "textures", round(sum(f.stat().st_size for f in O.glob("*.webp")) / 1e6, 1), "MB, small", round(sum(f.stat().st_size for f in (O / "s").glob("*.webp")) / 1e6, 1), "MB")
