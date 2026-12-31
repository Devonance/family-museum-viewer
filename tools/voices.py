"""Reads every story aloud with the local Kokoro voice -> assets/voices/<id>.mp3 and voices.json. Only what is new or changed is read again.
The same words are kept as text files in docs/voice-scripts/ (made by tools/voices_text.mjs), ready for another voice.
To use other voices later (ElevenLabs, say): put your own <id>.mp3 over the file and run this with --index; files made elsewhere are never overwritten.
usage: <python with kokoro_onnx> tools/voices.py [part/parts] [--threads n] [--kinds guide,story] | --index"""
import sys, json, hashlib, re, os, subprocess, tempfile, numpy as np; from pathlib import Path
M = Path(__file__).resolve().parent.parent; O = M / "assets/voices"; O.mkdir(exist_ok=True); W = M / "source/voices"; W.mkdir(exist_ok=True); H = Path.home() / ".cache/hyperframes/tts"; A = sys.argv
T = json.loads((M / "source/voices_text.json").read_text(encoding="utf-8")); kinds = A[A.index("--kinds") + 1].split(",") if "--kinds" in A else ["guide", "story"]; T = [t for t in T if t["kind"] in kinds]
VO = {0: ("am_michael", "af_bella"), 1: ("am_michael", "af_bella"), 2: ("am_fenrir", "af_heart"), 3: ("am_michael", "af_heart"), 4: ("bm_george", "af_bella"), 5: ("bm_george", "bf_emma"), 6: ("bm_george", "bf_emma")}
voice = lambda t: "af_heart" if t["kind"] == "guide" else VO[t["lv"]][int(hashlib.md5(t["id"].encode()).hexdigest(), 16) % 2]
key = lambda t: hashlib.md5((voice(t) + t["t"]).encode()).hexdigest()[:12]
def index():
    d = {}
    for f in sorted(O.glob("*.mp3")): d[f.stem] = f.name
    (O / "voices.json").write_text(json.dumps(d, separators=(",", ":"))); print(len(d), "voices,", round(sum(f.stat().st_size for f in O.glob("*.mp3")) / 1e6), "MB")
if "--index" in A: index(); sys.exit()
part, parts = map(int, next((a for a in A[1:] if re.fullmatch(r"\d+/\d+", a)), "1/1").split("/")); n = int(A[A.index("--threads") + 1]) if "--threads" in A else 4
import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = n; from kokoro_onnx import Kokoro; K = Kokoro.from_session(ort.InferenceSession(str(H / "models/kokoro-v1.0.onnx"), o, providers=["CPUExecutionProvider"]), str(H / "voices/voices-v1.0.bin"))
import soundfile as sf
def say(s): return re.sub(r"\bc\. (?=\d)", "about ", re.sub(r"\bCo\. ", "County ", re.sub(r"\bSt\. ", "Saint ", re.sub(r"\b(\d{4})-(\d{2,4})\b", r"\1 to \2", s.replace("–", " to ").replace("·", ", ")))))
def chunks(s):                                              # whole sentences, short enough for the model
    out, cur = [], ""
    for q in re.findall(r"[^.!?]+[.!?]*[\"”’)]*\s*", s):
        if len(cur) + len(q) > 320 and cur: out.append(cur); cur = ""
        while len(q) > 380: k = max(q.rfind(",", 0, 360), q.rfind(" ", 0, 360)); out.append(q[:k + 1]); q = q[k + 1:]
        cur += q
    return [c.strip() for c in out + [cur] if re.search(r"\w", c)]
for i, t in enumerate(T):
    if i % parts != part - 1: continue
    f, k = O / f"{t['id']}.mp3", W / f"{t['id']}.key"
    if f.exists() and (not k.exists() or k.read_text() == key(t)): continue
    P = []
    for j, c in enumerate(chunks(say(t["t"]))): a, sr = K.create(c, voice=voice(t), speed=.95 if t["kind"] != "guide" else .98, lang="en-gb" if voice(t)[0] == "b" else "en-us"); P += [a, np.zeros(int(sr * (.55 if j == 0 else .3)), a.dtype)]
    a = np.concatenate(P); a = a / max(.05, np.abs(a).max()) * .82; w = W / f"{t['id']}.wav"; sf.write(w, a, sr); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(w), "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2:attack=15:release=180,loudnorm=I=-18:TP=-2", "-ar", "24000", "-ac", "1", "-b:a", "40k", str(f)], check=True); w.unlink(); k.write_text(key(t)); print(i + 1, len(T), t["id"], round(len(a) / sr), "s", flush=True)
