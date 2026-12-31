"""Second fetch: height maps for every surface, skies and plants for the views outside the windows (Poly Haven, CC0)."""
from fetch_assets import *
import json
def disp(n):
    f = files(n); k = next((k for k in f if k.lower() in ("displacement", "disp", "height")), None)
    if k: get((f[k].get("1k") or f[k]["2k"])["jpg" if "jpg" in (f[k].get("1k") or f[k]["2k"]) else "png"]["url"], R / "tex" / n / "hgt.jpg"); return n
    raise KeyError(n)
TEX2 = "thatch_roof_angled roof_slates_02 weathered_planks brown_mud_dry coast_sand_01 aerial_grass_rock grass_path_2 forest_leaves_03 dry_ground_01 wood_shingles_01 weathered_brown_planks white_planks_clean rock_wall_08 asphalt_02 rocky_trail".split()
MOD2 = "island_tree_02 fir_sapling_medium grass_medium_01 boulder_01 weed_plant_02 flower_heliophila".split(); SKY2 = [(s, "4k") for s in "kloofendal_48d_partly_cloudy_puresky belfast_sunset_puresky autumn_field_puresky kloofendal_overcast_puresky qwantani_late_afternoon_puresky farm_field_puresky kloofendal_misty_morning_puresky industrial_sunset_02_puresky kloppenheim_06_puresky".split()]
with cf.ThreadPoolExecutor(8) as ex:
    js = {ex.submit(f, a): a for f, l in ((tex, TEX2), (mod, MOD2), (sky, SKY2)) for a in l}; js.update({ex.submit(disp, n): n for n in TEX if (R / "tex" / n).exists()})
    for j in cf.as_completed(js):
        if j.exception(): print("FAIL", js[j], repr(j.exception())[:120])
