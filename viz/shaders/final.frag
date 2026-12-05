in vec2 vUv;
out vec4 o;
uniform sampler2D uImg;
uniform sampler2D uRamp;
uniform float uAspect;
uniform vec2 uRes;
uniform int uFrame;
uniform float uVignette;
uniform float uVignetteInner;
uniform float uRollExposure;
uniform float uRollWhite;
uniform float uRampAmount;
uniform float uGrain;
uniform float uGrainShadow;
uniform float uGrainSize;
uniform float uDust;
uniform float uDustDensity;
uniform float uDustSize;
uniform float uHair;
uniform float uHairH;
uniform float uHairV;
uniform float uHairWidth;
uniform float uFilm;
uniform float uFringe;
float srgb(float x){ return x <= 0.0031308 ? 12.92*x : 1.055*pow(x, 1.0/2.4) - 0.055; }
float noise2(vec2 p, uint seed){
  vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  ivec3 I = ivec3(ivec2(i), int(seed));
  return mix(mix(H3(I), H3(I+ivec3(1,0,0)), f.x), mix(H3(I+ivec3(0,1,0)), H3(I+ivec3(1,1,0)), f.x), f.y);
}
vec3 grade(vec2 uv){
  vec3 c = texture(uImg, uv).rgb;
  vec2 q = vec2((uv.x-0.5)*uAspect, uv.y-0.5);
  float r = length(q) / (0.5*length(vec2(uAspect, 1.0)));
  c *= 1.0 - uVignette*smoothstep(uVignetteInner, 1.0, r);
  vec3 m = 1.0 - exp(-max(c, 0.0)*uRollExposure);
  float lw = 1.0 - exp(-max(dot(c, LUMA), 0.0)*uRollExposure);
  c = mix(m, vec3(lw), uRollWhite*smoothstep(0.5, 1.0, lw));
  c = vec3(srgb(c.r), srgb(c.g), srgb(c.b));
  float L = dot(c, LUMA);
  return mix(c, texture(uRamp, vec2((clamp(L, 0.0, 1.0)*255.0 + 0.5)/256.0, 0.5)).rgb, uRampAmount);
}
void main(){
  vec2 cc = vUv - 0.5;
  vec3 c = vec3(grade(0.5 + cc*(1.0+uFringe)).r, grade(vUv).g, grade(0.5 + cc*(1.0-uFringe)).b);
  float L = dot(c, LUMA);
  uint fr = uint(uFrame);
  vec2 px = gl_FragCoord.xy / uRes.y;   // frame-height units
  float g = noise2(px/uGrainSize, fr*3u+1u) - 0.5;
  c += uFilm*vec3(g*uGrain*(1.0 + uGrainShadow*(1.0 - clamp(L, 0.0, 1.0))));
  float cell = 0.05;
  vec2 ci = floor(px/cell);
  uint cs = hsh(uint(int(ci.x)+4096)*73856093u ^ uint(int(ci.y)+4096)*19349663u ^ fr*83492791u);
  if(rnd(cs) < uDustDensity*cell*cell){
    vec2 ctr = (ci + vec2(rnd(cs+1u), rnd(cs+2u)))*cell;
    float d = length(px - ctr)/uDustSize;
    c += uFilm*vec3(uDust*exp(-d*d)*(0.5+rnd(cs+3u)));
  }
  uint fh = hsh(fr*2654435761u + 17u);
  if(rnd(fh) < uHairV){
    float x = rnd(fh+1u)*uAspect;
    float d = abs(px.x - x - 0.01*sin(px.y*7.0 + rnd(fh+2u)*6.28))/uHairWidth;
    c += uFilm*vec3(uHair*exp(-d*d)*smoothstep(0.2, 0.8, noise2(vec2(px.y*6.0, 0.0), fr)));
  }
  if(rnd(fh+5u) < uHairH){
    float y = rnd(fh+6u);
    float d = abs(px.y - y - 0.01*sin(px.x*7.0 + rnd(fh+7u)*6.28))/uHairWidth;
    c += uFilm*vec3(uHair*exp(-d*d)*smoothstep(0.2, 0.8, noise2(vec2(px.x*6.0, 9.0), fr)));
  }
  o = vec4(clamp(c, 0.0, 1.0), 1.0);
}
