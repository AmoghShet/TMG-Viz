uint hsh(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
float rnd(uint x){return float(hsh(x))/4294967295.0;}
float H3(ivec3 I){return rnd(uint(I.x)*73856093u^uint(I.y)*19349663u^uint(I.z)*83492791u);}
float vnoise(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);ivec3 I=ivec3(i);
 return mix(mix(mix(H3(I),H3(I+ivec3(1,0,0)),f.x),mix(H3(I+ivec3(0,1,0)),H3(I+ivec3(1,1,0)),f.x),f.y),
            mix(mix(H3(I+ivec3(0,0,1)),H3(I+ivec3(1,0,1)),f.x),mix(H3(I+ivec3(0,1,1)),H3(I+ivec3(1,1,1)),f.x),f.y),f.z);}
const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);
