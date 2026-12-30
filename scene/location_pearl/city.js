import * as THREE from 'three';
import { mat } from './common.js';
import { ribbon, RIB_VS } from '../location/city.js';
const J = async (n, d = 'location') => (await fetch(`/data/${d}/${n}.json`)).json();
const pts = (a) => { const o = []; for (let i = 0; i < a.length; i += 2) o.push(new THREE.Vector2(a[i] / 10, a[i + 1] / 10)); return o; };
function buildings(list) {
  const tiles = new Map(); for (const b of list) { const k = Math.floor(b[1] / 15000) + ',' + Math.floor(b[2] / 15000); if (!tiles.has(k)) tiles.set(k, []); tiles.get(k).push(b); }
  const m = mat(`attribute vec4 aF; varying vec2 vF; flat varying vec2 vI; varying vec3 vW,vN; void main(){ vF=aF.xy; vI=aF.zw; vN=normal; vW=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
  `varying vec2 vF; flat varying vec2 vI; varying vec3 vW,vN; void main(){ vec3 n=normalize(vN),V=normalize(vW-cameraPosition); float s=vI.x,H=vI.y; float r=h21(vec2(s,1.7));
     vec3 a=mix(vec3(.90,.85,.77),r<.5?vec3(.84,.77,.67):vec3(.93,.90,.85),h21(vec2(s,9.1))); float sp=spotAt(vW.xz);
     if(n.y<.5){ float u=vF.y/3.6,w=fwidth(u),lod=smoothstep(.35,.9,w); float g=smoothstep(.36-w,.36+w,abs(fract(u)-.5)); a*=1.-.40*mix(g,.28,lod)*step(vF.y,H-1.5); a*=.80+.20*smoothstep(0.,16.,vF.y); } else a*=1.03;
     float sh=shadow(vW,n); vec3 c=a*(sunC()*max(dot(n,uSun),0.)*sh+amb(n)); c=mix(c,brass(n,V,sh)*(n.y<.5?.92:1.),sp*.92); gl_FragColor=vec4(haze(c,vW),1.); }`);
  const G = new THREE.Group();
  for (const [, L] of tiles) {
    let nv = 0, ni = 0; const tri = []; for (const b of L) { const c = pts(b.slice(1)), t = THREE.ShapeUtils.triangulateShape(c, []); tri.push([c, t]); nv += c.length * 5; ni += c.length * 6 + t.length * 3; }
    const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), F = new Float32Array(nv * 4), I = new Uint32Array(ni); let v = 0, q = 0;
    const put = (x, y, z, nx, ny, nz, a, h, s, H) => { P.set([x, y, z], v * 3); N.set([nx, ny, nz], v * 3); F.set([a, h, s, H], v * 4); return v++; };
    L.forEach((b, bi) => {
      const [c, t] = tri[bi], H = b[0] / 10, s = Math.abs(Math.sin(b[1] * 12.9898 + b[2] * 78.233) * 43758.5453) % 1 * 100, n = c.length; let a = 0;
      const en = c.map((p, i) => { const r = c[(i + 1) % n], dx = r.x - p.x, dy = r.y - p.y, l = Math.hypot(dx, dy) || 1; return [dy / l, dx / l, l]; });
      const vnm = (i, e) => { const A = en[(i - 1 + n) % n], B = en[i], C = e ? B : A, D = e ? A : B, dot = A[0] * B[0] + A[1] * B[1]; if (dot < .6) return C; const x = A[0] + B[0], z = A[1] + B[1], l = Math.hypot(x, z) || 1; return [x / l, z / l]; }; // smooth the rounded corners
      for (let i = 0; i < n; i++) { const p = c[i], r = c[(i + 1) % n], l = en[i][2], n0 = vnm(i, true), n1 = vnm((i + 1) % n, false);
        const A = put(p.x, 0, -p.y, n0[0], 0, n0[1], a, 0, s, H), B = put(r.x, 0, -r.y, n1[0], 0, n1[1], a + l, 0, s, H), C = put(r.x, H, -r.y, n1[0], 0, n1[1], a + l, H, s, H), D = put(p.x, H, -p.y, n0[0], 0, n0[1], a, H, s, H); I.set([A, B, C, A, C, D], q); q += 6; a += l; }
      const o = v; for (const p of c) put(p.x, H, -p.y, 0, 1, 0, 0, H, s, H); for (const f of t) { I.set([o + f[0], o + f[1], o + f[2]], q); q += 3; }
    });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('aF', new THREE.BufferAttribute(F, 4)); g.setIndex(new THREE.BufferAttribute(I, 1)); G.add(new THREE.Mesh(g, m));
  } return G;
}
export async function buildCity() {
  const [B, R, L, K, RT] = await Promise.all([J('buildings', 'location_pearl'), J('roads'), J('land'), J('parks'), J('routes')]);
  const root = new THREE.Group(); root.add(buildings(B));
  const lv = `varying vec3 vW; void main(){ vW=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }`;
  const land = mat(lv, `varying vec3 vW; uniform vec3 uC; void main(){ vec3 c=lit(uC*(.97+.05*vn(vW.xz*.02)),vec3(0,1,0),vW); gl_FragColor=vec4(haze(c,vW),1.); }`, { uC: { value: new THREE.Color(.80, .735, .64) } }, { side: THREE.DoubleSide });
  const park = land.clone(); park.uniforms = { ...land.uniforms, uC: { value: new THREE.Color(.60, .635, .50) } };
  const poly = (P, m, y) => { const o = new THREE.Mesh(new THREE.ShapeGeometry(P.map((r) => { const s = new THREE.Shape(pts(r[0])); s.holes = r.slice(1).map((h) => new THREE.Path(pts(h))); return s; }), 1), m); o.rotation.x = -Math.PI / 2; o.position.y = y; return o; };
  root.add(poly(L, land, 0), poly(K, park, .2));
  const w = [], wi = []; for (const r of L) for (const h of r) { const p = pts(h); for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length], o = w.length / 3; w.push(a.x, 0, -a.y, b.x, 0, -b.y, b.x, -4, -b.y, a.x, -4, -a.y); wi.push(o, o + 1, o + 2, o, o + 2, o + 3); } }
  const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(w, 3)); wg.setIndex(wi); root.add(new THREE.Mesh(wg, land));
  const road = mat('#define WMUL 1.0\n' + RIB_VS(1.1), `varying vec3 vW; varying float vS,vE; varying vec2 vD; void main(){ vec3 c=lit(vec3(.93,.90,.85),vec3(0,1,0),vW)*(1.-.16*smoothstep(.72,.95,abs(vS))); gl_FragColor=vec4(haze(c,vW),clamp(vE*1.1,.10,.95)); }`, {}, { transparent: true, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
  const rd = ribbon(R.r.map((r) => ({ p: pts(r.slice(2)), w: R.w[r[0]], k: r[0] })), road, () => .6); rd.renderOrder = 1; rd.userData.noShadow = true; root.add(rd);
  return { root, routes: RT, counts: { buildings: B.length } };
}
export function buildSky() {
  const o = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), mat(`varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.); gl_Position=p.xyww; }`, `varying vec3 vD; void main(){ vec3 d=normalize(vD); vec3 c=sky(d); vec2 nd=normalize(d.xz+1e-5); vec2 q=vec2(dot(nd,vec2(.62,.78))*2.4,d.y*8.+nd.x*1.7); float k=smoothstep(.48,.80,vn(q*1.4)*.6+vn(q*3.1+4.)*.3+vn(q*7.)*.1)*smoothstep(.03,.2,d.y); c=mix(c,mix(vec3(1.0,.96,.91),vec3(1.05,.78,.64),uGoldH),k*.42); gl_FragColor=vec4(c,1.); }`, {}, { side: THREE.BackSide, depthWrite: false }));
  o.frustumCulled = false; o.renderOrder = -10; o.userData.noShadow = true; return o;
}
export async function buildSea(refl) {
  const c = await J('coast', 'location_pearl'), u = new Uint16Array(await (await fetch('/data/location_pearl/coast.bin')).arrayBuffer()), h = new Uint16Array(u.length); for (let i = 0; i < u.length; i++) h[i] = THREE.DataUtils.toHalfFloat(u[i] / 8000);
  const t = new THREE.DataTexture(h, c.w, c.h, THREE.RedFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  const m = mat(`varying vec3 vW; varying vec4 vP; void main(){ vW=(modelMatrix*vec4(position,1.)).xyz; vP=projectionMatrix*viewMatrix*vec4(vW,1.); gl_Position=vP; }`,
  `varying vec3 vW; varying vec4 vP; uniform sampler2D tC,tR; uniform vec4 uC; uniform float uR,uBand; float coast(vec2 p){ return texture2D(tC,(vec2(p.x,-p.y)-uC.xy)/uC.zw).r*1000.; }
   void main(){ vec3 v=vW-cameraPosition; float d=length(v); v/=d; vec2 p=vW.xz; float D=coast(p); float q=pow(D/2600.,.52)*9.+.0; float w=fwidth(q); float b=floor(q), f=fract(q);
     vec2 gr=vec2(coast(p+vec2(24.,0.))-coast(p-vec2(24.,0.)),coast(p+vec2(0.,24.))-coast(p-vec2(0.,24.))); gr/=max(length(gr),1e-3);
     float k=mix(q,b+smoothstep(1.-w*1.2,1.,f),uBand)/9.; vec3 c=mix(vec3(.40,.64,.62),vec3(.060,.290,.360),smoothstep(0.,.55,k)); c=mix(c,vec3(.012,.110,.170),smoothstep(.45,1.15,k)); c=mix(c,c*vec3(1.02,.86,.88),uGoldH);
     float side=dot(gr,normalize(uSun.xz)); // each depth band is a layer: its lip catches light or drops a soft shadow
     float lip=1.-smoothstep(w*.6,w*.6+.045,f), shd=(1.-smoothstep(0.,.42,f)); c*=1.-uBand*shd*(.17+.30*max(side,0.)); c+=uBand*lip*vec3(.80,.86,.80)*(.10+.16*max(-side,0.))*(1.-smoothstep(.2,.8,w)); 
     vec3 n=vec3(0.,1.,0.); vec2 e=p-uPearl.xz; float r=length(e); vec2 g=vec2(0.); float a=1.,fr=.03,fa=1./(1.+d*.004); for(int i=0;i<3;i++){ vec2 z=p*fr*vec2(1.,1.3)+uT*vec2(.18,.13)*float(i+1); float n0=vn(z); g+=vec2(vn(z+vec2(.35,0.))-n0,vn(z+vec2(0.,.35))-n0)*a; a*=.55; fr*=2.6; }
     float L=uPearl.w*2.1; float ring=sin(r/L*6.283-uT*3.4)*exp(-r/(uPearl.w*11.))*smoothstep(uPearl.w*.6,uPearl.w*1.4,r); g=g*.16*fa+e/max(r,1.)*ring*.15*(1.-smoothstep(60.,240.,abs(cameraPosition.y)));
     n=normalize(vec3(g.x,1.,g.y)); float F=.03+.97*pow(1.-max(dot(-v,n),0.),4.2); vec3 R=reflect(v,n); vec3 rc=sky(normalize(vec3(R.x,abs(R.y)+.02,R.z))); vec2 uv=vP.xy/vP.w*.5+.5; uv.y=1.-uv.y; vec3 s=vec3(0.); for(int i=0;i<5;i++) s+=texture2D(tR,clamp(uv+n.xz*vec2(.12,.42)+vec2(0.,(float(i)-2.)*.004),.002,.998)).rgb; rc=mix(rc,s/5.,uR);
     float sh=shadow(vW,vec3(0,1,0)); c*=mix(.62,1.,sh)*mix(1.12,1.04,uGoldH); c=mix(c,rc,clamp(F,0.,.86)); c+=sunC()*pow(max(dot(R,uSun),0.),180.)*sh*.7; gl_FragColor=vec4(haze(c,vW),1.); }`,
    { tC: { value: t }, uC: { value: new THREE.Vector4(c.x0, c.y0, c.w * c.m, c.h * c.m) }, tR: { value: refl.texture }, uR: { value: 1 }, uBand: { value: 1 } });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(120000, 120000), m); o.rotation.x = -Math.PI / 2; o.position.y = -2; o.frustumCulled = false; o.userData.noShadow = true; return o;
}
export function buildRoute(R) {
  const p = []; for (let i = 0; i < R.pts.length; i += 2) p.push(new THREE.Vector2(R.pts[i], R.pts[i + 1]));
  let len = 0; for (let i = 1; i < p.length; i++) len += p[i].distanceTo(p[i - 1]); const uL = { value: 0 }, uA = { value: 1 };
  const m = mat('#define WMUL 1.0\n' + RIB_VS(6.5), `uniform float uL,uA; varying vec3 vW; varying float vS,vE; varying vec2 vD; void main(){ float a=step(vD.x,uL); float x=abs(vS); if(x>.96) discard; vec3 V=normalize(vW-cameraPosition); float bev=smoothstep(.55,.95,x)*sign(vS); vec3 n=normalize(vec3(bev*.55,1.,bev*.35)); vec3 c=brass(n,V,mix(.75,1.,shadow(vW,vec3(0,1,0))))*1.18; c*=1.-.35*smoothstep(.80,.96,x); vec3 gr=lit(vec3(.70,.60,.47),vec3(0,1,0),vW)*(x<.35?.9:1.1); float al=a+(1.-a)*step(x,.42)*.55; gl_FragColor=vec4(haze(mix(gr,c,a),vW),al*uA); }`, { uL, uA }, { transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 });
  const g = ribbon([{ p, w: 16 }], m, () => 3); g.renderOrder = 3; g.userData.noShadow = true;
  const at = (s) => { let a = 0; for (let i = 1; i < p.length; i++) { const l = p[i].distanceTo(p[i - 1]); if (a + l >= s) { const f = (s - a) / l; return [p[i - 1].x + (p[i].x - p[i - 1].x) * f, p[i - 1].y + (p[i].y - p[i - 1].y) * f]; } a += l; } const e = p[p.length - 1]; return [e.x, e.y]; };
  return { group: g, len, uL, uA, at };
}
export function buildPearl() {
  const m = mat(`varying vec3 vW,vN,vL; void main(){ vL=position; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`,
  `varying vec3 vW,vN,vL; uniform float uGlow; void main(){ vec3 n=normalize(vN),V=normalize(vW-cameraPosition); float nv=max(dot(-V,n),0.); vec3 R=reflect(V,n); float sh=mix(.5,1.,shadow(vW+n*uPearl.w*.2,n)); float dl=max(dot(n,uSun)*.75+.25,0.);
     vec3 a=vec3(.90,.87,.83); float t=1.-nv; vec3 ir=.5+.5*cos(6.283*(t*1.15+vec3(0.,.28,.55)+.10*vn(vL.xy*2.+vL.z))); vec3 c=a*(sunC()*dl*sh*.62+amb(n)*.95); c+=(ir-.45)*.13*smoothstep(.05,.8,t); c=mix(c,sky(vec3(R.x,abs(R.y),R.z)),.10+.42*pow(t,3.)); if(R.y<0.) c=mix(c,vec3(.42,.52,.50),.20*pow(t,1.5));
     c+=sunC()*(pow(max(dot(R,uSun),0.),90.)*1.1+pow(max(dot(R,uSun),0.),12.)*.16); c=mix(c,vec3(1.9,1.35,.85),uGlow); gl_FragColor=vec4(c,1.); }`, { uGlow: { value: 0 } });
  return new THREE.Mesh(new THREE.SphereGeometry(1, 96, 64), m);
}
// concentric brass rings set into the ground where the pearl arrives
export function buildDisc(x, y, r) {
  const m = mat(`varying vec3 vW; varying vec2 vU; void main(){ vU=uv*2.-1.; vW=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }`, `varying vec3 vW; varying vec2 vU; uniform float uK; void main(){ float r=length(vU),w=fwidth(r); float a=0.; for(int i=0;i<4;i++){ float q=(.40+.19*float(i))*uK+.02; float th=.020-.0035*float(i); a=max(a,(1.-smoothstep(th,th+w*1.4,abs(r-q)))*(1.-.2*float(i))); } if(a<.01) discard; gl_FragColor=vec4(haze(brass(vec3(0,1,0),normalize(vW-cameraPosition),1.)*1.25,vW),a*smoothstep(0.,.25,uK)); }`, { uK: { value: 0 } }, { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -10 });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(2 * r, 2 * r), m); o.rotation.x = -Math.PI / 2; o.position.set(x, 2.5, -y); o.renderOrder = 2; o.userData.noShadow = true; return o;
}
