// Looking closely: the picture or piece you choose fills the window. Wheel or pinch zooms in and out, dragging slides across it, and one step away brings you back.
import * as T from 'three'; import { piece } from './exhibits.js';
const V = (x, y, z) => new T.Vector3(x, y, z), C = T.MathUtils.clamp, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const HIGH = { book: .8, guest: .8, vitrine: .55, train: .5, press: .35, piano: .5, telegraph: .5, quiz: .35, hive: .2, cradle: .5, globe: .15 }, CY = { phone: .84, tv: .74, clock: .75, lantern: .62, book: .85, guest: .85 };
export class View {
  constructor(app) { this.a = app; this.on = null; this.back = 0; this.p = V(); this.yaw = this.pitch = 0; this.lens = this.L = 1; this.out = 1; }
  get h() { return this.on?.h; }
  start(o) { const c = this.a.cam; if (!this.on && !this.back) { this.p.copy(c.position); this.yaw = c.rotation.y; this.pitch = c.rotation.x; } this.on = Object.assign({ z: 1, u: 0, v: 0 }, o); this.lens = 1; this.back = 0; this.out = 1; const n = o.n; this.r = V(n.z, 0, -n.x).normalize(); this.up = n.clone().cross(this.r).normalize(); }
  item(h) { const lab = h.t === 'pic' ? .19 : 0; this.start({ h, c: V(h.x + h.n[0] * (h.off || .03), h.room.y + h.y - lab / 2, h.z + h.n[1] * (h.off || .03)), n: V(h.n[0], 0, h.n[1]), w: h.w + .1, hh: h.h + .1 + lab, cut: h.t === 'tree' && h.w > h.h ? 4.2 : 0 }); this.a.sharp.close?.(h); }
  ex(x, r, s) { const a = x.a * Math.PI / 180, q = HIGH[x.k] ?? .12, f = V(Math.sin(a), 0, Math.cos(a)), p = this.a.pos; if (['fan', 'globe', 'train', 'hive', 'cradle', 'vitrine', 'phone'].includes(x.k)) f.set(p.x - x.x, 0, p.z - x.z).normalize(); f.multiplyScalar(Math.cos(q)).setY(Math.sin(q)); const t = piece(x); this.start({ x, c: V(x.x, r.y + (s.y ?? s.h * (CY[x.k] ?? .55)), x.z), n: f, w: (t ? t.w : s.w) * 2 + .06, hh: s.hh ?? Math.min(1.5, s.h * .8), min: .85, deep: t ? t.dp : 0, cut: r.kind === 'atrium' && p.distanceTo(V(0, p.y, 0)) < 9 ? Math.max(t ? t.dp : s.w, .3) + .34 : 0 }); }
  button(h, t) { this.start({ c: t.clone().add(V(-h.n[1] * .05, .035, h.n[0] * .05)), n: V(h.n[0], .3, h.n[1]).normalize(), w: .2, hh: .2, min: .6 }); }
  off() { if (this.on) { this.on = null; this.back = .001; } this.lens = 1; }
  fit() { const o = this.on, a = this.a, t = Math.tan(this.fov / 2), W = innerWidth, H = innerHeight, pw = !a.ui.panel.hidden && a.pw < W * .7 ? a.pw : 0, [t0, t1] = this.free(), fh = (H - t0 - t1) / H; return Math.max(o.min || .3, o.hh / 2 / t / fh, o.w / 2 / t * H / ((W - pw) * .92)) + (o.deep || 0); }
  free() { return [innerHeight < 520 ? 12 : 18, Math.min(innerHeight * .68, (this.a.low || 0) + 14)]; }          // what the buttons cover, above and below
  get fov() { return T.MathUtils.degToRad(this.a.fov0 || 60); }
  wpp() { return 2 * this.fit() * this.on.z * Math.tan(this.fov / 2) / innerHeight; }          // metres in one pixel
  hold() { const o = this.on; o.u = C(o.u, -o.w / 2, o.w / 2); o.v = C(o.v, -o.hh / 2, o.hh / 2); }
  zoom(k, x, y) {                                          // k above 1 comes closer; x, y: the point that stays under the finger
    const o = this.on; if (!o) { this.lens = C(this.lens * k, 1, 3.2); return; } const m = this.wpp(), z = C(o.z / k, Math.min(1, .16 / this.fit()), 1), s = 1 - z / o.z; o.u += (x - innerWidth / 2 + (this.a.sh || 0)) * m * s; { const [t0, t1] = this.free(); o.v -= (y - (innerHeight + t0 - t1) / 2) * m * s; } o.z = z; this.hold(); if (k < 1 && z === 1) { o.u = o.v = 0; if ((this.out *= k) < .62) { this.out = 1; this.a.ui.panel.hidden ? this.off() : this.a.ui.close(); } } else this.out = 1;
  }
  tap(x, y) { if (this.on.z < .7) { this.on.z = 1; this.on.u = this.on.v = 0; } else this.zoom(2.3, x, y); }
  drag(dx, dy) { const m = this.wpp(); this.on.u -= dx * m; this.on.v += dy * m; this.hold(); }
  place(dt) {                                              // after the walker's own eyes have been set
    const c = this.a.cam, L0 = this.L; this.L += (this.lens - this.L) * Math.min(1, dt * 9); if (Math.abs(this.L - this.lens) < .002) this.L = this.lens; if (this.L !== L0 || this.f0 !== this.a.fov0) { this.f0 = this.a.fov0; c.fov = 2 * Math.atan(Math.tan(this.fov / 2) / this.L) * 57.29578; c.updateProjectionMatrix(); }
    { this.n0 ??= c.near; const n = this.on?.cut ? Math.max(.06, this.p.clone().sub(this.on.c).dot(this.on.n) - this.on.cut) : this.n0; if (Math.abs(n - c.near) > .004) { c.near = n; c.updateProjectionMatrix(); } }          // the railing round the tree must not stand between you and the thing
    if (!this.on && !this.back) return; let p = c.position, y = c.rotation.y, t = c.rotation.x; if (this.on) { const o = this.on, d = this.fit() * o.z, [t0, t1] = this.free(), v = o.v - (o.h ? (t1 - t0) / 2 * this.wpp() : 0); p = o.c.clone().addScaledVector(o.n, d).addScaledVector(this.r, o.u).addScaledVector(this.up, v); y = Math.atan2(o.n.x, o.n.z); t = -Math.asin(o.n.y); } else if ((this.back += dt) > .9) { this.back = 0; return; }
    const k = this.back > .6 ? 1 - Math.exp(-dt * 22) : 1 - Math.exp(-dt * 6.5); this.p.lerp(p, k); this.yaw += wrap(y - this.yaw) * k; this.pitch += (t - this.pitch) * k; c.position.copy(this.p); c.rotation.set(this.pitch, this.yaw, 0);
  }
}
