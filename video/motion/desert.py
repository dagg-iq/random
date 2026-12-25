"""المشهد 3 (29.6–56): صحراء ثلاثية الأبعاد محسوبة، ليل يمضي بنجومه، والبيتان بالنستعليق على إلقاء شوشة، ثم الفجر."""
from core import *
def init(s): pass
N=2048
@functools.lru_cache(1)
def terrain():
    y,x=np.mgrid[0:N,0:N].astype(f32)/N*2*np.pi;q=lambda a,b,p:np.sin(a*x+b*y+p)
    wx=.55*q(1,2,.3)+.35*q(3,-1,1.1)+.22*q(2,5,2.)+.10*q(7,3,.4);h=np.zeros((N,N),f32)
    for f,g,A,p in((5,1,1.,.2),(9,-2,.42,1.7),(3,2,.8,3.),(17,3,.12,.9)):
        u=((f*x+g*y+wx*(2.2+f*.14)+p)/(2*np.pi))%1;c=.70;v=np.where(u<c,(u/c)**1.45,((1-u)/(1-c))**1.05);h+=A*v*(.55+.45*q(1,-1,p)*q(2,1,p*2))
    h=cv2.GaussianBlur(np.pad(h,8,'wrap'),(0,0),1.3)[8:-8,8:-8];h=(h-h.min())/(h.max()-h.min())*150
    e=5.;gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*e);gy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*e);r=np.random.default_rng(2).normal(size=(N,N)).astype(f32);rp=np.sin((y*150+wx*22+x*20))*.05+.05*cv2.GaussianBlur(r,(0,0),1.)
    return h.astype(f32),(gx+rp).astype(f32),gy.astype(f32)
E_=5.                                                    # وحدة العالم لكل خلية
def samp(m,x,z): return cv2.remap(m,(x/E_%N).astype(f32),(z/E_%N).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
DZ=np.concatenate([np.geomspace(14,900,430),np.geomspace(905,7000,330)]).astype(f32)
def land(cx,cz,cy,pitch,sun,scol,sky,haze,w=960,hh=1080):   # مسح مسافات: ارتفاع كل عمود على كل مسافة
    h,gx,gy=terrain();X=(np.arange(w,dtype=f32)-w/2)*2/1500;d=DZ[:,None];px=cx+X[None]*d;pz=np.broadcast_to(cz+d,px.shape);A=samp(h,px,pz)
    sy=pitch-(A-cy)/d*1500;top=np.minimum.accumulate(sy,0);rows=np.arange(hh,dtype=f32);idx=np.empty((hh,w),np.int32)
    for c in range(w): idx[:,c]=np.searchsorted(-top[:,c],-rows,side='left')
    hit=idx<len(DZ);I=np.minimum(idx,len(DZ)-1);cc=np.arange(w)[None];dep=DZ[I];Pz=pz[I,cc];Px=px[I,cc]
    a=samp(gx,Px,Pz);b=samp(gy,Px,Pz);n=1/np.sqrt(1+a*a+b*b);lam=cl((-a*sun[0]-b*sun[2]+sun[1])*n);rim=cl(1-(dep/900))*0
    base=(.10+1.25*lam**1.25)[...,None]*scol;f=(1-np.exp(-(dep/2600)**1.25))[...,None];col=base*(1-f)+haze*f
    return cv2.resize(np.where(hit[...,None],col,0).astype(f32),(W,H),interpolation=cv2.INTER_LINEAR),cv2.resize(hit.astype(f32),(W,H),interpolation=cv2.INTER_LINEAR),sy
@functools.lru_cache(1)
def stars(): r=np.random.default_rng(4);n=1500;return 2300*np.sqrt(r.random(n)),r.random(n)*2*np.pi,r.random(n)**5*.95+.10,r.random(n)
def sky(t,dawn):
    y=GY/H;n0=f32([.012,.018,.045]);n1=f32([.085,.110,.190]);d0=f32([.13,.17,.29]);d1=f32([1.0,.56,.26]);u=cl(y/.66)[...,None]
    a=(n0*(1-u)+n1*u**2)*(1-dawn)+(d0*(1-u**2.2)+d1*u**2.2)*dawn
    R,T,B_,c=stars();sp=ss(t,42.6,45.0)*(1-.6*ss(t,48,51));ph=.012*(t-29)+.42*ss(t,42.8,48.2);tr=.004+.17*sp;L=np.zeros((H,W),f32);cx,cy=W*.36,H*.16
    for r,th,b,k in zip(R,T,B_,c):
        s=np.linspace(th+ph-tr,th+ph,max(2,int(2+r*tr/40)));P=np.stack([cx+r*np.cos(s),cy+r*np.sin(s)],1)
        if P[:,0].max()<0 or P[:,0].min()>W or P[:,1].min()>H*.7 or P[:,1].max()<0: continue
        tw=1 if sp>.3 else .75+.25*np.sin(t*5*(k+.4)+k*50);cv2.polylines(L,[np.int32(P*8)],False,float(b*tw*(1-.25*sp)),1 if b<.6 else 2,cv2.LINE_AA,3)
    L=L+cv2.GaussianBlur(L,(0,0),2.2)*1.3
    mw=cl(noise(12)*1.5-.55)*np.exp(-((GY-H*.10-GX*.18)/190)**2);a=a+((L*1.15+mw*.05)*(1-dawn)**1.5*(1-y**3*.8))[...,None]*f32([.86,.92,1.])
    return a
def moon(a,t,dawn):
    x,y,r=W*(.075+.001*(t-30)),H*(.20+.004*(t-30)),46;d=np.sqrt((GX-x)**2+(GY-y)**2);m=cl((r-d)/2)*(1-cl((r*.98-np.sqrt((GX-x+17)**2+(GY-y-6)**2))/3)*.93)
    return a+((m*.95+.16*np.exp(-d/95)+.07*np.exp(-d/330))*(1-dawn))[...,None]*f32([.92,.94,1.])
def path(t): u=t-29.6;return 640+u*3.,900+u*17.,0
L_=[  # سطر: نص، قياس، ص، زمن نهاية، [(كلمة، يبدأ، ينتهي)]
 ('فيا صاحِبَيْ رَحلي',165,.20,36.88,[('فيا',31.05,31.7),('صاحِبَيْ',31.75,32.1),('رَحلي',32.12,33.2)]),
 ('دنا الموتُ فانزِلا',165,.47,36.88,[('دنا',34.1,34.42),('الموتُ',34.5,35.35),('فانزِلا',36.08,36.9)]),
 ('برابيةٍ إنّي مُقيمٌ لَياليا',185,.34,42.2,[('برابيةٍ',37.02,38.4),('إنّي',38.98,39.3),('مُقيمٌ',39.35,39.95),('لَياليا',40.0,41.9)]),
 ('أَقيما عليَّ اليومَ',205,.22,47.9,[('أَقيما',42.92,43.55),('عليَّ',43.6,44.1),('اليومَ',44.12,45.1)]),
 ('أو بعضَ ليلةٍ',205,.545,47.9,[('أو',45.72,46.0),('بعضَ',46.02,46.8),('ليلةٍ',46.85,48.0)]),
 ('ولا تُعجِلاني',180,.22,54.4,[('ولا',48.6,48.95),('تُعجِلاني',48.98,50.8)]),
 ('قد تَبيَّنَ شانِيا',180,.49,54.4,[('قد',51.36,51.6),('تَبيَّنَ',51.74,52.85),('شانِيا',53.12,54.3)])]
def verse(a,t):
    for s,size,y,t1,ws in L_:
        if not ws[0][1]-.1<=t<t1+(.6 if t1<37 else 1.15): continue
        f=font('n',size);tot=f.getlength(s,**KW);x0=W/2+tot/2;p=x0+60;done=''
        for w,b,e in ws:                                    # القلم يتحرك من اليمين مع نطق كل كلمة
            l0=f.getlength(done,**KW) if done else 0;done=(done+' '+w).strip();l1=f.getlength(done,**KW);u=min(1,max(0,(t-b+.05)/(e-b)));u=1-(1-u)**1.7
            if t>=b-.05: p=x0-l0-(l1-l0)*u-(70 if u>=1 and w==ws[-1][0] else 10)
        m=place(word(s,'n',size),W/2,H*y,1+.0025*(t-ws[0][1]));r=cl((GX-p)/85);r=r*r*(3-2*r);m=m*r
        ink=np.exp(-((GX-p-40)/60)**2)*m*(t<ws[-1][2]);sh=cv2.GaussianBlur(m,(0,0),7);q=max(0,(t-t1)/(.5 if t1<37 else 1.05))
        rgb=pre(np.broadcast_to(f32([1.,.95,.84]),(H,W,3))+(ink*.9)[...,None]*AMB,m)
        if q>0: rgb,ed=sand(rgb,min(1,q),dx=760,dy=-170,seed=21);sh=sh*max(0,1-1.6*q)
        a=a*(1-.55*sh)[...,None];a=blendp(a,rgb);a=a+(glow(rgb[...,3],34)*.20+ink*.5)[...,None]*AMB
        if q>0: a=a+(ed*m)[...,None]*AMB*.6
    return a
def back(t,verses=True):
    dawn=ss(t,51.5,57.0);cx,cz,_=path(t);h,_,_=terrain();hx=lambda z:float(samp(h,f32([[cx]]),f32([[z]]))[0,0]);cy=np.mean([hx(cz+k*22) for k in range(-6,9)])+52+5*np.sin(t*.25);cy=max(cy,hx(cz)+24,hx(cz+25)+22)
    s=sky(t,dawn);s=moon(s,t,dawn);sun=np.array([.80*(1-dawn)-.35*dawn,.28*(1-dawn)+.22*dawn,.30*(1-dawn)-.75*dawn]);sun=sun/np.linalg.norm(sun)
    sc=f32([.58,.70,1.02])*(1-dawn)+f32([1.0,.58,.32])*dawn*.95;hz=f32([.085,.110,.190])*(1-dawn)+f32([.92,.52,.27])*dawn;pit=H*.70
    if dawn>0:                                             # قرص الشمس وراء الكثبان
        x,y=W*(.5-.17*ss(t,55.3,58.2)),pit+30-150*ss(t,53.6,59.5);d=np.sqrt((GX-x)**2+(GY-y)**2);s=s+((cl((92-d)/3)*.95+.55*np.exp(-d/170)+.22*np.exp(-d/560))*dawn)[...,None]*f32([1.,.74,.42])
    L,m,sy=land(cx,cz,cy,pit,sun,sc,s,hz);a=s*(1-m[...,None])+L
    # رمح مغروس على مرتفع: قبر المسافر
    gx,gz=cx*0+640+26.*3.+175,900+26*17.+520;d=gz-cz
    if d>40:
        X=W/2+(gx-cx)/d*1500;gh=float(samp(h,f32([[gx]]),f32([[gz]]))[0,0]);Y=pit-(gh-cy)/d*1500;l=1500/d*62;tp=(X+l*.10,Y-l)
        k=np.zeros((H,W),f32);P=lambda *q:np.int32(np.array(q)*8);cv2.line(k,tuple(P(X,Y+4)),tuple(P(*tp)),1.,max(2,int(l*.022)),cv2.LINE_AA,3)
        cv2.fillPoly(k,[P([tp[0]-l*.025,tp[1]],[tp[0]+l*.018,tp[1]-l*.15],[tp[0]+l*.035,tp[1]+l*.01])],1.,cv2.LINE_AA,3)
        w=[(tp[0]+l*(.0+.40*j/14),tp[1]+l*(.14+.05*np.sin(t*4.2-j*.55)*(j/14)+.03*j/14)) for j in range(15)];b=[(tp[0]-l*.03+l*.40*j/14,tp[1]+l*(.31+.06*np.sin(t*4.2-j*.55-.4)*(j/14)-.05*j/14)) for j in range(15)];cv2.fillPoly(k,[P(*(w+b[::-1]))],1.,cv2.LINE_AA,3)
        a=a*(1-.93*k[...,None])
    o=(t*430);n=noise(31);n=np.hstack([n,n[:,::-1]]);dr=np.stack([np.roll(n,(int(o*v),int(j*200)),(1,0))[:,:W] for j,v in((0,1.),(1,1.6))]).prod(0);w=np.exp(-((GY-pit-150)/170)**2)*cl(dr*2.2-.75);a=a*(1-.16*w[...,None])+(w*.16)[...,None]*(hz*1.5+sc*.18)   # رمل سافٍ
    return a,dawn
def scene(t):
    a,d=back(t);a=a*ss(t,29.6,31.4)
    if t<30.9+3.4:
        e=ss(t,33.3,33.95);w=word('مالك بن الريب','n',92);v=word('وهو يحتضر','m',50)
        for q,y,t0,c in((w,.80,29.75,BONE),(v,.905,30.2,f32([.72,.72,.76]))): u=ss(t,t0,t0+.7);a=over(a,place(q,W/2,H*y,1,0,10*(1-u)),c,u*(1-e))
    a=verse(a,t);return a*(1-ss(t,55.55,55.95)*0),dict(ab=1.,bloom=.35)
