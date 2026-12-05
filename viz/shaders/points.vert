uniform float uT;
uniform float uShutter;
uniform uint uIdOffset;
uniform float uAspect;
uniform int uStrings;
uniform float uStringSpan;
uniform float uFlow;
uniform float uFlowScale;
uniform float uFlowSpeed;
uniform int uSteps;
uniform float uFocusBlur;
out vec4 vCol;
out float vMatter;
vec3 fl(vec3 p){return vec3(vnoise(p+11.3),vnoise(p+47.1),vnoise(p+83.7))-0.5;}
void main(){
  uint id = uint(gl_VertexID) + uIdOffset;
  float u = rnd(id*5u+1u), v = rnd(id*5u+2u), s = rnd(id*5u+3u);
  float t = uT + uShutter*(s-0.5);
  float row = floor(v*float(uStrings));
  vec3 p = vec3((u-0.5)*uAspect*1.2, ((row+0.5)/float(uStrings)-0.5)*uStringSpan, 0.0);
  for(int k=0;k<uSteps;k++){ p += uFlow*(fl(p*uFlowScale + t*uFlowSpeed) + 0.4*fl(p*uFlowScale*2.85 - t*uFlowSpeed*0.7)); }
  float a = 6.2831853*rnd(id*5u+4u), r = sqrt(rnd(id*5u+5u));
  p.xy += uFocusBlur*r*vec2(cos(a), sin(a));
  gl_Position = vec4(p.x/(0.5*uAspect), p.y/0.5, 0.0, 1.0);
  gl_PointSize = 1.0;
  vCol = vec4(1.0);
  vMatter = 1.0;
}
