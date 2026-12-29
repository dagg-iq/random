# No instruments, no notes: a voice, a body, and the things it is buried under. Every effect is a field recording (CC0).
import sys; sys.path.insert(0,'../proj')
src=open('../proj/audio.py').read()
import timeline; timeline.DUR=31.0
src=src[:src.index("# ================= MUSIC")]; src=src.replace("O='../aud/'","O='audh/'"); exec(src)
P='../snd/raw/'
def db(x): return 10**(x/20)
def smp(i,a,b,fi=.004,fo=.05,lo=None,hi=None,rate=1.):                       # a slice of a real recording, peak-normalised
    x,_=sf.read(f'{P}{i}.flac',start=int(a*SR),frames=int((b-a)*SR)); x=x if x.ndim==1 else x.mean(1)
    if rate!=1.: x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    if lo or hi: x=bp(x,lo,hi)
    n=len(x); f=min(n//2,int(fi*SR)); g=min(n//2,int(fo*SR)); x=x.copy()
    if f: x[:f]*=np.linspace(0,1,f)**1.5
    if g: x[-g:]*=np.linspace(1,0,g)**1.5
    return x/np.abs(x).max()
def bed(i,a,b2,a2,lo=None,hi=None,mix=.35):                                 # wide ambience from two moments of the same place
    n=N; 
    def lp(a0):
        x,_=sf.read(f'{P}{i}.flac',start=int(a0*SR),frames=int((b2-a)*SR)); x=x if x.ndim==1 else x.mean(1); x=bp(x,lo,hi); f=int(1.*SR); o=np.zeros(n+len(x)); k=0; w=np.sqrt(np.linspace(0,1,f)); y=x.copy(); y[:f]*=w; y[-f:]*=w[::-1]
        while k<n: o[k:k+len(y)]+=y; k+=len(y)-f
        return o[:n]
    L,R=lp(a),lp(a2); o=np.stack([L+mix*R,R+mix*L],1); return o/np.sqrt((o**2).mean())
def sat(x,d): return np.tanh(x*d)/np.tanh(d)
S=Z(); R=Z(); Wd=Z(); U=Z()                                                  # dry, hall send, vast send, and "underground"
def hit(x,at,g,r=0.,w=0.,pan=0.,B=None): 
    y=st(x,pan); put(S if B is None else B,y,at,g); 
    if r: put(R,y,at,r)
    if w: put(Wd,y,at,w)
pk=lambda x: int(np.argmax(np.abs(x)))/SR
def at_pk(x,t0): return t0-pk(x)                                            # lands its peak on the frame

# ---- the heart. one man's, all the way through
hs,_=sf.read(P+'213181.flac'); hs=hs if hs.ndim==1 else hs.mean(1); HB=hs[int(1.05*SR):int(1.85*SR)].copy(); HB[:200]*=np.linspace(0,1,200); HB[-4000:]*=np.linspace(1,0,4000); HB/=np.abs(HB).max()
hm=smp(482826,1.80,2.45,.01,.12,110,420); hk=bp(sat(HB,14.),260,950); hk=sat(hk/np.abs(hk).max(),1.6)                                     # chest wall: what a phone speaker can still say
def heart(a,g,close=1.,B=None):
    h=sat(HB,3.2); x=h*.8+bp(sat(HB,9.),140,700)*.55*close; hit(x,a,g,B=B); hit(sat(hm,2.),a-.01,g*.55*close,B=B); hit(hk,a,g*(.30 if a<26 else .52)*close,B=B)
for a,g in ((1.02,.34),(1.98,.36),(2.86,.42),(4.02,.40)): heart(a,g)
# ---- 0  a gasp in the dark, before anything is seen
gasp=smp(389996,1.10,1.95,.02,.25,190,None); hit(gasp,.10,.40,.26,.12)
air=bed(544539,2,24,20,90,5200)*env([(0,0),(.7,.30),(2.6,.42),(3.1,.55),(3.75,1.25),(4.4,.95),(4.52,.25),(5.3,.8),(6.9,.8),(7.02,.22),(9.8,.20),(10.0,.30),(12.7,.30),(12.88,0),(13.75,0),(14.3,.16),(16.3,.16),(16.5,.12),(19.05,.12),(19.5,.75),(20.4,.95),(22.0,.85),(22.3,.45),(23.3,1.15),(23.76,0),(26.3,0),(27.2,.42),(29.4,.42),(30.8,0),(DUR,0)])[:,None]; S+=air*.026
hiw=bed(408266,2,21,9,500,7000)*env([(0,0),(3.0,0),(3.7,1.),(4.4,.6),(4.5,0),(5.4,.35),(6.9,.35),(7.0,0),(19.1,0),(20.1,.7),(22,.5),(22.4,.2),(23.72,1.1),(23.76,0),(DUR,0)])[:,None]; S+=hiw*.016
for a,g,p in ((.33,.05,.3),(.58,.07,.3),(.72,.12,.3)): hit(smp(145113,1.80,1.95,.001,.05,900,None),a,g,g*.6,pan=p)
# ---- 3.22  the shutters
cr=smp(629942,6.0,6.62,.03,.06,180,6000); hit(cr,2.80,.11,.08,pan=-.35)
sh1=smp(450376,6.25,7.0,.004,.3); sh2=smp(450379,18.0,18.9,.004,.4); sl=smp(522922,2.24,4.1,.002,.6); sl2=smp(209480,1.33,2.4,.002,.5)
hit(sh1,at_pk(sh1,3.215),.52,.26,.10,-.55); hit(sh2,at_pk(sh2,3.245),.46,.26,.10,.55); hit(sat(sl,2.),3.21,.50,.10,.08)
def rush(c,w,g,lo,hi,i=544539,a=18.,shape=2.2):                              # the air itself moving past the lens
    x=smp(i,a,a+w,.01,.01,lo,hi); q=np.linspace(0,1,len(x)); e=np.where(q<.62,(q/.62)**shape,((1-q)/.38)**1.4); y=x*e; L=st(y,-.5)*np.linspace(1,.3,len(y))[:,None]+st(np.roll(y,900),.5)*np.linspace(.3,1,len(y))[:,None]; put(S,L,c-w*.62,g); put(R,L,c-w*.62,g*.4)
rush(3.66,1.5,.42,120,3800)
# ---- 4.49  the round
ck=smp(522407,0,3.2,.0005,1.2); rf=smp(536636,.50,2.0,.0008,.7); rs=rf[:int(.42*SR)]*np.linspace(1,0,int(.42*SR))**1.6; hit(sat(rs,2.6),4.488,.80,.16,.14); hit(ck,4.488,.50,.12,.16); hit(sat(sl,3.),4.495,.44)
th=smp(367702,2.8,12.,.02,5.,35,900); hit(th[:int(3.2*SR)]*np.linspace(1,0,int(3.2*SR)),4.62,.26,.05)
for a,g in ((5.94,.09),(6.27,.11)): hit(smp(522407,0,2.2,.002,.9,40,420),a,g,.03,g)
heart(5.02,.52); heart(5.60,.44); heart(6.28,.38)
FR=bed(484338,3,40,60,350,9000)*env([(0,0),(5.0,0),(5.15,1.),(6.5,.9),(6.9,0),(23.3,0),(23.72,1.3),(23.80,1.6),(24.5,.55),(25.0,.9),(25.3,1.1),(25.62,1.),(25.70,0),(DUR,0)])[:,None]; S+=FR*.020
fk=smp(418274,9.8,13.6,.05,.3,700,None); hit(fk[:int(1.6*SR)],5.12,.16,.05,pan=.2); hit(fk[int(.4*SR):int(2.25*SR)],23.80,.22,.08,pan=-.15)
# ---- 6.96  cold wood. chalk, close enough to breathe on
rush(6.96,.9,.26,160,2600,a=16.)
CH=[(346008,4.12,4.52),(346008,5.50,5.95),(346008,7.70,8.15),(465256,2.05,2.55)]
for (i,a,b),t0,p in zip(CH,(7.05,7.45,7.99,8.43),(.2,.05,-.1,-.2)): hit(smp(i,a,b,.004,.05,500,9000),t0-.03,.20,.09,pan=p)
br=smp(462011,2.0,2.45,.03,.12,250,7000); ex=smp(336539,2.12,3.9,.02,.8,200,6000); hit(ex,8.92,.13,.05)
for a,g in ((7.10,.24),(8.20,.26),(9.36,.30)): heart(a,g)
# ---- 9.96  the coffin
cof=smp(275214,.20,.80,.002,.2); cof0=smp(275214,.02,.24,.004,.05)
hit(cof0,9.94,.30,.14); hit(cof,at_pk(cof,10.02),.42,.22); hit(smp(629942,3.55,4.75,.05,.1,140,5000),10.12,.10,.07,pan=.25)
heart(10.72,.34); heart(11.42,.40); heart(11.98,.46); heart(12.44,.54)
hit(smp(629942,14.0,14.95,.08,.05,120,5000)*np.linspace(.35,1,int(.95*SR))[:len(smp(629942,14.0,14.95))],11.93,.17,.10,pan=-.2)
lid=sat(cof,3.); hit(lid,at_pk(cof,12.88),.62,.10,.06); hit(sat(sl,3.5),12.875,.56,.03); hit(sat(sl2,1.6),at_pk(sl2,12.885),.40,.02); hit(sat(smp(435504,2.25,3.0,.003,.3),2.),at_pk(smp(435504,2.25,3.0,.003,.3),12.89),.4)
wd=smp(444409,.03,.6,.001,.2,350,7000); wl=smp(209480,1.33,2.0,.001,.3,380,8000); rk=smp(332163,.90,1.35,.0008,.15,300,8000)
for x,p,g in ((wd,-.5,.62),(wl,.5,.62),(rk,0,.40)): hit(sat(x,3.),at_pk(x,12.882),g,.05,pan=p); hit(sat(x,3.),at_pk(x,23.770),g*1.05,.10,.05,pan=-p)
hit(sat(wd,2.),at_pk(wd,3.215),.34,.12,pan=-.6); hit(sat(wl,2.),at_pk(wl,3.245),.30,.12,pan=.6)
# ---- the black: earth on the lid, heard from inside
for a,g,(x0,x1) in ((13.17,.30,(1.44,2.1)),(13.50,.20,(4.0,4.5))): e=smp(503672,x0,x1,.004,.2); hit(e,at_pk(e,a),g*.8,B=U); hit(smp(342535,.18,.52,.003,.15),a-.03,g,B=U); hit(smp(569746,.05,1.0,.01,.4,300,None),a+.02,g*.35,B=U); hit(smp(569746,.05,.8,.01,.4,350,5000),a+.02,g*.32,.04)
# ---- 13.74  the eye. nothing but her breath and one drop
hit(br,13.70,.10,.06); hit(smp(462011,3.62,4.2,.02,.2,250,7000),14.92,.0)
for a,g in ((14.02,.20),(15.02,.20),(16.02,.20)): heart(a,g,.8)
dx=smp(625270,0,27.); E=np.array([np.abs(dx[k:k+480]).max() for k in range(0,len(dx)-480,480)]); 
cand=[k for k in range(20,len(E)-30) if E[k]>.10 and E[k-18:k-2].max()<.02+.12*E[k] and E[k+14:k+28].max()<.05+.2*E[k]]; print('isolated drops at',[round(k*.01,2) for k in cand][:12])
k=cand[int(np.argmax([E[c] for c in cand]))]*.01 if cand else 25.4; drop=smp(625270,k-.02,k+.24,.001,.1); hit(drop,at_pk(drop,15.25),.34,.16,.34); hit(drop,at_pk(drop,17.55),.20,.12,.24)
# ---- 16.43  rain
RN=bed(380651,5,60,50,300,9000)*env([(0,0),(14.3,0),(16.35,.20),(16.45,1.),(18.3,.9),(19.05,.55),(19.3,0),(DUR,0)])[:,None]; S+=RN*.024; RS=bed(402595,.2,10.4,.7,700,8000)*env([(0,0),(16.42,0),(16.46,.8),(18.9,.6),(19.1,0),(DUR,0)])[:,None]; S+=RS*.012
hit(th[:int(3.0*SR)]*np.linspace(1,0,int(3.0*SR)),16.44,.30,.05); 
for a,g in ((17.0,.24),(18.06,.24)): heart(a,g)
# ---- 19.2  somebody is walking here from very far away
ST=[(504202,.05,.65),(504340,.05,.65),(504248,.05,.7),(504376,.05,.55)]
for j,a in enumerate((19.42,20.02,20.60,21.16,21.70)):
    q=j/4; x=smp(*ST[j%4],.003,.15,120,1100+q*6500); hit(x,at_pk(x,a),.05+.20*q**1.3,.07+.05*q,.06*(1-q),pan=.28*(-1)**j*(.4+q*.6))
rush(20.1,1.7,.24,140,3000,a=17.4)
for a,g in ((19.3,.20),(20.4,.24),(21.3,.30)): heart(a,g)
# ---- 22.2  iron on stone, once for every word, and the heart runs
HM=[(332163,.90,1.35),(332163,1.76,2.2),(332163,2.62,3.05),(332163,3.46,3.9),(332163,4.30,4.7),(332163,5.12,5.5)]; TN=[(461441,1.18,1.6),(461441,1.90,2.3),(461441,2.60,3.0)]
for w,(a0,n) in enumerate(((22.22,3),(22.76,3),(23.20,4))):
    for k in range(n):
        a=a0+k*(.135 if w<2 else .115)+rng.uniform(-.010,.010); g=(.20+.05*w)*(1. if k==0 else .62); x=smp(*HM[(w*3+k)%6],.001,.12); hit(x,at_pk(x,a),g,g*.35,g*.12,pan=.2*(-1)**k); y=smp(*TN[k%3],.001,.1,900,7000); hit(y,at_pk(y,a),g*.22,g*.10)
for j in range(5): x=smp(569746,.3+j*.7,.3+j*.7+.6,.01,.3,500,None); hit(x,22.3+j*.31,.05,.02,pan=.4*(-1)**j)
dg=smp(565110,8.0,10.6,.4,.05,60,2600); hit(dg[:int(1.5*SR)]*np.linspace(.1,1,int(1.5*SR))**1.5,22.26,.20,.08)
for a,g in ((22.02,.36),(22.50,.42),(22.92,.48),(23.26,.54),(23.54,.60)): heart(a,g)
rv=(sl[:int(1.0*SR)]*np.linspace(1,0,int(1.0*SR)))[::-1]; hit(rv,22.75,.34)          # the shutter's own echo, running backwards into the word
# ---- 23.76  everything stops but the word
sl_=sl[:int(1.0*SR)]*np.linspace(1,0,int(1.0*SR))**1.5; hit(sat(sl_,4.),23.765,.64,.04,.03); hit(sat(cof,2.),at_pk(cof,23.775),.5,.06,.03); hit(th[:int(1.5*SR)]*np.linspace(1,0,int(1.5*SR))**1.6,23.80,.40,.03)
gb2=smp(389996,1.10,1.95,.02,.22,190,None,rate=.94); hit(gb2,24.66,.50,.26,.14)      # he takes the breath
bl=smp(382667,9.55,10.55,.02,.35,140,6500); hit(bl,25.58,.24,.10,.05); hit(ex,25.64,.20,.12,.08)  # and it takes the flame
# ---- the face. wind, and a heart that is in no hurry any more
for a,g in ((26.72,.30),(27.38,.46),(28.62,.30),(30.02,.20)): heart(a,g)

SFX=S+rev(R,HALL)+rev(Wd,VAST); ug=bp(U,None,620); SFX=SFX+ug*1.0+rev(ug,BOX)*.9+bp(U,1200,4200)*.05
# ================= VOICE: closer than before, and truly alone =================
ev=np.sqrt(bp(V**2,None,22).clip(0)); top=np.percentile(ev[ev>1e-4],90); r_=20*np.log10(np.maximum(ev,1e-7)/top); gate=np.interp(r_,[-44,-30,-24],[db(-40),db(-14),1.]); gate=np.maximum(gate,np.roll(gate,-int(.02*SR))); gate=sosfiltfilt(butter(1,18,'low',fs=SR,output='sos'),gate).clip(0,1); Vg=V*gate; Vs=st(Vg)/1.2*1.41*.707; np.save('audh/vg.npy',Vg)
wet=env([(0,.10),(3.5,.10),(4.0,.24),(6.9,.22),(7.0,.05),(9.9,.05),(10.0,.12),(12.7,.16),(12.86,.02),(13.6,.10),(16.4,.10),(16.5,.13),(19.1,.13),(19.2,.26),(22.1,.24),(22.3,.20),(23.6,.26),(23.75,.62),(DUR,.6)])[:,None]; boxw=env([(0,0),(9.9,0),(10.05,.45),(12.6,.85),(12.9,.5),(13.2,0),(DUR,0)])[:,None]
VO=Vs+rev(bp(Vs*wet,300),HALL)+rev(Vs*boxw,BOX)*.9
# his own voice, arriving before he does: reversed tail into two lines only
def pre(c,w,g):
    a,b,o=CL[c]; i=int((a-o)*SR); x=Vg[i:i+int(.45*SR)][::-1]; x=np.pad(x,(0,int(w*SR))); y=rev(st(x),HALL)[::-1]; j=len(y)-int(.45*SR); y=y[:j][-int(w*SR):]; y=y*np.linspace(0,1,len(y))[:,None]**1.6; put(VO,y,a-o-len(y)/SR,g)
pre('G',.55,.42); pre('B',.30,.30)
def lev(x,a,b): q=bp(x.mean(1),300,4000)[int(a*SR):int(b*SR)]; return 20*np.log10(np.sqrt((q**2).mean())+1e-9)
VOX=VO*1.9*env([(0,1),(23.76,1),(23.84,1.38),(24.42,1.38),(24.6,1),(DUR,1)])[:,None]; e=np.sqrt(bp(Vg**2,None,8).clip(0)); duck=sosfiltfilt(butter(1,4,'low',fs=SR,output='sos'),1-.30*np.clip(e/.09,0,1))[:,None]; B_=SFX*1.05
def en(x,f): return np.sqrt(sosfiltfilt(butter(1,f,'low',fs=SR,output='sos'),bp(x.mean(1),300,4000)**2).clip(1e-14))
ve,be=en(VOX,7),en(B_*duck,7); need=8.5; act=np.clip((20*np.log10(ve/ve.max())+30)/8,0,1); cutdb=np.maximum(need-20*np.log10(ve/be),0).clip(0,20)*act
free=np.ones(N)                                                            # the blows themselves are never softened, only what follows them
for a,d in ((3.20,.10),(4.485,.10),(12.87,.10),(23.755,.085)): free*=1-np.interp(t,[a-.02,a,a+d,a+d+.07],[0,1,1,0])
gb=db(-sosfiltfilt(butter(1,9,'low',fs=SR,output='sos'),cutdb).clip(0))**1.; gb=1-(1-gb)*free
for c,(a,b,o) in CL.items(): p,q=a-o+.03,b-o-.1; print(c,'voice/bed before %.1f after %.1f'%(lev(VOX,p,q)-lev(B_*duck,p,q),lev(VOX,p,q)-lev(B_*duck*gb[:,None],p,q)))
hi=bp(B_,240); lo=B_-hi; mix=VOX+hi*(gb[:,None]*duck)+lo*(gb**.5)[:,None]
hole=env([(0,1),(12.965,1),(12.99,.0),(13.11,.0),(13.13,1),(23.695,1),(23.720,.02),(23.750,.0),(23.754,1),(24.40,1),(DUR,1)])[:,None]; mix=mix*(hole*.97+.03)
mix=bp(mix,28)*env([(0,1),(30.1,1),(30.95,0),(DUR,0)])[:,None]
sf.write('audh/premix.wav',mix/np.abs(mix).max()*.9,SR); k_=np.abs(mix).max(); sf.write('audh/bed.wav',(hi*(gb[:,None]*duck)+lo*(gb**.5)[:,None])/k_*.9,SR); sf.write('audh/vox.wav',VOX/k_*.9,SR); print('done',round(k_,2))
