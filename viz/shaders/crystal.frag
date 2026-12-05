// V2's sprites: a gaussian spot whose light sums to the sample's weight, whatever its size
in vec4 vCol;
in float vMatter;
flat in float vSigma;
flat in float vSize;
layout(location = 0) out vec4 o;
layout(location = 1) out vec4 oMatter;
void main(){
  vec2 d = (gl_PointCoord - 0.5)*vSize;
  float w = exp(-dot(d, d)/(2.0*vSigma*vSigma))/(6.2831853*vSigma*vSigma);
  o = vCol*w;
  oMatter = vec4(vMatter*w, 0.0, 0.0, 0.0);
}
