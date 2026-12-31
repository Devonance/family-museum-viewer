// Where you can stand, how you move, and how to find the way from one place to another.
import { D, R } from './data.js';
const FL = 7, RAD = .26, EYE = 1.62;
export class Ground {
  constructor() {
    this.rooms = [...R.values()]; this.byLv = {}; for (const r of this.rooms) (this.byLv[r.lv] ??= []).push(r); this.pass = {}; for (const r of this.rooms) for (const d of r.doors) { const w = d.w / 2 - RAD; (this.pass[r.lv] ??= []).push(d.ax === 'x' ? [d.x - w, d.z - .75, d.x + w, d.z + .75] : [d.x - .75, d.z - w, d.x + .75, d.z + w]); }
    this.walls = this.rooms.flatMap(r => r.parts.map(p => ({ lv: r.lv, p })));
    this.bn = D.layout.benches.filter(b => b.y > .5).map(b => ({ lv: R.get(b.room).lv, b })); this.cache = new Map(); this.obs = D.layout.obs.map(o => ({ c: o.c, b: o.b.filter(b => !(Math.abs(b[0]) < 1.7 && b[1] < -14 && b[1] > -16) && b[1] !== -19.3) })); const L = D.layout.lift; this.lift = L;
  }
  room(x, z, y) {                                           // the room a point is in
    let best = null, bd = 9; for (const r of this.rooms) { const hy = y - r.y; if (hy < -1 || hy > 6.9) continue; const dx = Math.max(r.rect[0] - x, 0, x - r.rect[2]), dz = Math.max(r.rect[1] - z, 0, z - r.rect[3]), d = Math.hypot(dx, dz) + (hy > r.h + .6 && r.kind !== 'stair' && r.kind !== 'atrium' ? 3 : 0); if (d < bd) { bd = d; best = r; } } return bd < 2.5 ? best : null;
  }
  floors(x, z, lv) {                                        // heights one can stand on at a spot, seen from level lv
    const out = []; for (let l = Math.max(0, lv - 1); l <= Math.min(6, lv + 1); l++) {
      const g = FL * l, hasN = x > -8.75 && x < 8.75 && z < -9.2 && z > -20.75;
      if (hasN && l < 6) { if (z < -17.75 && z > -20.75 + RAD && Math.abs(x) < 8.75 - RAD && !this.bn.some(o => o.lv === l && Math.abs(x - o.b.x) < o.b.len / 2 + .2 && Math.abs(z - o.b.z) < .45)) out.push(g + 3.5); if (z >= -17.9 && z <= -11.95) { if (x > .3 + .2 && x < 3 - .2) out.push(g + 3.5 * (-12 - Math.min(-12, z)) / 5.8); if (x > -3 + .2 && x < -.3 - .2) out.push(g + 3.5 + 3.5 * Math.min(1, (z + 17.8) / 5.8)); } }
      if (this.flat(x, z, l)) out.push(l || z < 23.2 || z > 46.9 ? g : this.street(x, z));
    } return out;
  }
  street(x, z) {                                            // the steps up to the two museums
    const f = D.layout.front; if (!f) return 0; const m = f.mark, up = (e, t) => f.low * Math.min(1, Math.max(0, (z - e) / (t - e))); if (Math.abs(x) < f.half + .2 && z < f.foot) return up(f.top, f.foot); if (m && z > m.foot && Math.abs(x) < m.half + .2) return up(m.edge, m.foot); return f.low;
  }
  flat(x, z, l) {
    if (!l && z > 23.3 && z < 46.9 && Math.abs(x) > 24) return false;          // the street ends in the fog
    let ok = false; for (const r of this.byLv[l] || []) if (x > r.rect[0] + RAD && x < r.rect[2] - RAD && z > r.rect[1] + RAD && z < r.rect[3] - RAD) { ok = true; break; } if (!ok) for (const p of this.pass[l] || []) if (x > p[0] && x < p[2] && z > p[1] && z < p[3]) { ok = true; break; } if (!ok) return false;
    if (z < -9.2 && Math.abs(x) < 8.75) { if (l > 0 && x > -3 - RAD - .1 && x < -.3 + RAD && z > -17.8 - RAD - .1 && z < -12) return false; if (l < 6) { if (x > .3 - RAD && x < 3 + RAD && z < -12.05 && z > -17.9) { const h = 3.5 * (-12 - z) / 5.8; if (h < 2.25) return false; } } if (Math.abs(Math.abs(x) - 6) < .13 + RAD * .6 && Math.abs(z + 17.9) < .13 + RAD * .6 && l < 6) return false; }
    if (l < 3 && Math.abs(x - this.lift.x) < 1.0 + RAD * .7 && Math.abs(z - this.lift.z) < 1.0 + RAD * .7) return false;
    const o = this.obs[l]; if (o) { for (const c of o.c) if ((x - c[0]) ** 2 + (z - c[1]) ** 2 < c[2] ** 2) return false; for (const b of o.b) { const a = b[2] * Math.PI / 180, dx = x - b[0], dz = z - b[1], u = dx * Math.cos(a) - dz * Math.sin(a), v = dx * Math.sin(a) + dz * Math.cos(a); if (Math.abs(u) < b[3] && Math.abs(v) < b[4]) return false; } }
    for (const w of this.walls) if (w.lv === l) { const { a, b, t } = w.p, dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz), u = ((x - a[0]) * dx + (z - a[1]) * dz) / L, v = Math.abs((x - a[0]) * dz - (z - a[1]) * dx) / L; if (u > -RAD && u < L + RAD && v < t + RAD) return false; } return true;
  }
  step(x, z, y, up = .42) { let b = null, bd = up; for (const f of this.floors(x, z, Math.round(y / FL))) { const d = Math.abs(f - y); if (d <= bd) { bd = d; b = f; } } return b; }
  move(p, dx, dz) {                                         // slide along walls; p.y is the floor
    const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .09)); for (let i = 0; i < n; i++) { const ux = dx / n, uz = dz / n; for (const [a, b] of [[ux, uz], [ux, 0], [0, uz], [ux * .7 - uz * .7, uz * .7 + ux * .7], [ux * .7 + uz * .7, uz * .7 - ux * .7]]) { if (!a && !b) continue; const y = this.step(p.x + a, p.z + b, p.y); if (y != null) { p.x += a; p.z += b; p.y = y; break; } } }
  }
  clear(a, b) { const d = Math.hypot(b.x - a.x, b.z - a.z), n = Math.ceil(d / .16); let y = a.y; for (let i = 1; i <= n; i++) { y = this.step(a.x + (b.x - a.x) * i / n, a.z + (b.z - a.z) * i / n, y, .3); if (y == null) return false; } return Math.abs(y - b.y) < .35; }
  near(x, z, y) { if (this.step(x, z, y, .6) != null) return { x, z, y: this.step(x, z, y, .6) }; for (let r = .2; r < 3.2; r += .2) for (let a = 0; a < 16; a++) { const X = x + Math.cos(a * .3927) * r, Z = z + Math.sin(a * .3927) * r, Y = this.step(X, Z, y, .6); if (Y != null) return { x: X, z: Z, y: Y }; } return null; }
  path(a, b) {                                              // A* on a 0.35 m grid over all floors
    const G = .35, k = (i, j, y) => i + ',' + j + ',' + Math.round(y * 2), s = this.near(a.x, a.z, a.y), e = this.near(b.x, b.z, b.y); if (!s || !e) return null; const S = { i: Math.round(s.x / G), j: Math.round(s.z / G), y: s.y, g: 0, p: null }, ei = Math.round(e.x / G), ej = Math.round(e.z / G);
    const via = y => Math.abs(y - e.y) > 1 ? 14 * Math.abs(y - e.y) / FL : 0, H = q => { const lv = Math.abs(q.y - e.y) > 1.2; return lv ? Math.hypot(q.i * G, q.j * G + 15) + Math.hypot(e.x, e.z + 15) * .9 + via(q.y) : Math.hypot((q.i - ei) * G, (q.j - ej) * G); }; const heap = [], push = q => { heap.push(q); let c = heap.length - 1; while (c) { const p = (c - 1) >> 1; if (heap[p].f <= heap[c].f) break; [heap[p], heap[c]] = [heap[c], heap[p]]; c = p; } }, pop = () => { const t = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let c = 0; for (;;) { let m = c, x = 2 * c + 1; if (x < heap.length && heap[x].f < heap[m].f) m = x; if (x + 1 < heap.length && heap[x + 1].f < heap[m].f) m = x + 1; if (m === c) break; [heap[m], heap[c]] = [heap[c], heap[m]]; c = m; } } return t; };
    S.f = H(S); push(S); const best = new Map([[k(S.i, S.j, S.y), 0]]); let it = 0, end = null;
    while (heap.length && it++ < 90000) { const q = pop(); if (Math.abs(q.i - ei) <= 1 && Math.abs(q.j - ej) <= 1 && Math.abs(q.y - e.y) < .6) { end = q; break; } if (q.g > best.get(k(q.i, q.j, q.y)) + 1e-6) continue; for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) { if (!di && !dj) continue; const i = q.i + di, j = q.j + dj, ck = i + ',' + j + ',' + Math.round(q.y * 5); let y = this.cache.get(ck); if (y === undefined) { y = this.step(i * G, j * G, q.y, .45); if (y != null && di && dj && this.step((q.i + di * .5) * G, (q.j + dj * .5) * G, q.y, .45) == null) y = null; this.cache.set(ck, y); if (this.cache.size > 4e5) this.cache.clear(); } if (y == null) continue; const g = q.g + G * (di && dj ? 1.414 : 1), kk = k(i, j, y); if (best.has(kk) && best.get(kk) <= g) continue; best.set(kk, g); const n = { i, j, y, g, p: q }; n.f = g + H(n); push(n); } }
    if (!end) return null; const pts = [e]; for (let q = end; q; q = q.p) pts.push({ x: q.i * G, z: q.j * G, y: q.y }); pts.push(s); pts.reverse(); const out = [pts[0]]; let c = 0; while (c < pts.length - 1) { let n = Math.min(pts.length - 1, c + 60); while (n > c + 1 && !this.clear(pts[c], pts[n])) n = n - c > 12 ? n - 6 : n - 1; out.push(pts[n]); c = n; } return out;
  }
}
export { EYE };
