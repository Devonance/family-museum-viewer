// Rooms: loading, surfaces, light, and which of them can be seen.
import * as T from 'three';
import { relabel, plaques, RATIO } from './labels.js'; import { D, R, quality, phone } from './data.js';
const EXPO = [.16, .72, 1.3], RANGE = 4, SMALL = quality === 'low' ? 's/' : '', V3 = T.Vector3;
export const Lv = T.Color;
// the picture: AgX with the contrast and colour of a print, so that whites are white and wood does not turn to mud
T.ShaderChunk.tonemapping_pars_fragment = T.ShaderChunk.tonemapping_pars_fragment.replace('color = AgXOutsetMatrix * color;', 'color = pow( color, vec3( 1.2 ) ); color = mix( vec3( dot( color, vec3( .2126, .7152, .0722 ) ) ), color, 1.14 ); color = AgXOutsetMatrix * max( color, vec3( 0. ) );');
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
  bk *= uWB; irradiance += bk * PI;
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
  vec3 rad = textureCubeUV( envMap, envMapRotation * rv, material.roughness ).rgb * envMapIntensity * locc; rad /= 1. + max( rad.r, max( rad.g, rad.b ) ) * ( 1. - metalnessFactor ) * smoothstep( .15, .5, material.roughness ) * .9; radiance += rad;                 // lamps and skylights shine softly in polished wood instead of burning out
#endif`;
// the sky of the misty morning outside, and the fog that hides both ends of the street and the top of the tower
export const SKYC = `vec3 skyc(vec3 d){ vec3 c=mix(vec3(.60,.70,.82),vec3(.16,.34,.68),smoothstep(-.02,.7,d.y)); float s=max(dot(d,vec3(.486,.670,.562)),0.); return c+vec3(.42,.30,.16)*pow(s,8.)+vec3(3.,2.6,1.9)*pow(s,900.); }
float hh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));} float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 hazec(vec3 d){ return mix(vec3(.70,.74,.79),vec3(.86,.85,.83),clamp(.5+.5*dot(d,vec3(.486,0.,.562)),0.,1.)); }
vec4 fogc(vec3 w,vec3 eye,float t){ vec3 v=w-eye; float l=length(v); vec3 d=v/max(l,.01); float n=n3(vec3(w.x*.12+t*.05,w.y*.16,w.z*.12+t*.03))-.5; float n2=n3(vec3(w.x*.45-t*.09,w.y*.5,w.z*.45))-.5; float X=abs(w.x)+n*3.5+n2*1.5-w.y*.10; float fx=max(smoothstep(21.,33.,X)*.55+smoothstep(26.,32.5,X)*.45,smoothstep(31.5,33.5,abs(w.x))), fy=smoothstep(26.,42.,w.y+n*9.+n2*2.); fx*=mix(1.,smoothstep(2.,16.,l),smoothstep(17.,23.,abs(eye.x))*(1.-smoothstep(32.4,33.4,abs(w.x)))); vec3 c=mix(hazec(d)*(.95+n*.10),skyc(d),smoothstep(.02,.34,d.y)); c=mix(c,skyc(d),smoothstep(.35,1.,fy)*.9); return vec4(c,1.-(1.-fx)*(1.-fy)); }`;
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
const INNER2 = `                                             // the rooms of the houses and of the round tower: one for each window, with curtains, pictures, books, a table and a lamp
varying vec2 vWin; float ih(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*4371.5); }
vec3 inroom(vec3 wp, vec3 N, vec3 d, float px){ vec3 t=normalize(cross(vec3(0.,1.,0.),N)); float sd=floor((vWin.x+3.)/6.); bool hi=wp.y>12.; float H=hi?6.4:3.15, W=hi?2.3:1.85, Z=hi?4.6:3.7, s1=ih(vec2(sd,1.)), s2=ih(vec2(sd,5.)), s3=ih(vec2(sd,8.)); vec3 ro=vec3(vWin.x-6.*sd,vWin.y,.05), rd=vec3(dot(d,t),d.y,max(-dot(d,N),.03));
  vec3 k=vec3(((rd.x>0.?W:-W)-ro.x)/(abs(rd.x)<1e-4?1e-4:rd.x), ((rd.y>0.?H:0.)-ro.y)/(abs(rd.y)<1e-4?1e-4:rd.y), (Z-ro.z)/rd.z); float m=min(k.x,min(k.y,k.z)); vec3 p=ro+rd*m, c; float aw=px*(1.+m)/max(rd.z,.25)+.006, warm=s1>.35?1.:.55; vec3 wall=s2<.2?vec3(.42,.50,.44):s2<.4?vec3(.62,.44,.34):s2<.6?vec3(.38,.45,.58):s2<.8?vec3(.68,.58,.38):vec3(.56,.30,.30); vec3 lamp=vec3((s3-.5)*1.3,1.32,1.75);
  if(m==k.y){ if(rd.y<0.){ c=mix(vec3(.30,.19,.11),vec3(.22,.13,.07),step(.5,fract(p.x*3.5))); vec2 r=abs(p.xz-vec2(0.,2.))-vec2(1.05,.95); float e=max(r.x,r.y); c=mix(mix(vec3(.45,.10,.09),vec3(.72,.55,.32),smoothstep(-.16-aw,-.16+aw,e)*smoothstep(-.06+aw,-.06-aw,e)),c,smoothstep(-aw,aw,e)); } else c=vec3(.80,.76,.68); }
  else { vec2 q=vec2(m==k.x?p.z:p.x,p.y); c=wall*(.93+.07*sin(q.x*22.)*smoothstep(.09,.02,aw)); c=mix(vec3(.80,.76,.66)*(.9+.1*smoothstep(.02,.02+aw,abs(fract(q.x/.62)-.5)*.62)),c,smoothstep(.92-aw,.92+aw,q.y)); c=mix(c,vec3(.84,.79,.70),smoothstep(H-.22-aw,H-.22+aw,q.y));
    if(m==k.z&&s1<.45){ vec2 b=abs(vec2(q.x,q.y-1.25))-vec2(.92,1.15); float e=max(b.x,b.y); if(e<aw){ float row=floor(q.y/.36), y=fract(q.y/.36), x=q.x*17.+row*3.7, id=ih(vec2(floor(x),row+sd)); vec3 bk=id<.3?vec3(.42,.12,.09):id<.55?vec3(.14,.26,.20):id<.75?vec3(.16,.20,.36):vec3(.58,.42,.22); bk*=.55+.45*smoothstep(.0,.25,.5-abs(fract(x)-.5)); vec3 bc=mix(vec3(.05,.03,.02),bk,step(y,.62+.25*id)*step(.1,y)); bc=mix(bc,vec3(.34,.20,.10),max(step(y,.1),smoothstep(-.09-aw,-.09+aw,e))); c=mix(bc,c,smoothstep(-aw,aw,e)); } }
    else { vec2 u=vec2(q.x-(m==k.z?(s3-.5)*.7:2.),q.y-(hi?2.7:1.78)); vec2 a=abs(u)-(m==k.z?vec2(.62,.44):vec2(.36,.46)); float e=max(a.x,a.y); vec3 pc=mix(mix(vec3(.20,.27,.14),vec3(.34,.36,.20),.5+.5*sin(u.x*9.+sd)),mix(vec3(.80,.72,.55),vec3(.46,.58,.70),smoothstep(0.,.4,u.y)),smoothstep(-.03,.03,u.y+.07*sin(u.x*5.+sd*2.)));
      pc=mix(vec3(.78,.55,.22)*(.7+.5*smoothstep(0.,-.07,e)),pc,smoothstep(-.07+aw,-.07-aw,e)); c=mix(pc,c,smoothstep(-aw,aw,e)); if(m==k.z&&s1>.72&&q.y<1.12){ vec2 f=abs(vec2(q.x,q.y-.5))-vec2(.72,.6); float g=max(f.x,f.y); vec2 o=abs(vec2(q.x,q.y-.32))-vec2(.36,.34); float h=max(o.x,o.y); vec3 fc=mix(vec3(1.9,.62,.14)*(.35+.65*smoothstep(.45,.05,q.y)*(.7+.3*sin(q.x*21.+uFW*7.)*sin(uFW*11.+q.x*9.))),vec3(.88,.85,.80),smoothstep(-aw,aw,h)); c=mix(fc,c,smoothstep(-aw,aw,g)); } } }
  c=pow(c,vec3(1.5)); { vec3 b=smoothstep(vec3(-.25),vec3(.9),vec3(W-abs(p.x),min(p.y,H-p.y),Z-p.z)); float dl=length(p-lamp); c*=(.42+.58*b.x)*(.5+.5*b.y)*(.55+.45*b.z)*(vec3(.50,.55,.62)*exp(-p.z*.28)*1.25+vec3(1.5,1.02,.58)*warm*(1.9/(1.+dl*dl*.75)+.25)); }
  { float s=(lamp.z-ro.z)/rd.z; if(s>0.&&s<m){ vec3 r=ro+rd*s; vec2 u=r.xy-lamp.xy; float sw=.20-.35*u.y; float e=max(abs(u.x)-sw,abs(u.y)-.13); vec3 tc=vec3(.10,.055,.03); float tb=max(abs(u.x)-.52,abs(u.y+.60)-.025), lg=max(abs(abs(u.x)-.46)-.022,abs(u.y+.96)-.36), ps=max(abs(u.x)-(.025+.05*smoothstep(-.3,-.56,u.y)),abs(u.y+.35)-.23); c=mix(tc*(1.+2.*warm*smoothstep(.02,-.02,abs(u.y+.58)-.01)),c,smoothstep(-aw*.5,aw*.5,min(tb,lg))); c=mix(vec3(.42,.28,.12)*(.4+.8*warm),c,smoothstep(-aw*.5,aw*.5,ps));
      c=mix(vec3(1.9,1.35,.72)*(warm>.6?1.:.22)*(1.-.35*abs(u.x)/max(sw,.02)),c,smoothstep(-aw*.5,aw*.5,e)); if(warm>.6) c+=vec3(1.,.66,.32)*.22*exp(-dot(u,u)*7.); if(s2>.4){ vec2 v=u-vec2(s3>.5?-.36:.36,-.36); float a=atan(v.x,v.y), l=length(v), lf=(.20+.09*sin(a*9.+sd))*smoothstep(2.3,1.2,abs(a)); c=mix(vec3(.07,.17,.05)*(.7+2.*l),c,smoothstep(-.02,.02,l-lf)); float pt=max(abs(v.x)-(.075+.12*(v.y+.16)),abs(v.y+.13)-.085); c=mix(vec3(.50,.20,.10)*.6,c,smoothstep(-aw*.5,aw*.5,pt)); } } }
  { float s=.1/rd.z; if(s<m){ vec3 r=ro+rd*s; float hw=hi?.56:.44, y0=hi?1.9:1.0, ed=hw+.10*sin(r.y*1.6+sd)-.16*smoothstep(y0+1.1,y0+.5,r.y)*smoothstep(y0-.3,y0+.3,r.y), f=.55+.45*sin(r.x*62.+sin(r.y*3.)*.6); vec3 cc=(s3<.33?vec3(.74,.70,.60):s3<.66?vec3(.46,.10,.10):vec3(.20,.32,.26))*(.35+.55*f); c=mix(c,cc,smoothstep(ed-aw,ed+aw,abs(r.x))); float vy=(hi?5.2:2.62)-.06*cos(r.x*14.); c=mix(c,cc*1.1,smoothstep(vy-aw,vy+aw,r.y)); } }
  return c*1.25; }
`;
const NORMAL = `
#ifdef USE_NORMALMAP_TANGENTSPACE
  vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz; mapN.xy = ( mapN.xy * 2. - 1. ) * normalScale; mapN.z = sqrt( max( 1. - dot( mapN.xy, mapN.xy ), .04 ) ); normal = normalize( tbn * mapN );
#endif`;
export const LV = await fetch('assets/data/levels.json').then(r => r.ok ? r.json() : {}).catch(() => ({}));          // black points of faded scans
export function patch(m, o = {}) {                         // o: vlight, bump, room (uniforms for box reflections), deep (parallax depth in uv)
  const def = m.defines = { ...(m.defines || {}) }; if (o.vlight) def.VLIGHT = 1; if (o.bump) def.BUMPLIT = 1; if (o.room) def.BOXENV = 1; if (o.deep) def.DEEP = 1; if (o.fog) def.FOGGY = 1; if (o.macro) def.MACRO = 1; if (o.glass) def.GLASS = 1; const U = { uBMin: { value: new V3(-99, -99, -99) }, uBMax: { value: new V3(99, 99, 99) }, uBPos: { value: new V3() }, uMean: { value: .5 }, uWB: { value: new V3(1, 1, 1) }, uMac: { value: o.macro || 0 }, uDeep: { value: o.deep || 0 }, uRep: { value: m.userData.rep || 1 }, uFT: o.fog || { value: 0 }, uFW: o.fog || { value: 0 } }; m.userData.u = U; m.userData.o = o;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;\nuniform float uRep;\n#ifdef VLIGHT\nattribute vec3 aL;\nvarying vec3 vL;\n#endif').replace('#include <uv_vertex>', '#include <uv_vertex>\n#ifdef USE_MAP\nvMapUv *= uRep;\n#endif\n#ifdef USE_NORMALMAP\nvNormalMapUv *= uRep;\n#endif\n#ifdef USE_ROUGHNESSMAP\nvRoughnessMapUv *= uRep;\n#endif\n#ifdef USE_METALNESSMAP\nvMetalnessMapUv *= uRep;\n#endif\n#ifdef USE_AOMAP\nvAoMapUv *= uRep;\n#endif').replace('#include <project_vertex>', '#include <project_vertex>\nvec4 wp4 = vec4( transformed, 1. );\n#ifdef USE_INSTANCING\nwp4 = instanceMatrix * wp4;\n#endif\nvWP = ( modelMatrix * wp4 ).xyz;\n#ifdef VLIGHT\nvL = aL;\n#endif');
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;\nuniform vec3 uBMin, uBMax, uBPos; uniform float uMean, uDeep, uMac; uniform vec3 uWB;\n' + (o.macro ? MACRO : '') + '\n#ifdef VLIGHT\nvarying vec3 vL;\n#endif\n#ifdef FOGGY\nuniform float uFT;\n' + SKYC + '\n#endif').replace('#include <opaque_fragment>', '#include <opaque_fragment>\n#ifdef FOGGY\n{ vec4 fg=fogc(vWP,cameraPosition,uFT); gl_FragColor.rgb=mix(gl_FragColor.rgb,fg.rgb,fg.a); }\n#endif').replace('#include <lights_fragment_maps>', LIGHT).replace('#include <normal_fragment_maps>', NORMAL);
    if (o.macro) f = f.replace('#include <map_fragment>', '#include <map_fragment>\nmac = mn( vWP * .85 ) * .6 + mn( vWP * 2.7 + 9. ) * .4 - .5; diffuseColor.rgb *= 1. + mac * 2. * uMac;').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = clamp( roughnessFactor * ( 1. - mac * uMac * 2.4 ), .04, 1. );');
    if (o.pic) {                                           // pictures: faded blacks are brought back, and the baked light is taken softly so its grain does not show on paper
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aB;\nvarying float vB;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvB = aB;');
      f = f.replace('#include <common>', '#include <common>\nvarying float vB;').replace('#include <map_fragment>', '#include <map_fragment>\n{ vec3 q = pow( max( diffuseColor.rgb, 0. ), vec3( 1. / 2.2 ) ); diffuseColor.rgb = pow( max( ( q - vB ) / ( 1. - vB ), 0. ), vec3( 2.2 ) ); }').replace('bk = texture2D( lightMap, vLightMapUv ).rgb', '{ vec2 px = 2.6 / vec2( textureSize( lightMap, 0 ) ); for ( int i = -1; i <= 1; i ++ ) for ( int j = -1; j <= 1; j ++ ) bk += texture2D( lightMap, vLightMapUv + px * vec2( float( i ), float( j ) ) ).rgb / 9.; } bk = bk');
    }
    if (o.glass) f = f.replace('#include <opaque_fragment>', '{ float nv = abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ); gl_FragColor = vec4( min( outgoingLight * .5, vec3( .35 ) ), .02 + .4 * pow( 1. - nv, 5. ) ); }');
    if (o.inner === 2) s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec2 vWin;\nvoid main() {\nvWin = uv;');
    if (o.inner) f = f.replace('void main() {', (o.inner === 2 ? 'uniform float uFW;\n' + INNER2 : INNER) + 'void main() {').replace(NORMAL, `vec3 wn = inverseTransformDirection( normalize( vNormal ), viewMatrix ); vec3 wt = normalize( cross( vec3( 0., 1., 0. ), wn ) ); vec2 pc = floor( vec2( dot( vWP, wt ) / .7 + .5, ( vWP.y - .92 ) / .82 ) ); vec2 tl = ( vec2( ih( pc ), ih( pc + 9. ) ) - .5 ) * .035 + .006 * sin( vWP.y * vec2( 5., 7. ) + dot( vWP, wt ) * vec2( 6., 4. ) ); normal = normalize( ( viewMatrix * vec4( normalize( wn + wt * tl.x + vec3( 0., tl.y, 0. ) ), 0. ) ).xyz );`).replace('#include <opaque_fragment>', `{ vec3 dv = normalize( vWP - cameraPosition ); float fr = .04 + .96 * pow( 1. - clamp( -dot( dv, wn ), 0., 1. ), 5. ); outgoingLight = outgoingLight + inroom( vWP, wn, dv, length( fwidth( vWP ) ) ) * ( 1. - fr ) * .92; }\n#include <opaque_fragment>`);
    if (o.deep) {                                          // the surface has real depth close up
      for (const c of ['map_fragment', 'roughnessmap_fragment', 'metalnessmap_fragment', 'normal_fragment_begin', 'aomap_fragment']) f = f.replace(`#include <${c}>`, T.ShaderChunk[c].replace(/vMapUv|vRoughnessMapUv|vMetalnessMapUv|vNormalMapUv|vAoMapUv/g, 'pUv')); f = f.replace(/vNormalMapUv/g, 'pUv');
      f = f.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
        vec2 pUv = vMapUv; { float dst = length( vViewPosition ); if ( dst < 5. ) { vec3 q0 = dFdx( vViewPosition ), q1 = dFdy( vViewPosition ); vec2 s0 = dFdx( vMapUv ), s1 = dFdy( vMapUv ); vec3 Nn = normalize( cross( q0, q1 ) ); vec3 q1p = cross( q1, Nn ), q0p = cross( Nn, q0 ); vec3 Tt = q1p * s0.x + q0p * s1.x, Bb = q1p * s0.y + q0p * s1.y; float idt = max( dot( Tt, Tt ), dot( Bb, Bb ) ); idt = idt == 0. ? 0. : inversesqrt( idt );
          vec3 vd = normalize( vViewPosition ); vec3 vt = vec3( dot( vd, Tt * idt ), dot( vd, Bb * idt ), abs( dot( vd, Nn ) ) ); float fade = 1. - smoothstep( 3., 5., dst ); vec2 st = - vt.xy / max( vt.z, .3 ) * uDeep * fade / 10.; float h = 1., pr = 1., cur = texture2D( normalMap, pUv ).b, last = cur;
          for ( int i = 0; i < 10; i ++ ) { if ( cur >= h ) break; pr = last; last = cur; h -= .1; pUv += st; cur = texture2D( normalMap, pUv ).b; } float a = cur - h, b = ( h + .1 ) - last; pUv -= st * clamp( a / max( a + b, 1e-4 ), 0., 1. ); } }`);
    }
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => `p${+!!o.vlight}${+!!o.bump}${+!!o.room}${+!!o.deep}${+!!o.fog}${o.inner || 0}${+!!o.macro}${+!!o.glass}${+!!o.pic}`; return m;
}
const MACRO = `float mh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));} float mn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(mh(i),mh(i+vec3(1,0,0)),f.x),mix(mh(i+vec3(0,1,0)),mh(i+vec3(1,1,0)),f.x),f.y),mix(mix(mh(i+vec3(0,0,1)),mh(i+vec3(1,0,1)),f.x),mix(mh(i+vec3(0,1,1)),mh(i+vec3(1,1,1)),f.x),f.y),f.z);} float mac=0.;
`;
const macro = k => quality === 'low' ? 0 : /^(w_|ceil|t_|fr_|mat|marble)/.test(k) ? .07 : /^(fl_marble|fl_diag)/.test(k) ? .10 : .17;                 // slow changes of shade and polish across a whole surface, so that the eye does not find the repeat
const DEEP = /cobble|brick|drystone|stonefire|limestone|fl_flag|gravel|hull|fl_old|paving|w_earth|soil/;
export const matOf = (k, r) => D.mats[`${k}@${r.style}`] || D.mats[k];                 // a surface may differ from one style of room to another
const clear = env => new T.MeshStandardMaterial({ color: '#000', roughness: .04, metalness: 0, envMap: env, envMapIntensity: 1.3, transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor });
export class World {
  constructor(renderer, scene) {
    this.r = renderer; this.scene = scene; this.ex0 = renderer.toneMappingExposure; this.rooms = new Map(); this.time = { value: 0 }; this.queue = []; this.busy = 0; this.pending = 0; this.max = phone ? 5 : quality === 'low' ? 7 : 9; this.up = [];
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
    { const q = this.rooms.get(cur)?.key, t = q ? Math.min(EXPO[2], Math.max(EXPO[1], (EXPO[0] / q) ** .55)) : this.ex || 1; this.ex = !this.ex || !vis.has(this.was) ? t : this.ex + (t - this.ex) * Math.min(1, dt * 1.6); this.was = cur; this.r.toneMappingExposure = this.ex0 * this.ex; }
    this.want = want; const now = performance.now(); let ready = true;
    for (const [id, d] of [...want].sort((a, b) => a[1] - b[1])) { const e = this.room(id); e.used = now; if (e.state === 0 && this.busy < 2) this.load(e); if (vis.has(id) && d < 2 && e.state < 3) ready = false; }
    for (const e of this.rooms.values()) { const on = vis.has(e.id) && e.state === 3 && !(e.r.kind === 'street' && R.get(cur).kind === 'garden'); e.group.visible = on; if (on) for (const f of e.tick) f(this.time.value, cam); if (e.veils) for (const w of e.veils) { const s = this.rooms.get(w.to); w.mesh.visible = !(s && s.state === 3); if (w.mesh.visible) ready = ready && !vis.has(w.to); } }
    const old = [...this.rooms.values()].filter(e => e.state === 3 && !want.has(e.id)).sort((a, b) => a.used - b.used); let n = [...this.rooms.values()].filter(e => e.state === 3).length; while (n > this.max && old.length) { this.unload(old.shift()); n--; }
    const t0 = performance.now(); while (this.up.length && performance.now() - t0 < 5) this.up.shift()(); return ready;
  }
  room(id) { let e = this.rooms.get(id); if (!e) { e = { id, r: R.get(id), state: 0, group: new T.Group(), tex: [], tick: [], mats: [], used: 0 }; e.group.position.y = e.r.y; e.group.visible = false; e.group.name = id; this.rooms.set(id, e); this.scene.add(e.group); } return e; }
  tx(e, url, srgb, rep) { e.tex.push(url); return tex.get(url, srgb, rep); }
  async surface(e, k, o) { const fog = e.r.kind === 'street' ? this.time : null;                                 // one surface of the material list
    const m = matOf(k, e.r), c = new T.Color(m.c); if (k === 'lamp') { const m = this.own(e, new T.MeshBasicMaterial({ color: new T.Color(9, 7.4, 5) })); m.userData.lamp = 1; return m; } if (k === 'laylight') return this.own(e, new T.MeshBasicMaterial({ color: e.r.style === 'atr0' ? new T.Color(1.5, 1.7, 2.1) : new T.Color(2.1, 2.2, 2.3), side: T.DoubleSide })); if (k === 'pane' || k === 'glass') return this.own(e, patch(clear(this.env0), { vlight: 1, room: 1, fog, glass: 1 })); if (k === 'litpane' || k === 'winpane') { const s = new T.MeshStandardMaterial({ color: '#0b0a09', roughness: .03, metalness: 0, envMap: this.env0, envMapIntensity: 1.5 }); return this.own(e, patch(s, { vlight: 1, room: 1, fog, inner: k === 'winpane' ? 2 : 1 })); } if (k === 'clockface') { const m = this.own(e, new T.MeshBasicMaterial({ color: new T.Color(1.05, .95, .74) })); return fog ? foggy(m, fog) : m; } if (k === 'glow') { const m = this.own(e, new T.MeshBasicMaterial({ color: fog ? new T.Color(1.15, .72, .34) : new T.Color(2.2, 1.35, .6) })); return fog ? foggy(m, fog) : m; }
    const s = new T.MeshStandardMaterial({ color: c, roughness: m.r, metalness: m.m, envMap: this.env0, envMapIntensity: 1 }); if (k === 'grass' || k === 'hedge') s.side = T.DoubleSide;
    if (m.t) { const b = `assets/tex/${SMALL}${m.t}_`, [a, n, r] = await Promise.all([this.tx(e, b + 'c.webp', true), this.tx(e, b + 'n.webp'), quality === 'low' && !m.m ? null : this.tx(e, b + 'r.webp')]); s.map = a; s.normalMap = n; s.normalScale.set(m.n, m.n); if (r) { s.roughnessMap = r; s.metalnessMap = m.m ? r : null; if (m.a) { s.aoMap = r; } } s.userData.rep = m.s ? 1 / m.s : 1; } else s.userData.rep = 1;
    if (o.lm) s.lightMap = o.lm; return this.own(e, patch(s, { vlight: !o.lm, bump: !!m.t, room: 1, fog, macro: m.t && o.lm ? macro(k) : 0, deep: quality === 'high' && o.lm && m.t && DEEP.test(k) ? .028 / (m.s || 1) * (k === 'cobble' ? 1.6 : 1) : 0 }));
  }
  own(e, m) { e.mats.push(m); this.fit(e, m); return m; }
  fit(e, m) { const u = m.userData.u; if (u && e.wb) { u.uWB.value.copy(e.wb); u.uMean.value = e.mean; } }
  gauge(e, c) {                                            // the eye gets used to the colour of the lamps: take out a good part of it. c: baked light at all points (square root, 0 to 255)
    const s = [0, 0, 0]; let n = 0; for (let i = 0; i < c.length - 2; i += 39) { s[0] += c[i] ** 2; s[1] += c[i + 1] ** 2; s[2] += c[i + 2] ** 2; n++; } const k = RANGE / 65025 / Math.max(1, n), v = s.map(x => Math.max(x * k, 1e-3)), l = v[0] * .2126 + v[1] * .7152 + v[2] * .0722; e.mean = Math.min(1, Math.max(.08, l * .9)); const w = v.map(x => (l / x) ** (e.r.kind === 'street' || e.r.kind === 'garden' ? .12 : .5)), g = w[0] * v[0] * .2126 + w[1] * v[1] * .7152 + w[2] * v[2] * .0722; e.wb = new V3(...w).multiplyScalar(l / g);
  }
  meter(e) {                                               // how bright the room is to somebody standing in it, for the exposure
    const n = 128, L = [...Array(6).keys()].map(f => { const b = new Uint16Array(n * n * 4); return this.r.readRenderTargetPixelsAsync(this.cubeRT, 0, 0, n, n, b, f).then(() => b); }); Promise.all(L).then(A => { let s = 0, c = 0; A.forEach((b, f) => { for (let i = 0; i < n * n; i += 11) { const j = i * 4, H = T.DataUtils.fromHalfFloat, l = H(b[j]) * .2126 + H(b[j + 1]) * .7152 + H(b[j + 2]) * .0722, w = f === 2 ? .3 : 1; s += Math.log(Math.min(4, Math.max(l, .004))) * w; c += w; } }); e.key = /street|garden/.test(e.r.kind) ? EXPO[0] : e.r.kind === 'atrium' ? e.mean * .34 : Math.exp(s / c); }).catch(() => {});
  }
  async movers(e, h, a) {                                  // doors, wheels, pendulums: each part turns or slides about its own point
    const mm = await Promise.all(h.mv.mats.map(k => this.surface(e, k, {}))), g = geom(h.mv, a, 'k'); g.setAttribute('aL', new T.BufferAttribute(a.kc, 3, true)); e.mv = h.mv.q.map((q, i) => { const s = new T.BufferGeometry(); for (const k in g.attributes) s.setAttribute(k, g.attributes[k]); s.setIndex(g.index); const b = new T.Box3(), v = new V3(); for (const w of g.groups) if (w.materialIndex >> 6 === i) { s.addGroup(w.start, w.count, w.materialIndex & 63); for (let j = w.start; j < w.start + w.count; j += 3) b.expandByPoint(v.fromBufferAttribute(g.attributes.position, g.index.getX(j))); } s.boundingSphere = b.getBoundingSphere(new T.Sphere()); s.boundingSphere.radius *= 1.1; const o = new T.Group(), m = new T.Mesh(s, mm); o.position.set(...q.p); m.position.set(-q.p[0], -q.p[1], -q.p[2]); o.add(m); e.group.add(o); return { ...q, o, m }; });
  }
  async model(name) { if (!this.models.has(name)) this.models.set(name, bin(`assets/models/${name}.bin.gz`).then(({ h, a }) => ({ h, g: geom(h, a, '') }))); return this.models.get(name); }
  modelMats(e, h) { const fog = e.r.kind === 'street' ? this.time : null;
    return Promise.all(h.mats.map(async m => { if (m.k) return this.surface(e, m.k, {}); if (m.glow) { const q = this.own(e, new T.MeshBasicMaterial({ color: new T.Color(...m.b).multiplyScalar(5) })); q.userData.lamp = 1; return q; }
      const s = new T.MeshStandardMaterial({ roughness: m.r ?? 1, metalness: m.m ?? 0, envMap: this.env0 }); if (m.glass) return this.own(e, patch(clear(this.env0), { vlight: 1, room: 1, glass: 1 }));
      if (m.t) { const b = `assets/tex/${SMALL}${m.t}_`, [a, n, r] = await Promise.all([this.tx(e, b + 'c.webp', true), m.n ? this.tx(e, b + 'n.webp') : null, m.o ? this.tx(e, b + 'r.webp') : null]); s.map = a; if (n) s.normalMap = n; if (r) s.roughnessMap = s.metalnessMap = s.aoMap = r; else s.metalness = 0; if (m.a) { s.alphaTest = .45; s.side = T.DoubleSide; } } else s.color.setRGB(...m.b);
      return this.own(e, patch(s, { vlight: 1, bump: !!m.n && !m.a, room: 1, fog })); }));
  }
  async load(e) {
    e.state = 1; this.busy++; const t0 = performance.now();
    try {
      const r = e.r, [{ h, a }, lm, art] = await Promise.all([bin(`assets/rooms/${e.id}.bin.gz`), this.tx(e, `assets/rooms/${SMALL}${e.id}.webp`, true, false), D.art[e.id] ? this.tx(e, `assets/rooms/${SMALL}${e.id}.art.webp`, true, false) : null]); this.gauge(e, a.dc); if (art) relabel(art, r); lm.channel = 1; lm.generateMipmaps = false; lm.minFilter = T.LinearFilter; e.h = h; const G = e.group, all = [];
      const sm = await Promise.all(h.shell.mats.map(k => k === '~pic' ? new T.MeshBasicMaterial() : this.surface(e, k, { lm }))), gs = geom(h.shell, a, 's'); const shell = new T.Mesh(gs, sm); G.add(shell); all.push(shell);
      const dm = await Promise.all(h.detail.mats.map(k => this.surface(e, k, {}))), gd = geom(h.detail, a, 'd'); gd.setAttribute('aL', new T.BufferAttribute(a.dc, 3, true)); G.add(new T.Mesh(gd, dm));
      for (const q of h.place) { const { h: mh, g } = await this.model(q.m), mm = e['m_' + q.m] ??= await this.modelMats(e, mh); const gg = new T.BufferGeometry(); for (const k in g.attributes) gg.setAttribute(k, g.attributes[k]); gg.setIndex(g.index); g.groups.forEach(x => gg.addGroup(x.start, x.count, x.materialIndex)); gg.setAttribute('aL', new T.BufferAttribute(a.pc.subarray(q.c[0] * 3, (q.c[0] + q.c[1]) * 3), 3, true)); gg.boundingSphere = g.boundingSphere; const m = new T.Mesh(gg, mm); m.position.set(...q.p); m.rotation.y = q.a * Math.PI / 180; m.scale.setScalar(q.s); G.add(m); }
      if (h.mv) await this.movers(e, h, a);
      if (art) G.add(this.pictures(e, h, lm, art)); this.extras(e, h, lm);
      const bx = r.rect, H = r.H; for (const m of e.mats) if (m.userData.u) { const u = m.userData.u; u.uBMin.value.set(bx[0], r.y - .02, bx[1]); u.uBMax.value.set(bx[2], r.y + (r.kind === 'atrium' ? 7 : H), bx[3]); u.uBPos.value.set((bx[0] + bx[2]) / 2, r.y + 1.9, (bx[1] + bx[3]) / 2); }
      e.state = 2; const maps = new Set(); for (const m of e.mats) for (const k of ['map', 'normalMap', 'roughnessMap', 'lightMap']) if (m[k]) maps.add(m[k]); for (const t of maps) this.up.push(() => this.r.initTexture(t)); await new Promise(f => this.up.push(f)); G.visible = true; const hide = [...this.rooms.values()].filter(x => x !== e).map(x => [x.group, x.group.visible]); await this.r.compileAsync(G, this.cubeCam.children[0], this.scene).catch(() => {}); G.visible = false;
      this.up.push(() => { this.capture(e); try { this.onroom(e); if (e.r.kind === 'street') { this.pending++; import('./cloth.js').then(m => m.banners(this, e)).catch(x => console.warn('banners', x)).finally(() => { this.pending--; }); } } catch (x) { console.error('exhibits', e.id, x); } e.state = 3; e.ms = performance.now() - t0; });
    } catch (x) { console.error('room', e.id, x); e.state = 9; }
    this.busy--;
  }
  capture(e) {                                             // the room as its own shiny things see it
    const vis = this.scene.children.map(c => [c, c.visible]); for (const [c] of vis) c.visible = c === e.group; const c = e.mats.find(m => m.userData.u)?.userData.u.uBPos.value; if (!c) return; const p = c.clone(); if (e.r.parts.length) p.x += 1.4; this.cubeCam.position.copy(p); const tm = this.r.toneMapping; this.r.toneMapping = T.NoToneMapping; this.cubeCam.update(this.r, this.scene); this.r.toneMapping = tm; for (const [o, v] of vis) o.visible = v;
    this.meter(e); e.env = this.pm.fromCubemap(this.cubeRT.texture); for (const m of e.mats) if (m.envMap) { m.envMap = e.env.texture; m.userData.u && m.userData.u.uBPos.value.copy(p); }
  }
  pictures(e, h, lm, art) {
    const A = D.art[e.id], pos = [], nor = [], uv = [], l = [], bl = [], idx = [], r = e.r, cards = []; const quad = (c, d, w, hh, n, t, q) => { const b = pos.length / 3; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(c[0] + d[0] * i * w / 2, c[1] + j * hh / 2, c[2] + d[1] * i * w / 2); nor.push(n[0], 0, n[1]); uv.push((t[0] + (i + 1) / 2 * t[2]) / A.w, 1 - (t[1] + (1 - j) / 2 * t[3]) / A.h); l.push(q[0] + (i + 1) / 2 * (q[2] - q[0]), q[1] + (j + 1) / 2 * (q[3] - q[1])); } idx.push(b, b + 1, b + 2, b, b + 2, b + 3); };
    for (const o of r.hang) {
      const t = A.r[o.id], pr = h.pics[o.id]; if (!t || !pr) continue; const f = r.faces[o.f], off = pr[4] + .002; o.off = off; quad([o.x + o.n[0] * off, o.y, o.z + o.n[1] * off], f.d, o.w, o.h, o.n, t[0], pr); { const k = o.t === 'pic' && LV[o.q] || 0; bl.push(k, k, k, k); }
      if (o.t !== 'pic') { const rail = r.dado, q = o.t === 'sheet' ? .125 : .075; let y = o.y - o.h / 2 - q, k = .002; if (rail && y < rail + .05) { k = .024; if (y > rail - .09) y = o.y - o.h / 2 > rail + q + .015 ? rail + .06 : Math.min(y, rail - .12); if (y < rail + .02) k = .024; else k = .002; } o.btn = [o.x + o.n[0] * k, y, o.z + o.n[1] * k]; }          // stories and name sheets have their button below the middle
      if (o.t === 'pic') { const w = o.lw || (o.big ? .34 : .26), hh = w * RATIO; let y = o.y - o.h / 2 - (o.big ? .085 : .05) - hh / 2, u = o.u, rail = r.dado; let off = r.style === 'fachwerk' ? .03 : .002, yl = 0; if (rail && y - hh / 2 < rail + .05) { off = .024; if (y + hh / 2 > rail - .05) { if (o.y - o.h / 2 - (o.big ? .07 : .035) > rail + hh / 2) { y = rail; off = .04; yl = rail - .16; } else y = Math.min(y, rail - .062 - hh / 2); } } { const c = yl || y; if (rail && c + hh / 2 > rail - .2 && c - hh / 2 < rail + .14) yl = rail - .2 - hh / 2; }          // a plaque that meets the wall rail is mounted on it or just below it; its light is taken from the clear wall below
        { const k = w / 2 + .038; o.btn = [o.x + f.d[0] * k + o.n[0] * off, y, o.z + f.d[1] * k + o.n[1] * off]; } const fc = h.faces[o.f]; if (fc) { const L = f.len, H = r.H === f.h || r.style !== 'greathall' ? f.h : r.H, U = x => fc[0] + (fc[2] - fc[0]) * x / L, W = v => fc[1] + (fc[3] - fc[1]) * v / H; { const q = off + (o.bk || 0); cards.push({ o, w, hh, d: f.d, at: [o.x + o.n[0] * q, y, o.z + o.n[1] * q], uv: [U(u - w / 2), W((yl || y) - hh / 2), U(u + w / 2), W((yl || y) + hh / 2)] }); } } }
      if (o.bk && o.btn) o.btn = [o.btn[0] + o.n[0] * o.bk, o.btn[1], o.btn[2] + o.n[1] * o.bk];          // in front of a beam
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setAttribute('uv1', new T.Float32BufferAttribute(l, 2)); g.setAttribute('aB', new T.Float32BufferAttribute(bl, 1)); g.setIndex(idx); const m = this.own(e, patch(new T.MeshStandardMaterial({ map: art, lightMap: lm, roughness: .42, metalness: 0, envMap: this.env0, envMapIntensity: .18 }), { room: 1, pic: 1 })); e.picMat = m; const K = new T.Group(), q = plaques(this, e, cards, lm, patch); K.add(new T.Mesh(g, m)); if (q) K.add(q); return K;
  }
  extras(e, h, lm) { for (const f of World.extras) f(this, e, h, lm); }
  refresh() { for (const e of [...this.rooms.values()]) if (e.state === 3) this.unload(e); else { const f = () => this.rooms.get(e.id) === e && (e.state === 3 ? this.unload(e) : setTimeout(f, 60)); f(); } }          // the visitor changed, so the words on the walls do too
  unload(e) { this.scene.remove(e.group); e.group.traverse(o => { if (o.isMesh) { if (o.geometry.boundingSphere !== undefined) o.geometry.dispose(); } }); for (const m of e.mats) { m.dispose(); } e.env?.dispose(); for (const u of e.tex) tex.drop(u); for (const f of e.off || []) f(); this.rooms.delete(e.id); }
}
World.extras = [];
