import * as THREE from 'three';
// Shared atmosphere: every surface fades into the same sky, so dusk -> night is one uniform.
export const U = {
  uNight: { value: 0 }, uT: { value: 0 }, uFog: { value: 1 }, uPx: { value: 0.0006 },
  uSun: { value: new THREE.Vector3(-0.86, 0.03, 0.42).normalize() },
  uSpots: { value: Array.from({ length: 5 }, () => new THREE.Vector4(0, 0, 200, 0)) }, // x, z, radius, intensity
};
export const ATMOS = /* glsl */`
  uniform float uNight, uT, uFog; uniform vec3 uSun; uniform vec4 uSpots[5];
  float h11(float p){ p = fract(p*.1031); p *= p+33.33; p *= p+p; return fract(p); }
  float h21(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  float vnoise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
    return mix(mix(h21(i),h21(i+vec2(1,0)),f.x), mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x), f.y); }
  vec3 sky(vec3 d){
    float y = max(d.y, 0.0), s = max(dot(normalize(vec3(d.x,0.,d.z)+1e-5), normalize(vec3(uSun.x,0.,uSun.z))), 0.);
    float hz = exp(-y*7.), hz2 = exp(-y*2.6);
    vec3 dusk = mix(vec3(.035,.062,.150), vec3(.17,.15,.25), hz2);
    dusk = mix(dusk, mix(vec3(.24,.17,.25), vec3(.98,.38,.15), pow(s,2.6)), hz);
    dusk += vec3(1.3,.55,.2)*pow(s,14.)*exp(-y*13.)*.75;
    vec3 night = mix(vec3(.0035,.0075,.022), vec3(.016,.028,.066), hz2);
    night += vec3(.050,.034,.026)*exp(-y*11.) + vec3(.05,.025,.02)*pow(s,3.)*exp(-y*8.);
    return mix(dusk, night, uNight);
  }
  vec3 haze(vec3 c, vec3 wp){
    vec3 v = wp - cameraPosition; float d = length(v); v /= d;
    float hh = 420.; float k = abs(v.y) < 1e-3 ? 1. : (1.-exp(-clamp(v.y*d/hh,-6.,30.)))/(v.y*d/hh);
    float f = 1. - exp(-d*mix(.000050,.000060,uNight)*uFog*exp(-cameraPosition.y/hh*.6)*k);
    vec3 fc = sky(vec3(v.x, max(v.y,.0)*.35+.012, v.z));
    fc=mix(fc, mix(vec3(.105,.095,.165),vec3(.012,.020,.048),uNight), clamp(cameraPosition.y/800.,0.,1.)*.72*(1.-smoothstep(.35,.85,f)));
    return mix(c, fc*mix(.92,1.,f), clamp(f*1.04,0.,1.));
  }
  float spotAt(vec2 xz){ float s=0.; for(int i=0;i<5;i++){ float d=distance(xz,uSpots[i].xy)/uSpots[i].z; s+=uSpots[i].w*exp(-d*d*1.6);} return s; }
  vec3 ambient(vec3 n){ return mix(vec3(.17,.17,.26), vec3(.020,.030,.062), uNight)*(.55+.45*n.y) + mix(vec3(.62,.28,.12), vec3(.012,.01,.012), uNight)*pow(max(dot(n, normalize(vec3(uSun.x,.12,uSun.z))),0.),1.4); }
`;
export function mat(vs, fs, uniforms = {}, opt = {}) {
  return new THREE.ShaderMaterial({ uniforms: { ...U, ...uniforms }, vertexShader: vs, fragmentShader: ATMOS + fs, ...opt });
}
export const ease = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * x * (x * (6 * x - 15) + 10); };
export const ramp = (t, a, b) => ease((t - a) / (b - a));
