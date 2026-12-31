"""Third fetch: floors, plasters and tiles that fit each century, from Poly Haven and ambientCG (both CC0) -> source/tex/<name>/{col,nor,arm,hgt}.jpg. usage: python tools/fetch_surfaces.py"""
import io, zipfile, concurrent.futures as cf, requests, numpy as np
from PIL import Image
from fetch_assets import R, H, tex, files, get
PH = "wood_planks old_planks_02 floor_tiles_02 floor_tiles_04 brown_floor_tiles".split()
ACG = "WoodFloor070 WoodFloor025 WoodFloor014 WoodFloor043 WoodFloor064 Planks033A Planks037A Planks023A Plaster001 Plaster003 Tiles012 Tiles013 Tiles055 Tiles131 Bricks097".split()          # the folder is the name in small letters
def ph(n):
    tex(n); f = files(n); k = next((k for k in f if k.lower() in ("displacement", "disp", "height")), None)
    if k: q = f[k].get("1k") or f[k]["2k"]; get(q["jpg" if "jpg" in q else "png"]["url"], R / "tex" / n / "hgt.jpg")
    return n
def acg(n):
    O = R / "tex" / n.lower()
    if (O / "arm.jpg").exists(): return n
    r = requests.get(f"https://ambientcg.com/get?file={n}_2K-JPG.zip", headers=H, timeout=300); r.raise_for_status(); z = zipfile.ZipFile(io.BytesIO(r.content)); m = {}
    for i in z.namelist():
        for k in ("Color", "NormalGL", "Roughness", "AmbientOcclusion", "Displacement", "Metalness"):
            if i.endswith(f"_{k}.jpg"): m[k] = Image.open(io.BytesIO(z.read(i))); m[k].load()
    O.mkdir(parents=True, exist_ok=True); c = m["Color"].convert("RGB"); c.save(O / "col.jpg", quality=94); m["NormalGL"].convert("RGB").save(O / "nor.jpg", quality=95)
    if "Displacement" in m: d = m["Displacement"]; (Image.fromarray((np.asarray(d, float) / 257).astype("uint8")) if d.mode.startswith("I") else d.convert("L")).save(O / "hgt.jpg", quality=95)
    g = lambda k, v: np.asarray(m[k].convert("L").resize(c.size)) if k in m else np.full(c.size[::-1], v, "uint8"); Image.fromarray(np.dstack([g("AmbientOcclusion", 255), g("Roughness", 160), g("Metalness", 0)])).save(O / "arm.jpg", quality=92); return n
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(6) as ex:
        js = {ex.submit(f, a): a for f, l in ((ph, PH), (acg, ACG)) for a in l}
        for j in cf.as_completed(js): print("FAIL" if j.exception() else "ok", js[j], repr(j.exception())[:160] if j.exception() else "")
