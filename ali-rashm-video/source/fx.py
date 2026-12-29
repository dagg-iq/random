"""type that belongs to the scene: carved in marble, poured in water, burning; plus drifting dust"""
from eng import *
@functools.lru_cache(4)
def fbm(seed=1,n=512,base=6):
    r=np.random.default_rng(seed); o=np.zeros((n,n),F4); a=1.; tot=0
    for k in range(5):
        c=base*2**k
        if c>n//2: break
        g=r.random((c,c)).astype(F4); g=np.pad(g,2,mode='wrap'); s=n//1; z=n/c; big=cv2.resize(g,(int((c+4)*z),int((c+4)*z)),interpolation=cv2.INTER_CUBIC); q=int(2*z); o+=a*big[q:q+n,q:q+n]; tot+=a; a*=.5
    o/=tot; return ((o-o.min())/(o.max()-o.min())).astype(F4)
def nz(x,y,seed=1): return cv2.remap(fbm(seed),np.mod(x,511).astype(F4),np.mod(y,511).astype(F4),1)
RAMP=[(0,'000000'),(.18,'3a0600'),(.4,'c42200'),(.62,'ff6a10'),(.82,'ffc060'),(1,'fff6e0')]
def ramp(v,st=RAMP):
    p=[s[0] for s in st]; C=np.array([hx(s[1]) for s in st]); xs=np.linspace(0,1,512); T=np.stack([np.interp(xs,p,C[:,i]) for i in range(3)],1).astype(F4)
    return cv2.remap(T[None],(np.clip(v,0,1)*511).astype(F4),np.zeros_like(v,F4),1)
# ------------------------------------------------ fire
def burn(img,m,t,k=1.,a=1.,x0=140,x1=940,y0=0,y1=1920):
    """m = full-frame word mask. flames are torn off the letters themselves and climb"""
    if a<=.01: return img
    ys,xs=np.where(m>.2)
    if len(ys)==0: return img
    y0=max(0,ys.min()-330); y1=min(H,ys.max()+110); x0=max(0,xs.min()-110); x1=min(W,xs.max()+110)
    M=m[y0:y1,x0:x1]; x,y=X[y0:y1,x0:x1],Y[y0:y1,x0:x1]; F=np.zeros_like(M); N=16
    if k>.02:
        nb=nz(x*1.5,y*1.1+t*900,2); src=np.clip(blur(M,2.2)*1.5,0,1)*ss(.30,.62,nb)
        for i in range(1,N+1):
            up=i*4.6*k; w=(nz(x*1.3,y*1.3+t*620,3)-.5)*i*3.6; F=np.maximum(F,cv2.remap(src,(x-x0+w).astype(F4),(y-y0+up).astype(F4),1)*(1-i/(N+1))**1.25)
        F=blur(F,1.6)*1.15*ss(.18,.55,nz(x*1.2,y*.75+t*760,4)+.12)
    o=img[y0:y1,x0:x1]
    # air shimmers over the heat
    hz_=blur(cv2.warpAffine(M,np.array([[1,0,0],[0,1,-70]],F4),(M.shape[1],M.shape[0])),40)*k*22; dx=(nz(x*1.1,y*1.1+t*700,5)-.5)*hz_; o=cv2.remap(o,(x-x0+dx).astype(F4),(y-y0+dx*.6).astype(F4),1,borderMode=cv2.BORDER_REPLICATE)
    halo=(blur(M,8)*.7+blur(M,28)*1.0)[...,None]*hx('ff3408'); o=screen(o,halo*a*(.55+.6*k)); o=screen(o,ramp(F*.62)*a*.8)
    hot=.52+.48*k; tex=nz(x*1.7,y*1.7+t*160,6); v=np.clip(.86+.10*k+(tex-.5)*(.62-.2*k),.66,1); core=ramp(v); K=(M*a)[...,None]; o=o*(1-K)+core*K
    out=img.copy(); fe=np.minimum(np.minimum(x-x0,x1-1-x),np.minimum(y-y0,y1-1-y)); fe=np.clip(fe/40,0,1)[...,None]; out[y0:y1,x0:x1]=out[y0:y1,x0:x1]*(1-fe)+o*fe; return out
def embers(img,t,t0,box,n=46,seed=1,col='ff8a30',up=230,life=1.3,spread=60,rate=1.2,size=1.7):
    """sparks: position is a pure function of time"""
    r=np.random.default_rng(seed); q=t-t0
    if q<=0: return img
    L=np.zeros((H,W),F4)
    for i in range(n):
        b=r.random()*rate; lf=life*(.5+.7*r.random()); px,py=r.uniform(box[0],box[2]),r.uniform(box[1],box[3]); vx,vy=r.normal(0,spread),-up*(.5+.8*r.random()); ph=r.random()*6; sz=size*(.6+.8*r.random()); s=q-b
        if not 0<s<lf: continue
        f=lambda s:(px+vx*s+18*np.sin(s*7+ph)*s,py+vy*s*(1-.25*s)); a=min(1,s*12)*(1-s/lf)**1.2*(.7+.3*np.sin(s*40+ph)); p0,p1=f(s),f(max(0,s-.03)); cv2.line(L,tuple(int(v*8) for v in p0),tuple(int(v*8) for v in p1),float(a),max(1,int(round(sz))),cv2.LINE_AA,3)
    return screen(img,(L*1.3)[...,None]*hx('ffd9a0')+(blur(L,5)*3.2)[...,None]*hx(col))
def sparks(img,t,t0,cx,cy,n=60,seed=2,v=1500,life=.42,col='ffb060'):
    r=np.random.default_rng(seed); q=t-t0
    if not 0<=q<life*1.4: return img
    L=np.zeros((H,W),F4)
    for i in range(n):
        th=r.uniform(0,2*np.pi); sp=v*r.random()**1.7+80; lf=life*(.4+r.random()); 
        if q>lf: continue
        f=lambda s:(cx+np.cos(th)*sp*(1-np.exp(-s*5))/5,cy+np.sin(th)*sp*.75*(1-np.exp(-s*5))/5+420*s*s); p0,p1=f(q),f(max(0,q-.028)); cv2.line(L,tuple(int(z*8) for z in p0),tuple(int(z*8) for z in p1),float((1-q/lf)),1+int(r.random()>.7),cv2.LINE_AA,3)
    return screen(img,(L*1.4)[...,None]*hx('fff0d0')+(blur(L,5)*3.)[...,None]*hx(col))
_du=np.random.default_rng(11).random((260,4)).astype(F4)
def dust3d(img,p,t,amt=1.,col='ffd9b0',D0=.6,D1=3.2):
    """motes hanging in the room: real perspective, so moving forward reads as moving forward"""
    L=np.zeros((H,W),F4); B=np.zeros((H,W),F4)
    for a,b,c,e in _du:
        D=D0+(D1-D0)*c; z=D-p
        if z<.06: continue
        x=((a-.5)*2.4+.02*np.sin(t*1.3+e*9))/z; y=((b-.5)*4.0+.03*np.sin(t*.9+e*17)+.02*t)/z; px,py=W/2+x*W*.5,H/2+y*W*.5
        if not(-20<px<W+20 and -20<py<H+20): continue
        r_=min(16,(.0022+.0022*e)*W/z*.55); far=np.exp(-max(0,z-.5)*.9); 
        if r_>4: cv2.circle(B,(int(px),int(py)),int(r_),float(.16*far),-1,cv2.LINE_AA)
        else: cv2.circle(L,(int(px*8),int(py*8)),int(max(.8,r_)*8),float(.55*far),-1,cv2.LINE_AA,3)
    return screen(img,(L+blur(B,2.5))[...,None]*hx(col)*amt)
# ------------------------------------------------ water on skin
def curve(x): u=(x-930)/330.; return 1352-34*u*u+34*u*(u<9)       # follows the lower lid
WATER=[("خـــاف",16.51,1178,0,190),("بجفـــن",16.85,922,0,250),("گبـــري",17.19,632,0,248),("دمـــوع",17.53,850,1610,370),("ما تلگـــه",17.95,850,1800,430)]
@functools.lru_cache(1)
def water_pl():
    """per word: rounded height of the liquid in plate space (x 350..1450, y 1150..2050), 1.5x"""
    S=1.5; x0,y0,w,h=350,1150,1100,900; out=[]; gy,gx=np.mgrid[0:int(h*S),0:int(w*S)].astype(F4); px=gx/S+x0; py=gy/S+y0
    for s,t0,cx,cy,wd in WATER:
        m=tx(s,'mi',int(wd*S)); M=np.zeros((int(h*S),int(w*S)),F4); hh,ww=m.shape; Y0=int(((cy or 1352)-y0)*S-hh/2); X0=int((cx-x0)*S-ww/2); xa,xb=max(0,X0),min(M.shape[1],X0+ww); M[Y0:Y0+hh,xa:xb]=m[:,xa-X0:xb-X0]
        sh=(curve(px)-1352) if not cy else -.05*(px-cx)
        M=cv2.remap(M,gx,gy-(sh*S).astype(F4),1); M=ss(.34,.62,blur(M,2.6)); out.append(M)
    return out,(S,x0,y0)
def pour(M,p,seed=1):
    """droplets gather into letters. p 0..1"""
    if p>=1: f=M
    else:
        h,w=M.shape; yy,xx=np.mgrid[0:h,0:w].astype(F4); n=nz(xx*1.9,yy*1.9,20+seed); f=ss(0,.16,blur(M,2.)*(.2+.95*p+.0)-(1-p)*(.28+.75*n))
    b=(f>.5).astype('u1'); d=cv2.distanceTransform(b,cv2.DIST_L2,5); R=11.; q=np.clip(d/R,0,1); return blur(np.sqrt(np.clip(1-(1-q)**2,0,1)).astype(F4),1.3)
def wet(g,h,amt=1.,warm=.0):
    """light through a bead of water: lens, dark rim, hard highlight, bright caustic, contact shadow"""
    hs=blur(h.astype(F4),1.1); g=g.astype(F4); gx_=cv2.Sobel(hs,cv2.CV_32F,1,0,ksize=3)/8; gy_=cv2.Sobel(hs,cv2.CV_32F,0,1,ksize=3)/8; nx,ny=-gx_*9,-gy_*9; nl=np.sqrt(nx*nx+ny*ny+1); nx/=nl; ny/=nl; nz_=1/nl; a=np.clip(hs*2.2,0,1)[...,None]*amt
    sh=np.clip(blur(cv2.warpAffine(hs,np.array([[1,0,5],[0,1,8]],F4),(W,H)),4)-hs*.7,0,1); g=g*(1-.62*sh*amt)[...,None]
    r=cv2.remap(blur(g,1.2),(X-nx*30).astype(F4),(Y-ny*30).astype(F4),1,borderMode=cv2.BORDER_REPLICATE)
    lx,ly,lz=-.52,-.66,.54; dif=nx*lx+ny*ly; r=r*(1.12-.55*np.clip(1-nz_,0,1)*1.3+.0*dif)[...,None]; r=r*(1-.38*np.clip(dif,0,1))[...,None]+(np.clip(-dif,0,1)**1.3*.80)[...,None]
    hxv=np.array([lx,ly,lz+1]); hxv/=np.linalg.norm(hxv); sp=np.clip(nx*hxv[0]+ny*hxv[1]+nz_*hxv[2],0,1); s=np.clip(sp**60*1.5,0,1.5); r=r*1.25+s[...,None]+.24
    if warm: r=screen(np.clip(r,0,1),(hs*warm)[...,None]*hx('ff4a20')); 
    o=g*(1-a)+r*a; return screen(np.clip(o,0,1),(blur((s*a[...,0]).astype(F4),9)*.8)[...,None])
# ------------------------------------------------ carved in marble
CX0,CV0,CS=552,640,4.          # face origin in plate px, texture scale
CARVE=[("تدليـــك",22.26,800),("بمكانـي",22.80,985),("حـــرورة",23.30,1170)]
@functools.lru_cache(1)
def carve_tex():
    """depth + normals of a chisel cut, 4x plate"""
    w,h=int(300*CS),int(700*CS); D=np.zeros((h,w),F4); ID=np.zeros((h,w),F4); yy,xx=np.mgrid[0:h,0:w].astype(F4)
    for i,(s,t0,v) in enumerate(CARVE):
        m=tx(s,'mi',1220); m=cv2.resize(m,(int(m.shape[1]*.83),m.shape[0]),interpolation=cv2.INTER_AREA); ys,xs=np.where(m>.3); m=m[ys.min()-6:ys.max()+6,xs.min()-6:xs.max()+6]; hh,ww=m.shape; k=min(1,238*CS/ww,165*CS/hh); m=cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); hh,ww=m.shape
        y0=int((v-CV0)*CS-hh/2); x0=int(149*CS-ww/2); M=np.zeros((h,w),F4); M[y0:y0+hh,x0:x0+ww]=m; n=nz(xx*.9,yy*.9,31)-.5; M=(blur(M,5.)+n*.14>.27).astype('u1')      # the edge chips a little
        d=cv2.distanceTransform(M,cv2.DIST_L2,5); D=np.maximum(D,np.minimum(d,52)); y_=(yy>y0-40)&(yy<y0+hh+40); ID[y_]=i+1
    D=blur(D+(nz(xx*2.4,yy*2.4,32)-.5)*5*(D>2),1.6); z=-D*1.25; nx=-cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3)/8; ny=-cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)/8
    # shadow the lip throws into the cut (light from upper left)
    Sh=np.zeros_like(D)
    for s in range(3,60,4): q=cv2.warpAffine(z,np.array([[1,0,.72*s],[0,1,.62*s]],F4),(w,h),borderValue=0); Sh=np.maximum(Sh,np.clip((q-z-s*.95)/9,0,1))
    return np.dstack([D/52.,nx,ny]).astype(F4),blur(Sh,2.5),ID
def face_uv(u,v):
    """plate px -> texture px on the lit face, following its own perspective"""
    ul=555.5+.004*(v-625); ur=846+.008*(v-617); U=(u-ul)/(ur-ul); V=v-(1-U)*8*(1200-v)/580; return (U*292*CS).astype(F4),((V-CV0)*CS).astype(F4)
def carve(g,u,v,t,heat=0.,sweep=0.):
    T,Sh,ID=carve_tex(); tu,tv=face_uv(u,v); du=float(np.abs(tu[960,541]-tu[960,540])); s=lambda A,f=1:cv2.remap(A,tu,tv,f,borderValue=0); T_=T if du<1.6 else blur(T,du*.33); q=s(T_); d,nx,ny=q[...,0],q[...,1],q[...,2]; sh=s(Sh); W_=292*CS
    rv=np.zeros((H,W),F4); idf=s(ID,0)
    for i,(_,t0,vv) in enumerate(CARVE):
        p=eio(t0-(.10 if i<2 else .16),t0+(.34 if i<2 else .16),t,1.6); e=(W_-tu)/W_; n=(nz(tu*.35,tv*.35,33)-.5)*.16; rv+=(np.abs(idf-(i+1))<.4)*np.clip((p*1.25-e+n)/.10,0,1)*(p>0)
    d=d*rv; nx=nx*rv; ny=ny*rv; L=np.array([-.62+.5*sweep,-.52,.58]); L/=np.linalg.norm(L); nl=np.sqrt(nx*nx+ny*ny+1); lam=np.clip((nx*L[0]+ny*L[1]+L[2])/nl,0,2)/L[2]; k=np.clip(d*7,0,1)
    S=1+k*(np.clip(lam,.10,1.75)*(1-.62*sh)*(1-.34*d)-1); 
    lipd=np.clip(blur(d,3.2)*5,0,1)*(1-k); g=g*(1-.16*lipd)[...,None]; g=g*S[...,None]                                       # bruised stone around the cut
    if heat>0:
        n=nz(tu*.55,tv*.55-t*260,34); e=np.clip((d*1.35+.12)*(.55+.75*n),0,1)*k; hw=np.zeros_like(d)
        for i,(_,t0,vv) in enumerate(CARVE): hw+=(np.abs(idf-(i+1))<.4)*float(np.clip(ss(23.30-.02,23.52,t) if i==2 else ss(23.42+.08*(1-i),23.66+.05*(1-i),t),0,1))
        E=e*hw*heat; g=screen(g,ramp(E*1.35)); al=lum(g)[...,None]; sp=(blur(E,10)*1.4+blur(E,38)*2.6)[...,None]; g=screen(g,np.clip(sp*(al*1.6+.18),0,1)*hx('ff6a1e')); g=screen(g,(blur(E,75)*.9)[...,None]*hx('ff5210'))
    return g
def chips(img,t,c,t0,v,seed):
    """marble crumbs and powder from the chisel"""
    q=t-t0+.08
    if not 0<q<1.2: return img
    r=np.random.default_rng(seed); L=np.zeros((H,W),F4); P_=np.zeros((H,W),F4)
    for i in range(70):
        b=r.random()*.36; s=q-b; x=846-290*(b/.36)*.95-10+r.normal(0,8); y=v+r.normal(0,34); vx,vy=r.normal(-25,60),r.normal(-60,60); sz=r.random(); lf=.35+.5*r.random()
        if not 0<s<lf: continue
        f=lambda s:c.fwd(x+vx*s,y+vy*s+620*s*s,.45); a=1-s/lf; p0,p1=f(s),f(max(0,s-.02)); cv2.line(L,tuple(int(z*8) for z in p0),tuple(int(z*8) for z in p1),float(a*(.4+.6*sz)),1+int(sz*2.6),cv2.LINE_AA,3)
        if i%3==0: cx,cy=c.fwd(x+vx*s*.4,y+60*s,.45); cv2.circle(P_,(int(cx),int(cy)),int(16+70*s),float(.10*a),-1,cv2.LINE_AA)
    return screen(img,(L*.75+blur(P_,14)*.9)[...,None]*hx('dfeeea'))
