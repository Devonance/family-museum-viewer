// Doors that slide into the wall when somebody comes near. A shut solid door also means the room behind it need not be drawn.
import { R } from './data.js';
const key = (a, b) => a < b ? a + '|' + b : b + '|' + a;
export class Doors {
  constructor(world, sound) { this.w = world; this.s = sound; this.m = new Map(); for (const r of R.values()) for (const d of r.doors) { const k = key(r.id, d.to); if (!this.m.has(k)) this.m.set(k, { a: r.id, b: d.to, x: d.x, z: d.z, y: r.y, w: d.w, ax: d.ax, open: 0, want: 0, solid: false, has: false }); } world.shut = (a, b) => { const d = this.m.get(key(a, b)); return !!(d && d.has && d.solid && d.open < .004); }; }
  update(dt, p) {
    for (const d of this.m.values()) { if (Math.abs(p.y - d.y) > 2.5) { d.want = 0; } else { const q = Math.hypot(p.x - d.x, p.z - d.z), up = [d.a, d.b].every(i => this.w.rooms.get(i)?.state === 3), was = d.want; d.want = up && q < (was ? 3.5 : 3) + (d.w > 2.2 ? .5 : 0) ? 1 : 0; if (d.want !== was && d.has) this.s.door(d.want, d.solid); } d.open += Math.sign(d.want - d.open) * Math.min(Math.abs(d.want - d.open), dt / .75); }
    for (const e of this.w.rooms.values()) if (e.mv && e.state === 3) for (const q of e.mv) if (q.id === 'door') { const d = this.m.get(key(e.id, q.to)); if (!d) continue; d.has = true; d.solid = !!q.solid; const k = d.open * d.open * (3 - 2 * d.open) * (q.w - .05); q.o.position.x = q.p[0] + q.d[0] * k; q.o.position.z = q.p[2] + q.d[1] * k; }
  }
  block(ox, oz, p) {                                        // wait for a door that is not open yet
    for (const d of this.m.values()) { if (!d.has || d.open > .55 || Math.abs(p.y - d.y) > 1.5) continue; const [u, v, v0] = d.ax === 'x' ? [p.x - d.x, p.z - d.z, oz - d.z] : [p.z - d.z, p.x - d.x, ox - d.x]; if (Math.abs(u) < d.w / 2 && Math.abs(v) < .5 && Math.abs(v) < Math.abs(v0)) return true; } return false;
  }
}
