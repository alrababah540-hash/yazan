import * as THREE from 'three';
import { mat } from './common.js';
// Same massing as concept 1 (IMKAN's design, solved from the hero render), in champagne metal and sea-blue glass.
export const SITE = { x: -91, y: 86, rot: -41.1 * Math.PI / 180 };
export function buildProject() {
  const P = [], N = [], F = [], I = []; let v = 0, seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const quad = (a, b, c, d, n, w, h, ty, s, y0 = 0, u0 = 0) => { P.push(...a, ...b, ...c, ...d); for (let i = 0; i < 4; i++) N.push(...n); F.push(u0, y0, ty, s, u0 + w, y0, ty, s, u0 + w, y0 + h, ty, s, u0, y0 + h, ty, s); I.push(v, v + 1, v + 2, v, v + 2, v + 3); v += 4; };
  const box = (x0, x1, y0, y1, z0, z1, ty, s = rnd() * 50, fy = 0) => {
    quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, 1], x1 - x0, y1 - y0, ty, s, fy, x0); quad([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [0, 0, -1], x1 - x0, y1 - y0, ty, s, fy, x0);
    quad([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [1, 0, 0], z1 - z0, y1 - y0, ty, s, fy, z0); quad([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [-1, 0, 0], z1 - z0, y1 - y0, ty, s, fy, z0);
    quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [0, 1, 0], x1 - x0, z1 - z0, 0, s); quad([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [0, -1, 0], x1 - x0, z1 - z0, 0, s);
  };
  const FH = 3.62, PH = 18.8;
  const tower = (cx, cz, w, d, slope) => {
    const x0 = cx - w / 2, x1 = cx + w / 2, z0 = cz - d / 2, z1 = cz + d / 2, NF = 23;
    box(x0 + 1.9, x1 - 1.9, PH - 3, PH + NF * FH, z0 + 1.9, z1 - 1.9, 2, Math.abs(cx) + 3);
    for (let i = 0; i <= NF; i++) box(x0, x1, PH + i * FH - .38, PH + i * FH, z0, z1, 0);
    // each bay is a column alternating glass blocks (3-5 storeys) and open balconies (2-3); a few blocks push out
    for (const side of [0, 1, 2, 3]) {
      const L = side < 2 ? w : d, nb = Math.round(L / 5.6), bw = L / nb;
      for (let i = 0; i < nb; i++) {
        let f = -Math.floor(rnd() * 5);
        while (f < NF) {
          const n = 3 + Math.floor(rnd() * 3), gap = (i % 2 ? 2 : 1) + Math.floor(rnd() * 2.6), wide = rnd() < .22 && i < nb - 1, a = Math.max(0, f), b = Math.min(NF, f + n), top = NF - f < 6 && rnd() < .7;
          if (b > a) {
            const out = rnd() < .16 ? 1.7 : .28, e0 = i === 0 ? .28 : 0, e1 = i + (wide ? 2 : 1) >= nb ? .28 : 0, s0 = i * bw - e0 + .04, s1 = (i + (wide ? 2 : 1)) * bw + e1 - .04, ya = PH + a * FH - .36, yb = PH + (top ? NF : b) * FH - .36, s = rnd() * 50;
            if (side === 0) box(x0 + s0, x0 + s1, ya, yb, z0 - out, z0 + 1.95, 1, s, a * FH - .36); if (side === 1) box(x0 + s0, x0 + s1, ya, yb, z1 - 1.95, z1 + out, 1, s, a * FH - .36);
            if (side === 2) box(x0 - out, x0 + 1.95, ya, yb, z0 + s0, z0 + s1, 1, s, a * FH - .36); if (side === 3) box(x1 - 1.95, x1 + out, ya, yb, z0 + s0, z0 + s1, 1, s, a * FH - .36);
          }
          if (top) break; f += n + gap;
        }
      }
    }
    // level lattice crown, slightly set back
    const y = PH + NF * FH; box(x0 + .9, x1 - .9, y, y + 4.2, z0 + .9, z1 - .9, 4, 1);
  };
  tower(-90.2, -5.1, 43, 23); tower(0, 0, 43, 23); tower(94.6, 0, 43, 23); // plan + spacing solved from the hero render
  // podium: stepped levels, long horizontal bands towards the water (-z)
  const lv = [[-127, 125, -15.5, 26], [-126, 125, -18.5, 26], [-125, 125, -16.8, 26], [-123, 122, -14.5, 25]];
  // gently waving terrace edge, as in the render: short facets along the water side
  lv.forEach(([a, b, c, d], i) => { const y0 = i * 3.95 + .2, n = 42, st = (b - a) / n; box(a + 2, b - 2, y0, y0 + 3.8, c + 4.4, d - 1.5, 2, 3 + i, 200);
    for (let k = 0; k < n; k++) { const x = a + k * st, q = c + 1.5 * Math.sin(x * .075 + i * .9) + .8 * Math.sin(x * .19 + i); box(x, x + st, y0 + 3.45, y0 + 4.05, q, d, 5, i); } });
  box(124.4, 126.2, 4.6, 16.6, -18, 26, 3, 1); box(104, 126.2, 4.6, 16.6, -19.6, -18.2, 3, 2); // timber-fin screen, south-east end
  box(-133, 132, -.2, .3, -26, 30, 6, 9);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aF', new THREE.Float32BufferAttribute(F, 4)); g.setIndex(I);
  const m = mat(`attribute vec4 aF; flat varying vec2 vI; varying vec4 vF; varying vec3 vW,vN,vL; void main(){ vF=aF; vI=aF.zw; vL=position; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=mat3(modelMatrix)*normal; gl_Position=projectionMatrix*viewMatrix*w; }`,
  `flat varying vec2 vI; varying vec4 vF; varying vec3 vW,vN,vL; void main(){ vec3 n=normalize(vN),V=normalize(vW-cameraPosition); float ty=floor(vI.x+.5),s=vI.y; vec3 c; vec2 fw=fwidth(vF.xy); float sh=shadow(vW,n);
     vec3 R=reflect(V,n); float F=.16+.84*pow(1.-max(dot(-V,n),0.),4.); vec3 L=sunC()*max(dot(n,uSun),0.)*sh+amb(n);
     if(ty<.5||ty>4.5){ vec3 a=ty>5.5?vec3(.80,.74,.65):vec3(.86,.68,.45); c=a*L; if(n.y<-.5) c=vec3(.72,.44,.22)*(.62+.25*uGoldH); }
     else if(ty<2.5){ bool gl=ty<1.5; vec2 cell=gl?vec2(1.75,3.62):vec2(2.55,3.62); vec2 uv=(vF.xy+vec2(200.,0.))/cell,id=floor(uv),f=fract(uv),w=fw/cell; float lod=smoothstep(.4,1.2,max(w.x,w.y));
       float mx=min(f.x,1.-f.x)*cell.x,my=min(f.y,1.-f.y)*cell.y; float fr=1.-smoothstep(.05,.05+fw.x*1.2,mx)*smoothstep(.12,.12+fw.y*1.2,my); fr=mix(fr,.10,lod); float r=h21(id+s*11.);
       vec3 glass=gl?mix(vec3(.045,.17,.26),vec3(.12,.33,.43),h21(vec2(s,3.))):vec3(.10,.09,.08); c=glass*L*.85+sky(vec3(R.x,abs(R.y)+.05,R.z))*F*(gl?.46:.22)*(.70+.6*r)+sunC()*pow(max(dot(R,uSun),0.),40.)*sh*.8;
       c+=vec3(1.,.62,.30)*(gl?.10:.42)*step(gl?.72:.35,r)*(.45+.75*uGoldH)*(1.-.5*lod); if(vL.y<16.8&&!gl) c+=vec3(1.,.66,.36)*.22; c=mix(c,vec3(.84,.64,.40)*L,fr); }
     else { float st=vF.x/(ty<3.5?.62:.75),w=fwidth(st),lod=smoothstep(.4,1.1,w); float k=1.-mix(smoothstep(.36-w,.36+w,abs(fract(st)-.5)),.28,lod); c=(ty<3.5?vec3(.62,.36,.21):vec3(.90,.68,.42))*L*mix(.45,1.,k); }
     gl_FragColor=vec4(haze(c,vW),1.); }`, {}, { side: THREE.DoubleSide });
  const G = new THREE.Group(); G.add(new THREE.Mesh(g, m));
  const T = []; for (let i = 0; i < 150; i++) { const x = -120 + rnd() * 240; T.push([x, 16.8 + rnd() * .6, rnd() < .75 ? -13.5 + rnd() * 2.5 : 18 + rnd() * 4, 1.3 + rnd() * 1.5]); }
  for (let i = 0; i < 70; i++) T.push([-126 + i * 3.6 + rnd() * 2.4, 4 + rnd() * 1.6, -22.5 + rnd() * 2, 1.5 + rnd() * 1.4]);
  const tg = new THREE.IcosahedronGeometry(1, 2), tp = tg.attributes.position; for (let i = 0; i < tp.count; i++) { const q = new THREE.Vector3().fromBufferAttribute(tp, i), k = .78 + .4 * Math.abs(Math.sin(q.x * 5.1 + q.y * 7.7) * Math.cos(q.z * 6.3 + q.y * 3.1)); tp.setXYZ(i, q.x * k, q.y * k * .9, q.z * k); } tg.computeVertexNormals();
  const tm = mat(`varying vec3 vW,vN; void main(){ vec4 w=modelMatrix*instanceMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`,
    `varying vec3 vW,vN; void main(){ vec3 n=normalize(vN); vec3 c=lit(mix(vec3(.36,.44,.30),vec3(.50,.55,.38),vn(vW.xz*.5)),n,vW); gl_FragColor=vec4(haze(c,vW),1.); }`);
  const im = new THREE.InstancedMesh(tg, tm, T.length), M = new THREE.Matrix4(); T.forEach(([x, y, z, r], i) => im.setMatrixAt(i, M.makeScale(r, r, r).setPosition(x, y, z))); im.frustumCulled = false; G.add(im);
  G.position.set(SITE.x, 0, -SITE.y); G.rotation.y = SITE.rot; G.updateMatrixWorld(true); return { group: G };
}

export function buildLandmarks() {
  const G = new THREE.Group(), uL = { value: 0 };
  const m = mat(`varying vec3 vW,vN,vL; void main(){ vL=position; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`,
    `varying vec3 vW,vN,vL; uniform float uL,uD; void main(){ vec3 n=normalize(vN),V=normalize(vW-cameraPosition); if(dot(n,V)>0.) n=-n; float sh=shadow(vW,n); vec3 c=vec3(.88,.83,.75)*(sunC()*max(dot(n,uSun),0.)*sh+amb(n));
      if(uD>.5){ float hole=0.; for(int j=0;j<2;j++){ vec2 p=vL.xz/(j==0?12.:7.); if(j==1) p=mat2(.8,.6,-.6,.8)*p; float l=0.; for(int i=0;i<3;i++){ float th=float(i)*1.0472; float q=dot(p,vec2(cos(th),sin(th))); float d=abs(fract(q)-.5),w=fwidth(q); l=max(l,mix(1.-smoothstep(.10,.10+w,d),.35,smoothstep(.3,.9,w))); } hole+=(1.-l)*.5; } c*=1.-.62*hole; }
      vec3 b=brass(n,V,sh); c=mix(c,b,uL*(uD>.5?.55:.9)); gl_FragColor=vec4(haze(c,vW),1.); }`, { uL, uD: { value: 1 } }, { side: THREE.DoubleSide });
  const m3 = m.clone(); m3.uniforms = { ...m.uniforms, uD: { value: 0 }, uL: { value: .03 } }; const dome = new THREE.Mesh(new THREE.SphereGeometry(1, 96, 24, 0, Math.PI * 2, 0, Math.PI / 2), m); const dg = dome.geometry.attributes.position; for (let i = 0; i < dg.count; i++) dg.setXYZ(i, dg.getX(i) * 90, dg.getY(i) * 22, dg.getZ(i) * 90); dome.geometry.computeVertexNormals();
  for (const [x,z,w2,d2,h] of [[-20,30,120,60,9],[30,-10,90,70,12],[-50,-30,60,60,8],[60,50,50,40,7],[0,70,150,26,6]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w2,h,d2), m3); b.position.set((54.3981 - 54.4152) * 101296 + x, h/2-1, -(24.5337 - 24.5063) * 110800 + z); G.add(b); }
  dome.position.set((54.3981 - 54.4152) * 101296, 8, -(24.5337 - 24.5063) * 110800); G.add(dome);
  const m2 = m.clone(); m2.uniforms = { ...m.uniforms, uD: { value: 0 } };
  for (let i = 0; i < 5; i++) { const h = [66, 84, 123, 98, 74][i], s = new THREE.Shape(); s.moveTo(-24, 0); s.quadraticCurveTo(-13, h * .55, 5, h); s.quadraticCurveTo(12, h * .45, 22, 0); const e = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 5, bevelEnabled: false, curveSegments: 10 }), m2); e.position.set((54.4055 - 54.4152) * 101296 + (i - 2) * 30, 4, -(24.5325 - 24.5063) * 110800 + (i % 2) * 34); e.rotation.y = .5; G.add(e); }
  return { group: G, uL };
}
