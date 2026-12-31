"""The view from the unfinished floor: a sea of clouds seen from above -> assets/views/clouds_far.webp"""
import cv2, numpy as np; from pathlib import Path
M = Path(__file__).resolve().parent.parent; O = M / "assets/views"; W, H = 2048, 1024; rng = np.random.default_rng(5); N = 1024; far = cv2.imread(str(O / "sea_far.webp")).astype(np.float32) / 255
def noise(f): g = rng.random((f, f)).astype(np.float32); g = np.tile(g, (3, 3)); return cv2.resize(g, (N * 3, N * 3), interpolation=cv2.INTER_CUBIC)[N:2 * N, N:2 * N]
h = sum(np.abs(noise(6 * 2 ** o) - .5) * 2 * (.52 ** o) for o in range(7)); h = h / np.percentile(h, 99.5); h = np.clip((h - .12) / .88, 0, 1) ** .8       # billows
sx = np.roll(h, -3, 1) - np.roll(h, 3, 1); sy = np.roll(h, -3, 0) - np.roll(h, 3, 0); sh = h.copy()
for i in range(1, 26): sh = np.maximum(sh, np.roll(np.roll(h, i * 3, 1), i * 2, 0) - i * .022)                                              # shadows from a low sun
lit = np.clip(.62 + sx * 2.2 + sy * 1.4, .15, 1.15) * np.clip(1 - (sh - h) * 1.7, .25, 1); c = np.stack([.62 + .33 * lit, .53 + .42 * lit, .47 + .52 * lit], 2) * (.72 + .28 * h[..., None]); c = np.clip(c, 0, 1.1)
el = np.radians(50 - 90 * (np.arange(H) + .5) / H)[:, None] * np.ones((1, W)); az = np.radians(-90 + 180 * (np.arange(W) + .5) / W)[None] * np.ones((H, 1)); d = np.where(el < -.004, 1 / np.tan(np.maximum(-el, .004)), 250); par = 1.0
u = (np.sin(az) * d * .16 + .3) * N; v = (np.cos(az) * d * .16) * N; mips = [c.astype(np.float32)]
for k in range(8): mips.append(cv2.resize(cv2.GaussianBlur(mips[-1], (0, 0), 1), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
foot = np.log2(np.maximum(1, d * d * .16 * N * (np.pi / 2 / H) * .55)); out = np.zeros((H, W, 3), np.float32)
for k in range(9): w = np.clip(1 - np.abs(np.clip(foot, 0, 8) - k), 0, 1)[..., None].astype(np.float32); s = 2 ** k; out += w * cv2.remap(mips[k], ((u / s) % (N / s)).astype(np.float32), ((v / s) % (N / s)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
hz = np.array([.95, .90, .86], np.float32); fog = (1 - np.exp(-np.maximum(d - 2, 0) * .055))[..., None]; g = out * (1 - fog) + hz * fog; hr = int(H * 50 / 90); sky = far.copy(); e = np.clip((hr - np.arange(H)) / 150, 0, 1)[:, None, None]; sky = sky * e ** .6 + hz * (1 - e ** .6); im = np.where((el > 0)[..., None], sky, g); im = cv2.GaussianBlur(im, (0, 0), .7); q = (np.clip(im, 0, 1) * 255).astype(np.uint8); cv2.imwrite(str(O / "clouds_far.webp"), q, [cv2.IMWRITE_WEBP_QUALITY, 84]); cv2.imwrite(str(O / "s/clouds_far.webp"), cv2.resize(q, (1024, 512), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 82]); cv2.imwrite(str(M / "source/views/clouds.jpg"), q)
