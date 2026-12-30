import * as THREE from 'three';
import { U, ATMOS, ease, ramp } from './common.js';
import { buildCity, buildSky, buildWater, buildRoute } from './city.js';
import { buildProject, buildLandmarks } from './project.js';
import { KEYS, CUES } from './timeline.js';
const q = new URLSearchParams(location.search), SC = +(q.get('scale') || 1), W = Math.round(1080 * SC), H = Math.round(1920 * SC);
const r = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: false, preserveDrawingBuffer: true }); r.setPixelRatio(1); r.setSize(W, H, false); r.outputColorSpace = THREE.LinearSRGBColorSpace; r.autoClear = true;
const HF = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
const main = new THREE.WebGLRenderTarget(W, H, { ...HF, samples: 4 }); main.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType);
const refl = new THREE.WebGLRenderTarget(W >> 1, H >> 1, { ...HF, samples: 0 });
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(44, W / H, 2, 60000), mir = cam.clone();
const city = await buildCity(), sky = buildSky(), water = buildWater(refl), proj = buildProject(), lm = buildLandmarks();
const routes = Object.fromEntries(Object.entries(city.routes).map(([k, v]) => [k, buildRoute(v)]));
scene.add(sky, city.root, water, proj.group, lm.group, ...Object.values(routes).map((x) => x.group));

// post: bloom pyramid + camera motion blur from depth + filmic grade
const fsq = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); fsq.frustumCulled = false; const fs = new THREE.Scene(); fs.add(fsq); const fc = new THREE.Camera();
const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
const pm = (f, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 v;' + f, uniforms: u, depthTest: false, depthWrite: false });
const down = pm(`uniform sampler2D t; uniform vec2 px; uniform float th; void main(){ vec3 c=vec3(0.); for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){ vec3 s=min(texture2D(t,v+vec2(x,y)*px*1.3).rgb,vec3(12.)); c+=s*(x==0?2.:1.)*(y==0?2.:1.); } c/=16.; if(th>0.){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(th*.4,th*1.6,l);} gl_FragColor=vec4(c,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, th: { value: 0 } });
const up = pm(`uniform sampler2D t,b; uniform vec2 px; uniform float k; void main(){ vec3 c=vec3(0.); for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++) c+=texture2D(t,v+vec2(x,y)*px).rgb*(x==0?2.:1.)*(y==0?2.:1.); gl_FragColor=vec4(texture2D(b,v).rgb+c/16.*k,1.); }`, { t: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() }, k: { value: .85 } });
const D = [], UP = []; for (let i = 1; i <= 6; i++) { D.push(new THREE.WebGLRenderTarget(Math.max(4, W >> i), Math.max(4, H >> i), HF)); UP.push(D[i - 1].clone()); }
const comp = pm(`uniform sampler2D t,b,d; uniform mat4 iVP,pVP; uniform float mb,uTime,fade,expo; uniform vec2 res;
  float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  vec3 tm(vec3 x){ x*=.62; return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
  void main(){ float z=texture2D(d,v).r; vec4 w=iVP*vec4(v*2.-1.,z*2.-1.,1.); w/=w.w; vec4 p=pVP*w; vec2 pv=p.xy/p.w*.5+.5; vec2 vel=(v-pv)*mb; float l=length(vel*res); vel*=min(1.,90./max(l,1.));
    vec3 c=vec3(0.); float j=h(gl_FragCoord.xy+uTime)-.5; for(int i=0;i<14;i++) c+=min(texture2D(t,v+vel*((float(i)+.5+j)/14.-.5)).rgb,vec3(9.)); c/=14.;
    c=c+texture2D(b,v).rgb*.115; c*=expo; vec2 q=v-.5; c*=1.-.42*smoothstep(.12,.62,dot(q*vec2(.9,1.),q)*1.5);
    c=tm(c); c=pow(c,vec3(1./2.2)); float y=dot(c,vec3(.3,.6,.1)); c=mix(c,c*vec3(.93,.99,1.08),(1.-smoothstep(0.,.45,y))*.6); c=mix(vec3(y),c,1.08);
    c+=(h(gl_FragCoord.xy+fract(uTime*7.7)*317.)-.5)*.028; gl_FragColor=vec4(c*fade,1.); }`,
  { t: { value: main.texture }, b: { value: UP[0].texture }, d: { value: main.depthTexture }, iVP: { value: new THREE.Matrix4() }, pVP: { value: new THREE.Matrix4() }, mb: { value: .5 }, uTime: { value: 0 }, fade: { value: 1 }, expo: { value: 1.25 }, res: { value: new THREE.Vector2(W, H) } });
const pass = (m, rt) => { fsq.material = m; r.setRenderTarget(rt); r.render(fs, fc); };

// centripetal-ish smooth camera path through the keys
const herm = (k, t) => { let i = 0; while (i < KEYS.length - 2 && t > KEYS[i + 1].t) i++; const a = KEYS[Math.max(0, i - 1)], b = KEYS[i], c = KEYS[i + 1], d = KEYS[Math.min(KEYS.length - 1, i + 2)], h = c.t - b.t, u = Math.min(1, Math.max(0, (t - b.t) / h)); return b[k].map((_, n) => { const m0 = (c[k][n] - a[k][n]) / (c.t - a.t || 1) * h, m1 = (d[k][n] - b[k][n]) / (d.t - b.t || 1) * h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * b[k][n] + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * c[k][n] + (u3 - u2) * m1; }); };
const setCam = (c, t) => { const p = herm('p', t), g = herm('g', t), f = herm('f', t); c.fov = f[0]; c.position.set(p[0], p[2], -p[1]); c.up.set(0, 1, 0); c.lookAt(g[0], g[2], -g[1]); c.near = Math.max(1.5, p[2] * .06); c.far = 60000; c.updateProjectionMatrix(); const s = herm('s', t); c.projectionMatrix.elements[8] = s[0]; c.projectionMatrix.elements[9] = s[1]; c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); c.updateMatrixWorld(true); };
const $ = (i) => document.getElementById(i), op = (i, a) => { $(i).style.opacity = a; };
const load = (el, src) => new Promise((ok) => { el.onload = ok; el.onerror = ok; el.src = src; });
await Promise.all([load($('himg'), '/scene/location/assets/hero_comp.jpg'), load($('limg'), '/scene/location/assets/logo_project.svg'), document.fonts.load('200 100px Jost'), document.fonts.load('300 40px Jost')]);

window.renderAt = (t) => {
  U.uT.value = t; const S = CUES(t); U.uNight.value = S.night; U.uSun.value.set(...S.sun).normalize(); proj.uGold.value = S.gold; lm.uL.value = S.louvre;
  setCam(cam, t - 1 / 60); const pv = cam.projectionMatrix.clone().multiply(cam.matrixWorldInverse); setCam(cam, t);
  // while the project key light: spots light the destination blocks on arrival
  S.spots.forEach((s, i) => U.uSpots.value[i].set(s[0], -s[1], s[2], s[3]));
  for (const [k, R] of Object.entries(routes)) { const a = S.route[k] || [0, 0]; R.uL.value = a[0] * R.len; R.uA.value = a[1]; R.group.visible = a[1] > .003 && a[0] > 0; }
  city.setCars(t);
  U.uPx.value = 2 * Math.tan(cam.fov * Math.PI / 360) / H; const px = U.uPx.value;
  const low = cam.position.y < 900; water.material.uniforms.uR.value = low ? 1 : 0;
  if (low) { mir.copy(cam); mir.position.y = -4 - cam.position.y; const g = herm('g', t); mir.up.set(0, 1, 0); mir.lookAt(g[0], -4 - g[2], -g[1]); mir.updateMatrixWorld(true); mir.projectionMatrix.copy(cam.projectionMatrix); mir.projectionMatrix.elements[9] *= -1; mir.projectionMatrixInverse.copy(mir.projectionMatrix).invert(); water.visible = false; U.uPx.value = px * 2; r.setRenderTarget(refl); r.clear(); r.render(scene, mir); U.uPx.value = px; water.visible = true; }
  r.setRenderTarget(main); r.clear(); r.render(scene, cam);
  let src = main; D.forEach((d, i) => { down.uniforms.t.value = src.texture; down.uniforms.px.value.set(1 / src.width, 1 / src.height); down.uniforms.th.value = i ? 0 : .55; pass(down, d); src = d; });
  let hi = D[5]; for (let i = 4; i >= 0; i--) { up.uniforms.t.value = hi.texture; up.uniforms.b.value = D[i].texture; up.uniforms.px.value.set(1 / hi.width, 1 / hi.height); pass(up, UP[i]); hi = UP[i]; }
  comp.uniforms.iVP.value.copy(cam.projectionMatrix).multiply(cam.matrixWorldInverse).invert(); comp.uniforms.pVP.value.copy(pv); comp.uniforms.uTime.value = t; comp.uniforms.fade.value = S.fade; comp.uniforms.expo.value = S.expo; pass(comp, null);
  const x = S.text; if ($('num').innerHTML !== x.num) $('num').innerHTML = x.num; $('sub').textContent = x.sub; $('q').textContent = x.q; $('close').textContent = x.close;
  op('num', x.aNum); op('sub', x.aSub); op('q', x.aQ); op('hero', S.hero); op('logo', S.logo); op('close', x.aClose); op('shade', S.shade);
  return true;
};
window.__counts = city.counts; window.__cam = cam; window.__proj = proj; window.__THREE = THREE; window.__ready = true;
