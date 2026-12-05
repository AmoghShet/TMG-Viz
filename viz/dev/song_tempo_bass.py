import sys, numpy as np, librosa, librosa.display, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
F=sys.argv[1]; out=sys.argv[2]
y,sr=librosa.load(F,sr=44100,mono=True)
# fine tempo
hop=128
oenv=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop)
for st in (120,):
  t,b=librosa.beat.beat_track(onset_envelope=oenv,sr=sr,hop_length=hop,start_bpm=st)
  bt=librosa.frames_to_time(b,sr=sr,hop_length=hop); print("fine tempo",t,"median IBI bpm",60/np.median(np.diff(bt)))
ac=librosa.autocorrelate(oenv,max_size=int(2*sr/hop)); lags=np.arange(len(ac))*hop/sr
bpms=60/lags[1:]; m=(bpms>70)&(bpms<180); idx=np.argsort(ac[1:][m])[::-1][:5]; print("AC peaks bpm",bpms[m][idx].round(1))
# bass note per 2s (lowest strong pitch via CQT 30-130 Hz)
C=np.abs(librosa.cqt(y,sr=sr,hop_length=1024,fmin=librosa.note_to_hz('C1'),n_bins=36))
fps=sr/1024; names=librosa.cqt_frequencies(36,fmin=librosa.note_to_hz('C1'))
row=[]
for i in range(0,C.shape[1],int(4*fps)):
  seg=C[:,i:i+int(4*fps)].mean(1); row.append(librosa.hz_to_note(names[np.argmax(seg)]))
print("bass note per 4s:"," ".join(row))
# short-term loudness proxy & figure
yl,_=librosa.load(F,sr=22050,mono=True)
S=librosa.amplitude_to_db(np.abs(librosa.stft(yl,n_fft=4096,hop_length=1024)),ref=np.max)
fig,ax=plt.subplots(2,1,figsize=(16,8),sharex=True,gridspec_kw={'height_ratios':[3,1]})
librosa.display.specshow(S,sr=22050,hop_length=1024,x_axis='time',y_axis='log',ax=ax[0],cmap='magma',vmin=-80)
ax[0].set_title("Today's Modern Graves — log spectrogram")
rms=librosa.feature.rms(y=yl,hop_length=1024)[0]; tt=librosa.times_like(rms,sr=22050,hop_length=1024)
ax[1].plot(tt,20*np.log10(rms+1e-9),color='#c0392b'); ax[1].set_ylabel('RMS dB'); ax[1].set_ylim(-50,0)
for x,l in [(0,'Intro'),(44,'Build/A'),(87,'Lift'),(127,'Breakdown'),(167,'Climax'),(211,'Outro')]:
  for a in ax: a.axvline(x,color='w' if a is ax[0] else 'k',lw=.8,ls='--')
  ax[1].text(x+1,-8,l,fontsize=9)
ax[1].xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(15))
plt.tight_layout(); plt.savefig(out,dpi=90)
