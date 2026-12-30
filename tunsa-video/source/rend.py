import sys; from film import *
sys.path.insert(0,'../v2'); from mark import mark
CD,CZ,CX,ZC,WW=5.4,1.22,.14,1.43,1.80
W0,H0=1440,2560; OW,OH=1080,1920
class Final(Room):
    def __init__(s,d='LF'):
        s.S,s.A,s.G=[rd(f'{d}/{k}1.exr') for k in'SAG']; E0=[rd(f'{d}/{k}0.exr') for k in'SAG']
        x0,x1,y0,y1=int(.442*W0),int(.553*W0),int((1-.338)*H0),int((1-.232)*H0); m=np.zeros((H0,W0),np.float32); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(0,0),3)[...,None]; s.E=[a*(1-m)+b*m for a,b in zip((s.S,s.A,s.G),E0)]
        # the bounce card must not be seen through clear glass
        for ys,xs in ((slice(1540,1889),slice(620,1000)),(slice(1889,1907),slice(833,893)),(slice(1889,1905),slice(685,747))):
            for g_,a_ in ((s.E[2],s.E[1]),(s.G,s.A)): g_[ys,xs]=np.minimum(g_[ys,xs],a_[ys,xs]*.85)
        P=np.load(f'{d}/pos.npy'); q=sil.proj(P); s.mx=((q[...,0]-X0)*PPM-.5).astype(np.float32); s.my=((Z1-q[...,1])*PPM-.5).astype(np.float32); wl=(np.abs(P[...,1])<.022)&(P[...,2]>.09); s.w=cv2.GaussianBlur(wl.astype(np.float32),(3,3),0)
        # split wall / objects at their shared edges so the light of one never bleeds onto the other
        ob=(~wl).astype(np.uint8); K=np.ones((3,3),np.uint8); oi=cv2.erode(ob,K).astype(np.float32); wi=cv2.erode(1-ob,K,iterations=2).astype(np.float32)
        def ext(a,m,sg):
            m3=m if a.ndim==2 else m[...,None]; n=cv2.GaussianBlur(a*m3,(0,0),sg); d=cv2.GaussianBlur(m,(0,0),sg); d=d if a.ndim==2 else d[...,None]; q=n/np.maximum(d,1e-6); return np.where((m3>.5),a,np.where(d>1e-4,q,a)).astype(np.float32)
        s.al=cv2.GaussianBlur(ob.astype(np.float32),(0,0),.85)[...,None]
        s.So=[ext(a,oi,1.1) for a in(s.S,s.E[0])]; s.Sw=[ext(a,wi,1.6) for a in(s.S,s.E[0])]
        s.ox,s.oy=ext(s.mx,oi,1.1),ext(s.my,oi,1.1)
        yy,xx=np.mgrid[0:H0,0:W0].astype(np.float32); s.wx=(((xx+.5)/W0-.5)*WW+CX-X0)*PPM-.5; s.wy=(Z1-(ZC+(H0/2-yy-.5)/W0*WW))*PPM-.5
        yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32); r=np.hypot((xx-OW/2)/OW*1.0,(yy-OH*.52)/OH*1.05); s.vig=(1-.42*ss(r,.34,.80))[...,None].astype(np.float32)
        r=np.random.default_rng(11); s.gr=[cv2.GaussianBlur(r.normal(size=(OH+64,OW+64)).astype(np.float32),(0,0),.75) for _ in range(5)]; s.gr=[g/g.std() for g in s.gr]
        m_=mark().astype(np.float32); s.ma=m_[...,3:]/255; s.mc=m_[...,:3]/255
        r=np.random.default_rng(5); n=150; s.du=np.stack([r.uniform(-1.3,1.7,n),r.uniform(-3.4,-.25,n),r.uniform(.1,2.9,n),r.uniform(.4,1.,n),r.uniform(0,6.28,n),r.uniform(.5,1.4,n)],-1)
        yy,xx=np.mgrid[0:220,0:90].astype(np.float32); from scipy.ndimage import gaussian_filter as gf; s.nz=[gf(np.random.default_rng(k).normal(size=(900,90)).astype(np.float32),(13+7*k,5+3*k),mode='wrap') for k in range(2)]; s.nz=[n/n.std() for n in s.nz]
def cam(P):
    """world -> base image px"""
    k=CD/(CD+P[:,1]); x=(P[:,0]-CX)*k/WW+.5; z=((P[:,2]-CZ)*k-(ZC-CZ))/WW; return x*W0-.5,H0/2-z*W0-.5
def view(t):
    """slow push; final move settles on the emptied glass"""
    z=1+.055*s5(t,-3,E['open'])+.012*t/40+(.32*s5(t,E['end0'],E['end1']))
    f=s5(t,E['end0'],E['end1']); cx=W0*(.5-.002*f); cy=H0*(.50+.02*s5(t,-3,E['open'])+.140*f); hw=W0/2/z; hh=H0/2/z
    return np.clip(cx,hw,W0-hw),np.clip(cy,hh,H0-hh),z
def frame(R,t,k=0,wm=True):
    Wc,cloud,sunset,dawn,op=light(t); T=memory(t); sw=ss(t,E['swap']-.6,E['swap']+.6); base=(R.S,R.A,R.G) if sw<=0 else R.E if sw>=1 else tuple(p_*(1-sw)+q_*sw for p_,q_ in zip((R.S,R.A,R.G),R.E))
    e_=0 if t<E['swap'] else 1; bz=(0,0,0); w=cv2.remap(Wc,R.ox,R.oy,cv2.INTER_LINEAR,borderValue=bz); wt=cv2.remap(Wc*T,R.wx,R.wy,cv2.INTER_LINEAR,borderValue=bz); D_=R.al*R.So[e_]*w+(1-R.al)*R.Sw[e_]*wt
    q=1-sunset; I=cloud*sunset**1.15+dawn*1.12
    c0=np.array([1.,.665,.345]); c1=np.array([1.,.40,.12]); c2=np.array([1.,.80,.56]); sun=(c0*(1-q)+c1*q)*(1-dawn)+c2*dawn; sun=sun*5.3*I
    lit=float((T.mean()*Wc.mean())/.30); gc=np.array([1.,.74,.48])*(1-dawn)+np.array([1.,.82,.62])*dawn; eg=.62*I*lit*(1+.35*dawn)
    ea=1.05*(1-.25*q*(1-dawn))+.35*dawn; sky=np.array([.50,.72,1.])
    x=D_*sun.astype(np.float32)+base[2]*(gc*eg).astype(np.float32)+base[1]*(sky*ea).astype(np.float32)
    # steam from the real glass, cooling as the poem goes on
    st=.30*(1-ss(t,1.,E['person']+1))*(1-ss(t,E['dusk'],E['dark']))
    if st>.004:
        n1=R.nz[0]; n2=R.nz[1]; o1=int(t*62)%900; o2=int(t*41)%900; a=np.roll(n1,-o1,0)[:220]; b=np.roll(n2,-o2,0)[:220]; yy=np.linspace(1,0,220)[:,None]; xx=np.arange(90)[None]; cxs=45+(b[:,45:46]*6+a[:,40:41]*2)*yy; wd=5+15*yy; g=np.exp(-((xx-cxs)/wd)**2)*np.clip(.55+.5*a+.4*b,0,None)*(1-yy)**1.1*np.clip(yy*9,0,1); g=cv2.GaussianBlur(g.astype(np.float32),(0,0),1.6)
        px,py=cam(np.array([[.135,-.66,.70+.118]])); x0,y0=int(px[0])-45,int(py[0])-214; x[y0:y0+220,x0:x0+90]+=(g*st*.55)[...,None]*(sun*w[y0+110,x0+45].mean()*.16+.02).astype(np.float32)
    # dust in the beam
    u=R.du; wa=.25+.75*(1-ss(t,E['person'],E['dusk']))+.9*ss(t,E['open'],E['open']+.5); ph=u[:,4]; P=np.stack([u[:,0]+.05*np.sin(t*.35*u[:,5]+ph)+.020*t*u[:,5]*.6,u[:,1]+.03*np.cos(t*.3+ph),u[:,2]+.045*np.sin(t*.27*u[:,5]+ph*2)-.006*t],-1); P[:,0]=(P[:,0]+1.3)%3.0-1.3; px,py=cam(P); qq=sil.proj(P); 
    wx,wy=((qq[:,0]-X0)*PPM).astype(int),((Z1-qq[:,1])*PPM).astype(int)
    for i in range(len(P)):
        if not(0<=wx[i]<CW and 0<=wy[i]<CH_ and 8<px[i]<W0-9 and 8<py[i]<H0-9): continue
        L=Wc[wy[i],wx[i]]; e=L.mean()*I
        if e<.02: continue
        r=.8+1.5*abs(P[i,1]+.62)/2.8; X,Y=int(px[i]),int(py[i]); yy,xx=np.mgrid[-7:8,-7:8]; g=np.exp(-((xx-(px[i]-X))**2+(yy-(py[i]-Y))**2)/(2*r*r))*u[i,3]*(.6+.4*np.sin(t*1.7*u[i,5]+ph[i]))**2*.42/r**1.2; x[Y-7:Y+8,X-7:X+8]+=(g[...,None]*L*np.array([1.,.78,.5])*I).astype(np.float32)
    # camera
    cx,cy,z=view(t); s_=OW*z/W0; M=np.float32([[s_,0,OW/2-cx*s_],[0,s_,OH/2-cy*s_]]); 
    y=cv2.warpAffine(cv2.GaussianBlur(x,(0,0),.35/s_) if s_<.95 else x,M,(OW,OH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); y=np.maximum(y,0)
    # lens: soft bloom + faint warm halation
    sm=cv2.resize(y,(OW//4,OH//4),interpolation=cv2.INTER_AREA); hi=np.maximum(sm-.9,0); b1=cv2.resize(cv2.GaussianBlur(hi,(0,0),5),(OW,OH)); b2=cv2.resize(cv2.GaussianBlur(sm,(0,0),26),(OW,OH)); y=y+b1*np.array([.13,.06,.03],np.float32)+b2*.035
    y=tosrgb(tone(y*R.vig*.98)); 
    lum=y.mean(-1,keepdims=True); g=R.gr[k%5]; ox,oy=(k*37)%64,(k*23)%64; y=y+g[oy:oy+OH,ox:ox+OW,None]*(.0085+.0035*np.clip(1-lum*1.6,0,1))
    y=y+np.array([.004,.006,.010])*(1-lum)
    if wm: y=y*(1-R.ma)+R.mc[...,::-1]*R.ma
    return np.clip(y,0,1)
if __name__=='__main__':
    cv2.setNumThreads(1)
    R=Final(); import time; o=[]
    for t in map(float,sys.argv[2:]):
        a=time.time(); f=frame(R,t,int(t*30)); print(t,round(time.time()-a,2),flush=True); o.append((f[...,::-1]*255+.5).astype(np.uint8)); cv2.imwrite(f'{sys.argv[1]}_{t:.2f}.png',o[-1])
    if len(o)>1: cv2.imwrite(f'{sys.argv[1]}.png',np.hstack([cv2.resize(a,(540,960),interpolation=3) for a in o[:4]]) if len(o)<=4 else np.vstack([np.hstack([cv2.resize(a,(432,768),interpolation=3) for a in (o+[o[0]*0]*5)[i:i+5]]) for i in range(0,len(o),5)]))
