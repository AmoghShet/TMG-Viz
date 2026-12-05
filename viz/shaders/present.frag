in vec2 vUv;
out vec4 o;
uniform sampler2D uImg;
uniform vec4 uRect;        // image rect in window pixels: x, y, w, h
uniform int uRotate;       // 1 = show the master turned 90 degrees clockwise
uniform float uProgress;
uniform float uBarHeight;
uniform int uRefining;
void main(){
  vec2 fc = gl_FragCoord.xy;
  if(fc.y < uBarHeight){
    float x = fc.x / (uRect.x*2.0 + uRect.z);
    o = vec4(x < uProgress ? (uRefining == 1 ? vec3(0.9,0.6,0.2) : vec3(0.6)) : vec3(0.15), 1.0);
    return;
  }
  vec2 uv = (fc - uRect.xy)/uRect.zw;
  if(any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))){ o = vec4(0,0,0,1); return; }
  if(uRotate == 1) uv = vec2(1.0 - uv.y, uv.x);
  o = vec4(texture(uImg, uv).rgb, 1.0);
}
