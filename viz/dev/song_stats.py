import sys, numpy as np, librosa, scipy.signal as ss
F=sys.argv[1]
y,sr=librosa.load(F,sr=22050,mono=False)
L,R=y; m=(L+R)/2; s=(L-R)/2
dur=len(m)/sr
print("dur",dur)
# tempo/beats
oenv=librosa.onset.onset_strength(y=m,sr=sr)
tempo,beats=librosa.beat.beat_track(onset_envelope=oenv,sr=sr)
bt=librosa.frames_to_time(beats,sr=sr)
print("tempo",tempo,"nbeats",len(bt))
print("tempo over time (30s windows):",[round(float(librosa.feature.tempo(onset_envelope=oenv[i:i+1300],sr=sr)[0]),1) for i in range(0,len(oenv)-1300,1300)])
# key
h=librosa.effects.harmonic(m)
chroma=librosa.feature.chroma_cqt(y=h,sr=sr)
cm=chroma.mean(1)
names=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
maj=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]);mn=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
sc=[]
for i in range(12):
  sc.append((np.corrcoef(cm,np.roll(maj,i))[0,1],names[i]+' major'));sc.append((np.corrcoef(cm,np.roll(mn,i))[0,1],names[i]+' minor'))
sc.sort(reverse=True);print("key cands",[(n,round(c,3)) for c,n in sc[:5]])
print("chroma profile",{names[i]:round(float(cm[i]/cm.max()),2) for i in range(12)})
# per-section keys + chords: 8 sec windows
hop=512; fps=sr/hop
win=int(8*fps)
print("\nWINDOW stats (8s): t, rmsdB, centroid, side/mid, top chroma, onset dens, low(<150)%, high(>5k)%")
S=np.abs(librosa.stft(m,n_fft=2048,hop_length=hop)); freqs=librosa.fft_frequencies(sr=sr,n_fft=2048)
Ss=np.abs(librosa.stft(s,n_fft=2048,hop_length=hop))
rms=librosa.feature.rms(S=S)[0]; cen=librosa.feature.spectral_centroid(S=S,sr=sr)[0]
on=librosa.onset.onset_detect(onset_envelope=oenv,sr=sr,units='time')
for i in range(0,S.shape[1],win):
  sl=slice(i,i+win); t=i/fps
  e=S[:,sl]**2; tot=e.sum()+1e-9
  low=e[freqs<150].sum()/tot; hi=e[freqs>5000].sum()/tot
  sm=(Ss[:,sl]**2).sum()/tot
  c=chroma[:,sl].mean(1); top=[names[j] for j in np.argsort(c)[::-1][:4]]
  od=((on>=t)&(on<t+8)).sum()/8
  print(f"{int(t//60)}:{int(t%60):02d} {20*np.log10(rms[sl].mean()+1e-9):6.1f} {cen[sl].mean():6.0f} {sm:.2f} {' '.join(top):14s} {od:4.1f} {low*100:4.0f} {hi*100:4.1f}")
# structure: recurrence segmentation
mfcc=librosa.feature.mfcc(y=m,sr=sr,n_mfcc=20)
bsync=librosa.util.sync(np.vstack([librosa.util.normalize(chroma),mfcc/ (np.abs(mfcc).max()+1e-9)]),beats)
for k in (6,8,10):
  b=librosa.segment.agglomerative(bsync,k)
  bt2=librosa.frames_to_time(librosa.util.fix_frames(beats[b] if len(b) else b),sr=sr)
  print("segments k",k,[f"{int(x//60)}:{x%60:04.1f}" for x in bt2])
# segment similarity labels
R=librosa.segment.recurrence_matrix(bsync,mode='affinity',sym=True)
# stereo correlation
print("LR corr",np.corrcoef(y[0],y[1])[0,1])
# clipping
import soundfile as sf
x,srf=sf.read(F,always_2d=True)
print("sample peak",20*np.log10(np.abs(x).max()),"samples>=0.999:",int((np.abs(x)>=0.999).sum()))
# crest
print("crest dB",20*np.log10(np.abs(x).max()/np.sqrt((x**2).mean())))
# tuning
print("tuning offset (cents)",librosa.estimate_tuning(y=h,sr=sr)*100)
