"""موسيقى ومؤثرات مركّبة بالكامل؛ يضاف الصوت البشري من assets/voice/ إن وُجد."""
import numpy as np,os,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
from cues import *
SR=48000;N=int(DUR*SR);rng=np.random.default_rng(7)
mix={k:np.zeros((N+SR*8,2)) for k in('heart','music','fx')}
def put(bus,x,t,g=1,pan=0):
    i=int(t*SR); 
    if i<0 or i>=N: return
    x=x if x.ndim==2 else np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
    n=min(len(x),len(mix[bus])-i); mix[bus][i:i+n]+=x[:n]*g
def flt(x,f,kind,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
def T(d): return np.arange(int(d*SR))/SR
def thump(f0,f1,d,k):
    t=T(d);f=f1+(f0-f1)*np.exp(-t*38);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*k)*np.minimum(1,t/.004)
def heart(s=1):
    x=np.zeros(int(.7*SR));a=thump(105,46,.38,13)+.25*flt(rng.normal(size=int(.38*SR)),180,'low')*np.exp(-T(.38)*45)
    b=thump(130,58,.28,18)*.62;x[:len(a)]+=a;i=int(.235*SR);x[i:i+len(b)]+=b
    return np.tanh(x*1.7*s)
def oud(f,d=3.2,br=.5):
    n=int(SR/f);buf=flt(rng.uniform(-1,1,n*3),2600+2500*br,'low')[-n:].copy();buf-=buf.mean();out=np.empty(int(d*SR))
    m=len(out)//n+1;c=[];
    for _ in range(m): c.append(buf.copy());buf=(.5*buf+.5*np.roll(buf,1))*.9965
    out=np.concatenate(c)[:len(out)];out=out/np.abs(out).max();return out*np.minimum(1,(len(out)-np.arange(len(out)))/2000)
def tick(f=3400): t=T(.05);return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*1.71*t)+rng.normal(size=len(t))*.6)*np.exp(-t*150)
def boom(d=2.6): t=T(d);return np.tanh((thump(95,31,d,1.9)+.5*flt(rng.normal(size=len(t)),420,'low')*np.exp(-t*6))*1.6)
def riser(d): 
    t=T(d);n=rng.normal(size=len(t));o=np.zeros_like(t);k=24
    for j in range(k):
        a,b=j*len(t)//k,(j+1)*len(t)//k;o[a:b]=flt(n[max(0,a-2000):b],[200+j*180,900+j*330],'band')[-(b-a):]
    return o*(t/d)**2.4
def pad(fs,d,br=900):
    t=T(d);x=np.zeros((len(t),2))
    for f in fs:
        for det in(-.35,.1,.4):
            for h in range(1,6):
                p=rng.uniform(0,6.28,2);x+=np.sin(2*np.pi*(f*h+det*h)*t[:,None]+p)/h**1.7
    x=flt(x,br,'low');e=np.minimum(1,t/(d*.35))*np.minimum(1,(d-t)/(d*.3));return x*e[:,None]/len(fs)/3
def scratch(d=.18): t=T(d);return flt(rng.normal(size=len(t)),[1500,7000],'band')*np.sin(np.pi*t/d)**2*(1+.8*np.sin(2*np.pi*38*t))
def f(m): return 440*2**((m-69)/12)
# ---- النبض
for i,b in enumerate(BEATS): put('heart',heart(1.25 if MONT[0]<=b<STOP else 1),b-.0,.95 if b>4 else 1.0)
# ---- تكتكة ساعة
t=4.0
while t<STOP: 
    put('fx',tick(3300 if int(t*4)%2 else 2700),t,.06+.10*max(0,(t-12)/10),.4 if int(t*4)%2 else -.4); t+=.5 if t<MONT[0] else .25
# ---- هواء + باد (ري حجاز)
put('music',pad([f(38),f(45),f(50)],6.8,500),3.9,.34)
put('music',pad([f(38),f(46),f(51),f(54)],8.6,750),12.9,.42)
for a,ch,d in[(V1-.1,[38,45,50,54],4.9),(V2-.3,[43,50,55,58],4.9),(V3-.3,[41,48,53,57],4.8),(V4-.3,[38,45,50,57],7.2)]: put('music',pad([f(x) for x in ch],d,1300),a,.62)
# ---- عود: جُمل حجاز قصيرة، تجاوب الكلام ولا تزاحمه
P=[(2.05,50,.5),(3.05,51,.4),(4.0,38,.5),(6.05,54,.3),(7.05,55,.28),(8.05,54,.3),(9.05,51,.34),(9.8,50,.4),
 (10.95,38,.55),(12.1,45,.35)]
for k in range(10): P.append((MONT[0]+k*.25,[50,51,54,55,57,55,54,51,54,57][k],.34+.02*k))
for k,(m) in enumerate([62,63,62,57,58,57,54,55,54,51]): P.append((15.6+k*.6,m-12,.27))
P+=[(V1,50,.75),(V1+1.05,57,.5),(V1+1.6,58,.42),(V1+2.1,57,.5),(V1+3.15,54,.5),(V1+3.7,51,.42),
 (V2,55,.7),(V2+1.05,58,.5),(V2+1.55,57,.4),(V2+2.1,55,.5),(V2+3.1,54,.46),(V2+3.6,55,.38),
 (V3,53,.7),(V3+1.0,57,.5),(V3+1.5,60,.5),(V3+2.05,62,.55),(V3+3.05,60,.44),(V3+3.5,58,.38),
 (V4,57,.7),(V4+1.0,55,.5),(V4+1.5,54,.48),(V4+2.1,51,.5),(V4+3.1,50,.75),(END+.6,38,.6),(43.0,51,.3),(44.6,50,.5)]
for t,m,g in P: put('music',oud(f(m),3.6,g),t,g*.42,rng.uniform(-.25,.25))
# ---- ضربات وانتقالات
for t,g in[(1.0,.35),(10.75,.62),(MONT[0],.75),(15.6,.6),(V1,.85),(V2,.4),(V3,.45),(V4,.4),(END+.6,.5)]: put('fx',boom(),t,g*.75)
put('fx',riser(1.5),8.7,.5); put('fx',riser(2.5),MONT[0],.75); put('fx',riser(3.0),STOP-3.0,.95)
for t in np.arange(MONT[0],MONT[1],.125): put('fx',tick(1900+rng.integers(1800)),t,.22,rng.uniform(-.6,.6))
for t,_ in WORDS: put('fx',scratch(.07),t-.02,.05)
for t in(V1+.1,V1+.5,V1+.95,V3+.3,V3+.8,V3+1.3,V3+1.9): put('fx',scratch(.3),t,.10,rng.uniform(-.5,.5))
# صفير التوقف: خط القلب المستقيم
t=T(1.35); put('fx',np.sin(2*np.pi*880*t)*np.minimum(1,(1.35-t)/.5)*np.minimum(1,t/.02),STOP,.045)
# ---- صدى
n=int(2.6*SR);ir=rng.normal(size=(n,2))*np.exp(-T(2.6)*2.6)[:,None];ir=flt(flt(ir,4200,'low'),180,'high');ir/=np.sqrt((ir**2).sum(0))
rev=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
mus=mix['music']+.55*rev(mix['music']);fx=mix['fx']+.28*rev(mix['fx']);h=mix['heart']+.05*rev(mix['heart'])
# ---- الصمت المحسوب: قبل «طيّب» وعند توقف القلب
g=np.ones(len(mus));T_=np.arange(len(mus))/SR
def hole(a,b,fl=.004,fi=.05,fo=.012):
    e=np.interp(T_,[a-fi,a,b-fo,b],[1,fl,fl,1]);g[:]=np.minimum(g,e)
hole(10.32,10.74); hole(22.35,V1-.01,.0015,.45)
hole(MONT[1]-.02,15.59,.02,.03)
mus*=g[:,None];fx*=g[:,None];h*=g[:,None]
# ---- الأصوات البشرية (اختياري)
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets/voice');voice=np.zeros_like(mus);poem=np.zeros_like(mus);has=False
def comp(y):                         # ضغط خفيف حتى تبقى الكلمات فوق الموسيقى
    e=np.sqrt(np.maximum(flt(y**2,12,'low',1),1e-9));y=y*np.minimum(4,(.16/np.maximum(e,.02)))**.45;return y/np.abs(y).max()
def load(p):
    import librosa;y,_=librosa.load(p,sr=SR,mono=True);return y
p=os.path.join(D,'podcast.wav')      # المقطع من 19:30 إلى 20:20 من المصدر
if os.path.exists(p):
    has=True;y=comp(flt(load(p),90,'high'))
    for a,b,s in SPEECH:
        seg=y[int((a-1170)*SR):int((b-1170)*SR)].copy();r=600;seg[:r]*=np.linspace(0,1,r);seg[-r:]*=np.linspace(1,0,r)
        i=int(s*SR);voice[i:i+len(seg)]+=seg[:,None]*.9
for k,s in enumerate((V1,V2,V3,V4),1):
    p=os.path.join(D,f'poem{k}.wav')
    if os.path.exists(p):
        has=True;y=comp(flt(load(p),70,'high'));i=int((s+.25)*SR);poem[i:i+len(y)]+=y[:,None]*1.08
if has:
    voice+=poem+.30*rev(poem)
    env=flt(np.abs(voice).max(1),6,'low',1);duck=1/(1+9*np.clip(env,0,1));mus*=duck[:,None];fx*=duck[:,None]**.6;h*=duck[:,None]**.45;voice+=.07*rev(voice)
out=(mus*.95+fx*.8+h*.92+voice)[:N];out*=np.interp(np.arange(N)/SR,[DUR-.8,DUR],[1,0])[:,None]
out=np.tanh(out*1.05);out/=np.abs(out).max()
import pyloudnorm as pyln
L=pyln.Meter(SR).integrated_loudness(out);out*=10**((-14-L)/20);pk=np.abs(out).max();out=out/max(1,pk/.94)
wavfile.write(sys.argv[1] if len(sys.argv)>1 else 'mix.wav',SR,(out*32767).astype(np.int16));print('voice',has,'beats',len(BEATS))
