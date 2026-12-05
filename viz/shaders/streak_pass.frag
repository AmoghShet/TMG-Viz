in vec2 vUv;
out vec4 o;
uniform sampler2D uSrc;
uniform vec2 uStep;        // half the pass spacing; binomial 1-4-6-4-1 taps stay denser than the blur so far
uniform float uGain;
void main(){
  o = uGain*(0.375*texture(uSrc, vUv)
           + 0.25*(texture(uSrc, vUv-uStep) + texture(uSrc, vUv+uStep))
           + 0.0625*(texture(uSrc, vUv-2.0*uStep) + texture(uSrc, vUv+2.0*uStep)));
}
