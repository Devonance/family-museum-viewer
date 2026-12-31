"""Reads every story aloud with the local Kokoro voice -> assets/voices/<id>.mp3 and voices.json. Only what is new or changed is read again.
The same words are kept as text files in docs/voice-scripts/ (made by tools/voices_text.mjs), ready for another voice.
To use other voices later (ElevenLabs, say): put your own <id>.mp3 over the file and run this with --index; files made elsewhere are never overwritten.
One recorder at a time is enough for a graphics card; a second one can help on the processor (--cpu --back).
Uses the graphics card if onnxruntime finds one (NVIDIA: pip install onnxruntime-gpu; any card on Windows: onnxruntime-directml) and otherwise the processor (pip install onnxruntime).
If the CUDA files are not found, name their folder in the environment variable CUDA_FILES, for instance the torch/lib folder of a PyTorch with CUDA.
usage: <python with kokoro_onnx and soundfile> tools/voices.py [part/parts] [--threads n] [--kinds guide,story,life] [--cpu] [--back | --middle] | --index | --check"""
import sys, json, hashlib, re, os, time, subprocess, tempfile, numpy as np; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from spoken import say          # 1698 is read as "sixteen ninety-eight"
M = Path(__file__).resolve().parent.parent; O = M / "assets/voices"; O.mkdir(exist_ok=True); W = M / "source/voices"; W.mkdir(exist_ok=True); H = Path.home() / ".cache/hyperframes/tts"; A = sys.argv
T = json.loads((M / "source/voices_text.json").read_text(encoding="utf-8")); kinds = A[A.index("--kinds") + 1].split(",") if "--kinds" in A else ["guide", "story", "life"]; T = [t for t in T if t["kind"] in kinds]
VO = {0: ("am_michael", "af_bella"), 1: ("am_michael", "af_bella"), 2: ("am_fenrir", "af_heart"), 3: ("am_michael", "af_heart"), 4: ("bm_george", "af_bella"), 5: ("bm_george", "bf_emma"), 6: ("bm_george", "bf_emma")}
voice = lambda t: "af_heart" if t["kind"] == "guide" else VO[t["lv"]][int(hashlib.md5(t["id"].removesuffix("_x").encode()).hexdigest(), 16) % 2]
key = lambda t: hashlib.md5((voice(t) + say(t["t"])).encode()).hexdigest()[:12]
def index():
    d = {}
    for f in sorted(O.glob("*.mp3")): d[f.stem] = f.name
    (O / "voices.json").write_text(json.dumps(d, separators=(",", ":"))); print(len(d), "voices,", round(sum(f.stat().st_size for f in O.glob("*.mp3")) / 1e6), "MB")
def check():                                                # everything that can be asked for has a recording, of these very words, and it was not cut short
    T = json.loads((M / "source/voices_text.json").read_text(encoding="utf-8")); have = json.loads((O / "voices.json").read_text()); bad = []; ids = {t["id"] for t in T}
    L, C = (json.loads((M / f"assets/data/{f}.json").read_text(encoding="utf-8")) for f in ("layout", "content"))
    want = {p["id"] for p in C["people"]} | {s["id"] for s in C["stories"]} | {s["id"] for s in L.get("stories2", [])} | {f"level{l['n']}" for l in L["levels"]} | {"room_" + r["id"] for r in L["rooms"] if r.get("text")}; bad += [f"{i}: no script" for i in sorted(want - ids)]
    for t in T:
        f, k = O / f"{t['id']}.mp3", W / f"{t['id']}.key"
        if t["id"] not in have or not f.exists(): bad.append(f"{t['id']}: no recording"); continue
        if k.exists() and k.read_text() != key(t): bad.append(f"{t['id']}: the words have changed since it was read")
        s = f.stat().st_size / (3000 if t["kind"] == "life" and k.exists() else 5000); v = len(say(t["t"])) / max(s, .1)
        if k.exists() and not 7 < v < 21: bad.append(f"{t['id']}: {len(say(t['t']))} letters in {s:.0f} seconds")
    print(*("VOICE " + b for b in bad), sep="\n"); print(len(T), "texts,", len(bad), "voices missing or wrong"); return bad
if "--index" in A: index(); sys.exit()
if "--check" in A: sys.exit(bool(check()))
part, parts = map(int, next((a for a in A[1:] if re.fullmatch(r"\d+/\d+", a)), "1/1").split("/")); n = int(A[A.index("--threads") + 1]) if "--threads" in A else 4
import onnxruntime as ort; from kokoro_onnx import Kokoro
def session():                                              # the graphics card first, the processor if there is none or it does not start
    o = ort.SessionOptions(); o.intra_op_num_threads = n; o.log_severity_level = 3; m = str(H / "models/kokoro-v1.0.onnx"); have = ort.get_available_providers()
    if "CUDAExecutionProvider" in have and "--cpu" not in A and hasattr(ort, "preload_dlls"):
        try: q = M / "source/cuda_files.txt"; ort.preload_dlls(directory=os.environ.get("CUDA_FILES") or (q.read_text().strip() if q.exists() else None))
        except Exception as e: print("CUDA files:", e)
    for g in [] if "--cpu" in A else ["CUDAExecutionProvider", "DmlExecutionProvider", "CoreMLExecutionProvider"]:
        if g not in have: continue
        try:
            s = ort.InferenceSession(m, o, providers=[(g, {"arena_extend_strategy": "kSameAsRequested"}) if g[:2] == "CU" else g, "CPUExecutionProvider"])
            if s.get_providers()[0] == g: Kokoro.from_session(s, str(H / "voices/voices-v1.0.bin")).create("Hello.", voice="af_heart"); return s
        except Exception as e: print(g, "did not start:", str(e)[:200])
    return ort.InferenceSession(m, o, providers=["CPUExecutionProvider"])
if os.name == "nt": import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)          # everything else on this computer goes first
else: os.nice(10)
Z = session(); print("reading on", Z.get_providers()[0], flush=True); K = Kokoro.from_session(Z, str(H / "voices/voices-v1.0.bin"))
import soundfile as sf
def chunks(s):                                              # whole sentences, short enough for the model
    out, cur = [], ""
    for q in re.findall(r"[^.!?]+[.!?]*[\"”’)]*\s*", s):
        if len(cur) + len(q) > 320 and cur: out.append(cur); cur = ""
        while len(q) > 380: k = max(q.rfind(",", 0, 360), q.rfind(" ", 0, 360)); out.append(q[:k + 1]); q = q[k + 1:]
        cur += q
    return [c.strip() for c in out + [cur] if re.search(r"\w", c)]
def put(a, b):                                              # somebody may just be listening to the old one
    for i in range(60):
        try: return a.replace(b)
        except PermissionError: time.sleep(1)
    a.replace(b)
def read(c, **o):                                           # if the graphics card gives up half way, the processor goes on
    global K, Z
    try: return K.create(c, **o)
    except Exception as e:
        if Z.get_providers()[0] == "CPUExecutionProvider": raise
        print("the graphics card stopped, going on with the processor:", str(e)[:160], flush=True); A.append("--cpu"); Z = session(); K = Kokoro.from_session(Z, str(H / "voices/voices-v1.0.bin")); return K.create(c, **o)
Q = list(enumerate(T)); Q = Q[::-1] if "--back" in A else Q[len(Q) // 2:] + Q[:len(Q) // 2] if "--middle" in A else Q          # --back: from the end, --middle: from half way, to help a recorder that began at the front
for i, t in Q:
    if i % parts != part - 1: continue
    f, k = O / f"{t['id']}.mp3", W / f"{t['id']}.key"
    if f.exists() and (not k.exists() or k.read_text() == key(t)): continue
    P = []
    for j, c in enumerate(chunks(say(t["t"]))): a, sr = read(c, voice=voice(t), speed=.95 if t["kind"] != "guide" else .98, lang="en-gb" if voice(t)[0] == "b" else "en-us"); P += [a, np.zeros(int(sr * (.55 if j == 0 else .3)), a.dtype)]
    a = np.concatenate(P); a = a / max(.05, np.abs(a).max()) * .82; w = W / f"{t['id']}~{os.getpid()}.wav"; sf.write(w, a, sr); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(w), "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2:attack=15:release=180,loudnorm=I=-18:TP=-2", "-ar", "24000", "-ac", "1", "-b:a", "24k" if t["kind"] == "life" else "40k", str(w.with_suffix(".mp3"))], check=True); w.unlink(); put(w.with_suffix(".mp3"), f); k.write_text(key(t)); print(i + 1, len(T), t["id"], round(len(a) / sr), "s", flush=True)
