// A layer look's resolved light, times its strength, added into the base look's (additive blend), before the lens
in vec2 vUv;
out vec4 o;
uniform sampler2D uSrc;
uniform float uGain;
void main(){ o = vec4(texelFetch(uSrc, ivec2(gl_FragCoord.xy), 0).rgb*uGain, 0.0); }
