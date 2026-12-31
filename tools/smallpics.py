"""Small pictures for the "Go to" list: one per person, cut from the picture that list shows. -> assets/pics/t/<id>.webp
python tools/smallpics.py      (after new people or pictures came in; only what is missing or older is made)"""
import json
from pathlib import Path
from PIL import Image, ImageOps
M = Path(__file__).resolve().parent.parent; A = M / "assets/pics"; T = A / "t"; T.mkdir(exist_ok=True); W, H = 144, 166; keep = set(); new = 0
for p in json.loads((M / "assets/data/content.json").read_text(encoding="utf-8"))["people"]:
    l = p.get("pics") or []; q = next((q for q in l if q[2] in ("portrait", "photo", "painting")), l[0] if l else None)
    if not q or q[0] in keep: continue
    f, o = A / f"{q[0]}.jpg", T / f"{q[0]}.webp"; keep.add(q[0])
    if not f.exists() or o.exists() and o.stat().st_mtime > f.stat().st_mtime: continue
    ImageOps.fit(Image.open(f).convert("RGB"), (W, H), Image.LANCZOS, centering=(.5, .25)).save(o, quality=74, method=6); new += 1
for o in T.glob("*.webp"):
    if o.stem not in keep: o.unlink()
print(len(keep), "small pictures,", new, "new,", round(sum(o.stat().st_size for o in T.glob("*.webp")) / 1e6, 1), "MB")
