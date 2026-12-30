import * as THREE from 'three';
import { U } from './common.js';
import { buildCity, buildSky, buildSea, buildRoute, buildPearl, buildDisc } from './city.js';
import { buildProject, buildLandmarks } from './project.js';
import { KEYS, CUES, DEST } from './timeline.js';
const q = new URLSearchParams(location.search), SC = +(q.get('scale') || 1), W = Math.round(1080 * SC), H = Math.round(1920 * SC);
const r = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: false, preserveDrawingBuffer: true }); r.setPixelRatio(1); r.setSize(W, H, false); r.outputColorSpace = THREE.LinearSRGBColorSpace; r.autoClear = true;
const HF = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
const main = new THREE.WebGLRenderTarget(W, H, { ...HF, samples: 4 }); main.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType);
const refl = new THREE.WebGLRenderTarget(W >> 1, H >> 1, { ...HF, samples: 0 });
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(44, W / H, 2, 60000), mir = cam.clone();
const city = await buildCity(), sky = buildSky(), water = await buildSea(refl), pearl = buildPearl(), discs = DEST.map((d) => buildDisc(d[5][0], d[5][1], d[5][2] * 1.35)), proj = buildProject(), lm = buildLandmarks();
const routes = Object.fromEntries(Object.entries(city.routes).map(([k, v]) => [k, buildRoute(v)]));
scene.add(sky, city.root, water, proj.group, lm.group, ...Object.values(routes).map((x) => x.group), pearl, ...discs);
const SZ = 4096, shRT = new THREE.WebGLRenderTarget(SZ, SZ); shRT.depthTexture = new THREE.DepthTexture(SZ, SZ, THREE.UnsignedIntType); U.tS.value = shRT.depthTexture; const sc = new THREE.OrthographicCamera(), om = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });
const noSh = []; scene.traverse((o) => o.userData.noShadow && noSh.push(o));

// post: bloom pyramid + camera motion blur from depth + filmic grade
const fsq = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); fsq.frustumCulled = false; const fs = new THREE.Scene(); fs.add(fsq); const fc = new THREE.Camera();
const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
const pm = (f, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 v;' + f, uniforms: u, depthTest: false, depthWrite: false });
const down = pm(`uniform sampler2D t; uniform vec2 px; uniform float th; void main(){ vec3 c=vec3(0.); for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){ vec3 s=min(texture2D(t,v+vec2(x,y)*px*1.3).rgb,vec3(12.)); c+=s*(x==0?2.:1.)*(y==0?2.:1.); } c/=16.; if(th>0.){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(th*.4,th*1.6,l);} gl_FragColor=vec4(c,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, th: { value: 0 } });
const up = pm(`uniform sampler2D t,b; uniform vec2 px; uniform float k; void main(){ vec3 c=vec3(0.); for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++) c+=texture2D(t,v+vec2(x,y)*px).rgb*(x==0?2.:1.)*(y==0?2.:1.); gl_FragColor=vec4(texture2D(b,v).rgb+c/16.*k,1.); }`, { t: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() }, k: { value: .85 } });
const D = [], UP = []; for (let i = 1; i <= 6; i++) { D.push(new THREE.WebGLRenderTarget(Math.max(4, W >> i), Math.max(4, H >> i), HF)); UP.push(D[i - 1].clone()); }
const aoA = new THREE.WebGLRenderTarget(W >> 1, H >> 1, HF), aoB = aoA.clone();
const ao = pm(`uniform sampler2D d; uniform mat4 iP,P; uniform vec2 px; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  vec3 vp(vec2 u){ vec4 w=iP*vec4(u*2.-1.,texture2D(d,u).r*2.-1.,1.); return w.xyz/w.w; }
  void main(){ float z=texture2D(d,v).r; if(z>.999999){ gl_FragColor=vec4(1.); return; } vec3 p=vp(v); vec3 a=vp(v+vec2(px.x*3.,0.))-p,b=p-vp(v-vec2(px.x*3.,0.)),c=vp(v+vec2(0.,px.y*3.))-p,e=p-vp(v-vec2(0.,px.y*3.)); vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(e.z)?c:e));
    float R=clamp(-p.z*.030,3.,70.),o=0.,ph=h(gl_FragCoord.xy)*6.283; for(int i=0;i<20;i++){ float r=(float(i)+.5)/20.,t=float(i)*2.39996+ph; vec2 u=v+vec2(cos(t),sin(t))*r*R*vec2(P[0][0],P[1][1])*.5/-p.z; vec3 q=vp(u)-p; float l=length(q); o+=max(0.,dot(q/max(l,1e-3),n)-.16-.0011*-p.z/max(l,1e-3))*(1.-smoothstep(R*.6,R*1.8,l)); } gl_FragColor=vec4(vec3(clamp(1.-o/20.*1.9,0.,1.)),1.); }`, { d: { value: main.depthTexture }, iP: { value: new THREE.Matrix4() }, P: { value: new THREE.Matrix4() }, px: { value: new THREE.Vector2(1 / W, 1 / H) } });
const bl = pm(`uniform sampler2D t; uniform vec2 px; void main(){ float s=0.; for(int x=-2;x<=2;x++)for(int y=-2;y<=2;y++) s+=texture2D(t,v+vec2(x,y)*px).r; gl_FragColor=vec4(vec3(s/25.),1.); }`, { t: { value: aoA.texture }, px: { value: new THREE.Vector2(2 / W, 2 / H) } });
const comp = pm(`uniform sampler2D t,b,d,tA; uniform mat4 iVP,pVP; uniform float mb,uTime,fade,expo; uniform vec2 res;
  float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  vec3 tm(vec3 x){ x*=.80; return 1.-exp(-x*(1.+.30*x)*1.10); }
  void main(){ float z=texture2D(d,v).r; vec4 w=iVP*vec4(v*2.-1.,z*2.-1.,1.); w/=w.w; vec4 p=pVP*w; vec2 pv=p.xy/p.w*.5+.5; vec2 vel=(v-pv)*mb; float l=length(vel*res); vel*=min(1.,90./max(l,1.));
    vec3 c=vec3(0.); float j=h(gl_FragCoord.xy+uTime)-.5; for(int i=0;i<14;i++) c+=min(texture2D(t,v+vel*((float(i)+.5+j)/14.-.5)).rgb,vec3(9.)); c/=14.; float A=texture2D(tA,v).r; c*=mix(vec3(.60,.50,.46),vec3(1.),A)*mix(.80,1.,A); c=c+texture2D(b,v).rgb*.035; c*=expo; vec2 q=v-.5; c*=1.-.16*smoothstep(.12,.62,dot(q*vec2(.9,1.),q)*1.5);
    c=tm(c); c=pow(c,vec3(1./2.2)); float y=dot(c,vec3(.3,.6,.1)); c=mix(c,c*vec3(.95,1.,1.04),(1.-smoothstep(0.,.5,y))*.5); c=mix(vec3(y),c,1.20); c=mix(c,c*c*(3.-2.*c),.62);
    c+=(h(gl_FragCoord.xy+fract(uTime*7.7)*317.)-.5)*.018; gl_FragColor=vec4(c*fade,1.); }`,
  { t: { value: main.texture }, b: { value: UP[0].texture }, d: { value: main.depthTexture }, iVP: { value: new THREE.Matrix4() }, pVP: { value: new THREE.Matrix4() }, mb: { value: .34 }, uTime: { value: 0 }, fade: { value: 1 }, expo: { value: 1.0 }, tA: { value: aoB.texture }, res: { value: new THREE.Vector2(W, H) } });
const pass = (m, rt) => { fsq.material = m; r.setRenderTarget(rt); r.render(fs, fc); };

// centripetal-ish smooth camera path through the keys
const herm = (k, t) => { let i = 0; while (i < KEYS.length - 2 && t > KEYS[i + 1].t) i++; const a = KEYS[Math.max(0, i - 1)], b = KEYS[i], c = KEYS[i + 1], d = KEYS[Math.min(KEYS.length - 1, i + 2)], h = c.t - b.t, u = Math.min(1, Math.max(0, (t - b.t) / h)); return b[k].map((_, n) => { const m0 = (c[k][n] - a[k][n]) / (c.t - a.t || 1) * h, m1 = (d[k][n] - b[k][n]) / (d.t - b.t || 1) * h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * b[k][n] + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * c[k][n] + (u3 - u2) * m1; }); };
const setCam = (c, t) => { const p = herm('p', t), g = herm('g', t), f = herm('f', t); c.fov = f[0]; c.position.set(p[0], p[2], -p[1]); c.up.set(0, 1, 0); c.lookAt(g[0], g[2], -g[1]); c.near = Math.max(1.5, p[2] * .06); c.far = 60000; c.updateProjectionMatrix(); const s = herm('s', t); c.projectionMatrix.elements[8] = s[0]; c.projectionMatrix.elements[9] = s[1]; c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); c.updateMatrixWorld(true); };
const $ = (i) => document.getElementById(i), op = (i, a) => { $(i).style.opacity = a; };
const load = (el, src) => new Promise((ok) => { el.onload = ok; el.onerror = ok; el.src = src; });
await Promise.all([load($('himg'), '/scene/location_pearl/assets/hero_comp.jpg'), load($('limg'), '/scene/location/assets/logo_project.svg'), document.fonts.load('300 100px Cor'), document.fonts.load('300 40px Jost')]);

window.renderAt = (t) => {
  U.uT.value = t; const S = CUES(t, routes); U.uGoldH.value = S.gold; U.uSun.value.set(...S.sun).normalize(); lm.uL.value = S.louvre;
  setCam(cam, t - 1 / 60); const pv = cam.projectionMatrix.clone().multiply(cam.matrixWorldInverse); setCam(cam, t);
  S.spots.forEach((s, i) => U.uSpots.value[i].set(s[0], -s[1], s[2], s[3])); discs.forEach((d, i) => { d.material.uniforms.uK.value = S.disc[i]; d.visible = S.disc[i] > .01; });
  for (const [k, R] of Object.entries(routes)) { const a = S.route[k]; R.uL.value = a[0] * R.len; R.uA.value = a[1]; R.group.visible = a[1] > .003 && a[0] > 0; }
  U.uPx.value = 2 * Math.tan(cam.fov * Math.PI / 360) / H; const px = U.uPx.value, P = S.pearl; pearl.visible = !!P;
  if (P) { const d = Math.hypot(P[0] - cam.position.x, cam.position.y, -P[1] - cam.position.z), r = P[2] || Math.max(9, d * 44 * px); pearl.scale.setScalar(r); const y = P[2] ? r * .80 - 2 : r + 3; pearl.position.set(P[0], y, -P[1]); pearl.rotation.set(t * 1.3, 0, t * .9); U.uPearl.value.set(P[0], y, -P[1], r); }
  // sun shadow map fitted to what the camera is looking at
  { const g = herm('g', t), h = cam.position.y, D = Math.hypot(g[0] - cam.position.x, -g[1] - cam.position.z), R = Math.max(420, Math.min(4200, h * 1.35 + D * .45)), k = h > 400 ? .75 : .62, c = new THREE.Vector3(cam.position.x + (g[0] - cam.position.x) * k, 0, cam.position.z + (-g[1] - cam.position.z) * k);
    sc.left = sc.bottom = -R; sc.right = sc.top = R; sc.near = 10; sc.far = 9000; sc.position.copy(c).addScaledVector(U.uSun.value, 4500); sc.up.set(0, 1, .01); sc.lookAt(c); sc.updateProjectionMatrix(); sc.updateMatrixWorld(true); U.uSM.value.copy(sc.projectionMatrix).multiply(sc.matrixWorldInverse); U.uSR.value = R;
    const vis = noSh.map((o) => o.visible); noSh.forEach((o) => (o.visible = false)); scene.overrideMaterial = om; r.setRenderTarget(shRT); r.clear(); r.render(scene, sc); scene.overrideMaterial = null; noSh.forEach((o, i) => (o.visible = vis[i])); }
  const low = cam.position.y < 500; water.material.uniforms.uR.value = low ? 1 : 0; water.material.uniforms.uBand.value = Math.min(1, Math.max(0, (cam.position.y - 60) / 500));
  if (low) { mir.copy(cam); mir.position.y = -4 - cam.position.y; const g = herm('g', t); mir.up.set(0, 1, 0); mir.lookAt(g[0], -4 - g[2], -g[1]); mir.updateMatrixWorld(true); mir.projectionMatrix.copy(cam.projectionMatrix); mir.projectionMatrix.elements[9] *= -1; mir.projectionMatrixInverse.copy(mir.projectionMatrix).invert(); water.visible = false; r.setRenderTarget(refl); r.clear(); r.render(scene, mir); water.visible = true; }
  r.setRenderTarget(main); r.clear(); r.render(scene, cam);
  ao.uniforms.iP.value.copy(cam.projectionMatrixInverse); ao.uniforms.P.value.copy(cam.projectionMatrix); pass(ao, aoA); pass(bl, aoB);
  let src = main; D.forEach((d, i) => { down.uniforms.t.value = src.texture; down.uniforms.px.value.set(1 / src.width, 1 / src.height); down.uniforms.th.value = i ? 0 : 1.2; pass(down, d); src = d; });
  let hi = D[5]; for (let i = 4; i >= 0; i--) { up.uniforms.t.value = hi.texture; up.uniforms.b.value = D[i].texture; up.uniforms.px.value.set(1 / hi.width, 1 / hi.height); pass(up, UP[i]); hi = UP[i]; }
  comp.uniforms.iVP.value.copy(cam.projectionMatrix).multiply(cam.matrixWorldInverse).invert(); comp.uniforms.pVP.value.copy(pv); comp.uniforms.uTime.value = t; pass(comp, null);
  $('n').textContent = S.num; $('sub').textContent = S.sub; $('q').textContent = S.q; $('close').textContent = S.close; const C = 2 * Math.PI * 158; $('arc').style.strokeDasharray = `${C * S.ring} ${C}`;
  op('num', S.aNum); op('sub', S.aSub); op('q', S.aQ); op('hero', S.hero); op('logo', S.logo); op('close', S.aClose); op('sun', S.sunDisc * S.hero);
  return true;
};
window.__counts = city.counts; window.__ready = true;
