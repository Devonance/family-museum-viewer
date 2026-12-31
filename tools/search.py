"""Search by meaning: typing "space" finds the rocket men, though the word may not be on their label. -> assets/data/search.bin (+ search.json)

A small language model on this computer (Ollama, model embeddinggemma) turns every room, story and life, and about 20,000 common English words, into lists
of numbers; things with a like meaning get like numbers. Only the numbers are published, so the search runs in the visitor's browser and sends nothing out.
Without Ollama this step is skipped and the museum's search goes by words only.   python tools/search.py [space "strong women"]   (words: try them)"""
import hashlib, json, re, sys, urllib.error, urllib.request
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "assets/data"; CACHE = ROOT / "source/search_cache.npz"; DIM = 192
VOCAB = Path.home() / ".cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2"          # only its list of common words is used
STOP = set("a an the of and or to in on at by for from with who that which was were is are be been did do does had has have he she it they his her their our my your we us you i me this these those as not no but about people person someone any all some one story stories what where when how why me show find tell go".split())
# short words with several meanings, said in full (the word stays the same, only its meaning is made clear)
MEAN = dict(x.split("=") for x in ("space=outer space, astronauts, rockets and the moon|moon=the moon landing and astronauts|flying=airplanes and pilots|flight=airplanes and pilots|plane=airplanes and pilots|pilot=airplanes and pilots|"
 "movies=film actors, Hollywood and movie stars|movie=film actors, Hollywood and movie stars|film=film actors, Hollywood and movie stars|books=authors, novels and writing books|writer=authors, novels and poems|poem=poets and poetry|food=cooking, bread, meals and kitchens|"
 "money=money, debts, riches and poverty|rich=great wealth and rich people|poor=poverty, debt and poor relief|crime=crimes, trials, murder and prison|jail=prison, crimes and trials|court=trials, judges and lawsuits|law=lawyers, judges and trials|school=schools, teachers and learning|"
 "war=war, soldiers and battles|army=soldiers in the army|navy=sailors and warships|civil=the American Civil War|revolution=the American Revolution and Continental soldiers|church=churches, ministers and faith|god=faith, churches and prayer|religion=faith, churches and ministers|"
 "women=women's rights and strong women|vote=elections and voting rights|sea=ships, sailors, voyages and the ocean|ship=ships, voyages and passengers|ships=ships, voyages and passengers|slaves=slavery and enslaved people|slavery=slavery and enslaved people|"
 "indians=Native Americans and wars with the settlers|native=Native Americans|witch=witchcraft and witch trials|witches=witchcraft and witch trials|sick=illness, disease and epidemics|doctor=doctors, medicine and illness|farm=farming, fields, crops and cattle|farmer=farming, fields, crops and cattle|"
 "love=love, courtship and romance|wedding=weddings and brides|marriage=weddings and marriage|baby=births and babies|children=children and childhood|orphan=orphans whose parents died|trains=railroads and trains|train=railroads and trains|car=automobiles and driving|cars=automobiles and driving|"
 "sports=games, athletes and baseball|music=music, singing and instruments|dance=dancing and music|art=painters, art and drawing|king=kings, queens and nobles|queen=kings, queens and nobles|castle=castles and knights|sad=sorrow, grief and early death|funny=funny and odd stories|death=deaths, graves and funerals|"
 "fire=fires and burned houses|storm=storms, floods and tornadoes|animals=horses, cattle, dogs and wild animals|horse=horses and riding|gold=gold miners and the gold rush|house=houses and homes|president=presidents of the United States|famous=famous people|science=scientists and inventions|invention=inventors and inventions").split("|"))
plain = lambda t: re.sub(r"\s*\([^()]*\bS\d{4}[^()]*\)|[*#`_]", "", t or "")


def ask(L):
    r = urllib.request.Request("http://localhost:11434/api/embed", data=json.dumps(dict(model="embeddinggemma", input=L, keep_alive="5m")).encode())
    try: return json.load(urllib.request.urlopen(r, timeout=300))["embeddings"]
    except urllib.error.HTTPError:                                       # one text the model cannot take spoils its whole batch
        return [[0.0] * 768] if len(L) == 1 else ask(L[:len(L) // 2]) + ask(L[len(L) // 2:])


def embed(texts):
    old = np.load(CACHE) if CACHE.exists() else {"k": np.array([], "U20"), "v": np.zeros((0, 768), "f2")}; ks, vs = list(old["k"]), old["v"]; at = {k: i for i, k in enumerate(ks)}
    key = [hashlib.sha1(t.encode()).hexdigest()[:20] for t in texts]; L = [(k, t) for k, t in dict(zip(key, texts)).items() if k not in at]; new = []
    print(len(L), "texts are new", flush=True)
    for i in range(0, len(L), 64):                                       # saved as it goes, so it can be stopped and started again
        q = L[i:i + 64]; new += ask([t for _, t in q]); ks += [k for k, _ in q]
        if i % 1280 == 1216 or i + 64 >= len(L): vs = np.vstack([vs, np.array(new, "f2")]); new = []; np.savez(CACHE, k=np.array(ks), v=vs); print("  ", i + len(q), flush=True)
    at = {k: i for i, k in enumerate(ks)}; return np.array([vs[at[k]] for k in key], "f4")


def chunks(t, size):
    out = []
    for m in re.finditer(r"\S[\s\S]*?(?=\n\s*\n|\Z)", t or ""):
        if re.match(r"### (Still to find|Sources|How sure|Notes?)", m[0]): break
        if out and m.end() - out[-1][0] < size: out[-1] = (out[-1][0], m.end())
        else: out.append((m.start(), m.end()))
    return out or [(0, min(len(t or ""), size))]


def main():
    C, L = (json.loads((D / f).read_text(encoding="utf-8")) for f in ("content.json", "layout.json")); ids, tx = [], []
    for r in L["rooms"]:
        if r.get("text"): ids.append(["r", r["id"]]); tx.append(f"title: {r['title']} | text: {r['title']}, {r['years']}. {r['text']}")
    for s in [(s["id"], s["t"], s.get("sub", ""), s["x"]) for s in C["stories"]] + [(s["id"], s["title"], f"{s.get('place', '')} {s.get('year', '')}", s["told"]) for s in L["stories2"]]:
        for a, b in chunks(s[3], 1000): ids.append(["s", s[0], a, b]); tx.append(f"title: {plain(s[1])[:200]} | text: {plain(s[2])}. {plain(s[3][a:b])}"[:1800])
    for p in C["people"]:
        for a, b in chunks(p.get("life", ""), 700): ids.append(["p", p["id"], a, b]); tx.append(f"title: {p['name']} | text: {p['name']}, {p['y']}. {p['kin']}. {plain(p.get('life', '')[a:b])}"[:1800])
    f = next(VOCAB.rglob("vocab.txt"), None) if VOCAB.exists() else None; v = [w for w in (f.read_text(encoding="utf-8").split("\n") if f else []) if re.fullmatch(r"[a-z]{3,}", w)]; n = {}
    for t in tx:
        for w in set(re.findall(r"\b[a-z]{4,}\b", t)): n[w] = n.get(w, 0) + 1                    # words written small in the texts, so no surnames
    W = [w for w in dict.fromkeys([*MEAN, *v, *[w for w, k in n.items() if k > 1]]) if w not in STOP]
    try: V = embed(tx); Q = embed(["task: search result | query: " + MEAN.get(w, w) for w in W])
    except urllib.error.URLError as e: return print("no Ollama with embeddinggemma here, so the search goes by words only:", e.reason)
    unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6); V = unit(V - V.mean(0)); Q = unit(Q)
    P = np.linalg.svd(np.vstack([V, V, unit(Q - Q.mean(0))[:len(V) * 2]]).astype("f8"), full_matrices=False)[2][:DIM].T
    q4 = lambda x: (lambda a: (a[:, ::2] << 4 | a[:, 1::2]).astype("u1"))(np.clip(np.round(unit(x @ P) * 40), -7, 7).astype("i1") & 15)      # two numbers of 4 bits (-7 to 7) in each byte
    (D / "search.bin").write_bytes(q4(V).tobytes() + q4(Q).tobytes()); (D / "search.json").write_text(json.dumps(dict(dim=DIM, stop=sorted(STOP), docs=ids, words=" ".join(W)), separators=(",", ":")), encoding="utf-8", newline="\n")
    print("search by meaning:", len(ids), "texts,", len(W), "words,", sum((D / f"search.{e}").stat().st_size for e in ("bin", "json")) // 1024, "KB")
    for q in sys.argv[1:]:
        k = [W.index(w) for w in q.lower().split() if w in W]; z = V @ unit(sum(Q[i] for i in k)[None])[0]; z = (z - z.mean()) / z.std(); print("==", q, *[f"\n   {z[i]:.1f} {tx[i][7:70]}" for i in np.argsort(-z)[:7]])


if __name__ == "__main__": main()
