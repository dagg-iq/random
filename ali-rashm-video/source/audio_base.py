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
v,sr=sf.read('../tmp/voc.wav',dtype='float64'); v=v.mean(1); v=resample_poly(v,160,147)
V=np.zeros(N)
for c,(a,b,o) in CL.items():
    x=v[int((a-188)*SR):int((b-188)*SR)].copy(); f=int(.018*SR); g=int(.09*SR); x[:f]*=np.linspace(0,1,f)**.5; x[-g:]*=np.linspace(1,0,g)
    x*=.10/np.sqrt(np.mean(x[np.abs(x)>.02*np.abs(x).max()]**2)); i=int((a-o)*SR); V[i:i+len(x)]+=x
V=bp(V,85); V=V+.35*bp(V,2600,5200)+.18*bp(V,120,240)            # presence + chest
e=np.sqrt(bp(V**2,None,14).clip(0)); e=np.maximum(e,1e-5); th=.075; g=np.where(e>th,(e/th)**(1/2.6-1),1); g=np.minimum(sosfiltfilt(butter(1,30,'low',fs=SR,output='sos'),g),1.); V=np.tanh(V*g*2.3)*.42
np.save(O+'v.npy',V); Vs=st(V)/1.2*1.41*.707
wet=env([(0,.16),(6.3,.16),(6.9,.22),(9.8,.22),(9.95,.05),(13,.05),(13.6,.26),(18.6,.28),(19.2,.42),(22,.42),(22.3,.30),(23.7,.40),(23.8,1.1),(DUR,.9)])[:,None]
boxw=env([(0,0),(9.85,0),(10.1,.55),(12.9,.75),(13,0),(DUR,0)])[:,None]
VO=Vs+rev(Vs*wet,HALL)*1.0+rev(Vs*boxw,BOX)*.9
# ================= MUSIC =================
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
# D minor / Kurd colour. chords from the tear onward
CH=[(15.24,17.45,[38,50,57,62,65]),(17.35,19.35,[34,50,58,62,65]),(19.25,21.05,[31,50,55,58,67]),(20.95,22.35,[39,51,55,63,70]),(22.25,23.62,[33,52,57,61,69])]
fin=[(26,24.56,28.9),(38,24.56,28.9),(50,24.56,28.9),(57,24.56,28.9),(64,24.6,28.9),(65,24.6,28.9),(69,24.65,28.9),(74,24.65,28.7)]
strn=[(p,a,b,86) for a,b,c in CH for p in c]
STR=midi('str',49,strn+[(p,a,b,92) for p,a,b in fin],[(0,0),(15.2,12),(17.3,44),(19.2,60),(21,86),(22.3,104),(23.55,127),(23.64,0),(24.54,0),(24.6,112),(25.9,74),(27.6,34),(28.8,0)],.36)
cel=[(50,3.95,6.5,70),(45,7.0,9.7,66),(46,9.75,11.4,72),(45,11.4,12.9,76)]
mel=[(57,15.30,16.5,78),(58,16.4,17.05,80),(57,17.0,17.45,78),(53,17.35,18.5,82),(55,18.45,19.35,82),(58,19.25,20.0,88),(62,19.9,21.0,92),(63,20.95,21.7,98),(62,21.6,22.35,96),(61,22.25,23.0,102),(64,22.95,23.62,108),(62,24.6,26.8,96),(57,26.6,28.8,70)]
CEL=midi('cel',42,cel+mel,[(0,60),(3.9,20),(5.2,84),(6.5,10),(7.0,20),(8.6,78),(9.7,40),(11,84),(12.7,96),(12.9,0),(15.2,30),(16.2,88),(17.3,74),(18.4,92),(19.2,84),(20.4,108),(21.6,112),(23.5,127),(23.63,0),(24.58,20),(25.0,104),(26.7,72),(28.7,0)],.50)
VLN=midi('vln',48,[(74,19.3,20.95,70),(75,20.95,22.3,80),(76,22.25,23.62,92),(81,22.9,23.62,80)],[(0,0),(19.2,10),(21,60),(23.55,124),(23.63,0),(28,0)],.20)
CHO=midi('cho',52,[(p,a,b,84) for p,a,b in fin if p>45]+[(62,20.9,23.62,60),(57,20.9,23.62,60)],[(0,0),(20.8,8),(23.5,86),(23.63,0),(24.56,0),(24.75,110),(26.3,62),(28.3,0)],.26)
pn=[(74,13.62,15.2,44),(69,14.42,16,40),(38,15.24,18,74),(74,15.24,18,66),(81,15.26,18,48),(65,16.32,18.6,46),(70,17.35,19.4,50),(46,17.35,19.4,56),(74,18.2,19.4,48),(67,19.25,21,58),(43,19.25,21,62),(26,24.56,28.9,112),(38,24.56,28.9,100),(74,26.4,28.9,40),(69,27.2,28.9,34),(62,27.95,28.9,28)]
PNO=midi('pno',0,pn,[],.40)
CB=midi('cb',43,[(26,3.95,6.4,80),(33,6.98,9.6,70),(34,9.75,11.4,80),(33,11.4,12.85,90),(26,15.24,17.4,84),(34,17.35,19.3,88),(31,19.25,21,92),(27,20.95,22.3,100),(33,22.25,23.62,110),(26,24.56,28.8,110)],[(0,70),(3.9,10),(5.5,80),(6.4,0),(7,20),(9,70),(12.8,100),(12.9,0),(15.2,60),(23.5,120),(23.62,0),(24.57,120),(28.6,0)],.40)
# muffle music while we lie in the box: filter closes with the lid
MUS=(STR+CEL+VLN+CHO+PNO*.9+CB)*env([(0,1),(18.8,.95),(21,.62),(23.62,.50),(24.5,1.05),(DUR,1.05)])[:,None]; MUS=MUS*.55+rev(MUS,HALL)*.75
lp=bp(bp(MUS,None,420),None,420); k=env([(0,0),(9.9,0),(10.1,.35),(12.2,.75),(12.8,1),(13.3,1),(13.55,0),(DUR,0)])[:,None]; MUS=MUS*(1-k)+lp*k*1.1
# ================= SFX =================
S=Z(); R=Z(); W=Z()   # dry, hall send, vast send
def boom(f0,f1,d,dec,drive=2.): n=int(d*SR); q=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-q*14); return np.tanh(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-q*dec)*drive)
def ex(d,dec,att=.0008): q=np.arange(int(d*SR))/SR; return np.exp(-q*dec)*np.clip(q/att,0,1)
# -- 0.0 firing pin + chamber blast, bullet time
put(S,bp(noise(.03),1800,9000)*ex(.03,220),.02,.5); TBH=1.13
n=int(1.13*SR); q=np.arange(n)/SR; k=(q/1.13)
rum=bp(noise(1.13),30,160)*(.25+.9*k**2)*3.2; fire=bp(noise(1.13),220,1500)*(.12+.8*k**3)*(1+.5*np.sin(2*np.pi*np.cumsum(11+34*k**2)/SR))*.9
whir=sum(np.sin(2*np.pi*np.cumsum(h*(95+190*k**2.2))/SR+h)*(.5/h) for h in (1,2,3,5))*(.05+.55*k**2.4)*(1+.6*np.sin(2*np.pi*np.cumsum(9+30*k**2)/SR))*.35
ris=np.sin(2*np.pi*np.cumsum(240*np.exp(k*1.9))/SR)*k**4*.12
put(S,boom(120,38,.9,5,2.5),.03,.27); put(S,(rum+fire+whir+ris)*np.clip(q/.05,0,1),0,.42); put(R,(fire+whir)*k,0,.2)
# -- bullet crosses the lens: the shot
sh=bp(noise(.5),60,9000)*ex(.5,16)*1.5+np.pad(boom(170,34,.5,6,4.),(0,0)); put(S,np.tanh(sh*1.6),TBH,.72); put(W,np.tanh(sh*1.4),TBH,.46); put(S,boom(62,27,1.9,2.1,1.6),TBH+.01,.62)
put(S,bp(noise(.25),2500,12000)*ex(.25,30),TBH,.35)
# tinnitus, deafness lifting slowly
tin=(np.sin(2*np.pi*5230*t)+.6*np.sin(2*np.pi*5262*t)+.3*np.sin(2*np.pi*7840*t))*env([(0,0),(1.14,0),(1.3,1),(2.2,.55),(4.2,.12),(6,0),(DUR,0)]); S+=st(tin)*.020
# cooling steel: tiny ticks, irregular, slowing
tk=[4.05,4.31,4.72,5.02,5.55,5.98,6.42,6.71]
for i,a in enumerate(tk):
    f=rng.uniform(2300,5200); d=.16; qq=np.arange(int(d*SR))/SR; x=(np.sin(2*np.pi*f*qq)+.6*np.sin(2*np.pi*f*1.51*qq)+.4*np.sin(2*np.pi*f*2.76*qq))*np.exp(-qq*48); put(S,st(x,rng.uniform(-.6,.6)),a,.050); put(R,st(x,0),a,.05)
put(S,bp(noise(3.2),2500,7000)*np.interp(np.arange(int(3.2*SR))/SR,[0,.5,1.6,3.2],[0,1,.5,0]),3.8,.012)   # smoke breath
# -- heart: alive in the coffin, fails after the frost
def heart(at,g=1.):
    put(S,boom(78,42,.22,20,1.8),at,.55*g); put(S,boom(66,38,.22,22,1.6),at+.235,.36*g); put(R,boom(78,42,.2,22),at,.06*g)
for a,g in ((3.86,.35),(4.95,.42),(6.02,.5),(6.62,.75),(7.42,.8),(8.42,.62),(9.62,.45)): heart(a,g)
for a,g in ((10.55,.42),(11.62,.5),(12.52,.62)): heart(a,g)
# -- frost: glassy crackle growing with the handprint
for i in range(230):
    a=7.45+2.0*rng.beta(1.2,1.7); f=rng.uniform(2600,9500); d=rng.uniform(.012,.05); qq=np.arange(int(d*SR))/SR; x=(np.sin(2*np.pi*f*qq*(1-qq*1.5))+.5*rng.standard_normal(len(qq)))*np.exp(-qq*rng.uniform(90,240)); put(S,st(x,rng.uniform(-.9,.9)),a,rng.uniform(.008,.040)); put(R,st(x,rng.uniform(-.9,.9)),a,.014)
put(S,bp(noise(.35),80,700)*ex(.35,16,.004)*1.4,7.43,.30); put(S,boom(95,50,.3,14),7.43,.35)  # palm lands
ice=sum(np.sin(2*np.pi*f*t+p)*a for f,p,a in ((1174.7,0,.5),(1760,.7,.4),(2349.3,1.9,.25),(1864.7,2.2,.2)))*env([(0,0),(7.4,0),(8.6,1),(9.5,.7),(10.1,0),(DUR,0)]); S+=st(ice*(1+.3*np.sin(2*np.pi*4.3*t)))*.010; R+=st(ice)*.03
# -- lid: scrape follows the lid's own velocity, then the slam, then earth
def scrape(a,b,g):
    d=b-a; n=int(d*SR); q=np.arange(n)/SR; en=np.sin(np.pi*np.clip(q/d,0,1))**.8; gr=np.repeat(rng.uniform(.25,1.,n//260+1),260)[:n]; gr=np.convolve(gr,np.ones(130)/130,'same')
    x=bp(noise(d)[:n],140,2600)*gr*en*1.3+bp(noise(d)[:n],60,240)*en*2.0; cr=np.zeros(n)
    f=np.interp(q,[0,d*.4,d],[210,320,170])*(1+.02*np.interp(q,np.linspace(0,d,20),rng.standard_normal(20))); ph=np.cumsum(f)/SR; cr=((ph%1)<.12)*1.; cr=bp(cr-cr.mean(),250,2400)*en**2*.55*np.interp(q,np.linspace(0,d,12),rng.uniform(0,1,12))
    x=x+cr; put(S,x,a,g); put(R,x,a,g*.12)
scrape(9.92,10.62,.26); scrape(10.74,11.52,.24); scrape(11.68,12.22,.22); scrape(12.2,12.8,.42)
def thud(at,g,f=70,wood=True):
    x=boom(f*1.7,f*.62,.6,9,3.); put(S,x,at,.62*g); put(S,bp(noise(.3),90,900)*ex(.3,22)*2.2,at,.40*g); 
    if wood: put(S,bp(noise(.12),500,3200)*ex(.12,55)*2,at,.30*g)
thud(12.80,1.35); put(W,boom(110,40,.5,9,3),12.80,.12)
for a,g in ((13.02,.62),(13.20,.55),(13.36,.66),(13.50,.5)):
    thud(a,g,54,False); x=bp(noise(.5),300,2400)*ex(.5,9,.01)*rng.uniform(.4,1.,int(.5*SR)); put(S,x,a+.02,.11*g)
# -- tear: falls through silence, one drop heard by everything
fall=np.sin(2*np.pi*np.cumsum(np.interp(t,[13.6,15.24],[2100,1480]))/SR)*env([(0,0),(13.7,0),(14.9,1),(15.22,1),(15.24,0),(DUR,0)]); S+=st(fall)*.008; W+=st(fall)*.022
q=np.arange(int(.35*SR))/SR; dp=np.sin(2*np.pi*np.cumsum(620+1500*np.clip(q/.05,0,1)**1.6)/SR)*np.exp(-q*26)*np.clip(q/.002,0,1); put(S,dp,15.25,.30); put(W,dp,15.25,.42); put(S,boom(90,36,1.4,3.2,1.4),15.24,.42); put(S,bp(noise(.09),1200,7000)*ex(.09,60),15.24,.12)
for i in range(26): x=bp(noise(.03),1500,8000)*ex(.03,190); put(S,st(x,rng.uniform(-.7,.7)),15.33+rng.exponential(.16),rng.uniform(.03,.10))
# -- dry earth cracking open along the eyelid
for i in range(70):
    a=16.45+1.25*rng.beta(1.6,1.5); x=bp(noise(.07),rng.uniform(150,500),rng.uniform(1500,5200))*ex(.07,rng.uniform(50,130)); put(S,st(x,rng.uniform(-.8,.8)),a,rng.uniform(.06,.28)); put(R,x,a,.04)
put(S,bp(noise(1.6),28,95)*np.hanning(int(1.6*SR))*3.4,16.3,.26)
# -- wind over the graves; two days sweeping past
wn=np.stack([bp(noise(DUR),180,900),bp(noise(DUR),180,900)],1); m1=1+.5*np.sin(2*np.pi*.31*t)+.35*np.sin(2*np.pi*.83*t+1); S+=wn*(m1*env([(0,0),(18.2,0),(19.4,1),(21.6,1.15),(23.3,.7),(23.62,0),(24.6,0),(25.8,.35),(27.6,.3),(28.8,0),(DUR,0)]))[:,None]*.055
def sweep(c,w,g,p0,p1):
    n=int(w*SR); q=np.arange(n)/n; x=bp(noise(w)[:n],240,2600)*np.sin(np.pi*q)**2; pan=np.interp(q,[0,1],[p0,p1]); a=(pan+1)*np.pi/4; put(S,np.stack([x*np.cos(a),x*np.sin(a)],1),c-w/2,g); put(R,x,c-w/2,g*.3)
sweep(18.95,1.2,.20,-.4,.4); sweep(19.95,.75,.30,-1,1); sweep(20.85,.75,.32,-1,1)
rs=bp(noise(1.45),300,6000)*np.linspace(0,1,int(1.45*SR))**3; put(S,rs,22.18,.17)
# -- the gasp: air rushing INTO a chest; formants of an open throat
def gasp(d,g,at):
    n=int(d*SR); q=np.arange(n)/SR; e_=np.clip(q/.05,0,1)*np.clip((d-q)/.05,0,1)*(.45+.55*np.sin(np.pi*np.clip(q/d,0,1)*.8+.3)); x=noise(d)[:n]; y=0
    for f,bw,am in ((620,160,1.),(1180,220,.9),(2550,420,.55),(3600,700,.35),(5200,1500,.18)): y=y+bp(x,f-bw/2,f+bw/2)*am*(3.2*np.sqrt(180/bw))
    fl=1+.35*np.interp(q,np.linspace(0,d,14),rng.standard_normal(14)); y=y*e_*fl; put(S,y,at,g); put(R,y,at,g*.45)
gasp(.30,.50,24.27)
# -- الشهگة : heat returns
put(S,boom(95,29,2.6,1.6,2.2),24.56,.72); put(W,boom(80,36,1.,3,2),24.56,.18); x=bp(noise(2.4),120,3800)*ex(2.4,2.4,.012); put(S,x,24.56,.20); put(W,x,24.56,.10)
em=bp(noise(4.5),900,5200)*np.interp(np.arange(int(4.5*SR))/SR,[0,.3,2.5,4.5],[0,1,.5,0]); em*=(rng.random(len(em))>.9985).astype(float).repeat(1); em=np.convolve(em,np.exp(-np.arange(900)/90.),'same'); put(S,em*6,24.62,.12)
heart(26.0,.62); heart(27.25,.44); 
n=int(1.3*SR); q=np.arange(n)/SR; ou=0; x=noise(1.3)[:n]
for f,bw,am in ((480,200,1.),(1050,300,.7),(2400,600,.35)): ou=ou+bp(x,f-bw/2,f+bw/2)*am
ou*=np.clip(q/.12,0,1)*np.exp(-q*2.4); put(S,ou,27.5,.24); put(R,ou,27.5,.10)      # last breath leaving
SFX=S+rev(R,HALL)+rev(W,VAST)
# ================= MIX =================
e=np.sqrt(bp(V**2,None,8).clip(0)); duck=1-.42*np.clip(e/.09,0,1); duck=sosfiltfilt(butter(1,5,'low',fs=SR,output='sos'),duck)[:,None]
vac=env([(0,1),(23.60,1),(23.68,.05),(24.50,.05),(24.55,1),(DUR,1)])[:,None]
vs=env([(0,1),(23.62,1),(23.72,.12),(24.25,.12),(24.27,1),(DUR,1)])[:,None]; bed=MUS*duck*vac*.62+SFX*(1-.25*(1-duck))*.80*vs
def lev(x,a,b): q=bp(x.mean(1),300,4000)[int(a*SR):int(b*SR)]; return 20*np.log10(np.sqrt((q**2).mean())+1e-9)
gb=np.ones(N); VOX=VO*1.9
for c,(a,b,o) in CL.items():
    A_,B_=a-o+.03,b-o-.1; d=lev(VOX,A_,B_)-lev(bed,A_,B_); need=11.5; cut=10**(-max(need-d,0)/20); w=np.interp(t,[A_-.10,A_+.02,B_-.05,B_+.28],[0,1,1,0]); gb*=1-w*(1-cut); print(c,'voice/bed dB before',round(d,1),'cut',round(20*np.log10(cut),1))
hi=bp(bed,220); lo=bed-hi; mix=VOX+hi*gb[:,None]+lo*(gb**.55)[:,None]
mix=bp(mix,24); fo=env([(0,1),(28.3,1),(28.95,0),(DUR,0)])[:,None]; mix*=fo
pk=np.abs(mix).max(); mix/=pk; sf.write(O+'premix.wav',mix*.9,SR); 
for n_,x in (('vo',VO),('mus',MUS),('sfx',SFX)): sf.write(O+n_+'_stem.wav',x/np.abs(x).max()*.8,SR)
subprocess.run(f"ffmpeg -v error -y -i {O}premix.wav -af 'volume=7.2dB,alimiter=limit=0.84:attack=4:release=90:level=false' {O}final.wav",shell=True,check=True)
