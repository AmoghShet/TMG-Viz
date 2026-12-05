// V4's prism-cross matter. Worked out in the 9:16 view's own coordinates (x right, y up, the view is 1 frame height
// wide) and turned into the master at the end, so V4's vertical strings stand upright in 9:16.
// Three populations by string: fibres (the flame at the current state's phase, shaped into the state's skeleton and
// drawn as dotted strings), the dotted horizon line, and burst rays (lit only during a burst).
uniform uint uIdOffset;
uniform float uAspect;
uniform int uNX;
uniform float uXW[6];
uniform vec4 uXV1[6];
uniform vec4 uXV2[6];
uniform vec4 uXV3[6];
uniform float uXC[6];
uniform float uColorSpeed;
uniform float uSoft;
uniform float uSoftPow;
uniform int uIters;
uniform int uStateA;        // previous shape state and the current one; a frame dissolves from A into B
uniform int uStateB;
uniform int uShapeA;
uniform int uShapeB;
uniform vec4 uParA;
uniform vec4 uParB;
uniform float uPhA;
uniform float uPhB;
uniform float uMorph;       // share of strings already in state B
uniform int uStringPoints;  // points per string
uniform float uStringLength;
uniform float uStringSpread;
uniform float uStringJitter;
uniform float uSkeleton;    // share of strings shaped into the state's skeleton; the rest fall as the flame does
uniform float uFibre;       // share of strings whose place inside the skeleton comes from the flame (else uniform)
uniform float uShapeGain;
uniform float uZoom;
uniform float uWander;      // how far the free flame cloud sits off-centre, new for each state
uniform float uFibreGain;
uniform float uSwell;       // the bass layer: the fibre form's size now (1 = as drawn); the cross and horizon stay put   // light of the fibres against the cross (beam and horizon)
uniform float uMirror;      // share of strings mirrored left to right
uniform float uLightRadius;
uniform float uBare;        // matter left in a bare-cross state
uniform float uBrightSpread;
uniform float uHorizonShare;
uniform float uHorizonWidth;
uniform float uHorizonThick;
uniform float uHorizonSparkle;
uniform float uBeamShare;     // the cross's vertical beam as matter: share of points...
uniform float uBeamWidth;     // ...its thin core's width...
uniform float uBeamGlow;      // ...the share of its points in a wide glow...
uniform float uBeamGlowWidth; // ...that glow's width...
uniform float uBeamLength;    // ...and its exponential falloff up and down the frame
uniform vec4 uArms;           // half-arm light in master order right, up, left, down (9:16: down, right, up, left)
uniform float uCrossGain;     // light of each beam and horizon point (light from many points on one line is compressed by the density log)
uniform float uBurstShare;
uniform float uBurst;       // 1 on the burst's white frame
uniform float uGlow;        // its afterglow, dying away
uniform int uBurstIndex;
uniform float uBurstLength;
uniform int uBurstRays;
uniform float uBurstFibre;
uniform sampler2D uPalette;
out vec4 vCol;
out float vMatter;           // 1 for the fibres (matter), 0 for the cross and burst light

float gauss(uint s){ return sqrt(-2.0*log(max(rnd(s), 1e-7)))*cos(6.2831853*rnd(s + 77u)); }

vec2 fan(vec4 par, vec2 q, float side, out vec2 dir){
  // a triangle between an apex near the vertical axis and an uneven base on the horizon; side 1 above, -1 below
  vec2 P = vec2((par.w - 0.5)*0.3, side*(0.15 + 0.45*par.z));
  vec2 B = vec2(mix(-(0.05 + 0.45*par.x), 0.05 + 0.45*par.y, 0.5 + 0.5*q.x), 0.0);
  dir = normalize(B - P);
  return mix(P, B, 0.5 + 0.5*q.y);
}

vec2 skeleton(int shape, vec4 par, vec2 q, uint sid, out vec2 dir, out float lit){
  lit = 1.0;
  if(shape == 0){   // curtain of vertical strings
    dir = vec2(0.0, 1.0);
    float lo = -0.85*(0.3 + 0.7*par.z), hi = 0.85*(0.3 + 0.7*par.w);
    return vec2((par.x - 0.5)*0.5 + 0.5*q.x*(0.2 + 0.7*par.y), mix(lo, hi, 0.5 + 0.5*q.y));
  }
  if(shape == 1) return fan(par, q, 1.0, dir);
  if(shape == 2) return fan(par, q, -1.0, dir);
  if(shape == 3) return rnd(sid*11u + 9u) < 0.5 ? fan(par, q, 1.0, dir) : fan(par.yxwz, q, -1.0, dir);   // above and below differ
  if(shape == 4){   // tilted streak with a bright head
    float al = (par.z - 0.5)*1.2;
    dir = vec2(cos(al), sin(al));
    lit = 0.3 + 1.5*smoothstep(0.3, 1.0, 0.5 + 0.5*q.x);
    return vec2((par.x - 0.5)*0.4, (par.y - 0.5)*0.6) + 0.5*(0.3 + 0.4*par.w)*q.x*dir + 0.012*q.y*vec2(-dir.y, dir.x);
  }
  dir = vec2(0.0, 1.0);   // bare cross: the matter almost out
  lit = uBare;
  return 0.3*q;
}

void main(){
  uint id = uint(gl_VertexID) + uIdOffset;
  uint sid = id/uint(uStringPoints);
  bool inB = rnd(sid*11u + 2u) < uMorph;
  int state = inB ? uStateB : uStateA;
  float pop = rnd(sid*11u + 1u);
  vec2 pos;
  float b, c;
  if(pop < uHorizonShare){
    // the horizon: a dotted line through the centre; its sparkles re-seed with each state; each half follows its arm
    float side = rnd(id*5u + 1u) < 0.5 ? -1.0 : 1.0;
    pos = vec2(side*uHorizonWidth*(-log(max(rnd(id*5u + 2u), 1e-6))), uHorizonThick*gauss(id*5u + 3u));
    b = uCrossGain*(1.0 + uHorizonSparkle*pow(rnd(id*5u + 4u ^ uint(state)*2654435761u), 40.0))*(side > 0.0 ? uArms.y : uArms.w);
    c = rnd(id*5u + 5u);
  } else if(pop < uHorizonShare + uBeamShare){
    // the vertical beam: a thin bright core in a wide glow, running up and down from the centre; each half follows its arm
    float side = rnd(id*5u + 6u) < 0.5 ? -1.0 : 1.0;
    float w = rnd(id*5u + 7u) < uBeamGlow ? uBeamGlowWidth : uBeamWidth;
    pos = vec2(w*gauss(id*5u + 8u), side*uBeamLength*(-log(max(rnd(id*5u + 9u), 1e-6))));
    b = uCrossGain*(side > 0.0 ? uArms.z : uArms.x);
    c = rnd(id*5u + 10u);
  } else if(pop < uHorizonShare + uBeamShare + uBurstShare){
    if(uBurst + uGlow <= 0.0){ vCol = vec4(0.0); vMatter = 0.0; gl_Position = vec4(9.0, 9.0, 0.0, 1.0); gl_PointSize = 1.0; return; }
    // burst: straight rays from the centre at random angles, new for every burst
    uint ray = sid % uint(uBurstRays);
    float an = 6.2831853*rnd(ray*13u + uint(uBurstIndex)*7919u + 3u);
    pos = uBurstLength*rnd(id*3u + 1u)*(0.4 + 0.6*rnd(ray*13u + 5u))*vec2(cos(an), sin(an));
    b = 4.0*uBurst + uGlow;
    c = uBurst > 0.0 ? 0.5 : 1.0 - uGlow;   // the afterglow runs across the palette as it dies
  } else {
    float ph = inB ? uPhB : uPhA;
    vec3 A[6], B[6];
    for(int j=0; j<uNX; j++) affineAt(j, ph, A[j], B[j]);
    uint seq = hsh(sid*9u + 5u ^ uint(state + 1048576)*2246822519u);
    vec2 p = vec2(rnd(seq + 1u), rnd(seq + 2u))*2.0 - 1.0;
    c = rnd(seq + 3u);
    float soft = uSoft*pow(rnd(sid*13u + 1u), uSoftPow);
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
    vec2 q = tanh(uShapeGain*p);
    if(rnd(sid*11u + 4u) > uFibre) q = vec2(rnd(seq + 7u), rnd(seq + 8u))*2.0 - 1.0;
    vec2 dir;
    float lit;
    vec2 ps = skeleton(inB ? uShapeB : uShapeA, inB ? uParB : uParA, q, sid, dir, lit);
    vec4 par = inB ? uParB : uParA;
    if(rnd(sid*11u + 7u) >= uSkeleton){ ps = uZoom*p + uWander*(par.yx - 0.5); dir = vec2(0.0, 1.0); lit = 1.0; }
    pos = ps;
    if(rnd(sid*11u + 3u) < 0.5*uMirror){ pos.x = -pos.x; dir.x = -dir.x; }
    float L = uStringLength*exp(uStringSpread*gauss(sid*11u + 5u));
    pos += dir*L*(rnd(id*3u + 2u) - 0.5) + uStringJitter*gauss(id*3u + 3u)*vec2(-dir.y, dir.x);
    b = lit*exp(uBrightSpread*gauss(sid*11u + 6u))*exp(-dot(pos, pos)/(2.0*uLightRadius*uLightRadius));
    b *= uFibreGain*(1.0 + uBurstFibre*(uBurst + uGlow));
    pos *= uSwell;
  }
  vec3 col = texture(uPalette, vec2((clamp(c, 0.0, 1.0)*255.0 + 0.5)/256.0, 0.5)).rgb;
  vCol = vec4(col*b, 1.0);
  vMatter = pop >= uHorizonShare + uBeamShare + uBurstShare ? 1.0 : 0.0;
  vec2 m = vec2(-pos.y, pos.x);   // 9:16 view -> master (the 9:16 view is the master turned clockwise)
  gl_Position = (any(isnan(m)) || any(isinf(m))) ? vec4(9.0, 9.0, 0.0, 1.0) : vec4(m.x/(0.5*uAspect), m.y/0.5, 0.0, 1.0);
  gl_PointSize = 1.0;
}
