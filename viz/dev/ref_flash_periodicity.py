import numpy as np, subprocess
from scipy.signal import find_peaks
exec(open('m.py').read().split('for i in range')[0])
for i in (1,2,3,4):
    F=frames(f'v{i}.mp4',96); L=(F@np.array([.2126,.7152,.0722],np.float32)).mean((1,2))
    d=L-np.convolve(L,np.ones(31)/31,'same'); pk,_=find_peaks(d,prominence=d.std()*1.2,distance=6)
    iv=np.diff(pk)/30
    ac=np.correlate(d-d.mean(),d-d.mean(),'full')[len(d)-1:]; ac/=ac[0]; lag=np.argmax(ac[8:60])+8
    print(f'v{i} flash times(s):',np.round(pk/30,2).tolist()); print(f'   median interval={np.median(iv) if len(iv) else 0:.2f}s  autocorr peak lag={lag/30:.2f}s ({60/(lag/30):.0f}/min) r={ac[lag]:.2f}')
