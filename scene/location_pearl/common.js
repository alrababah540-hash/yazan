import * as THREE from 'three';
// Concept 2 "The Pearl": studio daylight on an ivory city. uGoldH 0 = pearl morning, 1 = golden hour.
export const U = {
  uGoldH: { value: 0 }, uT: { value: 0 }, uPx: { value: .0006 }, uSun: { value: new THREE.Vector3(.7, .55, -.4).normalize() }, uFogK: { value: 1 },
  tS: { value: null }, uSM: { value: new THREE.Matrix4() }, uSR: { value: 1000 }, uShOn: { value: 1 }, uPearl: { value: new THREE.Vector4(0, 0, 0, 8) },
  uSpots: { value: Array.from({ length: 5 }, () => new THREE.Vector4(0, 0, 200, 0)) },
};
export const LIB = /* glsl */`
  uniform float uGoldH,uT,uSR,uShOn,uFogK; uniform vec3 uSun; uniform sampler2D tS; uniform mat4 uSM; uniform vec4 uSpots[5]; uniform vec4 uPearl;
  float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
  vec3 sky(vec3 d){ float y=max(d.y,0.); float s=max(dot(normalize(vec3(d.x,0.,d.z)+1e-5),normalize(vec3(uSun.x,0.,uSun.z)+1e-5)),0.);
    vec3 a=mix(vec3(.93,.86,.78),vec3(.62,.72,.77),smoothstep(0.,.75,pow(y,.7)));
    vec3 b=mix(vec3(1.02,.70,.50)+vec3(.28,.14,.02)*pow(s,4.),vec3(.50,.55,.68),smoothstep(0.,.62,pow(y,.72)));
    return mix(a,b,uGoldH); }
  vec3 sunC(){ return mix(vec3(1.42,1.28,1.08),vec3(1.85,1.16,.66),uGoldH); }
  vec3 amb(vec3 n){ return mix(vec3(.50,.53,.57),vec3(.40,.39,.47),uGoldH)*(.62+.38*n.y)+vec3(.16,.12,.08)*(.5-.5*n.y); }
  float shadow(vec3 w,vec3 n){ if(uShOn<.5) return 1.; vec4 p=uSM*vec4(w+n*uSR*.0022,1.); vec3 q=p.xyz/p.w*.5+.5; float ed=max(abs(q.x-.5),abs(q.y-.5)); if(ed>.495||q.z>1.) return 1.;
    float a=h21(gl_FragCoord.xy)*6.283, s=0.; mat2 R=mat2(cos(a),sin(a),-sin(a),cos(a)); for(int i=0;i<14;i++){ float r=sqrt((float(i)+.5)/14.), t=float(i)*2.39996; vec2 o=R*vec2(cos(t),sin(t))*r*.00085; s+=step(q.z-.0006,texture2D(tS,q.xy+o).r); }
    return mix(s/14.,1.,smoothstep(.40,.495,ed)); }
  vec3 haze(vec3 c,vec3 w){ vec3 v=w-cameraPosition; float d=length(v); v/=d; float f=1.-exp(-pow(d*.000060*uFogK,1.25)); return mix(c,sky(vec3(v.x,.02,v.z)),clamp(f,0.,1.)); }
  float spotAt(vec2 p){ float s=0.; for(int i=0;i<5;i++){ float d=distance(p,uSpots[i].xy)/uSpots[i].z; s+=uSpots[i].w*(1.-smoothstep(.80,1.,d)); } return min(s,1.); }
  vec3 brass(vec3 n,vec3 v,float sh){ vec3 r=reflect(v,n); vec3 e=sky(vec3(r.x,abs(r.y),r.z)); float sp=pow(max(dot(r,uSun),0.),26.); return vec3(.80,.55,.27)*(e*.72+sunC()*max(dot(n,uSun),0.)*sh*.62)+vec3(1.,.80,.5)*sp*sh*1.4; }
  vec3 lit(vec3 alb,vec3 n,vec3 w){ float sh=shadow(w,n); return alb*(sunC()*max(dot(n,uSun),0.)*sh+amb(n)); }
`;
export const mat = (vs, fs, u = {}, o = {}) => new THREE.ShaderMaterial({ uniforms: { ...U, ...u }, vertexShader: vs, fragmentShader: LIB + fs, ...o });
export const ease = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * x * (x * (6 * x - 15) + 10); };
export const ramp = (t, a, b) => ease((t - a) / (b - a));
