import numpy as np,soundfile as sf,mido,subprocess,os
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
from timeline import *
SR=48000; N=int(DUR*SR); rng=np.random.default_rng(5); O='../aud/'
t=np.arange(N)/SR
def bp(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
def noise(d): return rng.standard_normal(int(d*SR))
def st(x,pan=0.): a=(pan+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)*1.2
def ir(rt,bright=6000,pre=.02,seed=0):
    r=np.random.default_rng(seed); n=int(rt*1.3*SR); x=r.standard_normal((n,2)); tt=np.arange(n)/SR; y=0
    for lo,hi,m in ((60,400,1.15),(400,1800,1.),(1800,bright,.62)): y=y+bp(x,lo,hi)*np.exp(-6.9*tt/(rt*m))[:,None]
    y[:int(.004*SR)]*=np.linspace(0,1,int(.004*SR))[:,None]; y=np.pad(y,((int(pre*SR),0),(0,0))); return y/np.sqrt((y**2).sum(0)).max()
HALL=ir(3.6,6500,.03,1); ROOM=ir(.9,5000,.01,2); VAST=ir(6.0,4500,.05,3); BOX=ir(.28,2600,.001,4)
def rev(x,I): return np.stack([fftconvolve(x[:,c],I[:,c])[:len(x)] for c in (0,1)],1)
def put(B,x,at,g=1.):
    i=int(round(at*SR)); 
    if x.ndim==1: x=st(x)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(B)-i); 
    if n>0: B[i:i+n]+=x[:n]*g
def env(pts): p=np.array(pts,float); return np.interp(t,p[:,0],p[:,1])
Z=lambda: np.zeros((N,2))
# ================= VOICE =================
def midi(name,prog,notes,cc=[],vol=1.):
    m=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); m.tracks.append(tr); k=960  # 120bpm -> 960 ticks/s
    ev=[(0,mido.Message('program_change',program=prog,time=0)),(0,mido.Message('control_change',control=91,value=0)),(0,mido.Message('control_change',control=93,value=0))]
    for (p,a,b,ve) in notes: ev+=[(a,mido.Message('note_on',note=p,velocity=ve)),(b,mido.Message('note_off',note=p,velocity=0))]
    if cc:
        q=np.array(cc,float)
        for tt in np.arange(0,DUR,.03): ev.append((tt,mido.Message('control_change',control=11,value=int(np.clip(np.interp(tt,q[:,0],q[:,1]),0,127)))))
    ev.sort(key=lambda z:z[0]); last=0
    for a,msg in ev: tk=int(a*k); msg.time=tk-last; last=tk; tr.append(msg)
    m.save(O+name+'.mid'); subprocess.run(['fluidsynth','-ni','-q','-g','1.0','-r',str(SR),'-R','0','-C','0','-F',O+name+'.wav','/usr/share/sounds/sf3/MuseScore_General_Full.sf3',O+name+'.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    x,_=sf.read(O+name+'.wav'); y=Z(); n=min(N,len(x)); y[:n]=x[:n]; r=np.abs(y).max(); return y/r*vol if r>0 else y
