in vec2 vUv;
out vec4 o;
uniform sampler2D uScene;
uniform sampler2D uBloom0;
uniform sampler2D uBloom1;
uniform sampler2D uBloom2;
uniform vec3 uBloomGain;
uniform sampler2D uStreakH;
uniform sampler2D uStreakV;
uniform float uStreakHGain;
uniform float uStreakVGain;
uniform sampler2D uHatchH;
uniform sampler2D uHatchV;
uniform float uHatchGain;
uniform vec3 uStreakColor;  // the arms' own colour (sampled from the reference's cross lines)
uniform float uStreakTint;
uniform vec4 uArm;         // light of each half-arm of the streaks: right, up, left, down
void main(){
  vec3 sh = texture(uStreakH, vUv).rgb, sv = texture(uStreakV, vUv).rgb;
  sh = mix(sh, dot(sh, LUMA)*uStreakColor, uStreakTint);
  sv = mix(sv, dot(sv, LUMA)*uStreakColor, uStreakTint);
  vec3 c = texture(uScene, vUv).rgb
         + uBloomGain.x*texture(uBloom0, vUv).rgb + uBloomGain.y*texture(uBloom1, vUv).rgb + uBloomGain.z*texture(uBloom2, vUv).rgb
         + uStreakHGain*mix(uArm.z, uArm.x, smoothstep(0.49, 0.51, vUv.x))*sh
         + uStreakVGain*mix(uArm.w, uArm.y, smoothstep(0.49, 0.51, vUv.y))*sv
         + uHatchGain*(texture(uHatchH, vUv).rgb + texture(uHatchV, vUv).rgb);
  o = vec4(c, 1.0);
}
