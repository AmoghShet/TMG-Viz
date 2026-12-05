in vec2 vUv;
out vec4 o;
uniform sampler2D uSrc;
uniform vec2 uStep;
uniform float uSigma;
uniform int uRadius;
void main(){
  vec4 acc = texture(uSrc, vUv);
  float wsum = 1.0;
  for(int i=1;i<=uRadius;i++){
    float w = exp(-float(i*i)/(2.0*uSigma*uSigma));
    acc += w*(texture(uSrc, vUv+float(i)*uStep) + texture(uSrc, vUv-float(i)*uStep));
    wsum += 2.0*w;
  }
  o = acc/wsum;
}
