"""Things of their time shown on stands: the card (name, date), the words when you look closer, and who made the scan. Nothing here belonged to the family. Run it to paint the cards. Facts come from source/pieces/notes.json (what the museums and makers wrote) and general history."""
import json, re; from pathlib import Path
M = Path(__file__).resolve().parent.parent
PIECES = {}
def _(k, name, date, text): PIECES[k] = dict(n=name, d=date, t=text)
for _f in ("texts", "more_texts"): exec((M / f"source/pieces/{_f}.py").read_text(encoding="utf-8"))
def sizes():                                                # footprint and height as built, and how tall the stand under each is
    import numpy as np; o = {}
    for k in PIECES:
        p = np.load(M / f"source/npz/{k}.npz")["p"]; q = json.loads((M / f"source/pieces/size/{k}.json").read_text()); lo, hi = p.min(0), p.max(0); o[k] = dict(w=round(float(max(-lo[0], hi[0])), 3), dp=round(float(max(-lo[2], hi[2])), 3), h=round(float(hi[1]), 3), y=q["h"], low=q["low"])
    return o
def cards():
    from PIL import Image, ImageDraw, ImageFont; import numpy as np, io; from fontTools.ttLib import TTFont
    def font(n, z, c={}):
        if n not in c: b = io.BytesIO(); f = TTFont(M / f"assets/fonts/{n}.woff2"); f.flavor = None; f.save(b); c[n] = b.getvalue()
        return ImageFont.truetype(io.BytesIO(c[n]), z)
    rng = np.random.default_rng(3)
    for k, p in PIECES.items():
        W, H = 640, 320; im = Image.new("RGB", (W, H), "#efe6cf"); d = ImageDraw.Draw(im); d.rectangle((12, 12, W - 13, H - 13), outline="#8a7146", width=2); z = 62
        def lines(z):
            f = font("Caslon-Bold", z); o, l = [], ""
            for w in p["n"].split():
                if l and f.getlength(l + " " + w) > W - 90: o.append(l); l = w
                else: l = (l + " " + w).strip()
            return f, o + [l]
        f, L = lines(z)
        while len(L) > 2 or max(f.getlength(l) for l in L) > W - 80: z -= 3; f, L = lines(z)
        y = (H - len(L) * z * 1.05 - 62) / 2 - 4
        for l in L: d.text((W / 2, y), l, font=f, fill="#20160a", anchor="ma"); y += z * 1.05
        g = font("Caslon-Italic", 42); s = 42
        while g.getlength(p["d"]) > W - 80: s -= 2; g = font("Caslon-Italic", s)
        d.text((W / 2, y + 16), p["d"], font=g, fill="#4a3a20", anchor="ma"); a = np.asarray(im).astype(int) + rng.integers(-3, 4, (H, W, 1)); f_ = M / f"source/mtex/card_{k}_c.npy"; a = np.clip(a, 0, 255).astype(np.uint8)
        np.save(f_, a)
    W, H = 800, 1024; im = Image.new("RGB", (W, H), "#f3ecdb"); d = ImageDraw.Draw(im); y = 215          # the note on Billie's easel: nothing is made up, the place is kept for something of hers
    for t, n, z, c, gap in (("Kept for Billie", "Caslon-Bold", 92, "#8e1f1a", 60), ("Billie drew, painted", "Caslon-Italic", 58, "#2b2116", 8), ("and kept journals.", "Caslon-Italic", 58, "#2b2116", 60), ("If you have a picture", "Caslon-Italic", 58, "#2b2116", 8), ("she made, the museum", "Caslon-Italic", 58, "#2b2116", 8), ("would love to hang it here.", "Caslon-Italic", 58, "#2b2116", 0)):
        f = font(n, z); d.text((W / 2, y), t, font=f, fill=c, anchor="ma"); y += int(z * 1.12) + gap
    np.save(M / "source/mtex/note_easel_c.npy", np.asarray(im)); print(len(PIECES), "cards")
if __name__ == "__main__": cards()
