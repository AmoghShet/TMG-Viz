import sys, time
from pathlib import Path
import numpy as np
import moderngl
from PIL import Image

VS = '''#version 410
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
 vec3 p=vec3(u*2.0-1.0, (floor(v*40.0)/40.0)*2.0-1.0, 0.0);
 for(int k=0;k<uSteps;k++){p+=0.05*(fl(p*1.3+uT*0.1)+0.4*fl(p*3.7-uT*0.07));}
 gl_Position=vec4(p.xy*uAsp,0,1); gl_PointSize=1.0;}'''
FS = '''#version 410
out vec4 o; void main(){o=vec4(0.035,0.02,0.06,1.0);}'''

out_png = Path(sys.argv[1])
ctx = moderngl.create_standalone_context(require=410)
print('GL', ctx.info['GL_VERSION'], '|', ctx.info['GL_RENDERER'])
prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
vao = ctx.vertex_array(prog, [])
ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
ctx.blend_func = moderngl.ONE, moderngl.ONE
prog['uSteps'] = 8
for W, Hh in [(1280, 720), (3840, 2160)]:
    tex = ctx.texture((W, Hh), 4, dtype='f2')
    fbo = ctx.framebuffer(color_attachments=[tex])
    fbo.use()
    prog['uAsp'] = (Hh / W, 1.0)
    for N in (1_000_000, 4_000_000, 8_000_000):
        ts = []
        for f in range(6):
            fbo.clear(0, 0, 0, 0)
            prog['uT'] = f * 0.1
            t = time.perf_counter(); vao.render(moderngl.POINTS, vertices=N); ctx.finish(); ts.append(time.perf_counter() - t)
        rbs = []
        for _ in range(3):
            t = time.perf_counter(); a = np.frombuffer(fbo.read(components=3, dtype='f1'), np.uint8); rbs.append(time.perf_counter() - t)
        print(f'{W}x{Hh} N={N//10**6}M, 8 flow steps: draw median {np.median(ts[1:])*1000:.0f} ms '
              f'(min {min(ts[1:])*1000:.0f}, max {max(ts[1:])*1000:.0f}) | 8-bit readback {min(rbs)*1000:.0f}-{max(rbs)*1000:.0f} ms '
              f'| lit px {np.mean(a > 0)*100:.0f}% | err {ctx.error}')
    if W == 1280:
        # same frame the ctypes spike saves (uT=0.3, 8M points), for a pixel comparison
        fbo.clear(0, 0, 0, 0); prog['uT'] = 0.3; vao.render(moderngl.POINTS, vertices=8_000_000)
        a =np.frombuffer(fbo.read(components=3, dtype='f4'), np.float32).reshape(Hh, W, 3)
        assert a.max() > 1.0, 'RGBA16F target did not keep values above 1.0'
        print(f'RGBA16F max value {a.max():.2f} (>1 confirms float target)')
        Image.fromarray(((1 - np.exp(-a * 1.5))[::-1] * 255).astype(np.uint8)).save(out_png)
    fbo.release(); tex.release()
