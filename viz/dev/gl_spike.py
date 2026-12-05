import ctypes as C, time, numpy as np
gl = C.cdll.LoadLibrary('/System/Library/Frameworks/OpenGL.framework/OpenGL')
attrs = (C.c_int*8)(99, 0x4100, 73, 8, 24, 0, 0, 0)   # profile=4.1 core, accelerated, colour 24
pix = C.c_void_p(); n = C.c_int()
assert gl.CGLChoosePixelFormat(attrs, C.byref(pix), C.byref(n)) == 0 and pix.value, 'no pixel format'
cx = C.c_void_p(); assert gl.CGLCreateContext(pix, None, C.byref(cx)) == 0, 'no context'
gl.CGLSetCurrentContext(cx)
gl.glGetString.restype = C.c_char_p
print('GL', gl.glGetString(0x1F02).decode(), '|', gl.glGetString(0x1F01).decode())
gl.glUniform1f.argtypes=[C.c_int,C.c_float]; gl.glUniform2f.argtypes=[C.c_int,C.c_float,C.c_float]
VS = b'''#version 410
uniform float uT; uniform vec2 uAsp; uniform int uSteps;
uint h(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
float r(uint x){return float(h(x))/4294967295.0;}
float H(ivec3 I){return r(uint(I.x)*73856093u^uint(I.y)*19349663u^uint(I.z)*83492791u);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);ivec3 I=ivec3(i);
 return mix(mix(mix(H(I),H(I+ivec3(1,0,0)),f.x),mix(H(I+ivec3(0,1,0)),H(I+ivec3(1,1,0)),f.x),f.y),
            mix(mix(H(I+ivec3(0,0,1)),H(I+ivec3(1,0,1)),f.x),mix(H(I+ivec3(0,1,1)),H(I+ivec3(1,1,1)),f.x),f.y),f.z);}
vec3 fl(vec3 p){return vec3(vn(p+11.3),vn(p+47.1),vn(p+83.7))-0.5;}
void main(){uint id=uint(gl_VertexID);
 float u=r(id*3u+1u), v=r(id*3u+2u);
 vec3 p=vec3(u*2.0-1.0, (floor(v*40.0)/40.0)*2.0-1.0, 0.0);          // points seeded on 40 strings
 for(int k=0;k<uSteps;k++){p+=0.05*(fl(p*1.3+uT*0.1)+0.4*fl(p*3.7-uT*0.07));}
 gl_Position=vec4(p.xy*uAsp,0,1); gl_PointSize=1.0;}'''
FS = b'''#version 410
out vec4 o; void main(){o=vec4(0.035,0.02,0.06,1.0);}'''
def sh(t,src):
    s=gl.glCreateShader(t); p=C.c_char_p(src); gl.glShaderSource(s,1,C.byref(p),None); gl.glCompileShader(s)
    ok=C.c_int(); gl.glGetShaderiv(s,0x8B81,C.byref(ok))
    if not ok.value:
        b=C.create_string_buffer(4096); gl.glGetShaderInfoLog(s,4096,None,b); raise SystemExit(b.value.decode())
    return s
pr=gl.glCreateProgram(); gl.glAttachShader(pr,sh(0x8B31,VS)); gl.glAttachShader(pr,sh(0x8B30,FS)); gl.glLinkProgram(pr)
ok=C.c_int(); gl.glGetProgramiv(pr,0x8B82,C.byref(ok)); assert ok.value,'link'
gl.glUseProgram(pr); va=C.c_uint(); gl.glGenVertexArrays(1,C.byref(va)); gl.glBindVertexArray(va)
U=lambda nme: gl.glGetUniformLocation(pr,nme)
gl.glEnable(0x0BE2); gl.glBlendFunc(1,1); gl.glEnable(0x8642); gl.glPixelStorei(0x0D05,1)
for (W,Hh) in [(1280,720),(3840,2160)]:
    tex=C.c_uint(); gl.glGenTextures(1,C.byref(tex)); gl.glBindTexture(0x0DE1,tex)
    gl.glTexImage2D(0x0DE1,0,0x881A,W,Hh,0,0x1908,0x140B,None); gl.glTexParameteri(0x0DE1,0x2801,0x2600); gl.glTexParameteri(0x0DE1,0x2800,0x2600)
    fb=C.c_uint(); gl.glGenFramebuffers(1,C.byref(fb)); gl.glBindFramebuffer(0x8D40,fb); gl.glFramebufferTexture2D(0x8D40,0x8CE0,0x0DE1,tex,0)
    assert gl.glCheckFramebufferStatus(0x8D40)==0x8CD5,'fbo incomplete (float target unsupported?)'
    gl.glViewport(0,0,W,Hh); gl.glUniform2f(U(b'uAsp'),Hh/W,1.0); gl.glUniform1i(U(b'uSteps'),8)
    for N in (1_000_000,4_000_000,8_000_000):
        ts=[]
        for f in range(4):
            gl.glClear(0x4000); gl.glUniform1f(U(b'uT'),f*0.1)
            t=time.perf_counter(); gl.glDrawArrays(0,0,N); gl.glFinish(); ts.append(time.perf_counter()-t)
        buf=(C.c_ubyte*(W*Hh*3))(); t=time.perf_counter(); gl.glReadPixels(0,0,W,Hh,0x1907,0x1401,buf); rb=time.perf_counter()-t
        a=np.frombuffer(buf,np.uint8)
        print(f'{W}x{Hh} N={N//10**6}M, 8 flow steps: draw {np.median(ts[1:])*1000:.0f} ms | 8-bit readback {rb*1000:.0f} ms | lit px {np.mean(a>0)*100:.0f}% | err {gl.glGetError()}')
    if W==1280:
        fbuf=(C.c_float*(W*Hh*3))(); gl.glReadPixels(0,0,W,Hh,0x1907,0x1406,fbuf)
        a=np.frombuffer(fbuf,np.float32).reshape(Hh,W,3); a=1-np.exp(-a*1.5)
        from PIL import Image; Image.fromarray((a[::-1]*255).astype(np.uint8)).save('spike.png')
