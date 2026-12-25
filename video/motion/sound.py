"""«يوم واحد»: كل الأصوات تسجيلات حقيقية، لا توليد (عدا هواء خفيف). python3 sound.py <مجلد المواد> <out.wav>"""
import numpy as np,librosa,sys,glob
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
import pyloudnorm as pyln
S=sys.argv[1];SR=48000;DUR=67.0;N=int(DUR*SR);rng=np.random.default_rng(3)
B={k:np.zeros((N+SR*4,2)) for k in('v','m','x')}
def ld(p,a=0,d=None):
    y,_=librosa.load(glob.glob(f'{S}/{p}')[0],sr=SR,mono=False,offset=a,duration=d);return np.stack([y,y],1) if y.ndim==1 else y.T
def fl(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def fade(x,i,o):
    x=x.copy();a,b=int(i*SR),int(o*SR);x[:a]*=np.linspace(0,1,a)[:,None]**1.5;x[len(x)-b:]*=np.linspace(1,0,b)[:,None]**1.5;return x
def put(b,x,t,db=0,i=.01,o=.05):
    x=fade(x,i,o);k=int(t*SR);n=min(len(x),len(B[b])-k);B[b][k:k+n]+=x[:n]*10**(db/20)
def lvl(x,db): m=x.mean(1);r=np.sqrt((m[np.abs(m)>.02*np.abs(m).max()]**2).mean());return x*10**(db/20)/r
def comp(x):
    e=np.sqrt(np.maximum(fl((x**2).mean(1),10,'low',1),1e-9));return x*(np.minimum(3,.12/np.maximum(e,.03))**.4)[:,None]
def loop(p,d,a=0,l=None):
    y=ld(p,a,l);c=int(.4*SR);out=y
    while len(out)<d*SR: out=np.concatenate([out[:-c],out[-c:]*np.linspace(1,0,c)[:,None]+y[:c]*np.linspace(0,1,c)[:,None],y[c:]])
    return out[:int(d*SR)]
# ---- الكلام
P=lambda a,b:lvl(comp(fl(ld('pod/ep.mp3',a,b-a),80,'high')),-19)
put('v',P(971.80,987.27),3.35,0,.03,.1); put('v',P(1206.22,1212.82),21.57,0,.03,.1); put('v',P(5452.20,5458.62),56.0,0,.03,.1)
q=ld('lib/rec/Malek*.wav',134.3,24.05);q=fl(fl(q,130,'high'),3900,'low',4);q=lvl(comp(comp(q+.55*fl(q,(1500,3400),'band')-.22*fl(q,(180,380),'band'))),-17.6)   # شوشة، إذاعة القاهرة
n=int(3.2*SR);ir=rng.normal(size=(n,2))*np.exp(-np.arange(n)/SR*2.1)[:,None];ir=fl(fl(ir,3000,'low'),220,'high');ir/=np.sqrt((ir**2).sum(0))
q2=np.concatenate([q,np.zeros((SR*3,2))]);w=np.stack([fftconvolve(q2[:,c],ir[:,c])[:len(q2)] for c in(0,1)],1);put('v',q2+.13*w,31.0,0,.05,.5)
# ---- الموسيقى: مقطوعة واحدة، تصمت عند الموت وترجع مع الشعر
M=ld('lib/mus/*Lamentation.mp3',0,80);M=lvl(M,-24.5)
put('m',M[:int(25.0*SR)],2.6,0,2.5,.25); put('m',M[int(25.0*SR):int(25.0*SR)+int(32*SR)],33.2,1.5,3.5,5.0)
# ---- المؤثرات
hb=lvl(ld('lib/sfx/R15-45*',0,17),-19); put('x',hb[:int(3.6*SR)],.25,0,.05,.8); put('x',hb[:int(3.4*SR)],62.7,-1,.1,.03)
ck=lvl(loop('lib/sfx/R20-16*',17,1,30),-33); put('x',ck,4.0,0,1.5,.8)
ck2=lvl(loop('lib/sfx/R28-23*',5.2,1,30),-29); put('x',ck2,22.9,0,.8,.02)
pg=ld('lib/sfx/R17-54*'); e=np.abs(pg).max(1);on=[];k=0
while k<len(e):
    if e[k]>.35*e.max(): on.append(k);k+=int(.9*SR)
    else: k+=200
print('page hits',[round(o/SR,2) for o in on])
hit=lvl(ld('lib/sfx/R29-27*'),-16);h=np.abs(hit).max(1);h0=max(0,int(np.argmax(h>.4*h.max()))-400);hit=fl(hit[h0:h0+int(1.6*SR)],900,'low')
for j,t in enumerate((4.18,9.48,13.02)):
    put('x',hit,t,-3,.002,.9)
put('x',lvl(ld('lib/sfx/R10-26*',.2,5.0),-31),16.9,0,.4,2.2)
put('x',lvl(ld('lib/sfx/R17-51*',1,6.5),-32),20.9,0,.8,1.6)
bl=lvl(ld('lib/sfx/R04-59*',0,7),-29);put('x',bl,22.62,0,.002,3)
for j,t in enumerate((25.72,26.2,26.75)): o=max(0,on[(j+1)%len(on)]-int(.04*SR));put('x',lvl(pg[o:o+int(.5*SR)],-26),t,0,.005,.2)
put('x',lvl(ld('lib/sfx/R09-61*',.5,2.2),-30),26.95,0,.15,.02)
wn=fl(fl(rng.normal(size=(int(27*SR),2)),420,'low'),90,'high');t=np.arange(len(wn))/SR;wn*=(.55+.3*np.sin(t*.55)+.15*np.sin(t*1.31+1))[:,None];put('x',lvl(wn,-34),29.6,0,2.5,3)
put('x',lvl(ld('lib/sfx/R25-11*',20,2.25),-25),60.45,0,.45,.35)
# ---- طبقة الموشن: اندفاعات وضربات من تسجيلات النار والرمل والأجراس نفسها
fw=ld('lib/sfx/R09-57*');e=np.convolve(np.abs(fw).max(1),np.ones(4800)/4800,'same');pk=[]
for _ in range(4): c=int(np.argmax(e));pk.append(c);e[max(0,c-SR):c+SR]=0
print('whoosh peaks',[round(p/SR,2) for p in pk])
def whoosh(t,d=.9,db=-22,j=0,lo=250,hi=5200):               # الذروة عند t
    c=min(max(pk[j%4],int(d*SR)),len(fw)-int(d*SR));x=fw[c-int(d*SR/2):c+int(d*SR/2)].copy();n=len(x);w=np.hanning(n)**1.3;x=fl(fl(x*w[:,None],hi,'low'),lo,'high');p=np.linspace(0,1,n) if j%2 else np.linspace(1,0,n);x*=np.stack([.35+.65*p,1-.65*p],1);put('x',lvl(x,db),t-d/2)
drum=hit;low=fl(lvl(ld('lib/sfx/R29-27*'),-14)[h0:h0+int(2.2*SR)],160,'low')
def slam(t,db=0): put('x',lvl(drum,-15),t-.01,db,.002,1.0);put('x',lvl(low,-15),t-.01,db,.002,1.6)
bell=lvl(ld('lib/sfx/R04-59*',0,3.2),-26)
def rise(t,d=1.4,db=0): put('x',bell[:int(d*SR)][::-1],t-d,db,d*.7,.01)
for j,(t,d) in enumerate(((5.12,1.0),(10.13,.85),(13.65,.75),(17.2,1.1),(25.2,.9),(26.85,.6),(60.7,.6))): whoosh(t,d,-21,j)
for t,db in((4.18,-2),(9.47,-2),(13.02,-3),(16.85,0),(22.42,-3),(25.52,-4),(25.95,-4),(59.98,-5),(60.36,-3),(60.92,-9),(61.62,-6)): slam(t,db)
for t,d in((4.15,.7),(16.82,1.3),(25.34,1.2),(60.34,.5)): rise(t,d,2)
for t,d in((17.9,1.6),(18.7,1.6),(37.1,.8),(42.7,1.5),(48.4,1.5),(54.9,1.4)): whoosh(t,d,-33,1,1800,9000)      # رمل يتفتت
tk=lvl(loop('lib/sfx/R20-16*',17,1,4),-22)                  # داخل الساعة: التكّات قريبة وتتسارع مع أزيز المعدن
i_=np.arange(int(1.62*SR));f_=np.cumsum(1+1.3*(i_/len(i_))**1.6);f_=f_[f_<len(tk)-2];put('x',np.stack([np.interp(f_,np.arange(len(tk)),tk[:,c]) for c in(0,1)],1),25.34,0,.01,.05)
rise(26.95,.9,3)
whoosh(27.98,.45,-24,2,150,2500)
v=np.abs(fl(B['x'][:int(3.4*SR)],120,'low')).max(1)
# ---- المزج
env=fl(np.abs(B['v']).max(1),5,'low',1);d=1/(1+5*np.clip(env,0,1));mus=B['m']*d[:,None]
tt_=np.arange(len(mus))/SR;pm=np.interp(tt_,[31,33.5,54.6,56.2],[0,1,1,0])                       # مشهد مالك بن الريب
sp=np.abs(B['v']).max(1)>.035;hold=np.convolve(sp[::480].astype(float),np.ones(90),'same')>0;hold=np.interp(np.arange(len(mus)),np.arange(len(hold))*480,hold.astype(float));hold=np.clip(fl(hold,1.1,'low',1),0,1)
mus*=np.interp(tt_,[0,3.2,3.6,20,21,55.8,56,62,63],[1,1,.8,.8,.85,.85,.8,.8,1])[:,None];mid=fl(mus,(900,3600),'band');mus=mus-(.62*pm*hold)[:,None]*mid                                     # فراغ في تردد الكلام
lv=np.sqrt(np.maximum(fl((mus**2).mean(1),1.2,'low',1),1e-10));tg=10**(-37/20);g1=np.minimum(1,(tg/lv)**.85);g2=10**(-4.5/20);mus=mus*(1+pm*(hold*g1+(1-hold)*g2-1))[:,None]
o=(B['v']+mus+B['x']*(d**.5)[:,None])[:N]
T=np.arange(N)/SR;g=np.interp(T,[0,28.12,28.16,29.5,29.6,66.1,66.13,DUR],[1,1,0,0,1,1,0,0]);o*=g[:,None]
L=pyln.Meter(SR).integrated_loudness(o);o*=10**((-15-L)/20);th=.70;o=np.where(np.abs(o)>th,np.sign(o)*(th+(1-th)*np.tanh((np.abs(o)-th)/(1-th))*.6),o)
wavfile.write(sys.argv[2],SR,(o*32767).astype(np.int16));print('ok',round(L,1),np.abs(o).max())

# غلاف النبض للصورة
hh=np.zeros(N+SR*4);
for a,l,t in((0,3.6,.25),(0,3.4,62.7)): k=int(t*SR);n=int(l*SR);hh[k:k+n]+=np.abs(fl(hb[:n],150,'low')).max(1)
e=np.array([hh[int(i/30*SR):int((i+1)/30*SR)].max() for i in range(int(DUR*30))]);e/=np.quantile(e[e>0],.985);r=np.zeros_like(e)
for i in range(1,len(e)): r[i]=max(min(e[i],1),r[i-1]*.80)
r[int(66.1*30):]=0;np.save(f'{S}/hb.npy',r);print('beats',[round(i/30,2) for i in range(1,len(r)-1) if r[i]>.55 and r[i]>=r[i-1] and r[i]>r[i+1]])
