"""source/lm/<room>.npy -> assets/rooms/<room>.webp, cleaned of grain by the denoiser that comes with Blender (and a half-size copy for phones in assets/rooms/s/). usage: python tools/pack.py [room ...]"""
import os, sys, ctypes as C, numpy as np, concurrent.futures as cf; from pathlib import Path; from PIL import Image; from scipy import ndimage as nd
M = Path(__file__).resolve().parent.parent; O = M / "assets/rooms"; (O / "s").mkdir(exist_ok=True); RANGE = 4.0; B = Path(r"C:\Program Files\Blender Foundation\Blender 5.2\blender.shared"); N = None
if (B / "OpenImageDenoise.dll").exists():
    os.add_dll_directory(str(B)); os.environ["PATH"] = str(B) + ";" + os.environ["PATH"]; N = C.WinDLL(str(B / "OpenImageDenoise.dll")); P = C.c_void_p
    N.oidnNewDevice.restype = P; N.oidnNewDevice.argtypes = [C.c_int]; N.oidnCommitDevice.argtypes = [P]; N.oidnNewFilter.restype = P; N.oidnNewFilter.argtypes = [P, C.c_char_p]; N.oidnSetSharedFilterImage.argtypes = [P, C.c_char_p, P, C.c_int] + [C.c_size_t] * 5; N.oidnCommitFilter.argtypes = [P]; N.oidnExecuteFilter.argtypes = [P]; N.oidnReleaseFilter.argtypes = [P]; N.oidnGetDeviceError.argtypes = [P, C.POINTER(C.c_char_p)]; N.oidnGetDeviceError.restype = C.c_int
    N.oidnSetFilterBool.argtypes = [P, C.c_char_p, C.c_bool]
    dev = N.oidnNewDevice(1); N.oidnCommitDevice(dev)
def clean(a):
    if N is None: return a
    a = np.ascontiguousarray(a, np.float32); o = np.zeros_like(a); f = N.oidnNewFilter(dev, b"RT"); N.oidnSetFilterBool(f, b"hdr", True); h, w = a.shape[:2]
    for n, b in ((b"color", a), (b"output", o)): N.oidnSetSharedFilterImage(f, n, b.ctypes.data, 3, w, h, 0, 0, 0)
    N.oidnCommitFilter(f); N.oidnExecuteFilter(f); e = C.c_char_p(); k = N.oidnGetDeviceError(dev, C.byref(e)); N.oidnReleaseFilter(f)
    if k: print("denoiser:", e.value); return a
    return o
def load(f):
    a = np.nan_to_num(np.load(f).astype(np.float32)); e = a.max(-1) <= 0; i = nd.distance_transform_edt(e, return_distances=False, return_indices=True); return a[tuple(i)], e   # gaps between the charts take the nearest light, so edges stay clean
def one(f, a):
    a = np.clip(a[::-1] / RANGE, 0, 1); s = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055); im = Image.fromarray((s * 255 + .5).astype(np.uint8)); im.save(O / f"{f.stem}.webp", quality=90, method=5); im.resize((im.width // 2, im.height // 2), Image.BOX).save(O / "s" / f"{f.stem}.webp", quality=88, method=5)
fs = [M / f"source/lm/{r}.npy" for r in sys.argv[1:]] or sorted(f for f in (M / "source/lm").glob("*.npy") if not (O / f"{f.stem}.webp").exists() or (O / f"{f.stem}.webp").stat().st_mtime <= f.stat().st_mtime)
with cf.ThreadPoolExecutor(5) as ex:
    for i in range(0, len(fs), 5):
        g = fs[i:i + 5]; L = list(ex.map(load, g)); list(ex.map(one, g, [clean(a) for a, _ in L]))
print(len(fs), "lightmaps", round(sum(f.stat().st_size for f in O.glob("*.webp") if ".art" not in f.name) / 1e6, 1), "MB")
