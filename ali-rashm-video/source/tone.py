import soundfile as sf,numpy as np,sys
def tones(f,skip=()):                       # narrow spectral lines that hold one pitch: what an instrument does and wind, wood, breath do not
    x,sr=sf.read(f); m=x.mean(1); n=8192; h=1024; F=np.array([np.abs(np.fft.rfft(m[k:k+n]*np.hanning(n))) for k in range(0,len(m)-n,h)]); q=np.fft.rfftfreq(n,1/sr); lo,hi=np.searchsorted(q,120),np.searchsorted(q,4000); D=20*np.log10(F+1e-4)
    from scipy.ndimage import median_filter
    B=median_filter(D,(1,41)); P=(D-B>14)&(D>D.max()-60); P[:,:lo]=0; P[:,hi:]=0; runs=[]
    act={}
    for k in range(len(P)):
        new={}
        for b in np.where(P[k]&(D[k]>=np.roll(D[k],1))&(D[k]>=np.roll(D[k],-1)))[0]:
            s=next((act[c] for c in (b,b-1,b+1) if c in act),None); new[b]=s if s else (k,b)
        for c,s in act.items():
            if s not in new.values(): runs.append(((k-s[0])*h/sr,s[0]*h/sr,q[s[1]]))
        act=new
    runs=sorted(set(runs),reverse=True)[:6]; return ' '.join('%.2fs@%.1fs/%dHz'%r for r in runs)
for f in sys.argv[1:]: print(f,'| longest held pitches:',tones(f))
