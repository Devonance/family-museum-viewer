"""Poly Haven (CC0) textures, models and skies for the museum -> museum/source/. Skips what is already there.
usage: python tools/fetch_assets.py"""
import json, concurrent.futures as cf, requests
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "source"; H = {"User-Agent": "asset-fetch/1.0"}
TEX = """herringbone_parquet rectangular_parquet diagonal_parquet wood_floor_worn plank_flooring_02 plank_flooring_03 plank_flooring_04 old_wooden_floor_02 wooden_floor_02
stone_floor monastery_stone_floor marble_tiles marble_01 checkered_pavement_tiles beige_wall_001 painted_plaster_wall plastered_wall_04 white_plaster_rough_01 clay_plaster
dark_paneled_wood dark_wooden_planks oak_veneer_01 walnut_veneer rosewood_veneer1 black_walnut_veneer_01 rough_wood beam_wall_01 cobblestone_floor_04 cobblestone_floor_08 pavement_03 stone_pavers
red_brick_03 brick_wall_006 brick_wall_10 church_bricks_02 herringbone_brick_02 gravel_floor_02 leafy_grass white_sandstone_blocks_02 castle_wall_slates large_sandstone_blocks_01
brown_leather leather_red_02 fabric_leather_01 floral_jacquard quatrefoil_jacquard_fabric velour_velvet denim_fabric_04 cotton_jersey dirty_carpet grey_roof_tiles_02 mossy_brick""".split()
MOD = """potted_plant_01 potted_plant_02 potted_plant_04 pachira_aquatica_01 calathea_orbifolia_01 anthurium_botany_01 fern_02 shrub_01 shrub_02 shrub_03 shrub_04 periwinkle_plant tree_small_02 island_tree_01 grass_medium_02
ArmChair_01 Sofa_01 sofa_02 mid_century_lounge_chair Rockingchair_01 WoodenTable_01 WoodenChair_01 painted_wooden_bench Chandelier_01 Chandelier_02 Chandelier_03 lantern_chandelier_01 mantel_clock_01 vintage_grandfather_clock_01
ClassicConsole_01 marble_bust_01 brass_candleholders vintage_oil_lamp street_lamp_01 street_lamp_02 book_encyclopedia_set_01 decorative_book_set_01 wooden_bookshelf_worn GothicCabinet_01 GothicCommode_01 treasure_chest wooden_table_02
Television_01 Camera_01 vintage_suitcase brass_vase_01 antique_ceramic_vase_01 ceramic_vase_03 round_wooden_table_01 side_table_01 ornate_mirror_01 seadogs_compass wooden_candlestick modern_coffee_table_01 planter_box_01 planter_pot_clay
wooden_lantern_01 horse_statue_01 Ottoman_01 chess_set brass_goblets wooden_barrels_01""".split()
SKY = [("cobblestone_street_night", "2k"), ("rooftop_night", "2k"), ("winter_evening", "2k"), ("viale_giuseppe_garibaldi", "2k")]
def get(url, p):
    if p.exists() and p.stat().st_size: return
    p.parent.mkdir(parents=True, exist_ok=True); r = requests.get(url, headers=H, timeout=180); r.raise_for_status(); p.write_bytes(r.content)
def files(n): r = requests.get(f"https://api.polyhaven.com/files/{n}", headers=H, timeout=60); r.raise_for_status(); return r.json()
def tex(n):
    f = files(n)
    for m, ks in dict(col=["Diffuse", "diffuse", "col_01", "coll1", "col1", "col_1", "color"], nor=["nor_gl"], arm=["arm"]).items():
        k = next((k for k in ks if k in f and "2k" in f[k]), None)
        if k: get(f[k]["2k"]["jpg"]["url"], R / "tex" / n / f"{m}.jpg")
        elif m != "arm": raise KeyError(f"{m}: {[k for k in f]}")
    return n
def mod(n):
    g = files(n)["gltf"]; g = g.get("1k") or g[sorted(g)[0]]; g = g["gltf"]
    get(g["url"], R / "models" / n / f"{n}.gltf")
    for p, v in g.get("include", {}).items(): get(v["url"], R / "models" / n / p)
    return n
def sky(a): f = files(a[0]); get(f["hdri"][a[1]]["hdr"]["url"], R / "hdri" / f"{a[0]}.hdr"); return a[0]
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(8) as ex:
        js = {ex.submit(f, a): a for f, l in ((tex, TEX), (mod, MOD), (sky, SKY)) for a in l}; bad = 0
        for j in cf.as_completed(js):
            if j.exception(): bad += 1; print("FAIL", js[j], repr(j.exception())[:160])
        print(len(js) - bad, "ok,", bad, "failed")
