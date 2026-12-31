"""CREDITS.md from what is really used."""
import json, sys; from pathlib import Path
M = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(M / "tools")); from mats import MATS
L = json.load(open(M / "assets/data/layout.json", encoding="utf-8")); used = {p["m"] for p in L["props"]} | {h["m"] for h in L["hung"]} | {"street_lamp_01", "vintage_suitcase", "shrub_01", "shrub_02", "shrub_03", "shrub_04", "potted_plant_04", "cannon_01", "kite_shield", "spinning_wheel_01", "dutch_ship_medium", "tea_set_01"}
acg = {"granite_red": "Granite006A", "stone_fine": "Granite001B", "granite_grey": "Granite002A"}; tex = sorted({v[0] for v in MATS.values() if v[0] and v[0][0] != "@"}); ph = [t for t in tex if t not in acg]; mod = sorted(m for m in used if m[0] != "@" and (M / f"source/models/{m}").exists()); link = lambda n: f"[{n}](https://polyhaven.com/a/{n})"
bk = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((M / "source/bk").glob("*/*.json"))]; bk = [b for b in bk if isinstance(b, dict) and any(k in b.get("name", "") for k in ("dulcimer", "Halberd", "salet", "wheel"))]; sky = sorted({v["src"] for v in json.loads((M / "source/views/far.json").read_text()).values()} | {"kloofendal_misty_morning_puresky"})
(M / "CREDITS.md").write_text(f"""# Credits

Everything here may be shared and shown freely. The building, its furniture, its exhibits, the street, the two museum fronts and the oak were modelled by script for this project.

| What | From | Licence |
|---|---|---|
| Surfaces: {", ".join(link(t) for t in ph)} | Poly Haven | CC0 |
| Stone: {", ".join(f"[{v}](https://ambientcg.com/view?id={v})" for v in acg.values())} | ambientCG | CC0 |
| Models: {", ".join(link(m) for m in mod)} | Poly Haven | CC0 |
| Skies and fields behind the windows: {", ".join(link(s) for s in sky)} | Poly Haven | CC0 |
{chr(10).join(f"| [{b['name'].strip('. ')}]({b['url']}) | {b['author'].strip()}, BlenderKit | CC0 |" for b in bk)}
| Hands | Made for the Photoreal Hands project; first shape from [MakeHuman](http://www.makehumancommunity.org/) (CC0), skin pictures made with Google Gemini | Own work |
| Body and walk | MakeHuman body mesh and rig (CC0); movements generated with [NVIDIA MotionBricks](https://github.com/NVlabs/motionbricks) from poses in the [CMU motion capture database](http://mocap.cs.cmu.edu/), created with funding from NSF EIA-0196217; cloth textures from ambientCG (CC0) | as named |
| The globe's coastlines and rivers | [Natural Earth](https://www.naturalearthdata.com/) | Public domain |
| Lettering | Libre Caslon, Atkinson Hyperlegible, IM Fell English | SIL Open Font License |
| 3D in the browser | [three.js](https://threejs.org/) | MIT, see `vendor/THREE-LICENSE.txt` |
| Spoken stories | [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) text to speech | Apache 2.0 |
| Music | Made with Google Lyria | Google's terms for generated content |

The family pictures and documents each carry their own source beside them in the museum.
""", encoding="utf-8"); print(len(ph), "surfaces,", len(mod), "models,", len(bk), "BlenderKit pieces")
