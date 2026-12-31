// A brass button beside every label. Press it (or let your own hand press it) and the piece tells its story.
import * as T from 'three'; import { P, S, plain, phone } from './data.js'; import { canvas, ctex } from './features.js';
const ON = new T.Color('#ffcf6b'), OFF = new T.Color('#1d3f36'), o3 = new T.Object3D(); let face = null, geo = null;
const speaks = h => S.has(h.p) || P.has(h.p);
export const words = h => { const s = S.get(h.p), p = P.get(h.p); return s ? [s.id, plain(s.t + '. ' + s.x)] : [p.id, plain(`${p.name}. ${p.kin || ''}. ${(p.life || '').split(/\n### (?=Sources|Still to find)/)[0].replace(/^#+ (.*)$/gm, '$1.')}`)]; };
export class Listen {
  constructor(app) { this.a = app; this.now = null; this.press = 0; this.t = 0; }
  enter(e) {                                               // once a room is there: its buttons, two draw calls in all
    const L = e.r.hang.filter(h => h.btn && speaks(h)); if (!L.length) return; const w = this.a.world, env = e.env?.texture || w.env0;
    if (!geo) { const pr = [[0, .0], [.021, .0], [.0215, .004], [.0195, .0075], [.0155, .0085], [.0145, .006], [0, .006]].reverse().map(p => new T.Vector2(...p)); geo = [new T.LatheGeometry(pr, 28).rotateX(Math.PI / 2), new T.SphereGeometry(.0145, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, .42, 1).rotateX(Math.PI / 2)]; const [c, g] = canvas(128, 128); g.fillStyle = '#fff'; g.fillRect(0, 0, 128, 128); face = null; }
    const ring = new T.InstancedMesh(geo[0], w.own(e, new T.MeshStandardMaterial({ color: '#c99a48', metalness: 1, roughness: .28, envMap: env, envMapIntensity: 1.6, side: T.DoubleSide })), L.length), cap = new T.InstancedMesh(geo[1], w.own(e, new T.MeshStandardMaterial({ color: '#ffffff', roughness: .22, metalness: 0, envMap: env, envMapIntensity: 1.4, emissive: '#ffffff', emissiveIntensity: .16 })), L.length); cap.material.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= vColor.rgb * ( vColor.r > .5 ? 7. : 1. );'); };
    const G = new T.Group(); L.forEach((h, i) => { h.bi = i; this.put(ring, h, i, 0); this.put(cap, h, i, .006); cap.setColorAt(i, h === this.now ? ON : OFF); }); ring.frustumCulled = cap.frustumCulled = false; G.add(ring, cap); e.group.add(G); e.cap = cap; (e.off ??= []).push(() => { ring.dispose(); cap.dispose(); });
    const [c, g] = canvas(32, 32); g.fillStyle = '#ffe9b8'; g.beginPath(); g.moveTo(10, 6); g.lineTo(26, 16); g.lineTo(10, 26); g.fill(); const t = ctex(c), tri = new T.InstancedMesh(new T.PlaneGeometry(.015, .015), w.own(e, new T.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })), L.length); L.forEach((h, i) => this.put(tri, h, i, .0128)); tri.frustumCulled = false; G.add(tri); e.off.push(() => { t.dispose(); tri.dispose(); }); e.tri = tri;
  }
  put(m, h, i, z) { o3.position.set(h.btn[0] + h.n[0] * z, h.btn[1], h.btn[2] + h.n[1] * z); o3.rotation.set(0, Math.atan2(h.n[0], h.n[1]), 0); o3.updateMatrix(); m.setMatrixAt(i, o3.matrix); m.instanceMatrix.needsUpdate = true; }
  look(h, on, push = 0) { const e = this.a.world.rooms.get(h.room.id); if (!e?.cap || e.state !== 3 || h.bi === undefined || !h.btn) return; e.cap.setColorAt(h.bi, on ? ON : OFF); e.cap.instanceColor.needsUpdate = true; this.put(e.cap, h, h.bi, .006 - push * .005); this.put(e.tri, h, h.bi, .0128 - push * .005); }
  stop() { if (this.now) { const h = this.now; this.now = null; this.look(h, 0); this.a.sound.hush(); } this.bar(); }
  bar() { const b = document.querySelector('#play'), h = this.now; b.hidden = !h; if (h) { b.querySelector('p').textContent = S.has(h.p) ? plain(S.get(h.p).t) : P.get(h.p).name; } const q = document.querySelector('[data-a=listen]'); if (q) q.querySelector('span').textContent = h ? 'Stop' : 'Listen'; }
  go(h) {                                                  // walk up, lift the hand, press
    if (!speaks(h)) return; if (this.now === h) return this.stop(); this.stop(); const a = this.a; this.want = null; if (!h.btn) return this.start(h);
    const t = new T.Vector3(h.btn[0], h.room.y + h.btn[1], h.btn[2]), d = [h.n[1], -h.n[0]], n = [.78, .7, .9, 1.05].map(k => a.ground.near(t.x + h.n[0] * k - d[0] * .1, t.z + h.n[1] * k - d[1] * .1, h.room.y + (h.y > 3.6 && h.room.kind === 'stair' ? 3.5 : 0))).find(n => n && Math.hypot(n.x - t.x, n.z - t.z) < 1.4); const f = () => { a.face(t); a.view.button(h, t); this.want = { h, t, s: 0 }; }; if (n && Math.hypot(n.x - a.pos.x, n.z - a.pos.z) > .12) { if (a.go(n, f) === false) this.want = null; } else f();
  }
  start(h) { this.now = h; const s = this.a.sound; this.a.ui.see(h.p) && this.a.tree.lit(h.p); this.look(h, 1); this.bar(); const w = words(h); s.start().then(() => { if (this.now === h) s.say(w[0], w[1], () => { if (this.now === h) { this.now = null; this.look(h, 0); this.bar(); } }); }); }
  update(dt) {                                             // the eyes come close, the arm reaches out, the finger presses, and the picture fills the window
    const q = this.want, A = this.a.body.arm; if (!q) return; q.s += dt; const n = new T.Vector3(q.h.n[0], 0, q.h.n[1]), t = q.s - .45, e = A.ok ? T.MathUtils.clamp(t < .8 ? t / .55 : 1 - (t - .8) / .45, 0, 1) : 0, in_ = T.MathUtils.clamp(1 - Math.abs(t - .68) / .1, 0, 1), push = t > .6 && t < .8 ? 1 : 0;
    A.set(q.t.clone().addScaledVector(n, .0125), n, e, in_ * .005 - (1 - T.MathUtils.clamp((t - .5) / .1, 0, 1)) * .012, this.a.cam); if (push !== (q.p || 0)) { q.p = push; if (push) { this.a.sound.click?.(); this.start(q.h); } this.look(q.h, this.now === q.h, push); }
    if (t > 1.1 && !q.v) { q.v = 1; if (q.h.t) this.a.view.item(q.h); } if (t > 1.3) { A.g.visible = false; this.want = null; }
  }
  cancel() { this.want = null; const g = this.a.body.arm.g; g.visible = false; }
}
