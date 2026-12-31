"""Makes a clean copy of the museum for the web in site/ (only what a visitor or another family needs), checks it, and with --push sends it to GitHub Pages.
usage: python tools/publish.py [--push]      The first time: create an empty repository, then `git -C site remote add origin <address>`."""
import json, re, shutil, subprocess, sys; from pathlib import Path
M = Path(__file__).resolve().parent.parent; S = M / "site"; S.mkdir(exist_ok=True); PRIV = json.loads((M / "source/publish.json").read_text(encoding="utf-8")) if (M / "source/publish.json").exists() else {}
SKIP = set(PRIV.get("leave_out", [])); BAD = [re.compile(b) for b in PRIV.get("must_not_appear", [])]          # this family's own list stays on this computer
def wanted():
    for p in ["index.html", "config.json", "manifest.json", "README.md", "CREDITS.md", "Open museum.bat", ".nojekyll", *[q for d in ("src", "vendor", "tools", "docs", "assets") for q in (M / d).rglob("*")]]:
        p = M / p; r = p.relative_to(M).as_posix()
        if not p.is_file() or "__pycache__" in r or r in SKIP or p.suffix in (".npy", ".log") or (r.startswith("assets/tex/") and p.suffix == ".jpg"): continue
        yield p, r
def main():
    (M / ".nojekyll").touch(); keep = {}; new = 0
    for p, r in wanted(): keep[r] = p
    used = set(re.findall(r'"t": ?"([^"@]+)"', (M / "assets/data/mats.json").read_text(encoding="utf-8")))          # a few textures are only for tools
    for f in S.rglob("*"):
        r = f.relative_to(S).as_posix()
        if f.is_file() and not r.startswith(".git/") and r not in keep: f.unlink()
    for r, p in keep.items():
        q = S / r
        if not q.exists() or q.stat().st_size != p.stat().st_size or q.read_bytes() != p.read_bytes(): q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, q); new += 1
    size = sum((S / r).stat().st_size for r in keep); big = [r for r in keep if (S / r).stat().st_size > 50e6]; bad = []
    for r in keep:
        if Path(r).suffix in (".js", ".mjs", ".json", ".py", ".md", ".html", ".css", ".txt", ".csv", ".sh", ".bat"):
            t = (S / r).read_text(encoding="utf-8", errors="replace"); bad += [f"{r}: {b.pattern} ({t[max(0, m.start() - 30):m.end() + 30]!r})" for b in BAD for m in [b.search(t)] if m]
    print(len(keep), "files,", new, "new or changed,", round(size / 1e6), "MB"); print("too big for GitHub:", big or "none"); print("must not go out:", *(bad or ["nothing found"]), sep="\n  ")
    miss = [f"{r} needs {q}" for r in keep if r == "index.html" or r.startswith(("src/", "vendor/")) for q in re.findall(r"""(?:from|import|src=|href=)\s*\(?["'](\.{0,2}/?[\w./-]+\.(?:js|css))["']""", (S / r).read_text(encoding="utf-8", errors="replace")) if not q.startswith("three/") and not ((S / r).parent / q).exists()]; print("files that are missing:", *(miss or ["none"]), sep="\n  "); bad += miss
    if bad or big or size > 950e6: sys.exit("Not published.")
    if "--push" in sys.argv:
        sys.path.insert(0, str(M / "tools")); from check_all import stamp; c = M / "source/checked.json"; c = json.loads(c.read_text()) if c.exists() else {}
        if not c.get("ok") or c.get("stamp") != stamp(): sys.exit("Not published: run  bash tools/check_all.sh  first. Every room must pass, with the rooms and code as they are now.")
        g = lambda *a: subprocess.run(["git", "-C", str(S), *a], check=True)
        if not (S / ".git").exists(): g("init", "-b", "main")
        g("add", "-A"); subprocess.run(["git", "-C", str(S), "commit", "-q", "-m", "Update the museum\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"]); g("push", "-u", "origin", "main")
if __name__ == "__main__": main()
