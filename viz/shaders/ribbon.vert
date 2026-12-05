// V3's silk ribbons: the flame at the current phase, drawn as fibres. Each string of points is one chaos-game sample;
// its points are laid along the local direction of the sheet (where the last transform stretches it), so the sheets show
// a grain of fibres running along them. A share of strings is blurred into the translucent body of the sheet.
uniform uint uIdOffset;
uniform float uAspect;
uniform float uPhase;
uniform float uLife;         // phase units a fibre holds its place before it is drawn anew (fading in and out)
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
uniform float uZoom;
uniform vec2 uCenter;
uniform float uRotation;
uniform int uStringPoints;   // points per fibre
uniform float uStringLength; // median fibre length, frame heights
uniform float uStringSpread; // lognormal spread of fibre lengths
uniform float uStringJitter; // sideways scatter of a fibre's points
uniform float uHazeShare;    // share of strings blurred into the sheet's body...
uniform float uHazeBlur;     // ...by this radius (frame heights)
uniform float uLightRadius;
uniform float uBrightSpread;
uniform sampler2D uPalette;
out vec4 vCol;
out float vMatter;

float gauss(uint s){ return sqrt(-2.0*log(max(rnd(s), 1e-7)))*cos(6.2831853*rnd(s + 77u)); }

void main(){
  uint id = uint(gl_VertexID) + uIdOffset;
  uint sid = id/uint(uStringPoints);
  // each fibre is computed at its own emission phase and keeps it for its life, so the shape holds between changes
  float clock = rnd(sid*11u + 9u)*uLife + uPhase;
  float gen = floor(clock/uLife);
  float age = clock/uLife - gen;
  vec3 A[6], B[6];
  for(int j=0; j<uNX; j++) affineAt(j, uPhase - age*uLife, A[j], B[j]);
  uint seq = hsh(sid*9u + 5u ^ uint(int(gen) + 1048576)*2246822519u);
  vec2 p = vec2(rnd(seq + 1u), rnd(seq + 2u))*2.0 - 1.0;
  float c = rnd(seq + 3u);
  float soft = uSoft*pow(rnd(sid*13u + 1u), uSoftPow);
  vec2 dir = vec2(1.0, 0.0);
  for(int k=0; k<uIters; k++){
    uint s = hsh(seq + uint(k)*2654435761u);
    float u = rnd(s);
    int j = 0;
    for(int m=0; m<uNX-1; m++){ if(u > uXW[m]) j = m + 1; }
    vec2 q = vec2(dot(A[j], vec3(p, 1.0)), dot(B[j], vec3(p, 1.0)));
    float ja = 2.0*PI*rnd(s + 201u);
    vec2 jit = soft*(rnd(s + 202u) + rnd(s + 203u) + rnd(s + 204u) + rnd(s + 205u) - 2.0)*vec2(cos(ja), sin(ja));
    // the sheet's local direction: where this transform (with its variations) carries a small step along its long axis
    vec2 q2 = q + 1e-3*vec2(A[j].x, B[j].x);
    vec2 pn = vars(q + jit, uXV1[j], uXV2[j], uXV3[j], hsh(s));
    vec2 d = vars(q2 + jit, uXV1[j], uXV2[j], uXV3[j], hsh(s)) - pn;
    if(dot(d, d) > 1e-12) dir = normalize(d);
    p = pn;
    c = mix(c, uXC[j], uColorSpeed);
  }
  float cr = cos(uRotation), sr = sin(uRotation);
  vec2 pos = vec2(cr*p.x - sr*p.y, sr*p.x + cr*p.y)*uZoom + uCenter;
  dir = vec2(cr*dir.x - sr*dir.y, sr*dir.x + cr*dir.y);
  float L = uStringLength*exp(uStringSpread*gauss(sid*11u + 5u));
  pos += dir*L*(rnd(id*3u + 2u) - 0.5) + uStringJitter*gauss(id*3u + 3u)*vec2(-dir.y, dir.x);
  if(rnd(sid*11u + 4u) < uHazeShare){
    float ba = 6.2831853*rnd(id*3u + 6u);
    pos += uHazeBlur*sqrt(-2.0*log(max(rnd(id*3u + 7u), 1e-7)))*vec2(cos(ba), sin(ba));
  }
  float b = exp(uBrightSpread*gauss(sid*11u + 6u))*exp(-dot(pos, pos)/(2.0*uLightRadius*uLightRadius))
            *smoothstep(0.0, 0.15, age)*(1.0 - smoothstep(0.85, 1.0, age));
  vec3 col = texture(uPalette, vec2((clamp(c, 0.0, 1.0)*255.0 + 0.5)/256.0, 0.5)).rgb;
  vCol = vec4(col*b, 1.0);
  vMatter = 1.0;
  gl_Position = (any(isnan(pos)) || any(isinf(pos))) ? vec4(9.0, 9.0, 0.0, 1.0) : vec4(pos.x/(0.5*uAspect), pos.y/0.5, 0.0, 1.0);
  gl_PointSize = 1.0;
}
