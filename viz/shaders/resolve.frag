in vec2 vUv;
out vec4 o;
uniform sampler2D uAccum;   // rgb = summed point colour, a = point count
uniform sampler2D uMatter;  // r = count of the points that are matter (the centre flare reads this density)
uniform float uScale;
uniform float uDensity;     // count -> density relative to the frame mean (W x H / points drawn)
uniform float uDeRadius;    // density estimation: neighbourhood radius in pixels
uniform float uDeLevel;     // density below which a pixel takes its neighbourhood's mean (sparse points spread out)
uniform float uVibrancy;
uniform vec3 uWarm;        // the palette's warm end
uniform float uHotWarmth;  // dense, hot light shifts towards it (the reference's amber hot patches)
uniform float uHotLevel;   // density (x the frame mean) where that shift is half way    // chroma of the accumulated light: 1 = as summed
uniform float uDensityLog;  // 0 = linear; > 0 compresses dense areas so faint haze and bright folds both read
uniform float uCut;
uniform vec3 uCoreColor;
uniform float uHaloGain;
uniform float uHaloSize;
uniform float uAspect;
uniform float uCentreMatter; // centre flare on the matter now (0 = off)
uniform vec2 uCentreReach;   // its reach across / along the two axes from the crossing, frame heights
uniform float uCentreLevel;  // density (x the frame mean) that gets the full gain...
uniform float uCentrePow;    // ...and how steeply it falls below that, so the shape comes from the matter's density
void main(){
  ivec2 px = ivec2(gl_FragCoord.xy);
  vec4 a = texelFetch(uAccum, px, 0);
  vec4 m = a;
  float mm = texelFetch(uMatter, px, 0).r;
  if(uDeRadius > 0.5){
    ivec2 sz = textureSize(uAccum, 0);
    float sg = uDeRadius*0.5;
    m = vec4(0.0);
    mm = 0.0;
    float ws = 0.0;
    for(int dy=-3; dy<=3; dy++) for(int dx=-3; dx<=3; dx++){
      vec2 o = vec2(dx, dy)*uDeRadius/3.0;
      float w = exp(-dot(o, o)/(2.0*sg*sg));
      ivec2 q = clamp(px + ivec2(round(o)), ivec2(0), sz - 1);
      m += w*texelFetch(uAccum, q, 0);
      mm += w*texelFetch(uMatter, q, 0).r;
      ws += w;
    }
    m /= ws;
    mm /= ws;
    a = mix(m, a, smoothstep(0.0, uDeLevel, a.a*uDensity));
  }
  float n = a.a*uScale;
  float b = uDensityLog > 0.0 ? log(1.0 + uDensityLog*n)/uDensityLog : n;
  vec3 col = a.a > 0.0 ? a.rgb/a.a : vec3(0.0);
  // the hot test reads the neighbourhood density, not the pixel's own count: at the live tier's few points per pixel
  // the count is noisy and the threshold would turn noise into extra warm light
  col = mix(col, uWarm, uHotWarmth*smoothstep(0.0, 1.0, m.a*uDensity/uHotLevel - 0.5));
  float lc = dot(col, LUMA);
  vec3 pts = max(vec3(lc) + (col - vec3(lc))*uVibrancy, 0.0)*b;
  vec2 q = vec2((vUv.x-0.5)*uAspect, vUv.y-0.5);
  // the dense matter near the crossing blows out; where there is no matter nothing is added
  vec2 k = q*q/(2.0*uCentreReach*uCentreReach);
  vec2 kt = q.yx*q.yx/(2.0*uCentreReach*uCentreReach);
  float w = max(exp(-k.x - kt.y), exp(-kt.x - k.y));
  pts *= 1.0 + uCentreMatter*w*pow(mm*uDensity/uCentreLevel, uCentrePow);
  float core = uHaloGain*exp(-dot(q, q)/(2.0*uHaloSize*uHaloSize));
  o = vec4((pts + core*uCoreColor)*uCut, 1.0);
}
