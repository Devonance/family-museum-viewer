"""The building, the hanging plan, furniture, period pieces and lamps -> assets/data/layout.json (read by tools/build.py in Blender and by src/).
Down is back in time: level 0 is today at the street, each floor below is a century older. A compass corner is a family on every floor:
north-west Horton, south-west Sutton, north-east Hett, south-east Suffield. x east, z south, y up, metres; every room is given at its own floor (y = 0).
usage: python tools/layout.py"""
import json, math, re, zlib
from pathlib import Path
M = Path(__file__).resolve().parent.parent
C = json.load(open(M / "assets/data/content.json", encoding="utf-8")); PEOPLE = {p["id"]: p for p in C["people"]}
T, FLOOR = .25, 7.0
FAM = {4: ("Horton", "#2d5596"), 5: ("Sutton", "#27754f"), 6: ("Hett", "#b2352d"), 7: ("Suffield", "#d99b1c")}
LEVELS = [dict(n=0, name="Today", years="2000s", text="You are standing at the foot of the tree. Every floor above you is a hundred years older."),
 dict(n=1, name="The 1900s", years="1900 to 2000", text="Farms, main streets, two world wars and the first motor car. The last floor whose people anyone alive has met."),
 dict(n=2, name="The 1800s", years="1800 to 1900", text="Wagons west, a war between the states, steamships from Germany and Ireland. The lift was invented here, so the lift stops here. From here on up, people took the stairs."),
 dict(n=3, name="The 1700s", years="1700 to 1800", text="Colonies become a country. Taverns, militia companies, tobacco land and church books in Hesse and Frisia."),
 dict(n=4, name="The 1600s", years="1600 to 1700", text="The crossing. Small ships, first houses, plain meeting houses, and Salem in 1692."),
 dict(n=5, name="The 1500s and before", years="before 1600", text="The oldest branches. Parish England, and lines so old that most labels here say probable or possible."),
 dict(n=6, name="Under construction", years="the 1400s down to the 900s", text="The tree is still growing. Each time a record takes a family further back, a new floor is built up here in the clouds and its people move in.")]
DIG = [("The 1400s", "The building has started. Eleven of the family were already born in this century. They wait downstairs until there are enough to fill a floor."), ("The 1300s", "Wills, manor court rolls and tax lists. Nobody proven yet."), ("The 1200s", "Surnames begin about now. Before this, a line can only be followed through land."), ("The 1100s", "Only families who held land from the king left papers."), ("The 1000s", "Domesday Book, 1086. No branch of this family has been traced to it."), ("The 900s", "If a line ever reaches this far, this is where it will hang.")]
R, DOORS, WIN, FIRES, TITLES, PARTS = {}, [], [], [], [], []
def room(i, lv, rect, h, style, title, years="", text="", kind="wing", fam=0): R[i] = dict(id=i, lv=lv, c=rect, h=h, style=style, title=title, years=years, text=text, kind=kind, fam=fam)
W = {1: dict(Horton=(13, 12), Sutton=(13, 12), Hett=(13, 12), Suffield=(15, 14)), 2: dict(Horton=(18, 16), Sutton=(18, 16), Hett=(17, 15), Suffield=(19, 20)),
     3: dict(Horton=(19, 17), Sutton=(20, 18), Hett=(16, 14), Suffield=(20, 18)), 4: dict(Horton=(22, 21), Sutton=(22, 20), Hett=(12, 11), Suffield=(18, 16)), 5: dict(Horton=(22, 21), Sutton=(20, 18))}
STY = {1: dict(Horton="craftsman", Sutton="craftsman2", Hett="farmhouse", Suffield="farmhouse2"), 2: dict(Horton="victorian", Sutton="victorian2", Hett="parlour", Suffield="federal"),
       3: dict(Horton="georgian", Sutton="georgian2", Hett="hessian", Suffield="tidewater"), 4: dict(Horton="firstperiod", Sutton="firstperiod2", Hett="fachwerk", Suffield="frisian"), 5: dict(Horton="tudor", Sutton="tudor2")}
HT = {1: 3.5, 2: 4.4, 3: 3.9, 4: 2.95, 5: 4.6}
TXT = {(1, "Horton"): "Omaha, Nebraska, and the plains of Montana. Railway men, Irish Catholics, and a boy who joined the Army at eighteen.", (1, "Sutton"): "Nebraska towns between the wars. The Suttons, the Heidys and the Foldens, in studio portraits and snapshots.",
 (1, "Hett"): "A farm in Gale Township, Marion County, Kansas. A German name, a Kansas accent, and an album that survived.", (1, "Suffield"): "Marion County, Kansas. Farm workers and Frisian farmers, and a very full family album.",
 (2, "Horton"): "Shoemakers from Massachusetts, a family out of Wicklow, and one long murder trial in Nebraska.", (2, "Sutton"): "Illinois prairie, Tennessee hills and Ohio farms. Three generations moving one county west at a time.",
 (2, "Hett"): "From the village of Arnshain in Hesse to Ontario, and then to Kansas. A German line meets old American ones.", (2, "Suffield"): "Kentucky, Ohio, Illinois, the German colonies in Russia, and a farm on the moor in East Frisia.",
 (3, "Horton"): "Massachusetts, New Hampshire and the Carolina backcountry, through the years when subjects became citizens.", (3, "Sutton"): "Virginia, Connecticut and the Tennessee frontier, where one of them kept a tavern with a future governor as his bondsman.",
 (3, "Hett"): "Village Hesse, and Pennsylvania Dutch country. Pastors wrote these people down at the font, the altar and the grave.", (3, "Suffield"): "Tidewater and Piedmont Virginia, Kentucky after the war, and the parish of Uplengen in East Frisia.",
 (4, "Horton"): "Hingham, Scituate, Exeter, Salem. The people here built houses like this one, and quarrelled in meeting houses about how to live.", (4, "Sutton"): "Connecticut river towns and the Massachusetts Bay. First settlers, first graves, first town books.",
 (4, "Hett"): "Hessian villages at the end of the Thirty Years War. Only a handful of names survive, and each one is precious.", (4, "Suffield"): "East Frisia, a country of dykes, moor and stubborn farmers. In 1726 a thousand armed men came for one of these parishes.",
 (5, "Horton"): "Norfolk, Kent and Essex before anyone had thought of leaving. The parish registers begin in 1538. Before that there are only wills.", (5, "Sutton"): "Essex clothing towns and Suffolk villages. Yeomen, clothiers and their widows."}
for lv in range(7):
    room(f"a{lv}", lv, (-9, -9, 9, 9), 6.3 if lv < 6 else 3.2, ["atr0", "atr1", "atr2", "atr3", "atr4", "atr5", "dig"][lv], LEVELS[lv]["name"], LEVELS[lv]["years"], LEVELS[lv]["text"], "atrium")
    room(f"n{lv}", lv, (-9, -21, 9, -9), 6.7 if lv < 6 else 3.2, ["atr0", "atr1", "atr2", "atr3", "atr4", "atr5", "dig"][lv], "Lives that crossed the century" if lv < 5 else "The Stair", "", "", "stair")
    DOORS.append((f"a{lv}", "N", 0, 7.2, 3.4 if lv < 5 else 3.0 if lv < 6 else 2.5, f"n{lv}"))
    for f, (w, d) in W.get(lv, {}).items():
        we, no = f in ("Horton", "Sutton"), f in ("Horton", "Hett"); rect = (-9 - w if we else 9, -d if no else 0, -9 if we else 9 + w, 0 if no else d); i = f"{f.lower()}{lv}"; nf = [k for k in FAM if FAM[k][0] == f][0]
        room(i, lv, rect, HT[lv], STY[lv][f], f"{f}", LEVELS[lv]["years"], TXT[lv, f], "wing", nf); far = "W" if we else "E"; near = "E" if we else "W"; s = -1 if no else 1
        DOORS.append((f"a{lv}", "W" if we else "E", 4.6 * s, 2.0, 2.6 if lv < 4 else 2.35, i)); TITLES.append((i, "S" if no else "N", (-9 - 3.0) if we else 9 + 3.0, 3.6))
        if f in ("Horton", "Suffield", "Hett") or lv == 5: FIRES.append((i, far, s * d / 2, {1: 2.2, 2: 2.3, 3: 2.6, 4: 3.4, 5: 3.4}[lv])); wz = (.2, .8)
        else: wz = (.3, .7)
        for k in wz: WIN.append((i, far, s * d * k, *{1: (1.5, .8, 1.8), 2: (1.35, .55, 2.8), 3: (1.25, .7, 2.3), 4: (1.4, 1.0, 1.15), 5: (1.6, 1.1, 2.0)}[lv]))
        cx, cz = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2; hp = min(HT[lv] - .4, 3.0); L = d / 2 - (3.3 if d > 13 else 9)
        xs = [cx] if 15 <= w < 21 else [cx - 3.7, cx + 3.7] if w >= 21 else []
        for x in xs: PARTS.append((i, x, cz - L, x, cz + L, hp))
def link(a, b, x):                                          # the two corners of one side open into each other
    if a in R and b in R: DOORS.append((a, "S", x, 1.8, 2.5 if R[a]["lv"] < 4 else 2.3, b))
for lv in range(1, 6): link(f"horton{lv}", f"sutton{lv}", -9 - min(W[lv]["Horton"][0], W[lv]["Sutton"][0]) + 2.6); link(f"hett{lv}", f"suffield{lv}", 9 + min(W[lv].get("Hett", (9, 0))[0], W[lv].get("Suffield", (9, 0))[0]) - 2.6)
# level 0
room("entrance", 0, (-9, 9, 9, 23), 5.0, "gallery", "The Family Museum", "", "", "entrance"); DOORS += [("a0", "S", 0, 3.0, 3.2, "entrance"), ("entrance", "S", 0, 2.6, 2.9, "street"), ("entrance", "W", 16, 2.0, 2.7, "garden")]
room("father0", 0, (-25, -14, -9, 0), 4.2, "gallery2", "Your Father's People", "within living memory", "David Horton, and Joseph and Myrtle before him. People who were known, hugged, argued with and photographed.", "wing", 4)
room("mother0", 0, (9, -14, 25, 0), 4.2, "gallery3", "Your Mother's People", "within living memory", "Beverly Hett, and Lee Roger and Sharolyn before her. The fullest album in the building.", "wing", 6)
# across the street: Mark's own museum, in a great railway station (his grandfather Tilford worked for the steam railroad at Iatan, Missouri)
ROT = [(sx * 7.15, 53.5 + sz * 5.65) for sx in (-1, 1) for sz in (-1, 1)]          # Billie's hall: a red granite column in each corner, where it hides no picture
room("mark0", 0, (-8, 47, 8, 60), 6.6, "scarlet", "Billie Bee Museum", "Moore · Denham · Lee · Brittain", "Named in honor of Wilda Ann Denham (1937–2007), who went by Billie. She was a sculptor in pewter, she drew, painted and kept journals, and she loved a single red rose. Red was her favorite color, and it is carried through this building in her memory. She was the mother of your stepfather, Mark Moore, and the galleries here tell the story of his family.", "mark"); R["mark0"]["ded"] = ["DEDICATED TO WILDA ANN DENHAM", "who went by Billie  ·  1937 – 2007"]
R["mark0"]["tab"] = ["The Billie Bee Museum", "is dedicated to the memory of", "Wilda Ann Denham", "1937 – 2007", "who went by Billie", "Mother of Mark Moore, whose family is remembered in these galleries.", "An artist who sculpted in pewter, drew, painted and kept journals. Red was her favorite color, and a single red rose her flower. This building wears the red in her honor."]
room("moore0", 0, (-22, 47, -8, 60), 3.7, "farmhouse", "The Moores", "his father's side", "Iatan, a village on the Missouri River, the steam railroad, and La Junta, Colorado.", "mark")
room("denham0", 0, (8, 47, 24, 60), 3.7, "craftsman2", "The Denhams and Brittains", "his mother's side", "Iowa, Oklahoma, Idaho and Oregon. Farmers, soldiers and one very fine portrait in an army jacket.", "mark")
FRONT = dict(cols=[[round((i - 3.5) * 2.9, 3), 29.4] for i in (0, 1, 2, 5, 6, 7)], half=11.5, top=30.7, foot=32.5, low=-.75, z=23, fog=28.5, mark=dict(half=13.6, z=47, edge=43.8, foot=42.7, step=8.2, cols=[[x + e, 45.6] for x in (-9.94, -3.3, 3.3, 9.94) for e in (-.58, .58)]))
room("street", 0, (-34, 23, 34, 47), 15, "street", "The Street", "", "", "street"); room("garden", 0, (-29, 0, -9, 23), 3.4, "garden", "The Garden", "", "", "garden")
DOORS += [("a0", "W", -4.6, 2.0, 2.7, "father0"), ("a0", "E", -4.6, 2.0, 2.7, "mother0"), ("street", "S", 0, 2.4, 2.8, "mark0"), ("mark0", "W", 53.5, 2.0, 2.6, "moore0"), ("mark0", "E", 53.5, 2.0, 2.6, "denham0"), ("a0", "W", 4.6, 2.0, 2.8, "garden")]
TITLES += [("father0", "S", -12, 3.8), ("mother0", "S", 12, 3.8), ("mark0", "S", 0, 4.4), ("moore0", "N", -17.6, 3.6), ("denham0", "N", 18.6, 3.8)]; WIN += [("father0", "W", -4, 1.7, .7, 2.5), ("father0", "W", -10, 1.7, .7, 2.5), ("mother0", "E", -4, 1.7, .7, 2.5), ("mother0", "E", -10, 1.7, .7, 2.5), ("moore0", "W", 50.6, 1.3, .8, 1.8), ("moore0", "W", 56.6, 1.3, .8, 1.8), ("denham0", "E", 50.6, 1.5, .8, 1.8), ("denham0", "E", 56.6, 1.5, .8, 1.8)]
PARTS += [("entrance", -2.9, 15.0, 2.9, 15.0, 3.6)]
# the great rooms to the south, one or more on every floor, each for one kind of story
G = [("reading1", 1, (-9, 9, 9, 26), 4.3, "library", "The Reading Room", "Love, evidence and mistakes", "How we know what we know, what we got wrong, and the love stories."),
 ("cousins2", 2, (-9, 9, 9, 27), 4.7, "rotunda", "The Hall of Cousins", "kin you may have heard of", "None of these people is your ancestor, except where the label says so. Each shares an ancestor with you, and the label tells how far away."),
 ("court2", 2, (-27, 16, -9, 30), 4.6, "court", "The Courtroom", "trials and trouble", "Murder, witchcraft, slander, debt and one torn-up warrant. The law wrote down people nobody else did."),
 ("arms2", 2, (9, 20, 26, 34), 4.2, "armoury", "The Armoury", "war", "They fought in militias, in the Revolution and in the Civil War. The uniforms are pieces of the time, not theirs."),
 ("kitchen3", 3, (-9, 9, 9, 23), 3.3, "kitchen", "The Kitchen", "work and home", "Most of history happened in rooms like this one: cooking, spinning, mending, and waiting for news."),
 ("count3", 3, (-25, 18, -9, 30), 3.4, "counting", "The Counting House", "wills and belongings", "A feather bed, a cow, one shilling. Wills say who was loved, who was trusted, and who was left out."),
 ("quiet3", 3, (9, 18, 21, 29), 3.6, "quiet", "The Quiet Room", "slavery", "Some of your ancestors held other people in slavery. The names of the enslaved, where a record gives them, belong in this building too. Please take your time."),
 ("ship4", 4, (-5.5, 9, 5.5, 33), 2.7, "ship", "Between Decks", "journeys", "Ten or twelve weeks, a hundred people, and a ceiling you could touch. This is how they came."),
 ("meeting4", 4, (5.5, 16, 23, 30), 5.2, "meeting", "The Meeting House", "church and faith", "No altar, no cross, no stove. They sat here for hours, and argued about it all week."),
 ("hall5", 5, (-9, 9, 9, 32), 6.0, "greathall", "The Great Hall", "the kings we do not have", "Online trees promised pharaohs, Charlemagne and King David. We checked. This room shows where those lines break, and arms of an age that left this family no portraits.")]
for i, lv, c, h, st, t, y, x in G: room(i, lv, c, h, st, t, y, x, "great")
DOORS += [(f"a{l}", "S", 0, 2.4, [0, 2.8, 2.9, 2.5, 2.05, 2.8][l], i) for l, i in ((1, "reading1"), (2, "cousins2"), (3, "kitchen3"), (4, "ship4"), (5, "hall5"))]
DOORS += [("cousins2", "W", 19.4, 2.0, 2.8, "court2"), ("cousins2", "E", 23.4, 2.0, 2.8, "arms2"), ("kitchen3", "W", 20.4, 1.7, 2.3, "count3"), ("kitchen3", "E", 20.4, 1.7, 2.3, "quiet3"), ("ship4", "E", 19.6, 1.6, 2.05, "meeting4")]
TITLES += [("reading1", "S", 0, 3.8), ("cousins2", "S", 0, 3.8), ("court2", "W", 23, 3.8), ("arms2", "E", 27, 3.8), ("count3", "W", 24, 3.6), ("quiet3", "E", 23.5, 3.8), ("ship4", "S", 0, 3.4), ("meeting4", "E", 23, 3.6), ("hall5", "S", 0, 3.8)]
FIRES += [("kitchen3", "S", 0, 4.2), ("hall5", "E", 20.5, 3.6)]; TITLES += [("kitchen3", "N", 5.2, 3.0)]
WIN += [("court2", "S", -22, 1.6, .9, 2.8), ("court2", "S", -14, 1.6, .9, 2.8), ("arms2", "S", 13, 1.5, .9, 2.3), ("arms2", "S", 22, 1.5, .9, 2.3), ("count3", "S", -17, 1.3, .8, 1.9), ("quiet3", "S", 15, 2.2, .9, 1.9), ("meeting4", "S", 11, 1.5, 1.2, 2.6), ("meeting4", "S", 17.6, 1.5, 1.2, 2.6), ("hall5", "S", -5.6, 1.7, 1.6, 3.2), ("hall5", "S", 5.6, 1.7, 1.6, 3.2)]
CASES = [("court2", "E", 28.2, 1.7), ("count3", "N", -23.0, 1.7), ("meeting4", "W", 17.9, 1.5), ("unwritten5", "W", -12.4, 1.6), ("reading1", "W", 13.2, 3.6), ("reading1", "W", 22.2, 3.6), ("reading1", "E", 13.2, 3.6), ("reading1", "E", 22.2, 3.6)]
PARTS += [("court2", -21.5, 26.2, -14.5, 26.2, 2.8), ("arms2", 14, 27, 21, 27, 2.8)]
for lv, f, k in [(1, "Horton", .3), (1, "Sutton", .5), (1, "Hett", .7), (1, "Suffield", .4), (3, "Hett", .5), (4, "Hett", .5), (4, "Suffield", .82), (5, "Horton", .5), (4, "Horton", .5), (4, "Sutton", .5)]:
    r_ = R[f"{f.lower()}{lv}"]["c"]; WIN.append((f"{f.lower()}{lv}", "N" if f in ("Horton", "Hett") else "S", r_[0] + (r_[2] - r_[0]) * k, *{1: (1.5, .8, 1.8), 3: (1.25, .7, 2.3), 4: (1.4, 1.0, 1.15), 5: (1.6, 1.1, 2.0)}[lv]))
WIN += [("father0", "N", -17, 2.6, .6, 2.6), ("mother0", "N", 17, 2.6, .6, 2.6), ("ship4", "W", 18.4, .7, 1.1, .6), ("ship4", "W", 26.5, .7, 1.1, .6), ("ship4", "E", 25.4, .7, 1.1, .6)]          # beside the bunk, never behind it
WIN += [(f"n{lv}", "N", 0, 14.4 if lv != 5 else 11.6, .72, 2.1 if lv < 6 else 1.8) for lv in range(7)]   # the lookouts
VIEW = {**{k: "city" for k in ("father0", "mother0", "n0")}, "moore0": "plains", "denham0": "kansas", "n6": "clouds", "horton1": "plains", "sutton1": "plains", "hett1": "kansas", "suffield1": "kansas", "n1": "kansas", "horton2": "prairie", "sutton2": "prairie", "suffield2": "prairie", "hett2": "hesse", "n2": "prairie", "court2": "prairie", "arms2": "virginia",
 "horton3": "newengland", "sutton3": "virginia", "suffield3": "virginia", "hett3": "hesse", "n3": "newengland", "count3": "virginia", "quiet3": "virginia", "horton4": "massbay", "sutton4": "massbay", "suffield4": "frisia", "hett4": "hesse", "n4": "massbay", "ship4": "sea", "meeting4": "massbay", "horton5": "england", "sutton5": "england", "n5": "england", "hall5": "england"}
# the 1500s of the German lines are not written anywhere yet
room("unwritten5", 5, (9, -14, 25, 0), 4.2, "unwritten", "The Unwritten Room", "waiting", "The Hett and Suffield lines stop before this floor. The church books of Hesse and Frisia that could open them have not been read yet. These frames are for the people still to be found.", "great", 6)
DOORS += [("a5", "E", -4.6, 2.0, 2.35, "unwritten5")]; TITLES += [("unwritten5", "S", 12.2, 3.8)]
FRAMES = dict(gallery=["gold"], gallery2=["black", "oak", "walnut"], gallery3=["walnut", "black", "oldgold"], gallery4=["oak", "walnut", "black"], scarlet=["gold", "oldgold"], craftsman=["oak", "walnut", "oldgold"], craftsman2=["walnut", "oak", "black"], farmhouse=["oak", "walnut", "oldgold"], farmhouse2=["oak", "oldgold", "walnut"],
 victorian=["gold", "walnutgold", "gold"], victorian2=["walnutgold", "gold", "oldgold"], parlour=["gold", "walnut", "walnutgold"], federal=["gold", "blackgold", "walnut"], georgian=["blackgold", "gold", "walnut"], georgian2=["gold", "blackgold", "oldgold"], hessian=["darkoak", "walnut", "oldgold"], tidewater=["blackgold", "walnut", "gold"],
 firstperiod=["ebony", "darkoak", "ebony"], firstperiod2=["darkoak", "ebony", "oldgold"], fachwerk=["darkoak", "ebony"], frisian=["ebony", "darkoak"], tudor=["darkoak", "ebony", "oldgold"], tudor2=["ebony", "darkoak", "oldgold"], rotunda=["gold", "gold", "blackgold"], library=["walnut", "gold", "black"], unwritten=["darkoak", "oldgold", "ebony"])
KIND = {k: i for i, k in enumerate("portrait,photo,snapshot,famous,group photo,house,gravestone,record,newspaper,document,memorial,drawing,picture,place,place today".split(","))}
SID = ["N", "E", "S", "W"]; OPP = dict(N="S", S="N", E="W", W="E")
def inner(r): x0, z0, x1, z1 = R[r]["c"]; return x0 + T, z0 + T, x1 - T, z1 - T
def face(r, s):
    x0, z0, x1, z1 = inner(r); return dict(N=((x0, z0), (1, 0), (0, 1), x1 - x0), E=((x1, z0), (0, 1), (-1, 0), z1 - z0), S=((x1, z1), (-1, 0), (0, -1), x1 - x0), W=((x0, z1), (0, -1), (1, 0), z1 - z0))[s]
def along(r, s, c): (px, pz), (dx, dz), _, _ = face(r, s); return (c - px) * dx if dx else (c - pz) * dz
for i, r in R.items():
    r.update(rect=inner(i), y=FLOOR * r["lv"], faces=[], hang=[], lamps=[], beyond=[], parts=[], doors=[])
    for s in SID: p, d, n, l = face(i, s); r["faces"].append(dict(side=s, p=p, d=d, n=n, len=l, h=r["h"], holes=[], keep=[]))
fc = lambda r, s: next(f for f in R[r]["faces"] if f["side"] == s)
for a, s, c, w, h, b in DOORS:
    for r, sd, o in ((a, s, b), (b, OPP[s], a)):
        if r not in R: continue
        u = along(r, sd, c); f = fc(r, sd); assert w / 2 < u < f["len"] - w / 2, (a, s, c, b, r, u, f["len"])
        f["holes"].append(dict(k="door", u0=u - w / 2, u1=u + w / 2, y0=0, y1=h, to=o)); f["keep"].append((u - w / 2 - .32, u + w / 2 + .32)); R[r]["beyond"].append(o)
    x0, z0, x1, z1 = R[a]["c"]; R[a]["doors"].append(dict(x=c if s in "NS" else (x0 if s == "W" else x1), z=c if s in "EW" else (z0 if s == "N" else z1), ax="x" if s in "NS" else "z", w=w, to=b))
for r, s, c, w, y, h in WIN:
    u = along(r, s, c); f = fc(r, s); assert .6 < u < f["len"] - .6, (r, s, c); f["holes"].append(dict(k="win", u0=u - w / 2, u1=u + w / 2, y0=y, y1=y + h, to=VIEW[r])); f["keep"].append((u - w / 2 - .42, u + w / 2 + .42)) if r[0] != "n" else None
for r, s, c, w in FIRES: u = along(r, s, c); f = fc(r, s); f["fire"] = dict(u=u, w=w); f["keep"].append((u - w / 2 - .25, u + w / 2 + .25))
for r, s, c, w in TITLES: u = along(r, s, c); f = fc(r, s); f["title"] = dict(u=u, w=w); f["keep"].append((u - w / 2 - .2, u + w / 2 + .2))
for r, s, c, w in CASES: u = along(r, s, c); f = fc(r, s); f.setdefault("cases", []).append(dict(u=u, w=w)); f["keep"].append((u - w / 2 - .2, u + w / 2 + .2))
for r, x0, z0, x1, z1, h in PARTS:
    L = math.hypot(x1 - x0, z1 - z0); d = ((x1 - x0) / L, (z1 - z0) / L); t = .15; R[r]["parts"].append(dict(a=(x0, z0), b=(x1, z1), t=t, h=h))
    for sg in (1, -1):
        dd = (d[0] * sg, d[1] * sg); n = (-dd[1], dd[0]); p = ((x0 if sg > 0 else x1) + n[0] * t, (z0 if sg > 0 else z1) + n[1] * t); R[r]["faces"].append(dict(side="P", p=p, d=dd, n=n, len=L, h=h, holes=[], keep=[(-1, .12), (L - .12, L + 1)]))
# ---- furniture, plants and period pieces: (model, corner or place, turn, scale, stop radius, height). Corners are NE, NW, SE, SW of the room.
KIT = dict(gallery=[("potted_plant_01", "NW", 0, 1.3), ("potted_plant_01", "NE", 90, 1.3), ("pachira_aquatica_01", "SE", 0, 1.5), ("pachira_aquatica_01", "SW", 40, 1.5)], gallery2=[("pachira_aquatica_01", "NW", 0, 1.4), ("potted_plant_02", "SE", 0, 1.2), ("side_table_01", "NE", 225, 1)], gallery3=[("potted_plant_01", "NE", 0, 1.3), ("potted_plant_02", "SW", 0, 1.2), ("mid_century_lounge_chair", "NW", 135, 1)], scarlet=[], gallery4=[("pachira_aquatica_01", "SE", 0, 1.4), ("potted_plant_02", "SW", 0, 1.2)],
 craftsman=[("potted_plant_02", "SE", 0, 1.2), ("@wwii", "NE", 225, 1), ("Rockingchair_01", "NW", 135, 1)], craftsman2=[("fern_02", "SW", 0, 1.3, .55), ("vintage_suitcase", "SE", 200, 1), ("potted_plant_01", "NE", 0, 1.2)], farmhouse=[("Rockingchair_01", "NE", 225, 1), ("@churn", "NW", 135, 1), ("potted_plant_02", "SE", 0, 1.2)], farmhouse2=[("Rockingchair_01", "SE", 315, 1), ("@feedsack", "SW", 45, 1), ("fern_02", "NE", 0, 1.3, .55)],
 victorian=[("vintage_grandfather_clock_01", "NE", 225, 1), ("fern_02", "SW", 0, 1.5, .75), ("ArmChair_01", "NW", 135, 1), ("@giltclock", "SE", 315, 1)], victorian2=[("ArmChair_01", "SW", 45, 1), ("fern_02", "NW", 0, 1.5, .75), ("@gown_black", "SE", 315, 1), ("potted_plant_01", "NE", 0, 1.4)], parlour=[("@spinning", "NE", 170, 1), ("fern_02", "NW", 0, 1.4, .75), ("ArmChair_01", "SE", 315, 1), ("vintage_grandfather_clock_01", "SW", 45, 1)], federal=[("@teaset", "SE", 315, 1), ("potted_plant_01", "NE", 0, 1.4), ("@gown_white", "SW", 45, 1), ("marble_bust_01", "NW", 135, 1, 1.05)],
 georgian=[("@continental", "NW", 135, 1), ("potted_plant_01", "NE", 0, 1.4), ("clock", "SW", 45, 1)], georgian2=[("@coat_1710", "SW", 45, 1), ("potted_plant_01", "NW", 0, 1.4), ("@powderhorn", "SE", 315, 1)], hessian=[("@spinning", "NW", 80, 1), ("GothicCommode_01", "NE", 225, 1), ("potted_plant_02", "SE", 0, 1.2)], tidewater=[("@teaset", "NW", 135, 1), ("potted_plant_02", "NE", 0, 1.2), ("@earthglobe", "SE", 315, 1), ("wooden_barrels_01", "SW", 0, 1)],
 firstperiod=[("treasure_chest", "NW", 135, 1), ("@pikeman", "NE", 225, 1), ("wooden_barrels_01", "SW", 0, 1)], firstperiod2=[("@spinning", "SW", 350, 1), ("treasure_chest", "SE", 315, 1), ("WoodenChair_01", "NW", 135, 1)], fachwerk=[("wooden_barrels_01", "NE", 0, 1), ("WoodenChair_01", "SE", 315, 1)], frisian=[("GothicCommode_01", "NE", 225, 1), ("@spinning", "SE", 260, 1), ("wooden_barrels_01", "SW", 0, 1)],
 tudor=[("GothicCabinet_01", "NW", 135, 1), ("@greenjug", "NE", 225, 1), ("@ironchest", "SW", 45, 1)], tudor2=[("GothicCabinet_01", "SW", 45, 1), ("treasure_chest", "SE", 315, 1.1), ("wooden_barrels_01", "NW", 0, 1)], library=[], rotunda=[("marble_bust_01", "NW", 135, 1, 1.05), ("marble_bust_01", "NE", 225, 1, 1.05), ("marble_bust_01", "SE", 315, 1, 1.05), ("marble_bust_01", "SW", 45, 1, 1.05)],
 court=[("@gown_brown", "NW", 135, 1)], armoury=[("@union", "NE", 225, 1), ("@confederate", "SE", 315, 1), ("@continental", "SW", 45, 1), ("@saddle", "NW", 135, 1)], kitchen=[("@spinning", "NW", 80, 1), ("wooden_barrels_01", "SE", 0, 1), ("@copperpot", "NE", 225, 1)], counting=[("treasure_chest", "NE", 225, 1), ("GothicCommode_01", "SW", 45, 1)], quiet=[("potted_plant_02", "NE", 0, 1.2)], ship=[("wooden_barrels_01", "NW", 0, 1), ("treasure_chest", "NE", 200, 1), ("wooden_barrels_01", "SE", 60, 1)], meeting=[("@chair17", "SE", 315, 1)],
 greathall=[("@armour", "NW", 135, 1), ("@armour", "NE", 225, 1), ("@halberds", "SW", 45, 1), ("GothicCabinet_01", "SE", 315, 1)], dig=[("wooden_barrels_01", "NW", 0, 1)], unwritten=[("WoodenChair_01", "NE", 225, 1)])
RAD = dict(**{"@gown_black": .85, "@gown_white": .88, "@gown_brown": .8, "@union": .78, "@confederate": .78, "@wwii": .8, "@continental": .75, "@coat_1710": .75, "@giltclock": .33, "@powderhorn": .33, "@earthglobe": .55, "@greenjug": .33, "@ironchest": .72}, vintage_grandfather_clock_01=.4, ArmChair_01=.55, wooden_barrels_01=.75, treasure_chest=.55, GothicCabinet_01=.7, GothicCommode_01=.6, ClassicConsole_01=.6, wooden_bookshelf_worn=.6, Rockingchair_01=.55, mid_century_lounge_chair=.55, Television_01=.45)
props = []
def outline(m, a, s):                                       # how far a thing reaches west, north, east, south of its middle
    import numpy as np; f = M / "source/npz" / (dict(spinning="spinning_wheel_01").get(m.strip("@"), m.strip("@")) + ".npz")
    if not f.exists(): return (.3,) * 4
    p = np.load(f)["p"]; c, i = math.cos(math.radians(a)), math.sin(math.radians(a)); x, z = (p[:, 0] * c + p[:, 2] * i) * s, (p[:, 2] * c - p[:, 0] * i) * s; return -x.min(), -z.min(), x.max(), z.max()
def put(r, m, x, z, a, s=1, y=0, rad=None):
    if m == "pachira_aquatica_01" and not y: y = .44; rad = rad or .42          # a tree indoors stands in a pot
    props.append(dict(room=r, m=m, x=round(x, 3), z=round(z, 3), a=a, s=s, y=y, r=RAD.get(m, .62 if m[0] == "@" else .36) if rad is None else rad))
clocks = []
for i, r in R.items():
    x0, z0, x1, z1 = r["rect"]
    for m, c, a, s, *y in KIT.get(r["style"], []):
        if m == "clock":                                    # a tall clock stands in the corner, its plain back to the wall
            clocks.append((i, x0 + .52, z1 - .52, 135)); fc(i, "S")["keep"].append((fc(i, "S")["len"] - 1.2, fc(i, "S")["len"] + 1)); fc(i, "W")["keep"].append((-1, 1.2)); continue
        o = .3 + max(.42, RAD.get(m, .62 if m[0] == "@" else .36)); px, pz = x1 - o if "E" in c else x0 + o, z1 - o if "S" in c else z0 + o; u = o + .5
        if m == "@armour" or m in ("@union", "@confederate", "@continental", "@wwii", "@pikeman", "@coat_1710", "@feedsack", "@jacket_wwi", "@saddle", "@ironchest", "@chair17", "@churn") or m.startswith("@gown"): u = o + .35
        if any(math.hypot(px - d["x"], pz - d["z"]) < d["w"] / 2 + .8 for q in R.values() if q["lv"] == r["lv"] for d in q["doors"]): continue
        w_, n_, e_, s_ = outline(m, (180 - a) % 360, s); q_ = max(0, px + e_ - x1 + .07 if "E" in c else x0 + .07 - px + w_, pz + s_ - z1 + .07 if "S" in c else z0 + .07 - pz + n_); px += -q_ if "E" in c else q_; pz += -q_ if "S" in c else q_; u += q_
        put(i, m, px, pz, (180 - a) % 360, s, y[0] if y else 0)   # KIT's angles count the other way round
        for sd in c: 
            f = fc(i, sd); o_ = [k for k in c if k != sd][0]; end = (sd, o_) in (("N", "E"), ("E", "S"), ("S", "W"), ("W", "N")); f["keep"].append((f["len"] - u, f["len"] + 1) if end else (-1, u))
def clear_wall(i, sd, a, b): u = sorted((along(i, sd, a), along(i, sd, b))); fc(i, sd)["keep"].append((u[0], u[1]))   # nothing hangs behind this
clear_wall("court2", "N", -21.3, -14.7); clear_wall("hall5", "W", 25.7, 27.5); clear_wall("meeting4", "N", 13.4, 15.8); clear_wall("ship4", "W", 11.1, 13.3); clear_wall("ship4", "E", 27.3, 29.5)
for i, r in R.items():
    if r["kind"] == "wing": x0, z0, x1, z1 = r["rect"]; cz = (z0 + z1) / 2; q = (-4.6 if cz < 0 else 4.6) + (1.9 if cz < 0 else -1.9); clear_wall(i, "E" if x0 < 0 else "W", q - .42, q + .42)          # behind the listening post
def free(f, m=.18):
    iv, u = [], m
    for a, b in sorted(f["keep"]):
        if a - u > .5: iv.append((u, a))
        u = max(u, b)
    if f["len"] - m - u > .5: iv.append((u, f["len"] - m))
    return iv
# ---- who hangs where
def quarter(n):
    while n > 7: n //= 2
    return n
def level(y): return 1 if y >= 1860 else 2 if y >= 1780 else 3 if y >= 1685 else 4 if y >= 1590 else 5
def died(p): m = re.search(r"(1[0-9]{3}|20[0-9]{2})\D*$", p["y"]); return int(m[1]) if m and re.search(r"1[0-9]{3}.*[-–]", p["y"]) else 0
def rank(q): return KIND.get(q[2], 12)
def score(p): return sum(max(0, 7 - rank(q)) for q in p["pics"][:8]) + len(p["life"]) / 700 + (6 if p["n"] and p["n"] < 64 else 0)
where = {}
for p in C["people"]:
    n, i = p["n"], p["id"]
    if i[0] == "k": where[i] = "cousins2"
    elif i[0] == "s": m = int(i[1:]); where[i] = "mark0" if m < 4 else "moore0" if bin(m)[3] == "0" else "denham0"
    elif i[0] == "r": f = p["fam"]["father"]; where[i] = "mother0" if f == 6 else "hett1" if f == 12 else "suffield1"
    elif n == 1: where[i] = "entrance"
    elif n < 8: where[i] = "father0" if n in (2, 4, 5) else "mother0"
    else: where[i] = f"{FAM[quarter(n)][0].lower()}{level(p['born'])}"
for lv in range(1, 6):                                      # the landing: lives that began in one century and ended in the next
    cut = 2100 - 100 * lv; c = [p for p in C["people"] if where[p["id"]] in R and R[where[p["id"]]]["lv"] == lv and R[where[p["id"]]]["kind"] == "wing" and p["n"] > 7 and p["born"] < cut <= died(p)]
    for p in sorted(c, key=lambda p: -score(p))[:9]: where[p["id"]] = f"n{lv - 1}"
    R[f"n{lv - 1}"]["text"] = f"Born before {cut}, died after it. They belong to both floors, so they hang on the stairs between."
hangs = {r: sorted([p for p in C["people"] if where[p["id"]] == r], key=lambda p: (p.get("group") or "", p["n"].bit_length(), p["n"], p["id"])) for r in R}
used, mains = {"M0074", "M0111", "M0100", "M0527"}, {}          # a phone screenshot, and second prints of the same portrait
for own in (True, False):
    for r in hangs:
        for p in hangs[r]:
            if p["id"] in mains: continue
            c = [q for q in p["pics"] if q[0] not in used and (KIND.get(q[2], 12) <= 9) == own and min(q[5], q[6]) > 90 and q[5] / q[6] < 4]
            if c: q = c[0] if rank(c[0]) < 5 else min(c, key=rank); mains[p["id"]] = q; used.add(q[0])
def fit(q, w, h):
    a = q[5] / q[6]; w = min(w, max(.2, q[5] / 260)); h = min(h, max(.2, q[6] / 260)); return (round(w, 3), round(w / a, 3)) if a > w / h else (round(h * a, 3), round(h, 3))
def units(r, nA, mE, rows, taken):
    ps = hangs[r]; A = {p["id"] for p in sorted(ps, key=lambda p: -score(p))[:nA]}; out, col = [], []; lift = 3.5 if r[0] == "n" and r[1:].isdigit() else 0
    def flush():
        if col:
            w = max(i["w"] for i in col); ys = {1: [1.55], 2: [2.05, 1.22], 3: [2.72, 2.0, 1.24]}[len(col)]
            for i, y in zip(col, ys): i["dy"] = y + lift; i["dx"] = 0
            out.append((w + .1, list(col))); col.clear()
    for p in ps:
        q = mains.get(p["id"])
        if p["id"] in A:
            flush(); w, h = fit(q, 1.15, 1.02) if q else (.62, .82); it = [dict(t="pic" if q else "sheet", p=p["id"], q=q and q[0], w=w, h=h, dx=0, dy=1.66 + lift, big=1)]; W_ = w + .16
            ev = [x for x in p["pics"] if x[0] not in used and x[0] not in taken and min(x[5], x[6]) > 90 and x[5] / x[6] < 4][:mE]
            for j in range(0, len(ev), 2):
                two = ev[j:j + 2]; s = [fit(x, .5, .44 if len(two) == 2 else .6) for x in two]; cw = max(a for a, _ in s) + .1
                for x, (a, b), y in zip(two, s, (2.0, 1.27) if len(two) == 2 else (1.62,)): taken.add(x[0]); it.append(dict(t="pic", p=p["id"], q=x[0], w=a, h=b, dx=W_ + .1 + cw / 2, dy=y + lift))
                W_ += .1 + cw
            for i in it: i["dx"] = i["dx"] - W_ / 2 + (w + .16) / 2 if i.get("big") else i["dx"] - W_ / 2
            out.append((W_ + .16, it))
        else:
            w, h = fit(q, .5, .5) if q else (.37, .48); col.append(dict(t="pic" if q else "sheet", p=p["id"], q=q and q[0], w=w, h=h))
            if len(col) == rows: flush()
    flush(); return out
def walls(r): return [(f, a, b) for f in R[r]["faces"] if not (R[r]["kind"] == "stair" and f["side"] != "N") for a, b in (free(f) if R[r]["kind"] != "stair" else [(.4, f["len"] - .4)])]
def pack1(r, us, cap):
    out, i = [], 0
    for f, a, b in walls(r):
        x, line = 0, []
        while i < len(us) and x + us[i][0] <= b - a and (not line or x + us[i][0] / 2 <= (b - a) * cap): line.append(us[i]); x += us[i][0]; i += 1
        if line: out.append((f, a, b, line, x))
    return out if i == len(us) else None
def place(r, sol):
    for f, a, b, line, x in sol:
        gap = min(.9, (b - a - x) / (len(line) + 1)); u = a + (b - a - x - gap * (len(line) - 1)) / 2; fi = R[r]["faces"].index(f); up = 3.5 if R[r]["kind"] == "stair" else 0
        for w, it in line:
            c = u + w / 2; st = FRAMES.get(R[r]["style"], ["darkoak", "walnut", "oldgold"])
            for i in it:
                h = zlib.crc32(str(i["p"]).encode()); X, Z = (f["p"][k] + f["d"][k] * (c + i["dx"]) for k in (0, 1))
                R[r]["hang"].append(dict(id=len(R[r]["hang"]), t=i["t"], p=i["p"], q=i["q"], w=i["w"], h=i["h"], x=round(X, 3), y=round(i["dy"], 3), z=round(Z, 3), n=f["n"], f=fi, u=round(c + i["dx"], 3), big=i.get("big", 0), st=st[h % len(st)]))
            R[r]["lamps"].append(dict(x=round(f["p"][0] + f["d"][0] * c + f["n"][0] * 1.25, 3), z=round(f["p"][1] + f["d"][1] * c + f["n"][1] * 1.25, 3), n=f["n"], w=round(w, 2), up=up)); u += w + gap
BILLIE = json.load(open(M / "source/stories/more_billie.json", encoding="utf-8")) if (M / "source/stories/more_billie.json").exists() else []          # stories of the Moores and Denhams hang in their own museum
def catalogue():                                            # The Tin Man's catalogue: the story sheet and both pages side by side
    q = {x[0]: x for x in PEOPLE["s3"]["pics"]}; a, b = q.get("X0047"), q.get("X0048")
    if not a or not b: return []
    used.update((a[0], b[0])); (w1, h1), (w2, h2) = fit(a, .82, 1.16), fit(b, 1.62, 1.0); G = .24; W = .62 + w1 + w2 + 2 * G; x = -W / 2; o = []
    for k, w, h in (("s", .62, .84), (a, w1, h1), (b, w2, h2)): o.append(dict(t="story", p="billie-10", q=None, w=w, h=h, dx=round(x + w / 2, 3), dy=1.72) if k == "s" else dict(t="pic", p="s3", q=k[0], w=w, h=h, dx=round(x + w / 2, 3), dy=1.72, big=1)); x += w + G
    return [(W + .2, o)]
def hang(r, make):
    have = sum(b - a for _, a, b in walls(r))
    for args in make:
        tk = set(); us = units(r, *args, tk) + [(.76, [dict(t="story", p=q["id"], q=None, w=.62, h=.84, dx=0, dy=1.6)]) for q in BILLIE if where[q["who"][0]] == r and q["id"] != "billie-10"] + (CAT if r == "mark0" else []) if args[0] is not None else args[1]; tot = sum(u[0] for u in us)
        for k in range(24):
            sol = pack1(r, us, min(1, tot / have + .02 + k * .025)) if tot <= have else None
            if sol: used.update(tk); place(r, sol); return args[:3] if args[0] is not None else (len(us),), tot / have
    raise SystemExit(f"{r}: does not fit ({tot:.0f} m into {have:.0f} m)")
rep = []; CAT = catalogue()
for r in R:
    if not hangs[r] or r == "entrance": continue
    n = len(hangs[r]); a, fl = hang(r, [(min(n, 46), e, 2) for e in (12, 10, 8, 6, 5, 4, 3, 2)] + [(int(min(n, 46) * k), e, 2) for k in (.8, .65, .5, .35, .2) for e in (8, 4, 2, 1)] + [(int(n * k), 1, 3) for k in (.1, 0)]); rep.append((r, n, len(R[r]["hang"]), a, round(fl, 2)))
# the first person of the tree, first thing on the back of the welcome wall, facing the tree
f = next(f for f in R["entrance"]["faces"] if f["side"] == "P" and f["n"][1] < 0); p = PEOPLE["p1"]; q = p["pics"][0]; used.update(x[0] for x in p["pics"]); w, h = fit(q, 1.0, 1.25); ln = [(w + .16, [dict(t="pic", p="p1", q=q[0], w=w, h=h, dx=0, dy=1.72, big=1)])] + [(s[0] + .16, [dict(t="pic", p="p1", q=x[0], w=s[0], h=s[1], dx=0, dy=1.62)]) for x in p["pics"][1:5] for s in [fit(x, .8, .8)]]
place("entrance", [(f, .15, f["len"] - .15, ln[:4], sum(x[0] for x in ln[:4]))])
# stories: a framed broadside each, in the room of their kind
extra = []
for g in sorted((M / "source/stories").glob("*.json")) if (M / "source/stories").exists() else []:
    try: extra += json.load(open(g, encoding="utf-8"))
    except Exception as e: print("skipped", g.name, e)
S = [dict(id=s["id"], th=s["th"], t=s["t"]) for s in C["stories"]] + [dict(id=s["id"], th=s["theme"], t=s["title"]) for s in extra]
TH = {"War": "arms2", "Trials and trouble": "court2", "Work and home": "kitchen3", "Wills and belongings": "count3", "Slavery": "quiet3", "Journeys": "ship4", "Church and faith": "meeting4", "Love and family": "reading1", "Famous names": "hall5"}
if extra: C["stories2"] = extra
seen = set()
for th, r in TH.items():
    ss = [s for s in S if s["th"] == th and not s["id"].startswith("billie")]; big = []
    for w, h, rows in ((.62, .84, 1), (.5, .64, 2), (.42, .54, 2), (.36, .44, 3)):
        us = []
        for i in range(0, len(ss), rows): g = ss[i:i + rows]; ys = {1: [1.42 if r == "ship4" else 1.6], 2: [2.0, 1.2], 3: [2.3, 1.72, 1.14]}[rows]; us.append((w + .14, [dict(t="story", p=s["id"], q=None, w=w, h=h, dx=0, dy=y) for s, y in zip(g, ys)]))
        if r in ("reading1", "hall5"): us = [(1.16, [dict(t="board", p=k, q=t, w=1.0, h=1.3, dx=0, dy=1.68, big=1)]) for k, t in ((("wrong", "What we got wrong"),) if r == "reading1" else (("famous", "Pharaohs, King David and Charlemagne"), ("famous", "Famous people they met")))] + us
        if sum(u[0] for u in us) < sum(b - a for _, a, b in walls(r)) * .96:
            try: a, fl = hang(r, [(None, us)]); rep.append((r, len(ss), len(R[r]["hang"]), (rows,), round(fl, 2))); break
            except SystemExit: pass
    else: raise SystemExit(f"stories do not fit in {r}: {len(ss)}")
# the frames nobody has earned yet
place("unwritten5", [(f, a, b, us, sum(u[0] for u in us)) for f, a, b in walls("unwritten5") for us in [[(.9, [dict(t="blank", p="blank", q=None, w=w, h=h, dx=0, dy=1.62)]) for w, h in ((.5, .64), (.62, .8), (.46, .46), (.56, .72), (.4, .52), (.6, .5))[: max(1, int((b - a) // 1.3))]]]])
for r in R.values():
    for f in r["faces"]:
        if "title" in f: t = f["title"]; r["lamps"] += [dict(x=round(f["p"][0] + f["d"][0] * (t["u"] + k) + f["n"][0] * 1.4, 3), z=round(f["p"][1] + f["d"][1] * (t["u"] + k) + f["n"][1] * 1.4, 3), n=f["n"], w=1.6, up=0) for k in (-.9, .9)]
place("a6", [(f, a, b, [(w + .5, [dict(t="future", p="future", q=q, w=w, h=1.25, dx=0, dy=1.75, big=1)])], w + .5) for (f, a, b), q in zip([(f, a, b) for k in "WSE" for f in [fc("a6", k)] for a, b in ((.8, f["len"] / 2), (f["len"] / 2, f["len"] - .8))], [d[0] for d in DIG]) for w in [2.3]])
# ---- benches, listening posts, hanging lights, set pieces
bench, voices, hung = [], [], []
BK = dict(gallery="leather", craftsman="slat", farmhouse="slat", victorian="velvet", parlour="velvet", federal="silk", georgian="silk", hessian="oak", tidewater="silk", rotunda="leather", library="leather", unwritten="oak")
for i, r in R.items():
    x0, z0, x1, z1 = r["rect"]; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; k = BK.get(re.sub(r"\d$", "", r["style"]), "oak")
    if r["kind"] == "wing":
        ps = r["parts"]; fx = next((f for f in r["faces"] if "fire" in f), None); w = x1 - x0
        if not ps: bench.append((i, cx, cz, 90, 1.8, k)) if i != "father0" else None
        elif len(ps) == 1: bench += [(i, (ps[0]["a"][0] + (x0 if s < 0 else x1)) / 2, cz, 90, 1.7, k) for s in (-1, 1)]
        else: bench += [(i, cx, cz + s * 3, 90, 1.7, k) for s in (-1, 1)] + [(i, (ps[0]["a"][0] + x0) / 2, cz, 90, 1.7, k), (i, (ps[1]["a"][0] + x1) / 2, cz, 90, 1.7, k)]
        e = "W" if x0 < 0 else "E"; dz = -4.6 if cz < 0 else 4.6; voices.append((i, (x1 - 1.0 if x0 < 0 else x0 + 1.0), dz + (1.9 if cz < 0 else -1.9)))
bench += [("entrance", -6, 11.6, 0, 1.8, "leather"), ("entrance", 6, 11.6, 0, 1.8, "leather"), ("reading1", 0, 21, 0, 1.9, "leather"), ("cousins2", 0, 18, 0, 1.9, "leather"), ("court2", -18, 20.2, 180, 2.4, "oak"), ("court2", -18, 21.6, 180, 2.4, "oak"), ("arms2", 17.5, 24.0, 0, 1.9, "oak"), ("kitchen3", -3.6, 18.6, 180, 1.9, "oak"), ("count3", -17, 24, 0, 1.8, "oak"), ("quiet3", 15, 23.5, 0, 2.2, "oak"), ("quiet3", 15, 25.6, 0, 2.2, "oak"), ("ship4", -3.2, 21, 90, 1.8, "oak"), ("ship4", 3.2, 26, 90, 1.8, "oak"), ("hall5", 0, 14.6, 0, 2.2, "oak"), ("unwritten5", 17, -7, 90, 1.9, "oak"), ("garden", -23.4, 7.2, 45, 1.7, "park"), ("garden", -14.6, 7.2, -45, 1.7, "park"), ("garden", -23.4, 15.8, 135, 1.7, "park"), ("garden", -14.6, 15.8, -135, 1.7, "park")]
bench += [("meeting4", x, z, 180, 3.0, "pew") for z in (19.6, 21.0, 22.4, 23.8) for x in (12.2, 17.2)]
bench += [(f"n{l}", x, -19.3, 180, 1.6, "oak", 3.5) for l in range(6) for x in (-6.4, 6.4)] + [(f"n{l}", x, -18.9, 180, 1.8, "oak", 0) for l in range(7) for x in (-5.4, 5.4)]
bench += [("mark0", -3.4, 53.5, 90, 1.8, "velvet"), ("mark0", 3.4, 53.5, 90, 1.8, "velvet"), ("moore0", -15, 53.5, 90, 1.8, "slat"), ("denham0", 16, 53.5, 90, 1.8, "slat"), ("street", -6.6, 46.15, 180, 2.0, "stone"), ("street", 6.6, 46.15, 180, 2.0, "stone"), ("street", -8.7, 24.2, 0, 2.2, "stone"), ("street", 8.7, 24.2, 0, 2.2, "stone")]
voices += [("mark0", 2.3, 48.9), ("moore0", -9.4, 57.4), ("denham0", 9.4, 57.4), ("entrance", 4.2, 17.2), ("reading1", 3.4, 24.2), ("cousins2", 3.6, 24.4), ("court2", -24.4, 25.8), ("arms2", 23.6, 24.4), ("kitchen3", 6.2, 14.6), ("count3", -22.6, 20.8), ("quiet3", 18.8, 25.8), ("ship4", 2.6, 31.4), ("meeting4", 20.8, 25.6), ("hall5", 3.2, 29.6), ("unwritten5", 14.4, -1.6), ("garden", -20.05, 17.6)] + [(f"a{l}", -5.9, 7.6) for l in range(7)]
hung += [(f"{f}{l}", m, y) for l, m, y in ((2, "Chandelier_03", 2.7), (3, "Chandelier_01", 2.45), (5, "Chandelier_02", 2.8)) for f in ("horton", "sutton", "hett", "suffield") if f"{f}{l}" in R]
hung = [dict(room=r, m=m, x=x, z=(R[r]["rect"][1] + R[r]["rect"][3]) / 2, y=y) for r, m, y in hung for x in ([(R[r]["rect"][0] + R[r]["rect"][2]) / 2] if len(R[r]["parts"]) != 1 else [(R[r]["parts"][0]["a"][0] + e) / 2 for e in (R[r]["rect"][0], R[r]["rect"][2])])] + [dict(room="court2", m="Chandelier_01", x=-18, z=23, y=2.7), dict(room="hall5", m="Chandelier_02", x=0, z=17, y=3.6), dict(room="hall5", m="Chandelier_02", x=0, z=25, y=3.6), dict(room="meeting4", m="lantern_chandelier_01", x=14.6, z=22, y=3.4), dict(room="count3", m="lantern_chandelier_01", x=-17, z=24, y=2.4)]
for a in [("reading1", "wooden_table_02", 0, 15.2, 0, 1.0, 0, .8), ("reading1", "vintage_oil_lamp", -.38, 15.2, 0, .8, .8, 0), ("reading1", "book_encyclopedia_set_01", .28, 15.3, 160, .8, .8, 0), ("reading1", "WoodenChair_01", 0, 16.3, 180, 1, 0, .35), ("reading1", "ArmChair_01", -6.6, 17.7, 90, 1, 0, .55), ("reading1", "ArmChair_01", 6.6, 17.7, -90, 1, 0, .55), ("reading1", "potted_plant_01", -6.7, 19.2, 0, 1.4, 0, .36), ("reading1", "potted_plant_01", 6.7, 19.2, 0, 1.4, 0, .36), ("reading1", "chess_set", 4.6, 14.6, 20, .8, .606, 0), ("reading1", "side_table_01", 4.6, 14.6, 0, 1.1, 0, .4),
 ("kitchen3", "wooden_table_02", 0, 15.0, 90, 1.0, 0, .75), ("kitchen3", "wooden_table_02", 0, 16.13, 90, 1.0, 0, .75), ("kitchen3", "brass_goblets", 0, 16.2, 0, 1, .8, 0), ("kitchen3", "wooden_candlestick", 0, 15.1, 0, 1.2, .8, 0), ("count3", "WoodenTable_01", -17, 26.4, 0, 1.35, 0, 1.1), ("count3", "wooden_candlestick", -17.3, 26.4, 0, 1.2, .741, 0), ("count3", "seadogs_compass", -16.6, 26.4, 0, 1.5, .741, 0), ("arms2", "@cannon", 17.5, 30.4, 90, 1, 0, 1.2), ("ship4", "@shipmodel", 0, 16, 90, .84, 0, .7), ("court2", "WoodenChair_01", -24.6, 28.4, 135, 1, 0, .35), ("hall5", "WoodenTable_01", -4.6, 22, 0, 1.3, 0, 1.0), ("hall5", "brass_goblets", -4.6, 22, 0, 1, .714, 0), ("hall5", "@shield", -8.2, 26.6, 90, 1, 0, 0), ("mother0", "sofa_02", 17, -12.6, 0, 1, 0, .9), ("father0", "Sofa_01", -17, -5.6, 180, 1, 0, .9)] + [("garden", m, -19 + x, 11.5 + z, a, s, 0, r) for m, x, z, a, s, r in (("tree_small_02", -7.2, -8.2, 0, 1.2, .4), ("tree_small_02", 6.8, 7.9, 130, 1.1, .4), ("shrub_02", -7.6, 8, 0, 1, .6), ("shrub_02", 7.4, -8, 0, 1.3, .6), ("shrub_02", -7.3, 2.3, 70, .8, .6), ("shrub_02", 7.3, 2.2, 160, .9, .6), ("shrub_02", 7.3, -2.3, 250, .9, .6), ("shrub_02", -7.3, -2.2, 310, .8, .6), ("street_lamp_01", -5.45, -3.2, 0, 1, .3), ("street_lamp_01", 5.45, 3.2, 180, 1, .3), ("horse_statue_01", 0, 9.6, 180, 1, .7, ))]: put(a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7])
benches = [dict(room=r, x=round(x, 3), z=round(z, 3), a=a, len=l, kind=k, y=y[0] if y else 0) for r, x, z, a, l, k, *y in bench]; voices = [dict(room=r, x=round(x, 3), z=round(z, 3)) for r, x, z in voices]
LIFT = dict(x=6.7, z=6.7, s=1.9, stops=[0, 1, 2]); STAIR = dict(x0=-3, x1=3, xa=-.3, xb=.3, z0=-12, z1=-17.8, rise=FLOOR / 2); WELL = 4.2
# ---- things to work with your hands, set where the floor is emptiest: never in front of a door, with room to walk all round
import sys; sys.path.insert(0, str(M / "tools")); from exhibits import BOX; from pieces import PIECES; from pieces import sizes as _sz; PS = _sz(); bx = lambda e: (PS[e["m"]]["w"], PS[e["m"]]["dp"]) if e["k"] == "piece" else BOX[e["k"]]
WANT = dict(entrance=["guest", "globe"], a0=["fan", "quiz", "planter"], father0=["tv", "book", "vitrine"], mother0=["gramophone", "book"], mark0=["hive", "book", "tv", "@billie"], moore0=["train"], denham0=["book", "gramophone"],
 a1=["globe", "quiz", "phone"], horton1=["phone", "book"], sutton1=["vitrine", "book"], hett1=["gramophone", "book"], suffield1=["book", "phone"], reading1=["globe"], a2=["piano", "lantern", "telegraph"], horton2=["telegraph", "book"], sutton2=["book", "vitrine"], hett2=["cradle", "book"], suffield2=["piano", "book"], cousins2=["quiz", "vitrine"], court2=["book"], arms2=["telegraph"],
 a3=["press", "globe"], horton3=["book"], sutton3=["piano", "book"], hett3=["wheel", "book"], suffield3=["book", "vitrine"], kitchen3=["wheel", "cradle"], count3=["press"], a4=["helm", "press", "wheel"], ship4=["helm"], horton4=["book", "cradle"], sutton4=["book", "wheel"], hett4=["book"], suffield4=["book", "vitrine"], meeting4=["book"], a5=["piano", "globe", "book"], horton5=["book", "vitrine"], sutton5=["book", "cradle"], hall5=["piano", "vitrine"], unwritten5=["press"])
SHOW = {0: [("Camera_01", 1), ("chess_set", .7)], 1: [("Camera_01", 1), ("vintage_oil_lamp", .8), ("book_encyclopedia_set_01", .7)], 2: [("vintage_oil_lamp", .8), ("tea_set_01", .8), ("chess_set", .7)], 3: [("tea_set_01", .8), ("wooden_candlestick", 1), ("seadogs_compass", 1.3)], 4: [("seadogs_compass", 1.3), ("brass_goblets", .9), ("wooden_candlestick", 1)], 5: [("brass_goblets", .9), ("seadogs_compass", 1.3), ("wooden_candlestick", 1)]}
# furniture groups for the middle of a room, each on its own carpet: model, across, forward, turn, scale, height, radius
SETS = dict(lounge=((1.75, 1.0), [("mid_century_lounge_chair", -1.05, 0, 62, 1, 0, .5), ("mid_century_lounge_chair", 1.05, 0, -62, 1, 0, .5), ("side_table_01", 0, -.15, 0, 1, 0, .3), ("chess_set", 0, -.15, 20, .62, .55, 0)]),
 porch=((1.35, .85), [("Rockingchair_01", -.85, 0, 35, 1, 0, .42), ("Rockingchair_01", .85, 0, -35, 1, 0, .42), ("side_table_01", 0, -.1, 0, .92, 0, .28), ("vintage_oil_lamp", 0, -.1, 0, .62, .5, 0)]),
 salon=((1.75, 1.5), [("Sofa_01", 0, -1.05, 0, 1.1, 0, .6), ("ArmChair_01", -1.3, .2, 90, 1, 0, .45), ("ArmChair_01", 1.3, .2, -90, 1, 0, .45), ("WoodenTable_01", 0, .15, 0, .62, 0, .45), ("tea_set_01", 0, .15, 0, .8, .34, 0)]),
 circle=((1.25, 1.15), [("WoodenChair_01", -.9, -.4, 60, 1.0, 0, .24), ("WoodenChair_01", .9, -.4, -60, 1.0, 0, .24), ("WoodenChair_01", 0, .92, 178, 1.0, 0, .24), ("WoodenTable_01", 0, 0, 0, .62, 0, .45), ("tea_set_01", 0, 0, 0, .8, .34, 0)]),
 table=((.85, .95), [("wooden_table_02", 0, 0, 0, .98, 0, .5), ("WoodenChair_01", -.32, -.58, 4, 1.0, 0, .24), ("WoodenChair_01", .34, -.58, -7, 1.0, 0, .24), ("WoodenChair_01", -.3, .58, 176, 1.0, 0, .24), ("WoodenChair_01", .33, .58, 188, 1.0, 0, .24), ("tea_set_01", 0, .02, 8, .62, .784, 0)]),
 board=((.85, .95), [("wooden_table_02", 0, 0, 0, .98, 0, .5), ("WoodenChair_01", -.33, -.58, -6, 1.0, 0, .24), ("WoodenChair_01", .32, -.58, 5, 1.0, 0, .24), ("WoodenChair_01", 0, .58, 178, 1.0, 0, .24), ("brass_goblets", .2, .05, 30, .7, .784, 0), ("wooden_candlestick", -.32, .02, 0, 1.2, .784, 0)]))
GROUP = dict(father0=["lounge"], mother0=["lounge"], moore0=["porch"], denham0=["porch", "lounge"], horton1=["porch"], sutton1=["porch"], hett1=["porch"], suffield1=["porch", "lounge"], horton2=["salon", "table"], sutton2=["salon", "table"], hett2=["salon", "table"], suffield2=["salon", "salon", "table"], cousins2=["salon"], court2=[], arms2=[], horton3=["circle", "table"], sutton3=["table", "circle"], hett3=["table", "board"], suffield3=["table", "circle"], count3=["board"], quiet3=["board"], kitchen3=["board"],
 horton4=["board", "board"], sutton4=["board", "table"], hett4=["board"], suffield4=["board", "board"], horton5=["board", "board"], sutton5=["board", "board"], hall5=["board"], unwritten5=["board"])
BOX = {**BOX, **{k: v[0] for k, v in SETS.items()}, "tv": (.95, 1.5)};          # a television is set out together with the seat in front of it
carpets = []; SEEN = [(i, k) for i in {**WANT, **GROUP} for k in WANT.get(i, []) + GROUP.get(i, [])]; WANT = {i: WANT.get(i, []) + GROUP.get(i, []) for i in {**WANT, **GROUP}}
def SIZE_(m): import gzip, struct; d = gzip.open(M / f"assets/models/{m}.bin.gz").read(); n = struct.unpack("<I", d[:4])[0]; return json.loads(d[4:4 + n])["size"]
exhibits, left = [dict(id=f"{i}_clockc", room=i, k="clock", x=round(x, 3), z=round(z, 3), a=a) for i, x, z, a in clocks + [("a3", 8.15, 8.15, 225)]], []
for n, p in enumerate(props):                               # corner pieces that carry a card can be looked at closely too
    if p["m"][1:] in PIECES: exhibits.append(dict(id=f"{p['room']}_c{n}", room=p["room"], k="piece", m=p["m"][1:], x=p["x"], z=p["z"], a=p["a"]))
TIMES = {'father0': ['recordplayer'], 'mother0': ['jukebox'], 'moore0': ['milkcan'], 'denham0': ['radio'], 'a1': ['hornplayer', 'raillamp'], 'n1': ['kodak', 'milkcan'], 'horton1': ['jacket_wwi', 'raillamp'], 'sutton1': ['radio', 'phone30'], 'hett1': ['singer', 'washboard'], 'suffield1': ['stove', 'kodak'], 'reading1': ['typewriter', 'peacocklamp'], 'a2': ['conestoga', 'saddle'], 'n2': ['windsor', 'mantelclock'], 'horton2': ['violin'], 'sutton2': ['pocketwatch', 'doll'], 'hett2': ['rockinghorse', 'grinder'], 'suffield2': ['morsekey', 'mantelclock'], 'cousins2': ['pocketwatch', 'violin'], 'court2': ['giltclock'], 'arms2': ['springfield'], 'a3': ['starglobe', 'jarrose', 'jarsorrel'], 'n3': ['quill'], 'horton3': ['quill'], 'sutton3': ['delftbowl'], 'hett3': ['chalice'], 'suffield3': ['sextant', 'delftbowl'], 'kitchen3': ['jarrose'], 'count3': ['sextant', 'quill'], 'quiet3': ['windsor'], 'a4': ['anchor', 'damloper'], 'n4': ['chair17', 'hourglass'], 'horton4': ['jarsorrel'], 'sutton4': ['hourglass', 'copperpot'], 'hett4': ['copperpot'], 'suffield4': ['damloper'], 'ship4': ['jarsorrel'], 'meeting4': ['hourglass'], 'a5': ['ironchest', 'greenjug'], 'n5': ['sundial', 'astrolabe'], 'horton5': ['crossbow'], 'sutton5': ['astrolabe', 'sundial'], 'hall5': ['crossbow', 'greenjug'], 'unwritten5': ['sundial'], 'a6': ['nasalhelm', 'saxonsword']}
for i, ks in TIMES.items(): WANT[i] = WANT.get(i, []) + ["@" + k for k in ks]
MORE = dict(mark0=["skep"], moore0=["locomotive", "switchlamp"], denham0=["schooldesk", "accordion"], father0=["toytrain"], a1=["oldbike", "tillbrass"], n1=["barberchair", "fieldglass"], horton1=["ballbat", "toolchest"], sutton1=["schooldesk"], hett1=["accordion"], suffield1=["microscope"], reading1=["spectacles"],
 a2=["tophat", "highwheel"], n2=["wattengine", "highchair"], horton2=["smithy"], sutton2=["rocker"], hett2=["dowrychest", "kicksled"], cousins2=["irishcottage", "harrisonchair"], court2=["judgebench"], arms2=["closedhelm"], a3=["telescope", "chairlouis"], n3=["armillary"], horton3=["clearing"], hett3=["tablecentre"], suffield3=["typecase"], count3=["mortar"], kitchen3=["mortar", "bucket"],
 ship4=["pinnace", "trunkdome", "crate"], meeting4=["benchfoot", "benchfoot"], hett4=["tablefolk"], a4=["skep"], a5=["plough"], n5=["wheelbarrow"], horton5=["tablefolk"], sutton5=["tablefolk"])
_mr = json.load(open(M / "source/pieces/more_rooms.json", encoding="utf-8")); SWAP = _mr.pop("_swap")["WoodenChair_01"]; PLAIN = {"@" + k: v for k, v in _mr.items() if v["plain"]}      # furniture of the time, without a card
for i, ks in MORE.items(): WANT[i] = WANT.get(i, []) + ["@" + k for k in ks]

BOX.update({"@" + k: (v["w"], v["dp"]) for k, v in PS.items()}); BOX.update({k: (max(map(abs, v["x"])), max(map(abs, v["z"]))) for k, v in PLAIN.items()})
for i, ks in WANT.items():
    if i not in R: continue
    r = R[i]; x0, z0, x1, z1 = r["rect"]; lv = r["lv"]; at = r["kind"] == "atrium"; big = i in ("ship4", "hett4", "kitchen3", "count3", "meeting4", "court2", "arms2", "reading1", "cousins2", "hall5", "horton1", "sutton1", "hett1", "unwritten5")
    def boxes():
        o = [(x, z, 0, .4, .4) for x, z in ROT if i == "mark0"] + [(p["x"], p["z"], 0, p["r"], p["r"]) for p in props if p["room"] == i and p["r"]] + [(v["x"], v["z"], 0, .3, .3) for v in voices if v["room"] == i] + [(b["x"], b["z"], b["a"], b["len"] / 2, .3) for b in benches if b["room"] == i] + [(e["x"], e["z"], e["a"], *bx(e)) for e in exhibits if e["room"] == i]
        o += [((p["a"][0] + p["b"][0]) / 2, (p["a"][1] + p["b"][1]) / 2, 90 if p["a"][0] == p["b"][0] else 0, math.hypot(p["a"][0] - p["b"][0], p["a"][1] - p["b"][1]) / 2 + .1, .6) for p in r["parts"]]
        for q in R.values():
            if q["lv"] == lv:
                for d in q["doors"]:
                    if q["id"] == i or d["to"] == i: o.append((d["x"], d["z"], 0, *((d["w"] / 2, 2.0) if d["ax"] == "x" else (2.0, d["w"] / 2))))
        for f in r["faces"]:                                # keep the view of the room's sign open
            if "title" in f: u = f["title"]["u"]; w_ = f["title"]["w"] / 2; o.append((f["p"][0] + f["d"][0] * u + f["n"][0] * 1.3, f["p"][1] + f["d"][1] * u + f["n"][1] * 1.3, 0, *((w_, 1.3) if f["n"][0] == 0 else (1.3, w_))))
        if at:                                              # and the coloured lines on the floor
            for sx in (-1, 1):
                for sz in (-1, 1):
                    x_ = (WELL + .3) * .72 * sx; pt = [(x_, math.sqrt((WELL + .3) ** 2 - x_ * x_) * sz), (6.3 * sx, 4.6 * sz), (8.75 * sx, 4.6 * sz)] if lv else [(2.2 * sx, -1.2), (5.2 * sx, -4.6), (8.75 * sx, -4.6)]
                    for (a0, b0), (a1, b1) in zip(pt, pt[1:]): o += [(a0 + (a1 - a0) * t / 6, b0 + (b1 - b0) * t / 6, 0, .1 - .6, .1 - .6) for t in range(7)]
        if i[0] == "n" and i[1:].isdigit(): o.append((0, -15.2, 0, 3.7, 4.6))          # the stairs and the way onto them
        if at and lv < 3: o.append((LIFT["x"], LIFT["z"] - .6, 0, 1.1, 1.9))
        for f in r["faces"]:
            if "fire" in f: u = f["fire"]["u"]; o.append((f["p"][0] + f["d"][0] * u + f["n"][0] * .6, f["p"][1] + f["d"][1] * u + f["n"][1] * .6, 0, 1.2, 1.2))
        if i == "garden": o.append(((x0 + x1) / 2, (z0 + z1) / 2, 0, 2.6, 2.6))          # its middle
        if i == "reading1": o += [(s_ * 8.0, c, 90, 2.0, 1.1) for s_ in (-1, 1) for c in (13.2, 22.2)]
        return o
    def ext(a, hu, hv): return (hu, hv) if a % 180 == 0 else (hv, hu) if a % 90 == 0 else (math.hypot(hu, hv),) * 2
    for n, k in enumerate(ks):
        hu, hv = BOX[k]; ob = [(x, z, *ext(a, u, v)) for x, z, a, u, v in boxes()]; best = None
        for pad, wall in ((.95, 1.25), (.8, 1.05), (.68, .95)):
            for a in ((45, 135, 225, 315) if at else (0, 90, 180, 270)):
                eu, ev = ext(a, hu, hv) if not at else (max(hu, hv) * .9,) * 2; X = x0 + wall + eu
                while X <= x1 - wall - eu + 1e-6:
                    Z = z0 + wall + ev
                    while Z <= z1 - wall - ev + 1e-6:
                        g = min([max(abs(X - x) - eu - u, abs(Z - z) - ev - v) for x, z, u, v in ob] + [9]); w = math.hypot(X, Z) - WELL - math.hypot(eu, ev) * .75 if at else 9
                        if g >= pad and w >= .7:
                            fx, fz = X + math.sin(math.radians(a)) * (hv + .8), Z + math.cos(math.radians(a)) * (hv + .8); inn = -math.hypot(fx - (x0 + x1) / 2, fz - (z0 + z1) / 2); sc = min(g, 2.2) + .1 * inn - .12 * math.hypot(X - (x0 + x1) / 2, Z - (z0 + z1) / 2) * (0 if at else 1) + (0 if min(x1 - X, X - x0, z1 - Z, Z - z0) > 2 or at else -.3)
                            if best is None or sc > best[0]: best = (sc, X, Z, a)
                        Z += .25
                    X += .25
            if best: break
        if best and k in SETS:
            q = math.radians(best[3]); X, Z = best[1], best[2]
            for m, u, v, a, s, y, rad in SETS[k][1]: put(i, m, X + math.cos(q) * u + math.sin(q) * v, Z - math.sin(q) * u + math.cos(q) * v, (best[3] + a) % 360, s, y, rad)
            if lv < 5: carpets.append(dict(room=i, x=round(X, 3), z=round(Z, 3), a=best[3], w=2 * hu + .9, d=2 * hv + .9))
        elif best and k in PLAIN: put(i, k, best[1], best[2], best[3], rad=max(BOX[k]))
        elif best and k[0] == "@": put(i, k, best[1], best[2], best[3], rad=0); exhibits.append(dict(id=f"{i}_{k[1:]}{n}", room=i, k="piece", m=k[1:], x=round(best[1], 3), z=round(best[2], 3), a=best[3]))
        elif best and k == "tv":
            q = math.radians(best[3]); f = lambda v: (round(best[1] + math.sin(q) * v, 3), round(best[2] + math.cos(q) * v, 3)); X, Z = f(-1.2); exhibits.append(dict(id=f"{i}_{k}{n}", room=i, k=k, x=X, z=Z, a=best[3])); X, Z = f(1.1); benches.append(dict(room=i, x=X, z=Z, a=(best[3] + 180) % 360, len=1.7, kind="velvet" if i == "mark0" else "leather", y=0, tv=1)); carpets.append(dict(room=i, x=round(best[1], 3), z=round(best[2], 3), a=best[3], w=2.4, d=3.0))
        elif best: exhibits.append(dict(id=f"{i}_{k}{n}", room=i, k=k, x=round(best[1], 3), z=round(best[2], 3), a=best[3]))
        else: left.append((i, k))
for k, x, z, a in (("hivebox", -22.6, 5.6, 90), ("wheelbarrow", -15.4, 17.4, 270)): put("garden", "@" + k, x, z, a, rad=0); exhibits.append(dict(id=f"garden_{k}", room="garden", k="piece", m=k, x=x, z=z, a=a))      # on the lawns, clear of the paths
exhibits += [dict(id=f"{p['room']}_pot{n}", room=p["room"], k="planter", x=p["x"], z=p["z"], a=0, own=1) for n, p in enumerate(props) if p["m"] == "pachira_aquatica_01" and p["y"] == .44]      # no tree without its tub
for p in props:
    if p["m"] == "pachira_aquatica_01" and p["y"] == .44: p["y"] = .5
exhibits += [dict(id=f"mark0_planter{k}", room="mark0", k="planter", x=x, z=z, a=0) for k, x, z in ((8, 7.0, 51.5), (9, -7.05, 51.3))]
for e in exhibits:                                          # the way from the red door to the rose stays open
    if e["id"] == "mark0_hive0": e["x"], e["z"], e["a"] = 4.44, 56.83, 270
    if e["id"] == "mark0_book1": e["x"], e["z"] = 2.3, 50.6
exhibits.append(dict(id="street_tablet", room="street", k="tablet", x=5.35, z=44.75, a=180))
for e in exhibits:                                          # what lies in the glass cases, what grows in the tubs
    q = math.radians(e["a"]); w = lambda u, v: (e["x"] + math.cos(q) * u + math.sin(q) * v, e["z"] - math.sin(q) * u + math.cos(q) * v); lv = R[e["room"]]["lv"]
    if e["k"] == "vitrine": e["show"] = []; fit = lambda m, k: min(k, .4 / max(SIZE_(m)[::2]), .44 / SIZE_(m)[1]); [(put(e["room"], m, *w((j - (len(SHOW[lv]) - 1) / 2) * .48, 0), e["a"] + 12, round(fit(m, s_), 3), .812, 0), e["show"].append(m)) for j, (m, s_) in enumerate(SHOW[lv])]
    if e["k"] == "planter" and not e.get("own"): put(e["room"], "pachira_aquatica_01", e["x"], e["z"], 20, round(min(2.1, (min(e["x"] - R[e["room"]]["rect"][0], R[e["room"]]["rect"][2] - e["x"]) - .06) / .58), 2), .5, 0)
RUG = {k: v["r"] for k, v in json.load(open(M / "source/rugs/rugs.json")).items()}; KIND = {0: ("kashan", "garden", "hunting"), 1: ("hooked", "hunting", "kashan"), 2: ("savonnerie", "kashan", "hunting", "garden"), 3: ("animals", "garden", "lotto", "kashan")}; rugs = []; MARK = ("lotto", "hunting", "kashan")
for c in carpets + [dict(room=e["room"], x=e["x"], z=e["z"], a=e["a"], w=bx(e)[0] * 2 + 1.3, d=bx(e)[1] * 2 + 1.5) for e in exhibits if e["k"] in ("piano", "hive", "cradle", "gramophone", "train") and R[e["room"]]["lv"] < 4] + [dict(room=b["room"], x=b["x"], z=b["z"], a=b["a"], w=b["len"] + 1.5, d=2.4) for b in benches if R[b["room"]]["kind"] in ("wing", "mark") and R[b["room"]]["lv"] < 4 and not R[b["room"]]["parts"] and not b.get("tv")]:
    r = R[c["room"]]; K_ = MARK if r["kind"] == "mark" else KIND[min(3, r["lv"])]; x0, z0, x1, z1 = r["rect"]; mine = [q for q in rugs if q["room"] == c["room"]]; w, d, a = c["w"], c["d"], c["a"] % 180
    if d > w: w, d, a = d, w, (a + 90) % 180
    ks = sorted(K_, key=lambda k: (sum(q["m"] == "rug_" + k for q in mine), abs(RUG[k] - w / d) * .6 + (zlib.crc32((c["room"] + k).encode()) % 100) / 250)); k = ks[0]; W = max(w, min(d * RUG[k], w * 1.22))
    for f in (1, .93, .87, .8, .74, .68):                    # the whole carpet or a smaller one, but never one that runs into a wall, a doorway screen, a column or another carpet
        rw, rd = W * f, W * f / RUG[k]; u, v = (rw / 2 + .08, rd / 2) if a % 180 == 0 else (rd / 2, rw / 2 + .08); box = (c["x"] - u, c["z"] - v, c["x"] + u, c["z"] + v); hit = lambda o: box[0] < o[2] and o[0] < box[2] and box[1] < o[3] and o[1] < box[3]
        ob = [(min(p["a"][0], p["b"][0]) - .15, min(p["a"][1], p["b"][1]) - .15, max(p["a"][0], p["b"][0]) + .15, max(p["a"][1], p["b"][1]) + .15) for p in r["parts"]] + [(x - .45, z - .45, x + .45, z + .45) for x, z in ROT if r["id"] == "mark0"] + [(v_["x"] - .28, v_["z"] - .28, v_["x"] + .28, v_["z"] + .28) for v_ in voices if v_["room"] == r["id"]]
        for q in mine: qu, qv = (q["w"] / 2, q["d"] / 2) if q["a"] % 180 == 0 else (q["d"] / 2, q["w"] / 2); ob.append((q["x"] - qu - .1, q["z"] - qv - .1, q["x"] + qu + .1, q["z"] + qv + .1))
        if box[0] > x0 + .3 and box[2] < x1 - .3 and box[1] > z0 + .3 and box[3] < z1 - .3 and not any(map(hit, ob)): rugs.append(dict(room=c["room"], x=c["x"], z=c["z"], a=a, w=round(rw, 3), d=round(rd, 3), m="rug_" + k)); break
print(len(rugs), "carpets of", len(carpets), "+ benches and exhibits")
_n = 0                                                      # the plain stand-in chair becomes a chair of the room's own time
for p in props:
    if p["m"] == "WoodenChair_01" and p["room"] in SWAP: _n += 1; p["m"] = "@stooljoint" if p["room"] in ("horton5", "sutton5", "hall5") and _n % 2 else SWAP[p["room"]]; p["s"] = 1
    if p["m"] == "@chairfolk": q = math.radians(p["a"]); p["x"] = round(p["x"] - math.sin(q) * .11, 3); p["z"] = round(p["z"] - math.cos(q) * .11, 3)      # a deeper seat stands further from the table
print(len(exhibits), "exhibits; no room for:", left)
# ---- walkability: a quarter-metre grid of every level, and every room must be reachable from its atrium
OBS = []
def grid(lv):
    N = 480; ox = oz = -60; g = bytearray(N * N); near = []
    def cell(x, z): return int((x - ox) * 4), int((z - oz) * 4)
    for r in (r for r in R.values() if r["lv"] == lv):
        x0, z0, x1, z1 = r["rect"]
        for i in range(*[int((v - ox) * 4) + 1 for v in (x0 + .28, x1 - .28)]):
            for j in range(*[int((v - oz) * 4) + 1 for v in (z0 + .28, z1 - .28)]): g[j * N + i] = 1
        for d in r["doors"]:
            w = d["w"] / 2 - .3; a = (d["x"] - w, d["x"] + w, d["z"] - .7, d["z"] + .7) if d["ax"] == "x" else (d["x"] - .7, d["x"] + .7, d["z"] - w, d["z"] + w)
            for i in range(int((a[0] - ox) * 4) + 1, int((a[1] - ox) * 4) + 1):
                for j in range(int((a[2] - oz) * 4) + 1, int((a[3] - oz) * 4) + 1): g[j * N + i] = 1
    ids = {r["id"] for r in R.values() if r["lv"] == lv}; blk = [(p["x"], p["z"], p["r"] + .24) for p in props if p["room"] in ids and p["r"]] + [(v["x"], v["z"], .42) for v in voices if v["room"] in ids] + ([(0, 0, WELL + .4)] if lv else [(0, 0, 2.6)] + [(x, z, .62 + .24) for x, z in FRONT["cols"]] + [(x, z, .48 + .2) for x, z in FRONT["mark"]["cols"]] + [(x, z, .34 + .2) for x, z in ROT]) + ([(6.5, -6.4, 1.9), (6.3, 6.3, 1.7)] if lv == 6 else []) + ([(-19, 11.5, 2.3)] if lv == 0 else [])
    if not lv:                                              # stone pots by Billie's doors and the box balls on the garden lawns, as build.py sets them
        blk += [(x, 44.35, .5 + .2) for x in (-7.55, 7.55)]; near = [(q["x"], q["z"]) for q in props + benches + exhibits + voices if q["room"] == "garden"]; x0, z0, x1, z1 = R["garden"]["rect"]; mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        blk += [(x, z, .4 + .2) for x in (x0 + 2.3, mx - 2, mx + 2, x1 - 2.3) for z in (z0 + 2.3, mz - 2, mz + 2, z1 - 2.3) if math.hypot(x - mx, z - mz) >= 2.9 and not any(math.hypot(x - c, z - d) < 1.35 for c, d in near)]; near = []
    cz = [(b["x"], b["z"], b["a"], b["len"] / 2 + .24, .5) for b in benches if b["room"] in ids] + [(e["x"], e["z"], e["a"], bx(e)[0] + .22, bx(e)[1] + .22) for e in exhibits if e["room"] in ids] + [((p["a"][0] + p["b"][0]) / 2, (p["a"][1] + p["b"][1]) / 2, 90 if p["a"][0] == p["b"][0] else 0, math.hypot(p["a"][0] - p["b"][0], p["a"][1] - p["b"][1]) / 2 + .28, .15 + .28) for r in R.values() if r["lv"] == lv for p in r["parts"]] + ([(LIFT["x"], LIFT["z"], 0, 1.2, 1.2)] if lv < 3 else [])
    if lv > 0: cz.append((-1.65, -14.9, 0, 1.6, 3.2))
    if lv < 6: cz.append((1.65, -15.2, 0, 1.6, 2.8))
    for r in R.values():                                    # chimney breasts stand out from the wall
        if r["lv"] == lv:
            for f in r["faces"]:
                if "fire" in f: u = f["fire"]["u"]; cz.append((f["p"][0] + f["d"][0] * u + f["n"][0] * .2, f["p"][1] + f["d"][1] * u + f["n"][1] * .2, 0 if f["d"][0] else 90, f["fire"]["w"] / 2 + .2, .55))
    if lv == 0: q = FRONT["mark"]; cz += [(s * (FRONT["fog"] + 3), 35, 0, 3, 13) for s in (-1, 1)] + [(s * 11.62, 27, 0, .24, 4.2) for s in (-1, 1)] + [(s * 23, 23.3, 0, 11, .5) for s in (-1, 1)] + [(s * 24, 46.6, 0, 10.4, .6) for s in (-1, 1)] + [(s * (q["step"] + q["half"]) / 2, q["edge"], 0, (q["half"] - q["step"]) / 2, .3) for s in (-1, 1)] + [(s * 13.85, 45.4, 0, .3, 1.7) for s in (-1, 1)]
    if lv == 1: cz += [(s * 8.4, c, 90, 2.0, .7) for s in (-1, 1) for c in (13.2, 22.2)]
    OBS.append(dict(c=[[round(v, 3) for v in b] for b in blk], b=[[round(v, 3) for v in b] for b in cz]))
    for x, z, q in blk:
        for i in range(int((x - q - ox) * 4), int((x + q - ox) * 4) + 2):
            for j in range(int((z - q - oz) * 4), int((z + q - oz) * 4) + 2):
                if math.hypot(ox + i / 4 - x, oz + j / 4 - z) < q: g[j * N + i] = 0
    for x, z, a, hu, hv in cz:
        a = math.radians(a); q = math.hypot(hu, hv)
        for i in range(int((x - q - ox) * 4), int((x + q - ox) * 4) + 2):
            for j in range(int((z - q - oz) * 4), int((z + q - oz) * 4) + 2):
                dx, dz = ox + i / 4 - x, oz + j / 4 - z
                if abs(dx * math.cos(a) - dz * math.sin(a)) < hu and abs(dx * math.sin(a) + dz * math.cos(a)) < hv: g[j * N + i] = 0
    return g, N, ox
bad = []
for lv in range(7):
    g, N, o = grid(lv); st = int((-o) * 4), int((7 - o) * 4); q = [st]; seen = {st}
    while q:
        i, j = q.pop()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = (i + a, j + b)
            if c not in seen and g[c[1] * N + c[0]]: seen.add(c); q.append(c)
    for r in (r for r in R.values() if r["lv"] == lv):
        x0, z0, x1, z1 = r["rect"]; tot = sum(g[j * N + i] for i in range(int((x0 - o) * 4), int((x1 - o) * 4)) for j in range(int((z0 - o) * 4), int((z1 - o) * 4))); ok = sum(x0 < o + i / 4 < x1 and z0 < o + j / 4 < z1 for i, j in seen)
        if ok < tot * .9: bad.append((r["id"], ok, tot))
        for h in r["hang"]:                                 # and you must be able to stand in front of every frame
            if r["kind"] == "stair": continue
            if not any((int((h["x"] + h["n"][0] * k - o) * 4), int((h["z"] + h["n"][1] * k - o) * 4)) in seen for k in (.7, .9, 1.1, 1.4, 1.8, 2.2, 2.6)): bad.append((r["id"], h["p"], "nobody can stand there"))
import re as _re; _D = {k: float(v) for k, v in _re.findall(r'(\w+)=S_\("\w+", \((\d*\.?\d+), "', open(Path(__file__).with_name("build.py"), encoding="utf-8").read())}          # the height of each style's wall rail: the viewer keeps the labels clear of it
for _r in R.values():
    if _r["style"] in _D: _r["dado"] = _D[_r["style"]]
NOTES = json.load(open(M / "source/pieces/credit.json", encoding="utf-8")); BY = {**(json.load(open(M / "source/pieces/more_credit.json", encoding="utf-8")) if (M / "source/pieces/more_credit.json").exists() else {}), **NOTES}
# listen buttons that would sit behind a beam or a post (found by tools/buttons.mjs): how far they come forward
BK = {("ship4", "c97"): .047, ("ship4", "later-07"): .083, ("ship4", "newengland-27"): .046, ("ship4", "c75"): .052}          # listen buttons that would sit behind a rib of the hull
for (i, p_), v in BK.items():
    for h in R[i]["hang"]:
        if h.get("p") == p_: h["bk"] = v
# the wall-sized trees, drawn in the browser for whoever is visiting (src/chart.js): room, side of the room, middle along the wall, middle height, width, height
CHARTS = []
for i, side, x, z, y, w, h_, t, lu in (("entrance", "E", 0, 15.9, 2.6, 9.6, 3.9, "tree", 7.85), ("entrance", "W", 0, 12.6, 2.3, 4.1, 2.75, "cousin", 9.29), ("mark0", "W", 0, 56.55, 3.3, 3.3, 4.7, "tree", 0)):
    if i not in R: continue
    j, f = next((j, f) for j, f in enumerate(R[i]["faces"]) if f["side"] == side); u = round(abs(z - f["p"][1]) if f["d"][0] == 0 else abs(x - f["p"][0]), 3); assert not any(q["u0"] < u + w / 2 and q["u1"] > u - w / 2 for q in f["holes"]), i
    CHARTS.append(dict(room=i, f=j, u=u, y=y, w=w, h=h_, t=t, tree="s" if i == "mark0" else "p", lu=lu))      # lu: a clear spot of the wall whose light the paper takes
json.dump(dict(charts=CHARTS, pieces={k: {**v, **PS[k], "by": BY.get(k, "")} for k, v in PIECES.items()}, rooms=list(R.values()), levels=LEVELS, families=[dict(n=k, name=v[0], c=v[1]) for k, v in FAM.items()], benches=benches, props=props, hung=hung, voices=voices, exhibits=exhibits, rotunda=ROT, banners=[dict(room="street", x=round(x, 2), y=y, z=z, a=a, w=w, h=h, c=c, m=m, t=t) for x, y, z, a, w, h, c, m, t in [(s * 12.45, 8.55, 46.35, 180, 1.3, 2.75, "9a1218", "bee", "BILLIE") for s in (-1, 1)] + [(x, 7.0, 29.15, 0, 1.3, 3.1, {4: "173e78", 5: "14532f", 6: "8c1f1a", 7: "8a4a0c"}[f], "tree", FAM[f][0].upper()) for x, f in ((-8.7, 4), (-5.8, 5), (5.8, 6), (8.7, 7))]], rugs=rugs, dig=DIG, lift=LIFT, stair=STAIR, well=WELL, floor=FLOOR, obs=OBS, front=FRONT, stories2=extra, t=T), open(M / "assets/data/layout.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    for x in rep: print(f"{x[0]:11}{x[1]:4} -> {x[2]:4} frames {x[3]} fill {x[4]}")
    H = [h for r in R.values() for h in r["hang"]]; print(len(R), "rooms;", len(H), "frames;", len(used), "pictures;", sum(h["t"] == "sheet" for h in H), "name sheets;", sum(h["t"] == "story" for h in H), "stories;", sum(len(r["lamps"]) for r in R.values()), "lamps;", len(benches), "benches")
    print("not hung:", {p["id"] for p in C["people"]} - {h["p"] for h in H}); print("trouble:", bad or "none")
