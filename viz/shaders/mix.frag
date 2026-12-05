// The whole-song timeline's picture: one or two looks' finished pictures, each faded and weighted, summed. Every step is
// rounded to half precision exactly as the CPU mix it replaced (numpy float16: x * w with w already a half, rounded to
// nearest even after each multiply and add), so frames are bit-identical to it.
in vec2 vUv;
out vec4 o;
uniform sampler2D uA;
uniform sampler2D uB;
uniform int uCount;          // 1 or 2 pictures
uniform float uWA;           // weights, already rounded to half
uniform float uWB;
uniform float uFade;         // the song's fade, already rounded to half

float r16(float x){
  if(x == 0.0) return x;
  int ex;
  frexp(abs(x), ex);
  int e = max(ex - 1, -14) - 10;   // the half's quantum at this size (subnormals share the smallest)
  return ldexp(roundEven(ldexp(x, -e)), e);
}
vec3 r16(vec3 v){ return vec3(r16(v.x), r16(v.y), r16(v.z)); }

void main(){
  ivec2 p = ivec2(gl_FragCoord.xy);
  vec3 img = r16(r16(texelFetch(uA, p, 0).rgb*uFade)*uWA);
  if(uCount == 2) img = r16(img + r16(r16(texelFetch(uB, p, 0).rgb*uFade)*uWB));
  o = vec4(img, 1.0);
}
