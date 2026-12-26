"""مونتاج الاغنية الى ~1:35 على شبكة الايقاع + مؤثرات صوتية خفيفة. المخرجات: work/short.wav و work/beats_short.json"""
import numpy as np,json,subprocess,wave,os
W=os.environ.get('FATENA_WORK','work'); SRC=os.environ.get('FATENA_SONG','src/song.mp4'); sr=44100
raw=subprocess.run(['ffmpeg','-v','error','-i',SRC,'-vn','-f','f32le','-ac','2','-ar',str(sr),'-'],capture_output=True,check=True).stdout
y=np.frombuffer(raw,np.float32).reshape(-1,2).copy(); b=np.array(json.load(open(f'{W}/beats.json'))['beats'])
PICK=.96   # دخول الغناء يسبق الضربة. الضربة 84 تطابق 36 لحنياً، و424 امتداد طبيعي لنهاية اللازمة
segs=[(b[24]-.70,b[36]-PICK),(b[84]-PICK,b[202]-.03),(b[424]-.03,b[438]+1.2)]; xf=[int(.09*sr),int(.12*sr)]
out=y[int(segs[0][0]*sr):int(segs[0][1]*sr)]
out=out.copy(); q=int(.5*sr); out[:q]*=np.linspace(0,1,q)[:,None]; starts=[0.]
for (s,e),x in zip(segs[1:],xf):
    n=y[int(s*sr)-x:int(e*sr)]; r=np.linspace(0,np.pi/2,x)[:,None]; starts.append(len(out)/sr)
    out=np.concatenate([out[:-x],out[-x:]*np.cos(r)+n[:x]*np.sin(r),n[x:]])
nb=[t-segs[0][0] for t in b[24:36]]+[starts[1]+t-segs[1][0] for t in b[84:202]]+[starts[2]+t-segs[2][0] for t in b[424:439]]
D=len(out)/sr; nb=[float(t) for t in nb]; print('dur',D,'beats',len(nb),'max step err',np.abs(np.diff(nb)-.6503).max())
rg=np.random.default_rng(3); fx=np.zeros_like(out)
def add(t,s,g,pan=0):
    i=int(t*sr); 
    if i<0: s=s[-i:]; i=0
    m=min(len(s),len(fx)-i); fx[i:i+m,0]+=s[:m]*g*(1-max(0,pan)); fx[i:i+m,1]+=s[:m]*g*(1+min(0,pan))
def band(n,f0,f1):
    x=rg.normal(0,1,n); F=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/sr); return np.fft.irfft(F*np.exp(-((np.log(f+1)-np.log((f0*f1)**.5))/np.log(f1/f0)*1.6)**2),n)
def whoosh(d=.5):
    n=int(d*sr); t=np.linspace(0,1,n); lo,hi=band(n,250,900),band(n,1200,5200); e=np.exp(-((t-.62)/.2)**2); s=(lo*(1-t)+hi*t)*e; return s/np.abs(s).max()
def boom(d=1.4):
    t=np.arange(int(d*sr))/sr; return np.sin(2*np.pi*(42*t+26*(1-np.exp(-t*14))/14*2.2))*np.exp(-t*3.6)*np.minimum(1,t*400)
def riser(d):
    n=int(d*sr); t=np.linspace(0,1,n); s=band(n,1500,9000)*t**2.6; return s/np.abs(s).max()
def shimmer(d=2.4):
    t=np.arange(int(d*sr))/sr; return sum(np.sin(2*np.pi*f*t+k)*np.exp(-t*(1.8+k*.3)) for k,f in enumerate((2093,2637,3136,4186)))/4*np.minimum(1,t*30)
add(nb[5]-2.2,riser(2.2),.10); add(nb[5],boom(),.42); add(nb[5],shimmer(),.05)
add(nb[58]-3*.65,riser(3*.65),.15); add(nb[58],boom(1.8),.5); add(nb[58],shimmer(),.06); add(nb[130],boom(2),.35)
for q,i in enumerate(json.load(open(f'{W}/whoosh.json')) if os.path.exists(f'{W}/whoosh.json') else []): add(nb[i]-.33,whoosh(),.085,(-.4,.4)[q%2])
n=int(3.4*sr); out[-n:]*=np.linspace(1,0,n)[:,None]**1.5
z=out*.86+fx; z=np.tanh(z*1.02)/np.tanh(1.12); z=np.clip(z,-.985,.985)
w=wave.open(f'{W}/short.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((z*32767).astype('<i2').tobytes()); w.close()
json.dump(dict(beats=nb,end=D),open(f'{W}/beats_short.json','w'))
