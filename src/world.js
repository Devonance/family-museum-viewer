// Rooms: loading, surfaces, light, and which of them can be seen.
import * as T from 'three';
import { relabel } from './labels.js'; import { D, R, quality, phone } from './data.js';
const RANGE = 4, SMALL = quality === 'low' ? 's/' : '', V3 = T.Vector3;
export const Lv = T.Color;
// ---- files
export async function bin(url) {
  let b = await (await fetch(url)).arrayBuffer(); const m = new Uint8Array(b, 0, 2);
  if (m[0] === 0x1f && m[1] === 0x8b) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const n = new DataView(b).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), K = { u1: Uint8Array, i1: Int8Array, i2: Int16Array, u2: Uint16Array, u4: Uint32Array, f4: Float32Array }, a = {};
  for (const [k, [o, c, t]] of Object.entries(h.b)) a[k] = new K[t](b, 4 + n + o, c); return { h, a };
}
const blank = (() => { const t = new T.DataTexture(new Uint8Array([128, 128, 255, 255]), 1, 1); t.needsUpdate = true; return t; })();
class Cache {                                              // textures, counted by the rooms that use them
  constructor() { this.m = new Map(); }
  get(url, srgb, repeat = true, aniso = quality === 'low' ? 2 : 8) {
    let e = this.m.get(url);
    if (!e) { e = { n: 0, t: null }; this.m.set(url, e); e.p = fetch(url).then(r => { if (!r.ok) throw new Error(url); return r.blob(); }).then(b => createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' })).then(i => { const t = new T.Texture(i); t.flipY = false; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = aniso; t.needsUpdate = true; e.t = t; return t; }).catch(x => { console.warn('no picture', url, x.message); e.t = blank; return blank; }); }
    e.n++; return e.p;
  }
  drop(url) { const e = this.m.get(url); if (e && --e.n <= 0) { e.p.then(t => { if (e.n <= 0 && t !== blank) { t.image?.close?.(); t.userData.base?.close?.(); t.dispose(); } }); this.m.delete(url); } }
}
export const tex = new Cache();
const f32 = (a, k, o, n) => { const r = new Float32Array(a.length); for (let i = 0; i < a.length; i++) r[i] = a[i] * k + o[i % n]; return r; };
export function geom(h, a, p) {
  const g = new T.BufferGeometry(), n = new Float32Array(a[p + 'n'].length); for (let i = 0; i < n.length; i++) n[i] = a[p + 'n'][i] / 127;
  g.setAttribute('position', new T.BufferAttribute(f32(a[p + 'p'], h.k, h.o, 3), 3)); g.setAttribute('normal', new T.BufferAttribute(n, 3)); g.setAttribute('uv', new T.BufferAttribute(f32(a[p + 'u'], h.uk, h.uo, 2), 2)); g.setIndex(new T.BufferAttribute(a[p + 'i'], 1));
  if (a[p + 'l']) g.setAttribute('uv1', new T.BufferAttribute(f32(a[p + 'l'], 1 / 65535, [0, 0], 2), 2)); for (const [m, s, c] of h.g) g.addGroup(s, c, m); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}
// ---- surfaces: three maps hold colour | normal x, normal y, height | occlusion, roughness, metal
const LIGHT = `
#if defined( RE_IndirectDiffuse )
  vec3 bk = vec3(0.);
  #ifdef USE_LIGHTMAP
    bk = texture2D( lightMap, vLightMapUv ).rgb * ${RANGE.toFixed(1)};
  #endif
  #ifdef VLIGHT
    bk = vL * vL * ${RANGE.toFixed(1)};
  #endif
  #ifdef BUMPLIT
    vec3 upV = normalize( ( viewMatrix * vec4( 0., 1., 0., 0. ) ).xyz ), Lg = normalize( nonPerturbedNormal + upV * .75 );
    bk *= clamp( max( dot( normal, Lg ), 0. ) / max( dot( nonPerturbedNormal, Lg ), .2 ), .25, 1.6 );
  #endif
  irradiance += bk * PI;
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
  vec3 rv = reflect( - geometryViewDir, geometryNormal ); rv = normalize( mix( rv, geometryNormal, pow4( material.roughness ) ) ); rv = inverseTransformDirection( rv, viewMatrix );
  #ifdef BOXENV
    vec3 bmx = ( uBMax - vWP ) / rv, bmn = ( uBMin - vWP ) / rv, bfm = max( bmx, bmn ); rv = vWP + rv * max( min( min( bfm.x, bfm.y ), bfm.z ), 0. ) - uBPos;
  #endif
  float locc = 1.;
  #if defined( USE_LIGHTMAP ) || defined( VLIGHT )
    locc = clamp( dot( bk, vec3( .333 ) ) / uMean, .12, 1.5 );
  #endif
  radiance += textureCubeUV( envMap, envMapRotation * rv, material.roughness ).rgb * envMapIntensity * locc;
#endif`;
// the sky of the misty morning outside, and the fog that hides both ends of the street and the top of the tower
export const SKYC = `vec3 skyc(vec3 d){ vec3 c=mix(vec3(.60,.70,.82),vec3(.16,.34,.68),smoothstep(-.02,.7,d.y)); float s=max(dot(d,vec3(.486,.670,.562)),0.); return c+vec3(.42,.30,.16)*pow(s,8.)+vec3(3.,2.6,1.9)*pow(s,900.); }
float hh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));} float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec4 fogc(vec3 w,vec3 eye,float t){ float n=n3(vec3(w.x*.12+t*.05,w.y*.16,w.z*.12+t*.03))-.5; float n2=n3(vec3(w.x*.45-t*.09,w.y*.5,w.z*.45))-.5; float fx=smoothstep(20.5,31.,abs(w.x)+n*7.+n2*2.5), fy=smoothstep(26.,42.,w.y+n*9.+n2*2.); vec3 c=mix(vec3(.50,.57,.66),vec3(.80,.81,.82),clamp(.42+n*.75+n2*.45+w.y*.012,0.,1.)); return vec4(c,1.-(1.-fx)*(1.-fy)); }`;
export function foggy(m, time) { m.onBeforeCompile = s => { s.uniforms.uFT = time; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vFW;').replace('#include <project_vertex>', '#include <project_vertex>\nvFW=(modelMatrix*vec4(transformed,1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vFW; uniform float uFT;\n' + SKYC).replace('#include <opaque_fragment>', '#include <opaque_fragment>\n{ vec4 fg=fogc(vFW,cameraPosition,uFT); gl_FragColor.rgb=mix(gl_FragColor.rgb,fg.rgb,fg.a); }'); }; m.customProgramCacheKey = () => 'foggy'; return m; }
const INNER = `                                              // interior mapping: the rooms behind the glass, worked out for every ray, with nothing built there
float ih(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*4371.5); }
vec3 inroom(vec3 wp, vec3 N, vec3 d, float px){ vec3 t=normalize(cross(vec3(0.,1.,0.),N)); bool hi=wp.y>11.; float H=hi?6.5:7.4, W=hi?6.:11., Z=hi?7.:9.5; vec3 ro=vec3(dot(wp-vec3(0.,0.,58.6),t), hi?wp.y-16.6:wp.y, .06), rd=vec3(dot(d,t), d.y, max(-dot(d,N),.02)); if(!hi) ro.x=dot(wp,t);
  vec3 k=vec3(rd.x>0.?(W-ro.x)/rd.x:(-W-ro.x)/min(rd.x,-1e-4), rd.y>0.?(H-ro.y)/max(rd.y,1e-4):-ro.y/min(rd.y,-1e-4), (Z-ro.z)/rd.z); float m=min(k.x,min(k.y,k.z)); vec3 p=ro+rd*m, c; vec2 q; float lit, aw=px*(1.+m/max(distance(wp,cameraPosition),1.))/max(rd.z,.25)+.012;
  if(m==k.y){ if(rd.y<0.){ q=p.xz*1.1; q=(abs(fract(q*.5)-.5)-.25)/(aw*1.1); q=clamp(q,-1.,1.); c=mix(vec3(.62,.56,.48),vec3(.2,.17,.15),.5+.5*q.x*q.y); lit=.55+.9*exp(-1.2*abs(fract(p.x/6.6+.5)-.5)*6.6); } else { q=abs(fract(p.xz/vec2(2.2,2.4))-.5); float f=smoothstep(.40-aw*.4,.40+aw*.4,max(q.x,q.y)); c=mix(vec3(.42,.07,.05),vec3(.86,.78,.64),f); lit=.85; } }
  else { q=vec2(m==k.x?p.z:p.x,p.y); lit=.62+.5*smoothstep(0.,H,p.y); float dm=.5+.5*sin(q.x*9.+sin(q.y*7.)*1.3)*sin(q.y*6.); c=mix(vec3(.33,.028,.035),vec3(.47,.06,.055),smoothstep(.4,.6,dm)*.45); c=mix(vec3(.7,.64,.54)*(.86+.14*smoothstep(.06,.06+aw,abs(fract(q.x/1.1)-.5)*1.1)),c,smoothstep(1.-aw,1.+aw,q.y)); c=mix(c,vec3(.8,.72,.58)*(.8+.2*sin(q.y*26.)*smoothstep(.12,.02,aw)),smoothstep(H-.75-aw,H-.75+aw,q.y));
    vec2 g=vec2(floor(q.x/2.3),0.); vec2 u=vec2((fract(q.x/2.3)-.5)*2.3,q.y-2.35); float s=.42+.24*ih(g); vec2 a=abs(u)-vec2(s,s*(.7+.6*ih(g+3.))); float e=max(a.x,a.y), n=ih(floor(u*5.)+g*7.); vec3 pc=mix(vec3(.24,.18,.13),vec3(.52,.43,.32),smoothstep(-.3,.4,u.y+.12*sin(u.x*9.+g.x)))*(1.-.55*smoothstep(.22,.1,length(u*vec2(1.2,.9)-vec2(0.,-.05)))); pc=mix(vec3(.80,.55,.22)*(.6+.6*smoothstep(0.,-.085,e)),pc,smoothstep(-.085+aw*.5,-.085-aw*.5,e)); lit*=mix(1.,.72,smoothstep(.3,.0,e)); c=mix(pc,c,smoothstep(-aw*.5,aw*.5,e)); }
  c=pow(c,vec3(1.75)); { vec3 b=vec3(W-abs(p.x),min(p.y,H-p.y),Z-p.z); b=smoothstep(vec3(-.3),vec3(1.1),b); lit*=(.45+.55*b.x)*(.5+.5*b.y)*(.5+.5*b.z); } c*=lit*1.2;
  { float zc=3.6, s=(zc-ro.z)/rd.z; if(s>0.&&s<m){ vec3 r=ro+rd*s; float x=(fract(r.x/3.3)-.5)*3.3, w=r.y>H-1.1||r.y<.6?.42:.3; { float a=clamp(x/w,-1.,1.); vec3 cc=(r.y>H-1.1||r.y<.6?vec3(.55,.45,.3):vec3(.30,.045,.035))*(.2+.9*sqrt(1.-a*a))*(.6+.45*r.y/H)*(1.-.3*a); float k2=smoothstep(w+aw*.4,w-aw*.4,abs(x)); c=mix(c,cc,k2); if(k2>.5) m=s; } } }
  vec3 gl=vec3(0.); for(int i=-1;i<=1;i++){ vec3 L=vec3(float(i)*6.6,H-2.3,5.6)-ro; vec3 dn=normalize(rd); float b=dot(L,dn); if(b>0.){ float dd=length(L-dn*b); gl+=vec3(1.,.72,.40)*(.9*exp(-dd*dd*26.)+.13*exp(-dd*1.6)); if(b<m*length(rd)+.2) gl+=vec3(1.6,1.2,.7)*smoothstep(.17,.1,abs(dd)); } } return c*vec3(1.15,.93,.68)*1.05+gl; }
`;
const NORMAL = `
#ifdef USE_NORMALMAP_TANGENTSPACE
  vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz; mapN.xy = ( mapN.xy * 2. - 1. ) * normalScale; mapN.z = sqrt( max( 1. - dot( mapN.xy, mapN.xy ), .04 ) ); normal = normalize( tbn * mapN );
#endif`;
export function patch(m, o = {}) {                         // o: vlight, bump, room (uniforms for box reflections), deep (parallax depth in uv)
  const def = m.defines = { ...(m.defines || {}) }; if (o.vlight) def.VLIGHT = 1; if (o.bump) def.BUMPLIT = 1; if (o.room) def.BOXENV = 1; if (o.deep) def.DEEP = 1; if (o.fog) def.FOGGY = 1; const U = { uBMin: { value: new V3(-99, -99, -99) }, uBMax: { value: new V3(99, 99, 99) }, uBPos: { value: new V3() }, uMean: { value: .5 }, uDeep: { value: o.deep || 0 }, uRep: { value: m.userData.rep || 1 }, uFT: o.fog || { value: 0 } }; m.userData.u = U; m.userData.o = o;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;\nuniform float uRep;\n#ifdef VLIGHT\nattribute vec3 aL;\nvarying vec3 vL;\n#endif').replace('#include <uv_vertex>', '#include <uv_vertex>\n#ifdef USE_MAP\nvMapUv *= uRep;\n#endif\n#ifdef USE_NORMALMAP\nvNormalMapUv *= uRep;\n#endif\n#ifdef USE_ROUGHNESSMAP\nvRoughnessMapUv *= uRep;\n#endif\n#ifdef USE_METALNESSMAP\nvMetalnessMapUv *= uRep;\n#endif\n#ifdef USE_AOMAP\nvAoMapUv *= uRep;\n#endif').replace('#include <project_vertex>', '#include <project_vertex>\nvec4 wp4 = vec4( transformed, 1. );\n#ifdef USE_INSTANCING\nwp4 = instanceMatrix * wp4;\n#endif\nvWP = ( modelMatrix * wp4 ).xyz;\n#ifdef VLIGHT\nvL = aL;\n#endif');
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;\nuniform vec3 uBMin, uBMax, uBPos; uniform float uMean, uDeep;\n#ifdef VLIGHT\nvarying vec3 vL;\n#endif\n#ifdef FOGGY\nuniform float uFT;\n' + SKYC + '\n#endif').replace('#include <opaque_fragment>', '#include <opaque_fragment>\n#ifdef FOGGY\n{ vec4 fg=fogc(vWP,cameraPosition,uFT); gl_FragColor.rgb=mix(gl_FragColor.rgb,fg.rgb,fg.a); }\n#endif').replace('#include <lights_fragment_maps>', LIGHT).replace('#include <normal_fragment_maps>', NORMAL);
    if (o.inner) f = f.replace('void main() {', INNER + 'void main() {').replace(NORMAL, `vec3 wn = inverseTransformDirection( normalize( vNormal ), viewMatrix ); vec3 wt = normalize( cross( vec3( 0., 1., 0. ), wn ) ); vec2 pc = floor( vec2( dot( vWP, wt ) / .7 + .5, ( vWP.y - .92 ) / .82 ) ); vec2 tl = ( vec2( ih( pc ), ih( pc + 9. ) ) - .5 ) * .035 + .006 * sin( vWP.y * vec2( 5., 7. ) + dot( vWP, wt ) * vec2( 6., 4. ) ); normal = normalize( ( viewMatrix * vec4( normalize( wn + wt * tl.x + vec3( 0., tl.y, 0. ) ), 0. ) ).xyz );`).replace('#include <opaque_fragment>', `{ vec3 dv = normalize( vWP - cameraPosition ); float fr = .04 + .96 * pow( 1. - clamp( -dot( dv, wn ), 0., 1. ), 5. ); outgoingLight = outgoingLight + inroom( vWP, wn, dv, length( fwidth( vWP ) ) ) * ( 1. - fr ) * .92; }\n#include <opaque_fragment>`);
    if (o.deep) {                                          // the surface has real depth close up
      for (const c of ['map_fragment', 'roughnessmap_fragment', 'metalnessmap_fragment', 'normal_fragment_begin', 'aomap_fragment']) f = f.replace(`#include <${c}>`, T.ShaderChunk[c].replace(/vMapUv|vRoughnessMapUv|vMetalnessMapUv|vNormalMapUv|vAoMapUv/g, 'pUv')); f = f.replace(/vNormalMapUv/g, 'pUv');
      f = f.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
        vec2 pUv = vMapUv; { float dst = length( vViewPosition ); if ( dst < 5. ) { vec3 q0 = dFdx( vViewPosition ), q1 = dFdy( vViewPosition ); vec2 s0 = dFdx( vMapUv ), s1 = dFdy( vMapUv ); vec3 Nn = normalize( cross( q0, q1 ) ); vec3 q1p = cross( q1, Nn ), q0p = cross( Nn, q0 ); vec3 Tt = q1p * s0.x + q0p * s1.x, Bb = q1p * s0.y + q0p * s1.y; float idt = max( dot( Tt, Tt ), dot( Bb, Bb ) ); idt = idt == 0. ? 0. : inversesqrt( idt );
          vec3 vd = normalize( vViewPosition ); vec3 vt = vec3( dot( vd, Tt * idt ), dot( vd, Bb * idt ), abs( dot( vd, Nn ) ) ); float fade = 1. - smoothstep( 3., 5., dst ); vec2 st = - vt.xy / max( vt.z, .3 ) * uDeep * fade / 10.; float h = 1., pr = 1., cur = texture2D( normalMap, pUv ).b, last = cur;
          for ( int i = 0; i < 10; i ++ ) { if ( cur >= h ) break; pr = last; last = cur; h -= .1; pUv += st; cur = texture2D( normalMap, pUv ).b; } float a = cur - h, b = ( h + .1 ) - last; pUv -= st * clamp( a / max( a + b, 1e-4 ), 0., 1. ); } }`);
    }
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => `p${+!!o.vlight}${+!!o.bump}${+!!o.room}${+!!o.deep}${+!!o.fog}${+!!o.inner}`; return m;
}
const DEEP = /cobble|brick|drystone|stonefire|limestone|fl_flag|gravel|hull|fl_old|paving|w_earth|soil/;
export class World {
  constructor(renderer, scene) {
    this.r = renderer; this.scene = scene; this.rooms = new Map(); this.time = { value: 0 }; this.queue = []; this.busy = 0; this.max = phone ? 6 : quality === 'low' ? 9 : 16; this.up = [];
    this.pm = new T.PMREMGenerator(renderer); const s0 = new T.Scene(); s0.background = new T.Color(.35, .31, .27); this.env0 = this.pm.fromScene(s0, 0, .1, 100, { size: 128 }).texture;
    this.cubeRT = new T.WebGLCubeRenderTarget(128, { type: T.HalfFloatType, generateMipmaps: false }); this.cubeCam = new T.CubeCamera(.05, 80, this.cubeRT); this.portals = new Map(); for (const r of R.values()) this.portals.set(r.id, this.makePortals(r)); this.models = new Map(); this.onroom = () => {};
  }
  makePortals(r) {                                         // openings through which another room can be seen
    const out = []; for (const f of r.faces) for (const h of f.holes) if (h.k === 'door') { const A = u => [f.p[0] + f.d[0] * u, f.p[1] + f.d[1] * u], a = A(h.u0), b = A(h.u1), c = A((h.u0 + h.u1) / 2); out.push({ to: h.to, c: new V3(c[0], r.y, c[1]), n: new V3(f.n[0], 0, f.n[1]), w: h.u1 - h.u0, h: h.y1, q: [new V3(a[0], r.y + h.y0, a[1]), new V3(b[0], r.y + h.y0, b[1]), new V3(b[0], r.y + h.y1, b[1]), new V3(a[0], r.y + h.y1, a[1])] }); }
    const flat = (to, x0, z0, x1, z1, y) => R.has(to) && out.push({ to, hole: 1, c: new V3((x0 + x1) / 2, y, (z0 + z1) / 2), q: [new V3(x0, y, z0), new V3(x1, y, z0), new V3(x1, y, z1), new V3(x0, y, z1)] });
    if (r.kind === 'atrium' && r.lv > 0) flat('a' + (r.lv - 1), -4.2, -4.2, 4.2, 4.2, r.y); if (r.kind === 'atrium' && r.lv < 6) flat('a' + (r.lv + 1), -4.2, -4.2, 4.2, 4.2, r.y + 7); if (r.kind === 'stair') { if (r.lv) flat('n' + (r.lv - 1), -3, -17.8, -.3, -12, r.y); flat('n' + (r.lv + 1), -3, -17.8, -.3, -12, r.y + 7); }
    return out;
  }
  // ---- which rooms are visible: follow the doorways, narrowing the view each time
  visible(cam, cur) {
    const seen = new Map([[cur, 0]]), inv = cam.matrixWorldInverse, pm = cam.projectionMatrix, pos = cam.position, v = new V3(), near = .06;
    const clip = (q, rc) => { const p = q.map(a => v.copy(a).applyMatrix4(inv).clone()), o = []; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length], ia = a.z < -near, ib = b.z < -near; if (ia) o.push(a); if (ia !== ib) o.push(a.clone().lerp(b, (-near - a.z) / (b.z - a.z))); } if (o.length < 3) return null; let x0 = 9, y0 = 9, x1 = -9, y1 = -9; for (const a of o) { a.applyMatrix4(pm); x0 = Math.min(x0, a.x); x1 = Math.max(x1, a.x); y0 = Math.min(y0, a.y); y1 = Math.max(y1, a.y); } const n = [Math.max(x0, rc[0]), Math.max(y0, rc[1]), Math.min(x1, rc[2]), Math.min(y1, rc[3])]; return n[0] < n[2] && n[1] < n[3] ? n : null; };
    const go = (id, rc, dep, from) => { if (dep > 7) return; for (const o of this.portals.get(id)) { if (o.to === from || (!o.hole && this.shut?.(id, o.to))) continue; const near_ = !o.hole && Math.abs((pos.x - o.c.x) * o.n.x + (pos.z - o.c.z) * o.n.z) < .7 && Math.hypot(pos.x - o.c.x, pos.z - o.c.z) < o.w / 2 + .5 && Math.abs(pos.y - o.c.y - 1.6) < 2; const n = near_ ? [-1, -1, 1, 1] : clip(o.q, rc); if (!n) continue; if (!near_ && !o.hole && (pos.x - o.c.x) * o.n.x + (pos.z - o.c.z) * o.n.z < 0) continue; if (!seen.has(o.to) || seen.get(o.to) > dep + 1) seen.set(o.to, dep + 1); go(o.to, n, dep + 1, id); } };
    go(cur, [-1, -1, 1, 1], 0, null); return seen;
  }
  update(cam, cur, dt) {
    this.time.value += dt; const vis = this.visible(cam, cur), want = new Map(vis); this.vis = vis; for (const o of this.portals.get(cur)) if (!want.has(o.to)) want.set(o.to, 2); if (!phone) for (const o of this.portals.get(cur)) for (const q of this.portals.get(o.to)) if (!want.has(q.to)) want.set(q.to, 5);
    const now = performance.now(); let ready = true;
    for (const [id, d] of [...want].sort((a, b) => a[1] - b[1])) { const e = this.room(id); e.used = now; if (e.state === 0 && this.busy < 2) this.load(e); if (vis.has(id) && d < 2 && e.state < 3) ready = false; }
    for (const e of this.rooms.values()) { const on = vis.has(e.id) && e.state === 3 && !(e.r.kind === 'street' && R.get(cur).kind === 'garden'); e.group.visible = on; if (on) for (const f of e.tick) f(this.time.value, cam); if (e.veils) for (const w of e.veils) { const s = this.rooms.get(w.to); w.mesh.visible = !(s && s.state === 3); if (w.mesh.visible) ready = ready && !vis.has(w.to); } }
    const old = [...this.rooms.values()].filter(e => e.state === 3 && !want.has(e.id)).sort((a, b) => a.used - b.used); let n = [...this.rooms.values()].filter(e => e.state === 3).length; while (n > this.max && old.length) { this.unload(old.shift()); n--; }
    const t0 = performance.now(); while (this.up.length && performance.now() - t0 < 5) this.up.shift()(); return ready;
  }
  room(id) { let e = this.rooms.get(id); if (!e) { e = { id, r: R.get(id), state: 0, group: new T.Group(), tex: [], tick: [], mats: [], used: 0 }; e.group.position.y = e.r.y; e.group.visible = false; e.group.name = id; this.rooms.set(id, e); this.scene.add(e.group); } return e; }
  tx(e, url, srgb, rep) { e.tex.push(url); return tex.get(url, srgb, rep); }
  async surface(e, k, o) { const fog = e.r.kind === 'street' ? this.time : null;                                 // one surface of the material list
    const m = D.mats[k], c = new T.Color(m.c); if (k === 'lamp') return this.own(e, new T.MeshBasicMaterial({ color: new T.Color(9, 7.4, 5) })); if (k === 'laylight') return this.own(e, new T.MeshBasicMaterial({ color: e.r.style === 'atr0' ? new T.Color(1.5, 1.7, 2.1) : new T.Color(2.1, 2.2, 2.3), side: T.DoubleSide })); if (k === 'pane') { const s = new T.MeshStandardMaterial({ color: '#cfd8d8', roughness: .05, metalness: 0, envMap: this.env0, envMapIntensity: 1.5, transparent: true, opacity: .13, depthWrite: false }); return this.own(e, patch(s, { vlight: 1, room: 1, fog })); } if (k === 'litpane') { const s = new T.MeshStandardMaterial({ color: '#0b0a09', roughness: .03, metalness: 0, envMap: this.env0, envMapIntensity: 1.5 }); return this.own(e, patch(s, { vlight: 1, room: 1, fog, inner: 1 })); } if (k === 'clockface') { const m = this.own(e, new T.MeshBasicMaterial({ color: new T.Color(1.05, .95, .74) })); return fog ? foggy(m, fog) : m; } if (k === 'glow') { const m = this.own(e, new T.MeshBasicMaterial({ color: fog ? new T.Color(1.15, .72, .34) : new T.Color(2.2, 1.35, .6) })); return fog ? foggy(m, fog) : m; }
    const s = new T.MeshStandardMaterial({ color: c, roughness: m.r, metalness: m.m, envMap: this.env0, envMapIntensity: 1 }); if (k === 'grass' || k === 'hedge') s.side = T.DoubleSide;
    if (m.t) { const b = `assets/tex/${SMALL}${m.t}_`, [a, n, r] = await Promise.all([this.tx(e, b + 'c.webp', true), this.tx(e, b + 'n.webp'), quality === 'low' && !m.m ? null : this.tx(e, b + 'r.webp')]); s.map = a; s.normalMap = n; s.normalScale.set(m.n, m.n); if (r) { s.roughnessMap = r; s.metalnessMap = m.m ? r : null; if (m.a) { s.aoMap = r; } } s.userData.rep = m.s ? 1 / m.s : 1; } else s.userData.rep = 1;
    if (o.lm) s.lightMap = o.lm; return this.own(e, patch(s, { vlight: !o.lm, bump: !!m.t, room: 1, fog, deep: quality === 'high' && o.lm && m.t && DEEP.test(k) ? .028 / (m.s || 1) * (k === 'cobble' ? 1.6 : 1) : 0 }));
  }
  own(e, m) { e.mats.push(m); return m; }
  async movers(e, h, a) {                                  // doors, wheels, pendulums: each part turns or slides about its own point
    const mm = await Promise.all(h.mv.mats.map(k => this.surface(e, k, {}))), g = geom(h.mv, a, 'k'); g.setAttribute('aL', new T.BufferAttribute(a.kc, 3, true)); e.mv = h.mv.q.map((q, i) => { const s = new T.BufferGeometry(); for (const k in g.attributes) s.setAttribute(k, g.attributes[k]); s.setIndex(g.index); const b = new T.Box3(), v = new V3(); for (const w of g.groups) if (w.materialIndex >> 6 === i) { s.addGroup(w.start, w.count, w.materialIndex & 63); for (let j = w.start; j < w.start + w.count; j += 3) b.expandByPoint(v.fromBufferAttribute(g.attributes.position, g.index.getX(j))); } s.boundingSphere = b.getBoundingSphere(new T.Sphere()); s.boundingSphere.radius *= 1.1; const o = new T.Group(), m = new T.Mesh(s, mm); o.position.set(...q.p); m.position.set(-q.p[0], -q.p[1], -q.p[2]); o.add(m); e.group.add(o); return { ...q, o, m }; });
  }
  async model(name) { if (!this.models.has(name)) this.models.set(name, bin(`assets/models/${name}.bin.gz`).then(({ h, a }) => ({ h, g: geom(h, a, '') }))); return this.models.get(name); }
  modelMats(e, h) { const fog = e.r.kind === 'street' ? this.time : null;
    return Promise.all(h.mats.map(async m => { if (m.k) return this.surface(e, m.k, {}); if (m.glow) return this.own(e, new T.MeshBasicMaterial({ color: new T.Color(...m.b).multiplyScalar(5) }));
      const s = new T.MeshStandardMaterial({ roughness: m.r ?? 1, metalness: m.m ?? 0, envMap: this.env0 }); if (m.glass) { s.roughness = .06; s.color.set('#cfd6d6'); s.transparent = true; s.opacity = .25; return this.own(e, patch(s, { vlight: 1, room: 1 })); }
      if (m.t) { const b = `assets/tex/${SMALL}${m.t}_`, [a, n, r] = await Promise.all([this.tx(e, b + 'c.webp', true), m.n ? this.tx(e, b + 'n.webp') : null, m.o ? this.tx(e, b + 'r.webp') : null]); s.map = a; if (n) s.normalMap = n; if (r) s.roughnessMap = s.metalnessMap = s.aoMap = r; else s.metalness = 0; if (m.a) { s.alphaTest = .45; s.side = T.DoubleSide; } } else s.color.setRGB(...m.b);
      return this.own(e, patch(s, { vlight: 1, bump: !!m.n && !m.a, room: 1, fog })); }));
  }
  async load(e) {
    e.state = 1; this.busy++; const t0 = performance.now();
    try {
      const r = e.r, [{ h, a }, lm, art] = await Promise.all([bin(`assets/rooms/${e.id}.bin.gz`), this.tx(e, `assets/rooms/${SMALL}${e.id}.webp`, true, false), D.art[e.id] ? this.tx(e, `assets/rooms/${SMALL}${e.id}.art.webp`, true, false) : null]); if (art) relabel(art, r); lm.channel = 1; lm.generateMipmaps = false; lm.minFilter = T.LinearFilter; e.h = h; const G = e.group, all = [];
      const sm = await Promise.all(h.shell.mats.map(k => k === '~pic' ? new T.MeshBasicMaterial() : this.surface(e, k, { lm }))), gs = geom(h.shell, a, 's'); const shell = new T.Mesh(gs, sm); G.add(shell); all.push(shell);
      const dm = await Promise.all(h.detail.mats.map(k => this.surface(e, k, {}))), gd = geom(h.detail, a, 'd'); gd.setAttribute('aL', new T.BufferAttribute(a.dc, 3, true)); G.add(new T.Mesh(gd, dm));
      for (const q of h.place) { const { h: mh, g } = await this.model(q.m), mm = e['m_' + q.m] ??= await this.modelMats(e, mh); const gg = new T.BufferGeometry(); for (const k in g.attributes) gg.setAttribute(k, g.attributes[k]); gg.setIndex(g.index); g.groups.forEach(x => gg.addGroup(x.start, x.count, x.materialIndex)); gg.setAttribute('aL', new T.BufferAttribute(a.pc.subarray(q.c[0] * 3, (q.c[0] + q.c[1]) * 3), 3, true)); gg.boundingSphere = g.boundingSphere; const m = new T.Mesh(gg, mm); m.position.set(...q.p); m.rotation.y = q.a * Math.PI / 180; m.scale.setScalar(q.s); G.add(m); }
      if (h.mv) await this.movers(e, h, a);
      if (art) G.add(this.pictures(e, h, lm, art)); this.extras(e, h, lm);
      const bx = r.rect, H = r.H; for (const m of e.mats) if (m.userData.u) { const u = m.userData.u; u.uBMin.value.set(bx[0], r.y - .02, bx[1]); u.uBMax.value.set(bx[2], r.y + (r.kind === 'atrium' ? 7 : H), bx[3]); u.uBPos.value.set((bx[0] + bx[2]) / 2, r.y + 1.9, (bx[1] + bx[3]) / 2); }
      e.state = 2; const maps = new Set(); for (const m of e.mats) for (const k of ['map', 'normalMap', 'roughnessMap', 'lightMap']) if (m[k]) maps.add(m[k]); for (const t of maps) this.up.push(() => this.r.initTexture(t)); await new Promise(f => this.up.push(f)); G.visible = true; const hide = [...this.rooms.values()].filter(x => x !== e).map(x => [x.group, x.group.visible]); await this.r.compileAsync(G, this.cubeCam.children[0], this.scene).catch(() => {}); G.visible = false;
      this.up.push(() => { this.capture(e); try { this.onroom(e); if (e.r.kind === 'street') import('./cloth.js').then(m => m.banners(this, e)); } catch (x) { console.error('exhibits', e.id, x); } e.state = 3; e.ms = performance.now() - t0; });
    } catch (x) { console.error('room', e.id, x); e.state = 9; }
    this.busy--;
  }
  capture(e) {                                             // the room as its own shiny things see it
    const vis = this.scene.children.map(c => [c, c.visible]); for (const [c] of vis) c.visible = c === e.group; const c = e.mats.find(m => m.userData.u)?.userData.u.uBPos.value; if (!c) return; const p = c.clone(); if (e.r.parts.length) p.x += 1.4; this.cubeCam.position.copy(p); const tm = this.r.toneMapping; this.r.toneMapping = T.NoToneMapping; this.cubeCam.update(this.r, this.scene); this.r.toneMapping = tm; for (const [o, v] of vis) o.visible = v;
    e.env = this.pm.fromCubemap(this.cubeRT.texture); for (const m of e.mats) if (m.envMap) { m.envMap = e.env.texture; m.userData.u && m.userData.u.uBPos.value.copy(p); }
  }
  pictures(e, h, lm, art) {
    const A = D.art[e.id], pos = [], nor = [], uv = [], l = [], idx = [], r = e.r; const quad = (c, d, w, hh, n, t, q) => { const b = pos.length / 3; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(c[0] + d[0] * i * w / 2, c[1] + j * hh / 2, c[2] + d[1] * i * w / 2); nor.push(n[0], 0, n[1]); uv.push((t[0] + (i + 1) / 2 * t[2]) / A.w, 1 - (t[1] + (1 - j) / 2 * t[3]) / A.h); l.push(q[0] + (i + 1) / 2 * (q[2] - q[0]), q[1] + (j + 1) / 2 * (q[3] - q[1])); } idx.push(b, b + 1, b + 2, b, b + 2, b + 3); };
    for (const o of r.hang) {
      const t = A.r[o.id], pr = h.pics[o.id]; if (!t || !pr) continue; const f = r.faces[o.f], off = pr[4] + .002; o.off = off; quad([o.x + o.n[0] * off, o.y, o.z + o.n[1] * off], f.d, o.w, o.h, o.n, t[0], pr);
      if (t[1]) { const w = o.big ? .25 : Math.min(.2, Math.max(.15, o.w)), hh = w * t[1][3] / t[1][2]; let y = o.y - o.h / 2 - (o.big ? .085 : .045) - hh / 2, u = o.u, rail = r.dado; let off = .004, yl = 0; if (rail && y - hh / 2 < rail + .04) { off = .022; if (y + hh / 2 > rail - .05) { if (o.y - o.h / 2 - (o.big ? .07 : .035) > rail + hh / 2) { y = rail; off = .038; yl = rail - .14; } else y = Math.min(y, rail - .058 - hh / 2); } }          // a plate that meets the wall rail is mounted on it or just below it
        { const k = w / 2 + .034; o.btn = [o.x + f.d[0] * k + o.n[0] * (off - .003), y, o.z + f.d[1] * k + o.n[1] * (off - .003)]; } const fc = h.faces[o.f]; if (fc) { const L = f.len, H = r.H === f.h || r.style !== 'greathall' ? f.h : r.H, U = x => fc[0] + (fc[2] - fc[0]) * x / L, W = v => fc[1] + (fc[3] - fc[1]) * v / H; quad([o.x + o.n[0] * off, y, o.z + o.n[1] * off], f.d, w, hh, o.n, t[1], [U(u - w / 2), W((yl || y) - hh / 2), U(u + w / 2), W((yl || y) + hh / 2)]); } }
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setAttribute('uv1', new T.Float32BufferAttribute(l, 2)); g.setIndex(idx); const m = this.own(e, patch(new T.MeshStandardMaterial({ map: art, lightMap: lm, roughness: .32, metalness: 0, envMap: this.env0, envMapIntensity: .35 }), { room: 1 })); e.picMat = m; return new T.Mesh(g, m);
  }
  extras(e, h, lm) { for (const f of World.extras) f(this, e, h, lm); }
  refresh() { for (const e of [...this.rooms.values()]) if (e.state === 3) this.unload(e); else { const f = () => this.rooms.get(e.id) === e && (e.state === 3 ? this.unload(e) : setTimeout(f, 60)); f(); } }          // the visitor changed, so the words on the walls do too
  unload(e) { this.scene.remove(e.group); e.group.traverse(o => { if (o.isMesh) { if (o.geometry.boundingSphere !== undefined) o.geometry.dispose(); } }); for (const m of e.mats) { m.dispose(); } e.env?.dispose(); for (const u of e.tex) tex.drop(u); for (const f of e.off || []) f(); this.rooms.delete(e.id); }
}
World.extras = [];
