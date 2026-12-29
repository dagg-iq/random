import sys; sys.path.insert(0,'../proj')
src=open('../proj/audio.py').read()
import timeline; timeline.DUR=31.0
src=src.replace("O='../aud/'","O='aud/'").replace("'../tmp/voc.wav'","'../tmp/voc.wav'")
a=src.index("# D minor"); head=src[:a]
exec(head)
P_=[ # felt piano, D minor, lots of air
 (62,.25,2.6,34),(69,.95,2.8,30),(74,1.65,3.6,28),(65,3.95,6.8,36),(69,4.7,6.9,30),(58,7.0,9.9,38),(65,7.75,9.9,32),(70,8.6,9.9,28),(57,10.0,12.8,36),(64,10.9,12.8,30),
 (62,13.7,16.3,44),(69,14.35,16.4,40),(77,15.24,17.4,50),(76,16.45,18.6,42),(70,17.2,19.2,38),(74,17.95,19.3,46),(67,19.25,21,48),(74,19.95,21.4,46),(79,20.89,22.2,54),(69,22.26,23.7,52),(73,22.8,23.7,50),(76,23.3,23.8,56),
 (50,23.80,27.5,58),(62,23.80,27.5,52),(69,24.6,27.5,40),(74,25.4,28,36),(65,26.75,30.5,38),(69,27.35,30.7,40),(74,28.0,30.8,42),(62,29.3,30.9,30)]
LH=[(38,.25,3.7,40),(34,3.95,6.9,44),(31,7.0,9.9,46),(33,10,12.85,50),(38,13.7,16.4,46),(34,16.45,19.2,48),(31,19.25,22.2,52),(33,22.26,23.75,56),(26,23.8,30,60),(38,26.75,30.8,44)]
PNO=midi('pno',0,P_+LH,[],.55); PNO=bp(PNO,None,2600)*1.25
CH=[(0,3.9,[50,57,62]),(3.8,7.0,[46,53,62,65]),(6.9,10,[43,55,58,62]),(9.9,12.9,[45,52,57,64]),(13.6,16.5,[50,57,65,69]),(16.35,19.3,[46,58,62,70]),(19.15,22.3,[43,55,62,70]),(22.15,23.78,[45,57,61,64,69]),(23.82,30.9,[38,50,57,62,65])]
STR=midi('str',49,[(p,x,y,80) for x,y,c in CH for p in c],[(0,8),(2.6,40),(3.9,34),(6.8,58),(7.2,38),(9.8,62),(11.4,70),(12.7,86),(12.86,0),(13.6,10),(15.2,60),(17.5,64),(19.2,70),(21,88),(23.2,112),(23.72,120),(23.77,0),(23.82,14),(24.8,58),(27.4,72),(29,46),(30.8,0)],.34)
VC=midi('vc',42,[(50,1.3,3.8,60),(53,4.0,5.2,66),(57,5.1,6.9,70),(55,7.0,8.5,70),(50,8.4,9.8,68),(52,10,11.5,74),(57,11.4,12.8,80),(62,14.1,15.3,72),(65,15.2,16.4,80),(62,16.5,17.6,76),(58,17.5,19.2,74),(62,19.3,20.3,82),(67,20.2,21.0,88),(70,20.89,22.25,92),(69,22.26,23.75,98),(62,24.4,26.6,74),(57,26.7,28.2,70),(62,28.1,30.6,66)],[(0,30),(1.4,44),(3.7,30),(5.2,72),(6.9,28),(8.4,70),(9.9,40),(12.6,96),(12.86,0),(13.9,20),(15.4,86),(16.4,50),(17.6,80),(19.2,54),(21,104),(23.6,122),(23.77,0),(24.4,16),(25.4,76),(27,60),(28.6,76),(30.7,0)],.42)
MUS=(PNO*.95+STR+VC)*env([(0,1.15),(9.9,1.),(10.2,.72),(12.8,.72),(13.6,.70),(16.3,.55),(19.2,.50),(22.2,.36),(23.6,.42),(23.8,.95),(DUR,1.05)])[:,None]; MUS=MUS*.5+rev(MUS,HALL)*.8
S=Z(); R=Z(); Wd=Z()
def boom(f0,f1,d,dec,drive=2.): n=int(d*SR); q=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-q*14); return np.tanh(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-q*dec)*drive)
def ex(d,dec,att=.0008): q=np.arange(int(d*SR))/SR; return np.exp(-q*dec)*np.clip(q/att,0,1)
def ln(d,p,v): return np.interp(np.arange(int(d*SR))/SR,p,v)
# night air + lamp relay and hum
air=np.stack([bp(noise(DUR),120,700),bp(noise(DUR),120,700)],1)*(1+.4*np.sin(2*np.pi*.23*t))[:,None]
S+=air*env([(0,.5),(3.6,.6),(4,1.),(6.9,1),(7.1,.35),(9.9,.35),(10.1,.8),(12.8,.7),(12.9,.05),(13.6,.05),(14.2,.7),(16.4,.7),(16.6,.3),(19.1,.3),(19.3,1.),(22.2,1.3),(23.7,1.),(23.77,.0),(26,.15),(28,.25),(30.6,0),(DUR,0)])[:,None]*.040
for a,g in ((.20,.5),(.33,.35),(.58,.45),(.72,.7)): put(S,bp(noise(.02),1500,8000)*ex(.02,260),a,.16*g); put(R,bp(noise(.02),1500,8000)*ex(.02,260),a,.12*g)
hum=(np.sin(2*np.pi*100*t)+.5*np.sin(2*np.pi*200*t)+.3*np.sin(2*np.pi*300*t))*env([(0,0),(.7,0),(.75,1),(3.2,.8),(3.7,0),(DUR,0)]); S+=st(hum)*.006
def knock(at,g,lo=90,hi=1400,dec=26): put(S,boom(120,58,.35,14,2.),at,.40*g); x=bp(noise(.25),lo,hi)*ex(.25,dec)*2; put(S,x,at,.34*g); put(R,x,at,.22*g)
def creak(a,b,f0,f1,g):
    d=b-a; n=int(d*SR); q=np.arange(n)/SR; f=np.interp(q,[0,d*.5,d],[f0,f1,f0*.8])*(1+.03*np.interp(q,np.linspace(0,d,16),rng.standard_normal(16))); ph=np.cumsum(f)/SR; x=((ph%1)<.10)*1.; x=bp(x-x.mean(),300,2600)*np.sin(np.pi*q/d)**.7*np.interp(q,np.linspace(0,d,10),rng.uniform(.3,1,10)); put(S,x,a,g); put(R,x,a,g*.5)
def whoosh(c,w,g,lo=160,hi=1800):
    x=bp(noise(w),lo,hi)*np.sin(np.pi*np.linspace(0,1,int(w*SR)))**2; put(S,x,c-w*.6,g); put(R,x,c-w*.6,g*.35)
creak(2.86,3.10,150,310,.10); knock(3.22,.55); knock(3.28,.35); whoosh(3.60,1.3,.17)
# far artillery, never close
for a,g in ((4.52,.55),(4.66,.28),(4.84,.2),(5.96,.16),(6.31,.18)): x=boom(74,30,1.3,3.4,1.8)+bp(noise(1.3),40,260)*ex(1.3,4.5,.01)*1.2; put(Wd,x,a,.10*g); put(S,x,a,.20*g)
whoosh(6.95,.8,.15); 
for a in (7.05,7.45,7.99,8.43):       # chalk on wood
    d=.34; x=bp(noise(d),1800,6500)*np.interp(np.arange(int(d*SR))/SR,np.linspace(0,d,9),rng.uniform(.1,1,9)*np.hanning(9)); put(S,x,a-.02,.022); put(R,x,a-.02,.02)
creak(9.9,10.55,95,210,.10); knock(9.98,.35); whoosh(10.35,.9,.14); creak(11.98,12.78,85,190,.12); knock(12.88,1.25,60,1000,18); put(Wd,boom(95,38,.6,7,3),12.88,.10); put(S,boom(60,30,1.2,4,2),12.88,.38)
# one drop, one breath of rain
rain=np.stack([bp(noise(DUR),1500,7500),bp(noise(DUR),1500,7500)],1); S+=rain*env([(0,0),(13.7,0),(14.6,.35),(16.38,.4),(16.45,1),(19.05,.9),(19.2,.12),(20,0),(DUR,0)])[:,None]*.018
q=np.arange(int(.35*SR))/SR; dp=np.sin(2*np.pi*np.cumsum(620+1500*np.clip(q/.05,0,1)**1.6)/SR)*np.exp(-q*26)*np.clip(q/.002,0,1)
for a,g in ((15.25,1.),(17.55,.7)): put(S,dp,a,.13*g); put(Wd,dp,a,.22*g)
put(S,boom(82,40,.8,5,1.5),16.42,.28); creak(19.1,19.75,240,420,.045); whoosh(20.0,1.5,.16,120,900)
# a chisel, close and quiet, for each carved word
_r2=np.random.default_rng(77)
for a0 in (22.22,22.76,23.18):
    for k in range(5):
        a=a0+k*.075+_r2.uniform(-.012,.012); n=int(.09*SR); x=bp(_r2.standard_normal(n),1400,5200)*np.exp(-np.arange(n)/SR*60); y=np.sin(2*np.pi*(2350+_r2.uniform(-150,150))*np.arange(n)/SR)*np.exp(-np.arange(n)/SR*95)*.35; put(S,x+y,a,.045*_r2.uniform(.6,1)); put(R,x,a,.02)
hb=[(20.7,.35),(21.6,.45),(22.4,.55),(23.1,.7)]
def heart(a,g): put(S,boom(76,42,.22,20,1.8),a,.42*g); put(S,boom(64,38,.22,22,1.6),a+.235,.28*g)
for a,g in hb: heart(a,g)
fire=(rng.random(N)>.9996).astype(float)*rng.uniform(.2,1,N); fire=np.convolve(fire,np.exp(-np.arange(500)/60.),'same'); S+=st(bp(fire,900,7000)+bp(noise(DUR),200,900)*.05)*env([(0,0),(23.2,0),(23.7,.8),(23.85,1),(25.7,1),(25.75,0),(DUR,0)])[:,None]*.16
put(S,boom(80,30,2.4,1.8,1.6),23.80,.42); put(Wd,boom(70,34,1.,3,1.6),23.80,.08); heart(24.75,.6); heart(25.35,.4)
# the exhale that takes the flame
d=.75; n=int(d*SR); x=noise(d)[:n]; y=0
for f,bw,am in ((520,220,1.),(1150,320,.8),(2500,700,.5)): y=y+bp(x,f-bw/2,f+bw/2)*am
y*=ln(d,[0,.10,.25,.75],[0,1,.7,0])[:n]; put(S,y,25.56,.42); put(R,y,25.56,.25)
SFX=S+rev(R,HALL)+rev(Wd,VAST)
wet=env([(0,.20),(6.9,.20),(7.0,.10),(9.9,.10),(10.0,.30),(12.8,.30),(13.6,.24),(16.4,.24),(16.5,.12),(19.1,.12),(19.2,.40),(22.1,.40),(22.3,.24),(23.6,.3),(23.75,.95),(DUR,.9)])[:,None]; VO=Vs+rev(Vs*wet,HALL)
e=np.sqrt(bp(V**2,None,8).clip(0)); duck=sosfiltfilt(butter(1,4,'low',fs=SR,output='sos'),1-.30*np.clip(e/.09,0,1))[:,None]
bed=MUS*duck*.80+SFX*.85
def lev(x,a,b): q=bp(x.mean(1),300,4000)[int(a*SR):int(b*SR)]; return 20*np.log10(np.sqrt((q**2).mean())+1e-9)
gb=np.ones(N); VOX=VO*1.9
for c,(a,b,o) in CL.items():
    A_,B_=a-o+.03,b-o-.1; dd=lev(VOX,A_,B_)-lev(bed,A_,B_); cut=10**(-max(10.5-dd,0)/20); w=np.interp(t,[A_-.15,A_+.02,B_-.05,B_+.35],[0,1,1,0]); gb*=1-w*(1-cut); print(c,'voice/bed dB',round(dd,1),'cut',round(20*np.log10(cut),1))
hi=bp(bed,220); lo=bed-hi; mix=VOX+hi*gb[:,None]+lo*(gb**.6)[:,None]; mix=bp(mix,26)*env([(0,1),(29.8,1),(30.9,0),(DUR,0)])[:,None]
sf.write('aud/premix.wav',mix/np.abs(mix).max()*.9,SR); sf.write('aud/bed.wav',bed/np.abs(mix).max()*.9,SR)
