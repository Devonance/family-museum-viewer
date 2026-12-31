"""Reads the logs of tools/check_all.sh. A room only counts as tested if its own "ok" line is there: a test that stopped half way is a failure, not a pass."""
import json, re, sys, hashlib; from pathlib import Path
M = Path(__file__).resolve().parent.parent; L = M / "source/log/check"; bad = []
def stamp(): h = hashlib.sha1(); [h.update((M / p).read_bytes().replace(b"\r", b"")) for p in ["assets/data/layout.json", *sorted(q.relative_to(M).as_posix() for q in (M / "src").glob("*.js"))]]; return h.hexdigest()
if __name__ == "__main__":
    N = int(sys.argv[1])
    for t in ("labels", "buttons", "clip"):
        T = "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in sorted(L.glob(t + "*.log"))); ok = set(re.findall(r"^ok (\w+)", T, re.M)); w = [l[:200] for l in T.splitlines() if re.match(r"LABEL|BUTTON|CLIP|SLOW|slow|NO SUCH|FAILED|PAGE ?ERROR|.*Error", l)]
        print(f"{t}: {len(ok)} of {N} rooms tested, {len(w)} faults"); bad += w + ([f"{t}: {N - len(ok)} rooms were not tested"] if len(ok) != N else [])
    c = (L / "clear.log").read_text(encoding="utf-8", errors="replace").strip().splitlines(); print("clear:", c[-1] if c else "no answer"); bad += [] if c and c[-1].startswith("0 things touch; 0 pictures hidden") else ["clear.py found something: " + " / ".join(c[-4:])]
    print(*bad, sep="\n"); (M / "source/checked.json").write_text(json.dumps({"ok": not bad, "stamp": stamp()})); print("ALL CHECKS PASSED" if not bad else f"{len(bad)} FAULTS"); sys.exit(bool(bad))
