import * as THREE from 'three';
import { U, mat } from './common.js';
const J = async (n) => (await fetch(`/data/location/${n}.json`)).json();
const pts = (a) => { const o = []; for (let i = 0; i < a.length; i += 2) o.push(new THREE.Vector2(a[i] / 10, a[i + 1] / 10)); return o; };

function buildings(list) {
  // tiles of 1500 m so off-screen city is frustum-culled
  const tiles = new Map(), v2 = [];
  for (const b of list) {
    const k = Math.floor(b[1] / 15000) + ',' + Math.floor(b[2] / 15000);
    if (!tiles.has(k)) tiles.set(k, []); tiles.get(k).push(b);
  }
  const m = mat(`attribute vec4 aF; varying vec4 vF; flat varying vec2 vI; varying vec3 vW, vN; void main(){ vF=aF; vI=aF.zw; vN=normal; vW=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
  `varying vec4 vF; flat varying vec2 vI; varying vec3 vW, vN; // vF: along-wall m, height m, seed, total height
   void main(){
     vec3 n = normalize(vN); float seed=vI.x, H=vI.y; vec3 c;
     vec3 body = mix(vec3(.040,.043,.055), vec3(.062,.056,.056), h11(seed*7.1));
     float spot = spotAt(vW.xz);
     if (n.y > .5) {
       c = body*ambient(n)*1.1; c += vec3(1.,.62,.28)*spot*.10;
     } else {
       c = body*ambient(n);
       vec2 cell = vec2(mix(3.1,4.6,h11(seed*3.3)), 3.5), uv = vF.xy/cell, id = floor(uv), f = fract(uv);
       vec2 w = fwidth(uv); float lod = smoothstep(.35,1.1,max(w.x,w.y));
       float occ = mix(.16,.44,h11(seed*1.7)) * mix(.55,1.,uNight);
       float r = h21(id+seed*91.7), lit = step(1.-occ, r);
       float runs = step(.86, h21(vec2(floor(id.x/4.), id.y)+seed*17.)); lit = max(lit, runs*step(.3,r));
       vec2 e = smoothstep(vec2(.16,.20)-w, vec2(.16,.20)+w, f)*(1.-smoothstep(vec2(.84,.80)-w, vec2(.84,.80)+w, f));
       float win = e.x*e.y;
       vec3 warm = mix(vec3(1.,.50,.18), vec3(1.,.76,.46), h21(id*1.3+seed));
       float amt = mix(win*lit*(.35+1.1*h21(id+3.1*seed)), occ*.34, lod);
       float top = step(vF.y, H-1.2)*step(1.,vF.y);
       c += warm*amt*top*mix(.55,1.05,uNight)*(1.+spot*2.2);
       c += body*(1.-win*(1.-lod))*vec3(1.,.55,.25)*exp(-vF.y/9.)*mix(.5,1.3,uNight);
       c += vec3(1.,.60,.24)*spot*(.05+.12*exp(-vF.y/40.));
     }
     gl_FragColor = vec4(haze(c, vW), 1.);
   }`);
  const G = new THREE.Group();
  for (const [, L] of tiles) {
    let nv = 0, ni = 0; const tri = [];
    for (const b of L) { const n = (b.length - 1) / 2; const c = pts(b.slice(1)); const t = THREE.ShapeUtils.triangulateShape(c, []); tri.push([c, t]); nv += n * 4 + n; ni += n * 6 + t.length * 3; }
    const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), F = new Float32Array(nv * 4), I = new Uint32Array(ni); let v = 0, q = 0;
    const put = (x, y, z, nx, ny, nz, a, h, s, H) => { P.set([x, y, z], v * 3); N.set([nx, ny, nz], v * 3); F.set([a, h, s, H], v * 4); return v++; };
    L.forEach((b, bi) => {
      const [c, t] = tri[bi], H = b[0] / 10, s = Math.abs(Math.sin(b[1] * 12.9898 + b[2] * 78.233) * 43758.5453) % 1 * 100; let a = 0;
      for (let i = 0; i < c.length; i++) {
        const p = c[i], r = c[(i + 1) % c.length], dx = r.x - p.x, dy = r.y - p.y, l = Math.hypot(dx, dy) || 1, nx = dy / l, nz = dx / l;
        const A = put(p.x, 0, -p.y, nx, 0, nz, a, 0, s, H), B = put(r.x, 0, -r.y, nx, 0, nz, a + l, 0, s, H), C = put(r.x, H, -r.y, nx, 0, nz, a + l, H, s, H), D = put(p.x, H, -p.y, nx, 0, nz, a, H, s, H);
        I.set([A, B, C, A, C, D], q); q += 6; a += l;
      }
      const o = v; for (const p of c) put(p.x, H, -p.y, 0, 1, 0, 0, H, s, H);
      for (const f of t) { I.set([o + f[0], o + f[1], o + f[2]], q); q += 3; }
    });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('aF', new THREE.BufferAttribute(F, 4)); g.setIndex(new THREE.BufferAttribute(I, 1));
    G.add(new THREE.Mesh(g, m));
  }
  return G;
}

// camera-facing-width ribbon on the ground: never thinner than ~1.3 px, energy-compensated
export function ribbon(lines, material, yOf) {
  const P = [], S = [], D = [], I = []; let v = 0;
  for (const { p, w, k = 0 } of lines) {
    let L = 0;
    for (let i = 0; i < p.length; i++) {
      const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)], dx = b.x - a.x, dy = b.y - a.y, l = Math.hypot(dx, dy) || 1;
      if (i) L += p[i].distanceTo(p[i - 1]);
      for (const s of [-1, 1]) { P.push(p[i].x, yOf(k), -p[i].y); S.push(-dy / l * s, -dx / l * s, w / 2, s); D.push(L, k); }
      if (i) I.push(v - 2, v - 1, v, v - 1, v + 1, v); v += 2;
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aS', new THREE.Float32BufferAttribute(S, 4)); g.setAttribute('aD', new THREE.Float32BufferAttribute(D, 2)); g.setIndex(I);
  const m = new THREE.Mesh(g, material); m.frustumCulled = false; return m;
}
export const RIB_VS = (minPx, extra = '') => `attribute vec4 aS; attribute vec2 aD; uniform float uPx; varying vec3 vW; varying float vS,vE; varying vec2 vD; ${extra}
  void main(){ float d=distance(position,cameraPosition); float w=max(aS.z*WMUL, d*uPx*${minPx.toFixed(2)}); vE=aS.z*WMUL/w; vS=aS.w; vD=aD; vW=position+vec3(aS.x,0.,aS.y)*w; gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }`;

export async function buildCity() {
  const [B, R, L, K, RT] = await Promise.all(['buildings', 'roads', 'land', 'parks', 'routes'].map(J));
  const root = new THREE.Group(); root.add(buildings(B));
  // land
  const land = mat(`varying vec3 vW; uniform float uY; void main(){ vW=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }`,
    `varying vec3 vW; uniform vec3 uC; void main(){ float n=vnoise(vW.xz*.012)*.6+vnoise(vW.xz*.06)*.4; vec3 c=uC*(.7+.6*n)*ambient(vec3(0,1,0)); c+=vec3(1.,.58,.26)*(spotAt(vW.xz)*.05+.004*uNight*n); gl_FragColor=vec4(haze(c,vW),1.); }`, { uC: { value: new THREE.Color(.085, .078, .072) } }, { side: THREE.DoubleSide });
  const park = land.clone(); park.uniforms = { ...land.uniforms, uC: { value: new THREE.Color(.040, .070, .045) } };
  const poly = (P, m, y) => { const sh = P.map((r) => { const s = new THREE.Shape(pts(r[0])); s.holes = r.slice(1).map((h) => new THREE.Path(pts(h))); return s; }); const o = new THREE.Mesh(new THREE.ShapeGeometry(sh, 1), m); o.rotation.x = -Math.PI / 2; o.position.y = y; return o; };
  root.add(poly(L, land, 0), poly(K, park, .15));
  // sea wall + thin rim of promenade light along the coast
  const wall = []; const wi = [];
  for (const r of L) for (const h of r) { const p = pts(h); for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length], o = wall.length / 3; wall.push(a.x, 0, -a.y, b.x, 0, -b.y, b.x, -4, -b.y, a.x, -4, -a.y); wi.push(o, o + 1, o + 2, o, o + 2, o + 3); } }
  const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(wall, 3)); wg.setIndex(wi); root.add(new THREE.Mesh(wg, land));
  // roads
  const road = mat('#define WMUL 1.0\n' + RIB_VS(1.3), `varying vec3 vW; varying float vS,vE; varying vec2 vD; void main(){ float k=vD.y; float big=1.-smoothstep(2.,6.,k);
      float a=vD.x/34.; float lod=smoothstep(.04,.30,fwidth(a)); float pool=mix(.45+.75*exp(-pow((fract(a)-.5)*3.6,2.)),.80,lod);
      vec3 c=vec3(.030,.030,.034)*ambient(vec3(0,1,0))+vec3(1.,.56,.22)*pool*mix(.050,.20,big)*mix(.45,1.,uNight)*(1.-.35*vS*vS);
      c+=vec3(1.,.6,.25)*spotAt(vW.xz)*.05; gl_FragColor=vec4(haze(c,vW), clamp(vE*1.25,.12,1.)); }`, {}, { transparent: true, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
  const lines = R.r.map((r) => ({ p: pts(r.slice(2)), w: R.w[r[0]], k: r[0], br: r[1] }));
  const rd = ribbon(lines, road, () => .5); rd.renderOrder = 1; root.add(rd);
  // cars: head/tail lights running along the larger roads
  const cars = []; let seed = 1; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (const l of lines) {
    if (l.k > 4 || l.p.length < 2) continue; const c = [0]; for (let i = 1; i < l.p.length; i++) c.push(c[i - 1] + l.p[i].distanceTo(l.p[i - 1]));
    const len = c[c.length - 1], n = len / [48, 52, 62, 75, 120][l.k]; const N = Math.floor(n) + (rnd() < n % 1 ? 1 : 0);
    for (let i = 0; i < N; i++) cars.push({ l, c, len, s: rnd() * len, v: (22 - l.k * 3) * (.8 + .4 * rnd()), d: rnd() < .5 ? 1 : -1, o: (.18 + .26 * rnd()) * l.w });
  }
  const cp = new Float32Array(cars.length * 3), cd = new Float32Array(cars.length * 2), cg = new THREE.BufferGeometry();
  cg.setAttribute('position', new THREE.BufferAttribute(cp, 3)); cg.setAttribute('aV', new THREE.BufferAttribute(cd, 2));
  const cm = mat(`attribute vec2 aV; uniform float uPx; varying vec3 vC,vW; varying float vA; void main(){ vW=position; vec3 to=cameraPosition-position; float d=length(to); float f=dot(normalize(to.xz),aV);
      vC=mix(vec3(1.,.07,.02), vec3(1.,.86,.62), smoothstep(-.25,.25,f)); float s=1.7/(d*uPx); gl_PointSize=clamp(s,1.6,26.); vA=clamp(s/1.6,.22,1.); gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
    `varying vec3 vC,vW; varying float vA; void main(){ float r=length(gl_PointCoord-.5)*2.; float a=exp(-r*r*3.5)*vA*(1.-smoothstep(.8,1.,r)); vec3 c=vC*mix(1.5,2.6,uNight); gl_FragColor=vec4(mix(c,haze(c,vW),.6)*a,a); }`, {}, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const cm2 = new THREE.Points(cg, cm); cm2.frustumCulled = false; cm2.renderOrder = 3; root.add(cm2);
  const setCars = (t) => {
    cars.forEach((k, i) => {
      let s = (k.s + k.d * k.v * t) % k.len; if (s < 0) s += k.len; const c = k.c; let a = 1; while (a < c.length - 1 && c[a] < s) a++;
      const p = k.l.p[a - 1], q = k.l.p[a], f = (s - c[a - 1]) / (c[a] - c[a - 1] || 1), dx = (q.x - p.x) * k.d, dy = (q.y - p.y) * k.d, L2 = Math.hypot(dx, dy) || 1;
      cp[i * 3] = p.x + (q.x - p.x) * f + dy / L2 * k.o; cp[i * 3 + 1] = 1.4; cp[i * 3 + 2] = -(p.y + (q.y - p.y) * f - dx / L2 * k.o); cd[i * 2] = dx / L2; cd[i * 2 + 1] = -dy / L2;
    }); cg.attributes.position.needsUpdate = cg.attributes.aV.needsUpdate = true;
  };
  return { root, setCars, routes: RT, counts: { buildings: B.length, roads: R.r.length, cars: cars.length } };
}

export function buildSky() {
  const m = mat(`varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.); gl_Position=p.xyww; }`,
    `varying vec3 vD; void main(){ vec3 d=normalize(vD); vec3 c=sky(d);
      float cl=vnoise(d.xz/(d.y+.12)*2.2)*.6+vnoise(d.xz/(d.y+.12)*5.3)*.3+vnoise(d.xz/(d.y+.12)*11.)*.1; cl=smoothstep(.52,.86,cl)*smoothstep(.02,.16,d.y)*(1.-smoothstep(.35,.8,d.y));
      float s=max(dot(d,uSun),0.); c+=mix(vec3(.24,.12,.10)+vec3(.7,.28,.1)*pow(s,3.),vec3(.010,.012,.020),uNight)*cl*.55;
      vec2 g=vec2(atan(d.z,d.x)*180.,asin(d.y)*180.)*1.6; vec2 i=floor(g); float r=h21(i); vec2 o=fract(g)-.5; c+=vec3(.75,.85,1.)*step(.986,r)*exp(-dot(o,o)*110.)*(.06+.40*pow(h21(i+7.),3.))*uNight*smoothstep(.12,.45,d.y);
      gl_FragColor=vec4(c,1.); }`, {}, { side: THREE.BackSide, depthWrite: false });
  const o = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), m); o.frustumCulled = false; o.renderOrder = -10; return o;
}

export function buildWater(refl) {
  const m = mat(`varying vec3 vW; varying vec4 vP; void main(){ vW=(modelMatrix*vec4(position,1.)).xyz; vP=projectionMatrix*viewMatrix*vec4(vW,1.); gl_Position=vP; }`,
    `varying vec3 vW; varying vec4 vP; uniform sampler2D tR; uniform float uR;
     void main(){ vec3 v=vW-cameraPosition; float d=length(v); v/=d; float fa=1./(1.+d*.0022);
       vec2 p=vW.xz; vec2 g=vec2(0.); float a=1.,fr=.035; for(int i=0;i<4;i++){ vec2 q=p*fr*vec2(1.,1.35)+uT*vec2(.22,.17)*float(i+1)*(mod(float(i),2.)<.5?1.:-1.); float e=.35; float n0=vnoise(q); g+=vec2(vnoise(q+vec2(e,0.))-n0,vnoise(q+vec2(0.,e))-n0)*a; a*=.62; fr*=2.7; p=p.yx+17.3; }
       vec3 n=normalize(vec3(g.x*.34*fa,1.,g.y*.34*fa)); float F=.025+.975*pow(1.-max(dot(-v,n),0.),5.);
       vec3 r=reflect(v,n); r.y=abs(r.y)+.01; vec3 rc=sky(normalize(r))*.9;
       vec2 uv=vP.xy/vP.w*.5+.5; vec2 off=n.xz*vec2(.10,.55)*mix(.35,1.,fa); uv.y=1.-uv.y; vec4 s=vec4(0.); for(int i=0;i<5;i++){ float k=(float(i)-2.)*.0075*(1.+3.*fa); s+=texture2D(tR,clamp(vec2(uv.x,uv.y)+off+vec2(0.,k),.002,.998)); } s/=5.;
       rc=mix(rc,s.rgb,uR); vec3 deep=mix(vec3(.010,.022,.040),vec3(.0022,.0055,.013),uNight);
       gl_FragColor=vec4(haze(mix(deep,rc,clamp(F*1.05+.03,0.,.95)),vW),1.); }`, { tR: { value: refl.texture }, uR: { value: 1 } });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(120000, 120000), m); o.rotation.x = -Math.PI / 2; o.position.y = -2; o.frustumCulled = false; return o;
}

export function buildRoute(R) {
  const p = []; for (let i = 0; i < R.pts.length; i += 2) p.push(new THREE.Vector2(R.pts[i], R.pts[i + 1]));
  let len = 0; for (let i = 1; i < p.length; i++) len += p[i].distanceTo(p[i - 1]);
  const uL = { value: 0 }, uA = { value: 1 }, g = new THREE.Group();
  const mk = (mul, px, body, o) => mat(`#define WMUL ${mul.toFixed(1)}\n` + RIB_VS(px), `uniform float uL,uA,uK; varying vec3 vW; varying float vS,vE; varying vec2 vD; void main(){ if(vD.x>uL) discard; float head=exp(-(uL-vD.x)/140.); float flow=.75+.25*sin(vD.x*.02-uT*7.); ${body} }`, { uL, uA, uK: { value: o.k } }, { transparent: true, depthWrite: false, depthTest: o.dt, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
  const core = `float a=(1.-smoothstep(.45,1.,abs(vS))); vec3 c=mix(vec3(1.,.60,.20),vec3(1.,.90,.66),a*.6+head*.4)*(2.0*flow+head*3.5); gl_FragColor=vec4(c*a*uK*uA,1.);`;
  const halo = `float a=exp(-vS*vS*4.)*(1.-smoothstep(.85,1.,abs(vS))); gl_FragColor=vec4(vec3(1.,.52,.16)*a*(.34+head*.8)*uK*uA,1.);`;
  for (const [m, px, b, k, dt] of [[7, 9, halo, 1, true], [1, 2.2, core, 1, true], [1, 1.8, core, .2, false]]) { const r = ribbon([{ p, w: 10 }], mk(m, px, b, { k, dt }), () => 5); r.renderOrder = 4; g.add(r); }
  const at = (s) => { let a = 0; for (let i = 1; i < p.length; i++) { const l = p[i].distanceTo(p[i - 1]); if (a + l >= s) { const f = (s - a) / l; return new THREE.Vector3(p[i - 1].x + (p[i].x - p[i - 1].x) * f, 5, -(p[i - 1].y + (p[i].y - p[i - 1].y) * f)); } a += l; } const e = p[p.length - 1]; return new THREE.Vector3(e.x, 5, -e.y); };
  return { group: g, len, uL, uA, at };
}
