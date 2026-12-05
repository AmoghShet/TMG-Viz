// The flame's chaos-game step, shared by the point generators that use it (flame.vert, prism.vert): a seeded set of
// transforms (rotation x two bounded scales x shear + offset) whose coefficients drift with the phase, each followed
// by a mix of variations.
uniform float uGB[36];     // per transform: angle, log scale, log ratio, shear, offset x, offset y
uniform float uGF[108];    // drift frequencies (cycles per unit phase), 3 per coefficient
uniform float uGP[108];    // drift phases
uniform float uEvolve;
uniform float uSpread;
uniform vec4 uScaleRange;  // log scale lo, hi, log ratio lo, hi
const float PI = 3.14159265;

vec2 vars(vec2 q, vec4 w1, vec4 w2, vec4 w3, uint s){
  float r2 = dot(q, q) + 1e-9;
  float r = sqrt(r2);
  vec2 o = w1.x*q + w1.y*sin(q) + w1.z*q/r2;
  float sr = sin(r2), cr = cos(r2);
  o += w1.w*vec2(q.x*sr - q.y*cr, q.x*cr + q.y*sr);
  o += w2.x*vec2((q.x - q.y)*(q.x + q.y), 2.0*q.x*q.y)/r;
  o += w2.y*q*(4.0/(r2 + 4.0));
  float th = atan(q.x, q.y);
  float om = (s & 1u) == 1u ? PI : 0.0;
  o += w2.z*sqrt(r)*vec2(cos(th*0.5 + om), sin(th*0.5 + om));
  o += w2.w*(th/PI)*vec2(sin(PI*r), cos(PI*r));
  float ba = 2.0*PI*rnd(s + 101u);
  o += w3.x*rnd(s + 102u)*vec2(cos(ba), sin(ba));
  o += w3.y*(rnd(s + 103u) + rnd(s + 104u) + rnd(s + 105u) + rnd(s + 106u) - 2.0)*vec2(cos(ba), sin(ba));
  return o;
}

void affineAt(int j, float ph, out vec3 A, out vec3 B){
  float d[6];
  for(int q=0; q<6; q++){
    float s = 0.0;
    for(int r=0; r<3; r++){ int k = (j*6 + q)*3 + r; s += sin(6.2831853*uGF[k]*ph + uGP[k]); }
    d[q] = s/3.0;
  }
  float th = uGB[j*6] + uEvolve*PI*d[0];
  float sx = exp(clamp(uGB[j*6+1] + uEvolve*d[1], uScaleRange.x, uScaleRange.y));
  float sy = sx*exp(clamp(uGB[j*6+2] + uEvolve*d[2], uScaleRange.z, uScaleRange.w));
  float k = uGB[j*6+3] + 0.5*uEvolve*d[3];
  float c = cos(th), s = sin(th);
  A = vec3(c*sx, c*k - s*sy, uGB[j*6+4] + uEvolve*uSpread*d[4]);
  B = vec3(s*sx, s*k + c*sy, uGB[j*6+5] + uEvolve*uSpread*d[5]);
}

