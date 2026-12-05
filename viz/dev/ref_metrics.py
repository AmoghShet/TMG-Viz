import subprocess, sys, numpy as np, colorsys, librosa
def frames(p, w=160):
    info = subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',p],capture_output=True,text=True).stdout.split(',')
    W,H = int(info[0]),int(info[1]); h = int(round(H*w/W/2)*2)
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w,3).astype(np.float32)/255
def corr(a,b): a=a-a.mean(); b=b-b.mean(); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
for i in range(1,5):
    p=f'v{i}.mp4'; F=frames(p); fps=30
    L=F@np.array([.2126,.7152,.0722],np.float32)
    lum=L.mean((1,2)); diff=np.r_[0,np.abs(np.diff(L,axis=0)).mean((1,2))]
    lr=np.mean([corr(l,l[:,::-1]) for l in L[::5]]); tb=np.mean([corr(l,l[::-1]) for l in L[::5]])
    # brightest pixel location (centre of flare)
    cy=np.mean([np.unravel_index(l.argmax(),l.shape)[0]/l.shape[0] for l in L[::5]]); cx=np.mean([np.unravel_index(l.argmax(),l.shape)[1]/l.shape[1] for l in L[::5]])
    px=F.reshape(-1,3)[::97]; m=px.max(1)>0.15; hs=np.array([colorsys.rgb_to_hsv(*c) for c in px[m]])
    hh=np.histogram(hs[:,0]*360,bins=12,range=(0,360))[0]; hh=hh/hh.sum()
    blk=(L<0.05).mean(); sat=hs[:,1].mean()
    print(f'\n== v{i} frames={len(F)} lum mean={lum.mean():.3f} min={lum.min():.3f} max={lum.max():.3f} std={lum.std():.3f}')
    print(f' motion mean={diff[1:].mean():.4f} max={diff.max():.4f} | LRsym={lr:.2f} TBsym={tb:.2f} | brightest at x={cx:.2f} y={cy:.2f} | near-black={blk:.0%} sat(lit)={sat:.2f}')
    print(' hue% (30deg bins from red):',' '.join(f'{int(a)}:{v*100:.0f}' for a,v in zip(range(0,360,30),hh)))
    sec=[f'{lum[k:k+fps].mean():.2f}' for k in range(0,len(lum),fps)]; print(' lum/s:',' '.join(sec))
    pk=np.argsort(diff)[-6:]; print(' biggest cuts/jumps (s):',sorted(round(k/fps,2) for k in pk))
    lp=np.argsort(lum)[-1]; print(f' brightest frame t={lp/fps:.2f}s')
    r=subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip()
    if r:
        y,sr=librosa.load(p.replace('.mp4','.wav'),sr=None)
        hop=int(sr/fps); oe=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop)
        rms=librosa.feature.rms(y=y,hop_length=hop)[0]
        tempo,_=librosa.beat.beat_track(onset_envelope=oe,sr=sr,hop_length=hop)
        n=min(len(oe),len(lum))
        def xc(a,b):
            best=max(((corr(a[max(0,-k):n-max(0,k)],b[max(0,k):n-max(0,-k)]) ,k) for k in range(-10,11)),key=lambda t:t[0]); return best
        print(f' audio tempo≈{float(np.atleast_1d(tempo)[0]):.1f} BPM | corr(lum,rms)={corr(lum[:n],rms[:n]):.2f} best lag {xc(rms[:n],lum[:n])} | corr(motion,onset)={corr(diff[:n],oe[:n]):.2f} best {xc(oe[:n],diff[:n])} | corr(dlum+,onset)={corr(np.maximum(np.r_[0,np.diff(lum)],0)[:n],oe[:n]):.2f}')
