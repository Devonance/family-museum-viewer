"""Everything that hangs in a room on one sheet: pictures, name sheets, stories and labels -> assets/rooms/<id>.art.webp (+ s/ for phones) and assets/data/art.json with the places on it.
Close up, the viewer swaps in the full picture or draws the text sharply. usage: python tools/art.py [room ...]"""
import json, re, sys, textwrap, concurrent.futures as cf
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
M = Path(__file__).resolve().parent.parent; L = json.load(open(M / "assets/data/layout.json", encoding="utf-8")); C = json.load(open(M / "assets/data/content.json", encoding="utf-8")); PP = {p["id"]: p for p in C["people"]}; F = {}
ST = {s["id"]: dict(t=s["t"], sub=s.get("sub", ""), x=s["x"]) for s in C["stories"]} | {s["id"]: dict(t=s["title"], sub=", ".join(str(v) for v in (s.get("place"), s.get("year")) if v), x=s["told"]) for s in L["stories2"]}; DIG = dict(L["dig"])
DOT = dict(proven="#2f7d4f", probable="#2d5f9e", possible="#c98a1b")
def font(n, s):
    k = (n, max(5, int(s)));
    if k not in F: F[k] = ImageFont.truetype(str(M / f"source/fonts/{n}.ttf"), k[1])
    return F[k]
def wrap(d, t, f, w):
    out, cur = [], ""
    for x in t.split():
        q = (cur + " " + x).strip()
        if d.textlength(q, font=f) <= w or not cur: cur = q
        else: out.append(cur); cur = x
    return out + [cur] if cur else out
plain = lambda t: re.sub(r"\s+", " ", re.sub(r"[*#_`>]|\[([^\]]*)\]\([^)]*\)", r"\1", t or "")).strip()
def sheet(p, w, h):                                         # a person of whom no picture is known
    im = Image.new("RGB", (w, h), "#efe6cf"); d = ImageDraw.Draw(im); m = w * .08; d.rectangle([m * .6, m * .6, w - m * .6, h - m * .6], outline="#8d7a55", width=max(1, w // 160)); y = h * .2
    for s in (.115, .1, .085, .07):
        f = font("Caslon-Regular", w * s); L_ = wrap(d, p["name"], f, w - 2.6 * m)
        if len(L_) <= 4 and all(d.textlength(x, font=f) <= w - 2.2 * m for x in L_): break
    for t in L_[:5]: d.text((w / 2, y), t, font=f, fill="#2a2118", anchor="ma"); y += f.size * 1.22
    y += h * .02; d.line([w * .38, y, w * .62, y], fill="#8d7a55", width=max(1, w // 200)); y += h * .035; f = font("Caslon-Italic", w * .068); d.text((w / 2, y), p["y"], font=f, fill="#3f3222", anchor="ma"); y += f.size * 1.7; f = font("Caslon-Regular", w * .052)
    for t in wrap(d, p["kin"], f, w - 3 * m)[:3]: d.text((w / 2, y), t, font=f, fill="#3f3222", anchor="ma"); y += f.size * 1.3
    if y <= h - m * 2.1 - w * .03 and "living" not in (p["y"] or ""): d.text((w / 2, h - m * 1.6), "No picture is known", font=font("Caslon-Italic", w * .043), fill="#5e4c2e", anchor="mb")
    return im
def story(s, w, h):
    im = Image.new("RGB", (w, h), "#f3ecda"); d = ImageDraw.Draw(im); m = w * .09; y = m; f = font("Caslon-Bold", w * .082)
    for t in wrap(d, plain(s["t"]), f, w - 2 * m)[:3]: d.text((m, y), t, font=f, fill="#221a10"); y += f.size * 1.16
    if s["sub"]:
        f = font("Caslon-Italic", w * .05)
        for t in wrap(d, plain(s["sub"]), f, w - 2 * m)[:2]: d.text((m, y + 2), t, font=f, fill="#5a3f18"); y += f.size * 1.25
    y += h * .02; d.line([m, y, w - m, y], fill="#b9a67e", width=1); y += h * .025; room = h - m - y; n = plain(s["x"])
    for k in (.056, .05, .045, .041, .038):
        f = font("Caslon-Regular", w * k); T = wrap(d, n, f, w - 2 * m); lh = f.size * 1.38
        if len(T) * lh <= room: break
    q = int(room // lh)
    if len(T) > q:                                          # end at the end of a sentence, and say that there is more
        a = " ".join(T[:q - 1]); e = max([x.end() for x in re.finditer(r'(?<!\bSt)(?<!\bMr)(?<!\bMrs)(?<!\bDr)(?<!\bCo)(?<!\bJr)(?<!\bSr)(?<!\bCapt)(?<!\bRev)(?<!\b[A-Z])[.!?][”"’]?(?= [A-Z“"])', a)] or [0]); T = [*wrap(d, a[:e], f, w - 2 * m), "", "more"] if e > len(a) * .45 else [*T[:q - 1], "more"]
    for t in T:
        if t == "more": d.text((m, y), "Open it to read on.", font=font("Caslon-Italic", f.size), fill="#6b4510"); break
        d.text((m, y), t, font=f, fill="#140d06"); y += lh * (1 if t else .4)
    return im
def board(a, b, w, h, dark=False):
    im = Image.new("RGB", (w, h), "#3a2c1d" if dark else "#efe6cf"); d = ImageDraw.Draw(im); m = w * .07; ink = "#f3e7cb" if dark else "#2a2118"; y = h * .12
    if dark: d.text((w / 2, y), "UNDER CONSTRUCTION", font=font("Atkinson-Bold", w * .042), fill="#e9b64a", anchor="ma"); y += w * .08
    for t in wrap(d, a, font("Caslon-Regular", w * .105), w - 2 * m): f = font("Caslon-Regular", w * .105); d.text((w / 2, y), t, font=f, fill=ink, anchor="ma"); y += f.size * 1.2
    y += h * .03; f = font("Caslon-Regular", w * .043)
    for t in wrap(d, b, f, w - 2 * m): d.text((w / 2, y), t, font=f, fill=ink, anchor="ma"); y += f.size * 1.4
    return im
def listed(a, w, h):                                        # the first headings of a long list, so the board says something from where one stands
    im = Image.new("RGB", (w, h), "#efe6cf"); d = ImageDraw.Draw(im); m = w * .08; f = font("Caslon-Bold", w * .088); d.text((w / 2, h * .06), a, font=f, fill="#2a2118", anchor="ma"); y = h * .06 + w * .135; d.line([(w * .4, y), (w * .6, y)], fill="#b8924a", width=2); y += w * .04; f = font("Caslon-Regular", w * .046)
    for t in dict.fromkeys(re.sub(r"\s*\(\d+ Dec\w* 2026\)|\.$", "", x).strip() for k in ("Fixed", "Our own mistakes") for a_, b_ in C["wrong"] if a_ == k for x in re.findall(r"\*\*(.+?)\*\*", b_)):
        L = wrap(d, t, f, w - 2 * m - w * .04)
        if y + len(L) * f.size * 1.22 > h * .9: break
        d.ellipse([m, y + f.size * .42, m + w * .013, y + f.size * .42 + w * .013], fill="#b2352d")
        for l in L: d.text((m + w * .04, y), l, font=f, fill="#2a2118"); y += f.size * 1.22
        y += f.size * .42
    d.text((w / 2, h * .94), "Press or tap to read the whole list", font=font("Caslon-Italic", w * .042), fill="#5c3f10", anchor="mm"); return im
def label(p, w, h):
    im = Image.new("RGB", (w, h), "#f4f0e6"); d = ImageDraw.Draw(im); m = h * .16; s = h * .34; f = font("Caslon-Bold", s)
    while d.textlength(p["name"], font=f) > w - 2 * m - h * .2 and s > h * .17: s *= .94; f = font("Caslon-Bold", s)
    d.text((m, h * .30), p["name"], font=f, fill="#241c12", anchor="lm"); s = h * .235; t = " · ".join(x for x in (p["y"], p["kin"]) if x); f = font("Atkinson-Regular", s)
    while d.textlength(t, font=f) > w - 2 * m and s > h * .13: s *= .94; f = font("Atkinson-Regular", s)
    d.text((m, h * .70), t, font=f, fill="#4d4333", anchor="lm"); c = DOT.get(p["st"])
    if c: r = h * .07; d.ellipse([w - m - 2 * r, h * .16, w - m, h * .16 + 2 * r], fill=c)
    return im
def one(r):
    it = []
    for q in r["hang"]:
        t, w, h, big = q["t"], q["w"], q["h"], q["big"]; a = w / h; S = 330 if big else 236
        if t in ("story", "sheet"): S = 330 if t == "story" else 250
        if t in ("board", "future"): S = 860 if t == "board" else 520
        px, py = (S, max(8, round(S / a))) if a > 1 else (max(8, round(S * a)), S); p = PP.get(q["p"])
        if t == "pic": im = Image.open(M / f"assets/pics/{q['q']}.jpg").convert("RGB").resize((px, py), Image.LANCZOS)
        elif t == "sheet": im = sheet(p, px, py)
        elif t == "story": im = story(ST[q["p"]], px, py)
        elif t == "future": im = board(q["q"], DIG[q["q"]], px, py, True)
        elif t == "board": im = listed(q["q"], px, py) if q["p"] == "wrong" else board(q["q"], "Press or tap to read the list" , px, py)
        else: im = Image.new("RGB", (px, py), "#2b251d")
        it.append((q["id"], 0, im))
        if t == "pic": it.append((q["id"], 1, label(p, 300 if big else 236, 66 if big else 56)))
    if not it: return r["id"], None
    area = sum((i.width + 4) * (i.height + 4) for _, _, i in it); W = 1024 if area < 9e5 else 2048 if area < 3.6e6 else 4096; it.sort(key=lambda a: -a[2].height)
    x = y = row = 2; pos = {}; pl = []
    for k, l, im in it:
        if x + im.width + 2 > W: x = 2; y += row + 4; row = 0
        pl.append((im, x, y)); pos.setdefault(k, {})[l] = (x, y, im.width, im.height); x += im.width + 4; row = max(row, im.height)
    H = -(-(y + row + 4) // 64) * 64; at = Image.new("RGB", (W, H), "#6b6355")
    for im, x, y in pl: at.paste(im.crop((0, 0, 1, 1)).resize((im.width + 4, im.height + 4)), (x - 2, y - 2)); at.paste(im, (x, y))
    at.save(M / f"assets/rooms/{r['id']}.art.webp", quality=80, method=5); at.resize((W // 2, H // 2), Image.LANCZOS).save(M / f"assets/rooms/s/{r['id']}.art.webp", quality=74, method=5)
    return r["id"], dict(w=W, h=H, r={k: [list(v[0]), list(v[1]) if 1 in v else 0] for k, v in pos.items()})
if __name__ == "__main__":
    (M / "assets/rooms/s").mkdir(parents=True, exist_ok=True); f = M / "assets/data/art.json"; A = json.load(open(f)) if f.exists() and sys.argv[1:] else {}; rs = [r for r in L["rooms"] if not sys.argv[1:] or r["id"] in sys.argv[1:]]
    with cf.ProcessPoolExecutor(8) as ex: A.update({k: v for k, v in ex.map(one, rs) if v})
    json.dump(A, open(f, "w"), separators=(",", ":")); print(len(A), "sheets", round(sum(p.stat().st_size for p in (M / "assets/rooms").glob("*.art.webp")) / 1e6, 1), "MB, small", round(sum(p.stat().st_size for p in (M / "assets/rooms/s").glob("*.art.webp")) / 1e6, 1), "MB")
