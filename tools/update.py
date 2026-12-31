"""One command after any change to the family's data: hangs the pictures again, relights the rooms that changed, and prepares everything for the web. usage: python tools/update.py [samples]   (needs Blender 5.2 and Git's bash on Windows)"""
import hashlib, json, os, subprocess, sys; from pathlib import Path
M = Path(__file__).resolve().parent.parent; os.environ["PYTHONUTF8"] = "1"; S = sys.argv[1] if len(sys.argv) > 1 else "192"; H = M / "source/room_hash.json"; BASH = next((b for b in ("C:/Program Files/Git/bin/bash.exe", "/bin/bash") if Path(b).exists()), "bash")
def go(*a): print(">", *a, flush=True); subprocess.run([str(x) for x in a], cwd=M, check=True)
def marks():                                                # what the light in a room depends on
    L = json.loads((M / "assets/data/layout.json").read_text(encoding="utf-8")); code = hashlib.md5(b"".join((M / f"tools/{f}.py").read_bytes() for f in ("build", "bl", "exhibits", "mats"))).hexdigest(); o = {}
    for r in L["rooms"]:
        q = {k: v for k, v in r.items() if k not in ("text", "hang")}; q["hang"] = [[h.get(k) for k in ("t", "x", "y", "z", "w", "h", "st")] for h in r.get("hang", [])]
        for k in ("benches", "props", "exhibits", "rugs", "voices", "hung"): q[k] = [x for x in L.get(k, []) if x.get("room") == r["id"]]
        o[r["id"]] = hashlib.md5((code + json.dumps(q, sort_keys=True)).encode()).hexdigest()
    return o
if __name__ == "__main__":
    if "--mark" in sys.argv: H.write_text(json.dumps(marks())); sys.exit(print("rooms marked as lit"))
    for f in ("content", "layout", "clean"):                # content.py reads the family's own files; without it, edit content.json by hand
        if (M / f"tools/{f}.py").exists(): go(sys.executable, f"tools/{f}.py")
    new, old = marks(), json.loads(H.read_text()) if H.exists() else {}; do = [k for k in new if new[k] != old.get(k)]; print(len(do), "rooms to light again:", *do)
    if do: go(BASH, "tools/build.sh", S, *do); go(sys.executable, "tools/shrink.py"); H.write_text(json.dumps(new))
    if (M / "tools/voices_text.mjs").exists(): go("node", "tools/voices_text.mjs"); PY = next((q for q in (M / "source/voice_env/Scripts/python.exe", M / "source/voice_env/bin/python") if q.exists()), sys.executable); go(PY, "tools/voices.py"); go(sys.executable, "tools/voices.py", "--index")          # reads aloud what is new or changed, on the graphics card or the processor
    go(sys.executable, "tools/search.py")                    # search by meaning (needs Ollama; without it the search goes by words)
    if do: print("For the 3D map: start tools/serve.py and run  node tools/mapshots.mjs", *do)
    go(sys.executable, "tools/credits.py"); print("Done. Open the museum to look, then run tools/publish.py to put it on the web.")
