// The arm that reaches out and presses a button: a pointing hand in a sleeve, on its own, so the rest of you stays where it is.
import * as T from 'three'; import { clone } from 'three/addons/utils/SkeletonUtils.js';
const V = (x, y, z) => new T.Vector3(x, y, z), ease = k => k * k * (3 - 2 * k);
export class Arm {
  constructor(scene) { this.g = new T.Group(); this.g.visible = false; this.g.matrixAutoUpdate = false; scene.add(this.g); }
  build(hands, clip, wool, shirt) {
    const h = clone(hands), m = new T.AnimationMixer(h), a = m.clipAction(clip); a.play(); a.time = clip.duration; a.paused = true; m.update(0); h.updateMatrixWorld(true); h.traverse(o => { if (/^Left/.test(o.name) && o.isMesh) o.visible = false; if (o.isMesh) o.frustumCulled = false; });
    const at = n => h.getObjectByName('Right' + n).getWorldPosition(V()), d = at('IndexDistal'), f = d.clone().sub(at('IndexProximal')).normalize(), tip = d.clone().addScaledVector(d.clone().sub(at('IndexIntermediate')).normalize(), .0235), w = at('Hand'), k = at('MiddleProximal'), side = at('IndexProximal').sub(at('LittleProximal')).normalize();          // side points to the thumb
    const y = f.clone().cross(side).normalize(), z = f.clone().negate(), x = y.clone().cross(z).normalize(); y.copy(z).cross(x).normalize(); const M = new T.Matrix4().makeBasis(x, y, z).setPosition(tip).invert(), I = new T.Group(); I.matrixAutoUpdate = false; I.matrix.copy(M); I.add(h); this.g.add(I);
    const W = w.clone().applyMatrix4(M), ax = w.clone().sub(k).normalize().transformDirection(M).lerp(V(.1, -.1, 1), .3).normalize(), S = new T.Group(); S.position.copy(W); S.quaternion.setFromUnitVectors(V(0, 1, 0), ax); this.g.add(S);
    const lathe = (pts, mat) => { const G = new T.LatheGeometry(pts.map(q => new T.Vector2(...q)), 40), q = G.attributes.position, u = G.attributes.uv; for (let i = 0; i < q.count; i++) { const X = q.getX(i), Y = q.getY(i), Z = q.getZ(i), n = Math.atan2(Z, X), b = 1 + (Y > .05 ? .04 * Math.sin(Y * 58 + Math.sin(n * 2) * 1.9) * Math.sin(n + Y * 9) + .025 * Math.sin(n * 3 + Y * 24) : 0); q.setXYZ(i, X * b * 1.06, Y, Z * b * .9); u.setXY(i, n * .045, Y); } G.computeVertexNormals(); const o = new T.Mesh(G, mat); o.frustumCulled = false; S.add(o); };
    lathe([[.0275, .02], [.0325, .004], [.0345, .004], [.0355, .012], [.0355, .05]], shirt); const p = [[.031, .05], [.0365, .021], [.039, .0195], [.04, .024], [.0402, .036], [.0392, .039], [.0402, .043]]; for (let i = 1; i <= 26; i++) p.push([.0402 + .024 * (i / 26) ** .8, .043 + .021 * i]); lathe(p, wool); this.ok = true;
  }
  // P: the spot to press; n: out of the wall; e: 0 away, 1 finger on the button; push: metres
  set(P, n, e, push, cam) {
    this.g.visible = this.ok && e > .002; if (!this.g.visible) return; const k = ease(e), E = cam.localToWorld(V(.2, -.34, .12)), d = P.clone().sub(E).normalize(), F = d.lerp(n.clone().negate(), .35).normalize(), z = F.clone().negate(), up = V(0, 1, 0).addScaledVector(V(1, 0, 0).applyQuaternion(cam.quaternion), .18), x = up.cross(z).normalize(), y = z.clone().cross(x), q = P.clone().addScaledVector(F, push - .5 * (1 - k)).add(V(.16, -.3, .1).multiplyScalar(1 - k).applyQuaternion(cam.quaternion)); this.g.matrix.makeBasis(x, y, z).setPosition(q); this.g.matrixWorldNeedsUpdate = true;
  }
}
