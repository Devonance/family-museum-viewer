# Faded scans: how dark the darkest part of each picture is. The museum shows such a picture with its blacks brought back; the picture files are not changed.
# usage: python tools/levels.py  ->  assets/data/levels.json {picture: black point 0..1}
import json, numpy as np
from pathlib import Path
from PIL import Image
M = Path(__file__).resolve().parent.parent; o = {}
for f in sorted((M / "assets/pics").glob("*.jpg")):
    im = Image.open(f).convert("RGB"); im.thumbnail((300, 300)); g = np.asarray(im).astype(float) @ [.3, .59, .11]; h, w = g.shape; c = g[int(h * .1):int(h * .9) + 1, int(w * .1):int(w * .9) + 1]; lo, mid = np.percentile(c, [.7, 50])
    if lo > 55 and mid < 195 and (c > 220).mean() < .45: o[f.stem] = round((lo * .85 - 8) / 255, 3)
(M / "assets/data/levels.json").write_text(json.dumps(o, separators=(",", ":")), encoding="utf8"); print(len(o), "faded pictures")
