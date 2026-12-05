// V2: a rigid crystalline material seen through a macro lens. A scene lays out its pieces once, in depth; nothing moves on
// its own. Only the view (one camera per scene, near pieces passing faster than far ones) and the light change. Each piece
// is a shard (a random elongated triangle, or a needle) with its own facing; it glints when a light's direction lines up
// with it. Out of the focal plane a piece is drawn as soft sprites whose softness comes from its depth. Still vertical
// streaks and a dark lattice sit on the glass in front, fixed to the frame; a smooth glare washes in from one side.
// Vertex id -> piece (id % pieces) and sample (id / pieces): the sample set is fixed, the same at every quality tier.
uniform uint uIdOffset;
uniform float uAspect;
uniform float uPixH;         // frame height in pixels
uniform int uScene;
uniform int uPieces;
uniform int uSamples;        // samples per piece
uniform float uFill;         // share of material pieces present (held for the scene)
uniform float uAperture;     // defocus: blur radius = aperture x |z - 1| / z (frame heights; held for the scene)
uniform vec2 uCam;           // the camera's offset from where the scene began (frame heights at the focal plane)
uniform vec4 uSurface;       // the material's surface: direction across the frame (xy), where it crosses focus (z)
uniform float uSurfaceShare; // share of pieces on that surface (the rest float at any depth)
uniform float uSurfaceTilt;  // how fast the surface leaves the focal plane across the frame
uniform float uSurfaceThick;
uniform vec2 uDepth;         // nearest and farthest depth (focal plane = 1)
uniform float uMargin;       // extra field beyond the frame edge (frame heights), so travel never reveals an empty edge
uniform float uCluster;      // share of pieces gathered in clumps...
uniform int uClusters;       // ...around this many places...
uniform float uClusterSize;  // ...this wide
uniform float uLength;       // median shard length at the focal plane (frame heights)
uniform float uLengthSpread; // lognormal spread of lengths (a few large ones)
uniform vec2 uWidth;         // shard width as a fraction of its length
uniform float uNeedle;       // share of needles and scratches (very thin)
uniform float uBrightSpread;
uniform float uDiffuse;      // light every piece has without a glint
uniform float uGlintWidth;   // how closely a facet must face the light to glint
uniform vec2 uSlowLight;     // the slowly drifting light
uniform float uSlowGain;
uniform vec2 uPulseLight[3]; // the last three pulses' lights...
uniform float uPulseEnv[3];  // ...and how lit each is now (rises in a frame, dies over a few)
uniform float uPulseGain;
uniform vec2 uBurstLight;    // after a cut: a new light every frame...
uniform float uBurst;        // ...this strongly, calming over about a second
uniform float uBurstGain;
uniform float uGlintWhite;   // how far a glint goes towards white
uniform float uStreak;       // share of pieces that are still vertical streaks on the glass (this scene)
uniform vec2 uStreakLength;
uniform float uStreakBright;
uniform float uGlareShare;   // share of pieces that make the glare...
uniform float uGlare;        // ...this bright now (only the brightest frames)
uniform vec2 uGlareDir;      // the side it comes from
uniform float uGlareReach;
uniform float uGlareSize;
uniform float uSpriteMin;    // smallest sprite (px sigma): in-focus shards are filled with these
uniform float uSpriteMax;    // largest sprite (px sigma; points are at most 64 px); larger blur spreads the sprites
uniform vec4 uBars[6];       // lattice bars: centre x, half width, darkness
uniform int uBarCount;
uniform vec4 uBand;          // lattice band: centre y, half width, darkness, width of the thin lines beside it
uniform float uLineGap;
uniform float uEdge;         // softness of the lattice's edges (share of each half width)
uniform float uColor;
uniform float uColorSpread;
uniform sampler2D uPalette;
out vec4 vCol;
out float vMatter;
flat out float vSigma;
flat out float vSize;

float gauss(uint s){ return sqrt(-2.0*log(max(rnd(s), 1e-7)))*cos(6.2831853*rnd(s + 77u)); }
vec2 gauss2(uint s){ float r = sqrt(-2.0*log(max(rnd(s), 1e-7))), a = 6.2831853*rnd(s + 1u); return r*vec2(cos(a), sin(a)); }
float glint(vec2 n, vec2 l){ vec2 d = n - l; return exp(-dot(d, d)/(2.0*uGlintWidth*uGlintWidth)); }

float lattice(vec2 p){
  float m = 1.0;
  for(int i=0; i<6; i++){
    if(i >= uBarCount) break;
    m *= 1.0 - uBars[i].z*(1.0 - smoothstep((1.0 - uEdge)*uBars[i].y, uBars[i].y, abs(p.x - uBars[i].x)));
  }
  float dy = abs(p.y - uBand.x);
  m *= 1.0 - uBand.z*(1.0 - smoothstep((1.0 - uEdge)*uBand.y, uBand.y, dy));
  float lw = uBand.w;
  m *= 1.0 - uBand.z*(1.0 - smoothstep(0.5*lw, lw, abs(dy - uBand.y - uLineGap)));
  return m;
}

void hide(){ vCol = vec4(0.0); vMatter = 0.0; vSigma = 0.0; vSize = 1.0; gl_Position = vec4(9.0, 9.0, 0.0, 1.0); gl_PointSize = 1.0; }

// draw sample j of n_k with sprite sigma s (px) at p (frame heights); weight keeps each piece's light whatever n_k is
void emit(vec2 p, vec3 col, float b, float s, float w){
  vCol = vec4(col*b*w, w);
  vMatter = w;
  vSigma = s;
  vSize = min(64.0, max(1.0, ceil(6.0*s)));
  gl_PointSize = vSize;
  gl_Position = (any(isnan(p)) || any(isinf(p))) ? vec4(9.0, 9.0, 0.0, 1.0) : vec4(p.x/(0.5*uAspect), p.y/0.5, 0.0, 1.0);
}

void main(){
  uint id = uint(gl_VertexID) + uIdOffset;
  uint P = uint(uPieces);
  uint pid = id % P;
  uint j = id / P;
  if(j >= uint(uSamples)){ hide(); return; }
  uint sc = uint(uScene + 65536)*2654435761u;
  uint ps = hsh(pid*7u ^ sc);
  uint ss = hsh(ps ^ (j*2246822519u + 13u));
  float S = float(uSamples);
  float type = rnd(ps + 1u);
  vec3 pal = texture(uPalette, vec2((clamp(uColor + uColorSpread*(rnd(ps + 2u) - 0.5), 0.0, 1.0)*255.0 + 0.5)/256.0, 0.5)).rgb;
  float b0 = exp(uBrightSpread*gauss(ps + 3u));

  if(type < uGlareShare){
    // the glare: big soft sprites gathered at one side of the frame
    if(uGlare <= 0.0){ hide(); return; }
    vec2 g = uGlareDir, q = vec2(-g.y, g.x);
    float edge = 0.5*(abs(g.x)*uAspect + abs(g.y));
    vec2 c = g*(edge - uGlareReach*(-log(max(rnd(ps + 4u), 1e-7)))) + q*(rnd(ps + 5u) - 0.5)*1.4*max(uAspect, 1.0);
    float sp = uGlareSize*uPixH;
    float s = min(sp, uSpriteMax);
    vec2 p = c + sqrt(max(sp*sp - s*s, 0.0))/uPixH*gauss2(ss);
    emit(p, mix(pal, vec3(1.0), 0.5), uGlare*mix(1.0, lattice(p), 0.5), s, 1.0);
    return;
  }
  if(rnd(ps + 9u) >= uFill){ hide(); return; }
  if(type < uGlareShare + uStreak*(1.0 - uGlareShare)){
    // a still streak on the glass, beaded along its length, fixed to the frame
    float x = (rnd(ps + 4u) - 0.5)*uAspect, yc = rnd(ps + 5u) - 0.5;
    float len = mix(uStreakLength.x, uStreakLength.y, rnd(ps + 6u)*rnd(ps + 6u));
    float u = rnd(ss + 1u) - 0.5;
    float bead = 0.7 + 0.3*sin(6.2831853*(u*len*(8.0 + 12.0*rnd(ps + 7u)) + rnd(ps + 8u)));
    vec2 p = vec2(x + 0.3/uPixH*gauss(ss + 2u), yc + u*len);
    emit(p, pal, b0*uStreakBright*bead*smoothstep(0.5, 0.3, abs(u))*lattice(p), uSpriteMin, 1.0);
    return;
  }
  // where the piece sits: anchored on screen at the scene's start, at its depth. Most pieces belong to aggregates (broken
  // crystal: an elongated clump at one depth, its fragments sharing a grain direction); the rest are loose
  float lz0 = log(uDepth.x), lz1 = log(uDepth.y);
  vec2 a = vec2((rnd(ps + 10u) - 0.5)*(uAspect + 2.0*uMargin), (rnd(ps + 11u) - 0.5)*(1.0 + 2.0*uMargin));
  float lz = rnd(ps + 15u) < uSurfaceShare ? uSurfaceTilt*(dot(a, uSurface.xy) - uSurface.z) : mix(lz0, lz1, rnd(ps + 17u));
  float ang = 6.2831853*rnd(ps + 24u);
  if(rnd(ps + 12u) < uCluster){
    uint cl = hsh(uint(int(pid % uint(uClusters)) + 17)*31u ^ sc);
    vec2 cc = vec2((rnd(cl + 1u) - 0.5)*(uAspect + uMargin), (rnd(cl + 2u) - 0.5)*(1.0 + uMargin));
    float ca = 3.14159265*rnd(cl + 3u);
    vec2 ext = uClusterSize*(0.5 + rnd(cl + 4u))*vec2(1.0, mix(0.15, 0.6, rnd(cl + 5u)));
    vec2 g = gauss2(ps + 13u)*ext;
    a = cc + vec2(cos(ca)*g.x - sin(ca)*g.y, sin(ca)*g.x + cos(ca)*g.y);
    lz = (rnd(cl + 6u) < uSurfaceShare ? uSurfaceTilt*(dot(cc, uSurface.xy) - uSurface.z) : mix(lz0, lz1, rnd(cl + 7u)));
    ang = ca + 0.5*gauss(ps + 27u);
  }
  float z = exp(clamp(lz + uSurfaceThick*gauss(ps + 16u), lz0, lz1));
  vec2 c = a - uCam/z;
  float blur = uAperture*abs(z - 1.0)/z*uPixH;   // px
  // the shard: an elongated triangle (or a needle) with its own angle, projected by its depth
  float L = uLength*exp(uLengthSpread*gauss(ps + 18u))/z;
  float wr = rnd(ps + 19u) < uNeedle ? mix(0.02, 0.06, rnd(ps + 20u)) : mix(uWidth.x, uWidth.y, rnd(ps + 20u));
  float W = L*wr;
  vec2 v0 = vec2(0.5*L, 0.0), v1 = vec2(-0.5*L, W*(0.2 + 0.8*rnd(ps + 21u))), v2 = vec2(-0.5*L*(0.3 + 0.7*rnd(ps + 22u)), -W*(0.2 + 0.8*rnd(ps + 23u)));
  float r1 = sqrt(rnd(ss + 3u)), r2 = rnd(ss + 4u);
  vec2 t = (1.0 - r1)*v0 + r1*(1.0 - r2)*v1 + r1*r2*v2;
  t = vec2(cos(ang)*t.x - sin(ang)*t.y, sin(ang)*t.x + cos(ang)*t.y);
  // how many samples it needs: all of them in focus; out of focus about one per sprite area
  float s = clamp(blur, uSpriteMin, uSpriteMax);
  float spread = sqrt(max(blur*blur - s*s, 0.0));
  float lp = L*uPixH + 2.0*blur, wp = W*uPixH + 2.0*blur;
  float nk = blur <= uSpriteMin ? S : clamp(ceil(0.6*lp*wp/(s*s)), 4.0, S);
  if(float(j) >= nk){ hide(); return; }
  vec2 p = c + t + spread/uPixH*gauss2(ss + 5u);
  // glints: the facet's facing against each light
  vec2 n = sqrt(rnd(ps + 25u))*vec2(cos(6.2831853*rnd(ps + 26u)), sin(6.2831853*rnd(ps + 26u)));
  float g = uSlowGain*glint(n, uSlowLight) + uBurstGain*uBurst*glint(n, uBurstLight);
  for(int k=0; k<3; k++) g += uPulseGain*uPulseEnv[k]*glint(n, uPulseLight[k]);
  vec3 col = mix(pal, vec3(1.0), uGlintWhite*clamp(g, 0.0, 1.0));
  emit(p, col, b0*(uDiffuse + g)*lattice(p), s, S/nk);
}
