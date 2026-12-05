in vec2 vUv;
out vec4 o;
uniform sampler2D uSrc;
uniform vec2 uAxisStep;
uniform int uTaps;
uniform float uThreshold;
uniform float uDither;     // per-texel random brightness, new every frame (the hatch texture)
uniform uint uSeed0;
uniform uint uSeed1;
uniform float uSeedMix;
uniform float uCoreGain;   // the invisible core point, which only the streak arms see
uniform float uCoreSize;
uniform float uAspect;
void main(){
  vec3 acc = vec3(0.0);
  for(int i=0;i<uTaps;i++){
    vec2 uv = vUv + (float(i)-0.5*float(uTaps-1))*uAxisStep;
    vec2 q = vec2((uv.x-0.5)*uAspect, uv.y-0.5);
    vec3 c = texture(uSrc, uv).rgb + vec3(uCoreGain*exp(-dot(q, q)/(2.0*uCoreSize*uCoreSize)));
    acc += max(c - vec3(uThreshold), vec3(0.0));
  }
  uvec2 tx = uvec2(gl_FragCoord.xy);
  uint h = tx.x*73856093u ^ tx.y*19349663u;
  float n = mix(rnd(h ^ uSeed0), rnd(h ^ uSeed1), uSeedMix);
  o = vec4(acc/float(uTaps)*max(0.0, 1.0 + uDither*(2.0*n - 1.0)), 1.0);
}
