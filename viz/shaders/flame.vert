// Stateless smoke. Each point is emitted from a flame (chaos game through drifting transforms) and then carried
// along a 2D curl-noise flow for its life. Everything moves by the song-driven phase uPhase, not by clock time:
// a kick in the music makes the phase race, so points are carried far and re-emitted (the smoke re-forms);
// between kicks the phase creeps (slow drift). Flow steps sit on a fixed phase grid, so a point's path is the same
// from frame to frame.
uniform float uShutter;
uniform uint uIdOffset;
uniform float uAspect;
uniform float uPhase;
uniform float uPhaseRate;  // phase per second now, for motion blur
uniform int uNX;
uniform float uXW[6];
uniform vec4 uXV1[6];      // linear, sinusoidal, spherical, swirl
uniform vec4 uXV2[6];      // horseshoe, bubble, julia, disc
uniform vec4 uXV3[6];      // blur, gaussian, -, -
uniform float uXC[6];
uniform float uColorSpeed;
uniform float uSoft;
uniform float uSoftPow;
uniform int uIters;
uniform float uZoom;
uniform vec2 uCenter;
uniform float uRotation;
uniform float uLife;       // phase units a point is carried before it is re-emitted
uniform int uFlowSteps;    // flow steps per life
uniform float uFlow;       // distance carried per unit phase (frame heights)
uniform float uFlowScale;  // flow cells per frame height
uniform float uFlowEvolve; // how fast the flow field changes per unit phase
uniform float uFadePow;    // light fades with age as (1 - age)^pow
uniform float uFlowLarge;  // weight of a larger, slower flow octave (breaks the even cell size)
uniform float uSeamFlow;   // flow mismatch across the master's vertical axis (the 9:16 view's horizontal seam)
uniform float uZone;       // how much each point's colour comes from a colour field at its emission place
uniform float uZoneScale;  // colour zones per frame height
uniform float uZoneSpeed;  // how fast the zones change per unit phase
uniform float uZoneContrast;
uniform float uHazeShare;  // share of points blurred into haze volumes; the rest stay sharp (fold edges)
uniform float uHazeMin;
uniform float uHazeMax;
uniform float uLightRadius;
uniform vec4 uSeam;        // light per quadrant: (+x,+y) (-x,+y) (-x,-y) (+x,-y)
uniform float uBlurMin;
uniform float uBlurMax;
uniform float uBlurPow;
uniform float uTintC;      // palette position of the colour cast a kick pushes towards
uniform float uTint;       // how far (0..1)
uniform sampler2D uPalette;
out vec4 vCol;
out float vMatter;

vec4 noised(vec3 x){
  vec3 i = floor(x), f = fract(x);
  vec3 u = f*f*f*(f*(f*6.0 - 15.0) + 10.0);
  vec3 du = 30.0*f*f*(f*(f - 2.0) + 1.0);
  ivec3 I = ivec3(i);
  float a = H3(I), b = H3(I+ivec3(1,0,0)), c = H3(I+ivec3(0,1,0)), d = H3(I+ivec3(1,1,0));
  float e = H3(I+ivec3(0,0,1)), g = H3(I+ivec3(1,0,1)), h = H3(I+ivec3(0,1,1)), m = H3(I+ivec3(1,1,1));
  float k1 = b - a, k2 = c - a, k3 = e - a, k4 = a - b - c + d, k5 = a - c - e + h, k6 = a - b - e + g, k7 = -a + b + c - d + e - g - h + m;
  float v = a + k1*u.x + k2*u.y + k3*u.z + k4*u.x*u.y + k5*u.y*u.z + k6*u.z*u.x + k7*u.x*u.y*u.z;
  vec3 dv = du*vec3(k1 + k4*u.y + k6*u.z + k7*u.y*u.z, k2 + k5*u.z + k4*u.x + k7*u.z*u.x, k3 + k6*u.x + k5*u.y + k7*u.x*u.y);
  return vec4(v, dv);
}

vec2 curl(vec2 p, float ph){
  vec3 x = vec3(p*uFlowScale, ph*uFlowEvolve) + (p.x < 0.0 ? uSeamFlow*vec3(13.7, 7.1, 3.3) : vec3(0.0));
  vec4 n0 = noised(x*vec3(0.4, 0.4, 0.6) + vec3(41.3, 2.9, 7.7));
  vec4 n1 = noised(x);
  vec4 n2 = noised(x*vec3(2.03, 2.03, 1.7) + vec3(17.1, 5.3, 9.7));
  vec2 g = uFlowLarge*0.4*n0.yz + n1.yz + 0.35*2.03*n2.yz;
  return vec2(g.y, -g.x);
}

void main(){
  uint id = uint(gl_VertexID) + uIdOffset;
  float ph = uPhase + uPhaseRate*uShutter*(rnd(id*9u+1u) - 0.5);
  float clock = rnd(id*9u+10u)*uLife + ph;
  float gen = floor(clock/uLife);
  float age = clock - gen*uLife;
  float phEmit = ph - age;
  uint g = uint(int(gen) + 1048576);
  vec3 A[6], B[6];
  for(int j=0; j<uNX; j++) affineAt(j, phEmit, A[j], B[j]);
  uint seq = hsh(id*9u + 5u ^ g*2246822519u);
  vec2 p = vec2(rnd(seq + 1u), rnd(seq + 2u))*2.0 - 1.0;
  float c = rnd(seq + 3u);
  float soft = uSoft*pow(rnd(id*13u + 1u), uSoftPow);
  for(int k=0; k<uIters; k++){
    uint s = hsh(seq + uint(k)*2654435761u);
    float u = rnd(s);
    int j = 0;
    for(int m=0; m<uNX-1; m++){ if(u > uXW[m]) j = m + 1; }
    vec2 q = vec2(dot(A[j], vec3(p, 1.0)), dot(B[j], vec3(p, 1.0)));
    float ja = 2.0*PI*rnd(s + 201u);
    q += soft*(rnd(s + 202u) + rnd(s + 203u) + rnd(s + 204u) + rnd(s + 205u) - 2.0)*vec2(cos(ja), sin(ja));
    p = vars(q, uXV1[j], uXV2[j], uXV3[j], hsh(s));
    c = mix(c, uXC[j], uColorSpeed);
  }
  float cr = cos(uRotation), sr = sin(uRotation);
  vec2 v = vec2(cr*p.x - sr*p.y, sr*p.x + cr*p.y)*uZoom + uCenter;
  float hstep = uLife/float(uFlowSteps);
  int full = int(floor(age/hstep));
  for(int j=0; j<64; j++){
    if(j >= full) break;
    v += curl(v, phEmit + (float(j) + 0.5)*hstep)*uFlow*hstep;
  }
  float rest = age - float(full)*hstep;
  v += curl(v, phEmit + float(full)*hstep + 0.5*rest)*uFlow*rest;
  // colour zones: the smoke takes its colour from a field over the frame that re-forms with the song's phase, so
  // neighbouring parts carry different colours. The field (mean 0.5, sd ~0.127 after /1.5) is passed through a
  // logistic approximation of its own distribution, so palette positions come out evenly: the palette's proportions
  float zf = vnoise(vec3(v*uZoneScale, ph*uZoneSpeed)) + 0.5*vnoise(vec3(v*uZoneScale*2.1 + 5.3, ph*uZoneSpeed*1.3));
  c = mix(c, 1.0/(1.0 + exp(-uZoneContrast*13.4*(zf/1.5 - 0.5))), uZone);
  float a = age/uLife;
  float lw = pow(1.0 - a, uFadePow)*smoothstep(0.0, 0.04, a);
  lw *= exp(-dot(v, v)/(2.0*uLightRadius*uLightRadius));
  int quad = v.x >= 0.0 ? (v.y >= 0.0 ? 0 : 3) : (v.y >= 0.0 ? 1 : 2);
  float br = rnd(id*9u + 11u) < uHazeShare ? mix(uHazeMin, uHazeMax, rnd(id*9u + 7u))
                                            : mix(uBlurMin, uBlurMax, pow(rnd(id*9u + 7u), uBlurPow));
  float ba = 2.0*PI*rnd(id*9u + 8u);
  v += br*sqrt(-2.0*log(max(rnd(id*9u + 9u), 1e-7)))*vec2(cos(ba), sin(ba));
  vec3 col = texture(uPalette, vec2((clamp(c, 0.0, 1.0)*255.0 + 0.5)/256.0, 0.5)).rgb;
  vec3 tint = texture(uPalette, vec2((clamp(uTintC, 0.0, 1.0)*255.0 + 0.5)/256.0, 0.5)).rgb;
  vCol = vec4(mix(col, tint, uTint)*uSeam[quad]*lw, 1.0);
  vMatter = 1.0;
  gl_Position = (any(isnan(v)) || any(isinf(v))) ? vec4(9.0, 9.0, 0.0, 1.0) : vec4(v.x/(0.5*uAspect), v.y/0.5, 0.0, 1.0);
  gl_PointSize = 1.0;
}
