"""CREDITS.md from what is really used."""
import json, sys; from pathlib import Path
M = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(M / "tools")); from mats import MATS
L = json.load(open(M / "assets/data/layout.json", encoding="utf-8")); used = {p["m"] for p in L["props"]} | {h["m"] for h in L["hung"]} | {"street_lamp_01", "vintage_suitcase", "shrub_01", "shrub_02", "shrub_03", "shrub_04", "potted_plant_04", "cannon_01", "kite_shield", "spinning_wheel_01", "dutch_ship_medium", "tea_set_01"}
acg = {"granite_red": "Granite006A", "stone_fine": "Granite001B", "granite_grey": "Granite002A", **{v.lower(): v for v in "WoodFloor070 WoodFloor025 WoodFloor014 WoodFloor043 WoodFloor064 Planks033A Planks037A Planks023A Plaster001 Plaster003 Tiles012 Tiles013 Tiles055 Tiles131 Bricks097".split()}}; tex = sorted({v[0] for v in MATS.values() if v[0] and v[0][0] != "@"}); ph = [t for t in tex if t not in acg]; mod = sorted(m for m in used if m[0] != "@" and (M / f"source/models/{m}").exists()); link = lambda n: f"[{n}](https://polyhaven.com/a/{n})"
bk = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((M / "source/bk").glob("*/*.json"))]; bk = [b for b in bk if isinstance(b, dict) and any(k in b.get("name", "") for k in ("dulcimer", "Halberd", "salet", "wheel", "loafer"))]; sky = sorted({v["src"] for v in json.loads((M / "source/views/far.json").read_text()).values()} | {"kloofendal_misty_morning_puresky"})
met = [x for x in json.load(open(M / "source/rugs/met.json", encoding="utf-8")) if x["objectID"] in (447570, 446636, 450506, 446954, 446957, 227588, 13946)]
import re
SRC = dict(gown_black=["terra"], gown_brown=["bustle"], gown_white=["settlerwed"], jacket_wwi=["wwi"], coat_1710=["men1710"], continental=["frock", "tricorne"], confederate=["union"]); RE = dict(continental="coat recoloured from red to blue, waistcoat to buff, arms lowered, hat and head added", confederate="coat recoloured to grey, trousers to brown, arms lowered, rifle left out", union="coat and trousers recoloured, arms lowered, rifle left out", pikeman="placed on a wooden post", coat_1710="head, stockings and shoes added", feedsack="placed on a dress stand", jacket_wwi="placed on a stand")
UID = dict(phone30=("Antique 1930s Rotary Telephones", "c08787c11a494006afbc50a435e7c4c8"), raillamp=("Early 1900s Railroad Oil Lamps", "62f6c24afc4d438fa0742fe0294bee87"), windsor=("1800s Windsor Bow-Back Chairs", "3f1d7ca9158446d0a7fbdd829c195d43")); MORE = json.load(open(M / "source/pieces/more_credit.json", encoding="utf-8")) if (M / "source/pieces/more_credit.json").exists() else {}; rows, miss = [], []
for k in sorted(m[1:] for m in used if m[0] == "@"):
    for d in SRC.get(k, [k]):
        f = next((q for q in (M / f"source/pieces/in/{d}/license.txt", M / f"source/costume/in/{d}/license.txt") if q.exists()), None)
        if not f: miss.append(k) if k not in MORE else None; continue
        if d in UID: n, a, u, al, lic = UID[d][0], "Mad_Lobster_Workshop", f"https://sketchfab.com/3d-models/{UID[d][1]}", "https://sketchfab.com/Mad_Lobster_Workshop", "CC-BY-4.0"
        else: t = f.read_text(encoding="utf-8"); n = re.search(r"title:\s*(.*)", t)[1].strip(); u = re.search(r"source:\s*(\S+)", t)[1]; a, al = re.search(r"author:\s*(.*?) \((http\S+)\)", t).groups(); lic = re.search(r"license type:\s*(\S+)", t)[1]
        ll = "https://creativecommons.org/publicdomain/zero/1.0/" if "CC0" in lic or "zero" in lic else "https://creativecommons.org/licenses/by/4.0/"; assert "NC" not in lic and "ND" not in lic and "SA" not in lic, (k, lic)
        rows.append(f"| [{n}]({u}) | [{a}]({al}), Sketchfab | [{lic}]({ll}) | made smaller, cleaned and lit{', ' + RE[k] if k in RE else ''} |")
_ml = M / "source/pieces/more_links.json"                   # the second set of pieces, each with its makers
_LU = {"CC0": "https://creativecommons.org/publicdomain/zero/1.0/", "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/"}
for k, l in (json.loads(_ml.read_text(encoding="utf-8")) if _ml.exists() else {}).items():
    if not (M / f"assets/models/{k}.bin.gz").exists() and k != "wooden_barrels_01": continue
    for q in l:
        if any(q["link"] in r for r in rows): continue
        rows.append(f"| [{q['title']}]({q['link']}) | {q['by']}{', Sketchfab' if 'sketchfab' in q['link'] else ''} | [{q['licence']}]({_LU[q['licence'].replace("CC0 1.0", "CC0")]}) | made smaller, cleaned and lit |")
rows = sorted(set(rows))
(M / "CREDITS.md").write_text(f"""# Credits

Everything here may be shared and shown freely. The building, its furniture, its exhibits, the street, the two museum fronts and the oak were modelled by script for this project.

| What | From | Licence |
|---|---|---|
| Surfaces: {", ".join(link(t) for t in ph)} | Poly Haven | CC0 |
| Stone, wood, plaster, tiles and brick: {", ".join(f"[{v}](https://ambientcg.com/view?id={v})" for k, v in acg.items() if k in tex)} | ambientCG | CC0 |
| Models: {", ".join(link(m) for m in mod)} | Poly Haven | CC0 |
| Skies and fields behind the windows: {", ".join(link(s) for s in sky)} | Poly Haven | CC0 |
{chr(10).join(f"| [{b['name'].strip('. ')}]({b['url']}) | {b['author'].strip()}, BlenderKit | CC0 |" for b in bk)}
{chr(10).join(f"| Carpet: [{x['title'].strip(chr(34))}, {x['objectDate'].encode('ascii', 'replace').decode().replace('?', '-')}]({x['objectURL']}) | The Metropolitan Museum of Art, New York, Open Access | CC0 |" for x in met)}
| Hands | Made for the Photoreal Hands project; first shape from [MakeHuman](http://www.makehumancommunity.org/) (CC0), skin pictures made with Google Gemini | Own work |
| Body and walk | MakeHuman body mesh and rig (CC0); movements generated with [NVIDIA MotionBricks](https://github.com/NVlabs/motionbricks) from poses in the [CMU motion capture database](http://mocap.cs.cmu.edu/), created with funding from NSF EIA-0196217; cloth textures from ambientCG (CC0) | as named |
| The globe's coastlines and rivers | [Natural Earth](https://www.naturalearthdata.com/) | Public domain |
| Lettering | Libre Caslon, Atkinson Hyperlegible, IM Fell English | SIL Open Font License |
| 3D in the browser | [three.js](https://threejs.org/) | MIT, see `vendor/THREE-LICENSE.txt` |
| Spoken stories | [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) text to speech | Apache 2.0 |
| Music | Made with Google Lyria | Google's terms for generated content |

## Things of their time

Museum scans and models by other people, each changed as told in the last column. None of these makers has checked or approved this museum.

| Piece | Made or scanned by | Licence | Changes |
|---|---|---|---|
{chr(10).join(rows)}

The family pictures and documents each carry their own source beside them in the museum.
""", encoding="utf-8"); print(len(ph), "surfaces,", len(mod), "models,", len(bk), "BlenderKit pieces,", len(rows), "scans and models; own work:", miss)
