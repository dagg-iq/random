import cv2,numpy as np,math
from sf import txt,noise,F as FONTS
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS,DUR=1080,1920,30,35.5
S0=[0,2.80,5.25,8.62,9.32,10.47,13.0,13.30,16.25,19.78,23.0,25.95,28.86,DUR]
A3=lambda *c:np.array(c,'f4')
ss=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(max((t-a)/(b-a),0.),1.))
eo=lambda t,a,b,p=3:1-(1-min(max((t-a)/(b-a),0.),1.))**p
ei=lambda t,a,b,p=3:min(max((t-a)/(b-a),0.),1.)**p
def kf(t,*k):
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<=b: return x+(y-x)*ss(t,a,b)
    return k[-1][1]
def wob(t,s,a,f=.35): return a*(math.sin(t*f*6.28+s)+.5*math.sin(t*f*2.37*6.28+s*2.1)+.22*math.sin(t*f*5.1*6.28+s*3.7))
load=lambda n:(cv2.imread(f'pl/{n}.png').astype('f4')/255)
def ldepth(n,b=5):
    d=(cv2.imread(f'pl/{n}_d.png',-1)/65535.).astype('f4'); h,w=d.shape; d=cv2.resize(d,(w//4,h//4),interpolation=cv2.INTER_AREA); return cv2.GaussianBlur(cv2.dilate(d,np.ones((3,3),'u1')),(0,0),b/4)
GY,GX=np.mgrid[0:H:4,0:W:4].astype('f4'); GX=GX+1.5; GY=GY+1.5
def vmap(D,c0,s,dz=0,tx=0,ty=0,rot=0,d0=.3):
    """camera over a photograph with depth: where in the picture does every screen pixel look"""
    c0=(float(c0[0]),float(c0[1])); s=float(s); dz=float(dz); c,n=math.cos(-rot),math.sin(-rot); qx,qy=GX-W/2,GY-H/2; qx,qy=c*qx-n*qy,n*qx+c*qy; px,py=c0[0]+qx/s,c0[1]+qy/s
    if dz or tx or ty:
        for _ in range(6):
            d=cv2.remap(D,px/4-.375,py/4-.375,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-d0; m=s*(1+dz*d); px=.35*px+.65*(c0[0]+(qx-tx*d)/m); py=.35*py+.65*(c0[1]+(qy-ty*d)/m)
    return cv2.resize(px.astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR),cv2.resize(py.astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR)
rm=lambda a,M,b=cv2.BORDER_REFLECT:cv2.remap(a,M[0],M[1],cv2.INTER_LINEAR,borderMode=b)
bl=lambda a,s:cv2.GaussianBlur(a,(0,0),s) if s>.25 else a
def low(a,s,k=4): h,w=a.shape[:2]; return cv2.resize(cv2.GaussianBlur(cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA),(0,0),s/k),(w,h),interpolation=cv2.INTER_LINEAR)
def word(s,size,x,y,src,sc,off,quad=None,font='mirza'):
    """text designed in screen units, placed in the space of the picture (src w,h); off,sc: screen = src*sc+off"""
    m=txt(s,font,size,x=x,y=y); 
    if quad is not None: m=cv2.warpPerspective(m,quad,(W,H))
    Mx=np.float32([[1/sc,0,-off[0]/sc],[0,1/sc,-off[1]/sc]]); m=cv2.warpAffine(m,Mx,src,flags=cv2.INTER_LINEAR); xs=np.where(m.max(0)>.1)[0]; return m,xs.min(),xs.max()
def QT(a,b): return cv2.getPerspectiveTransform(np.float32(a),np.float32(b))
class Film:
    def __init__(s):
        s.gr=[noise(.75,k)*.8+noise(1.8,k+50)*.4 for k in range(6)]; s.n1=noise(5,90)*.6+noise(1.4,91)*.5; s.n2=noise(34,92)*.7+noise(9,93)*.5; s.n1=(s.n1-s.n1.min())/(np.ptp(s.n1)); s.n1=np.argsort(np.argsort(s.n1[::4,::4].ravel())).reshape(H//4,W//4).astype('f4')/(H*W/16); s.n1=cv2.resize(s.n1,(W,H))
        s.dis=np.argsort(np.argsort(s.n2[::4,::4].ravel())).reshape(H//4,W//4).astype('f4')/(H*W/16); s.dis=cv2.resize(s.dis,(W,H)); y,x=np.mgrid[:H,:W]; s.vg=np.clip(np.hypot((x/W-.5)*1.25,(y/H-.5)*1.1)-.25,0,1).astype('f4')*1.6; s.Y=(y/H).astype('f4'); s.X=(x/W).astype('f4')
        s.fog=np.load('pl/fog.npy',mmap_mode='r'); s.smk=np.load('pl/smk.npy',mmap_mode='r'); s.tr=np.load('pl/tr.npy',mmap_mode='r'); s.bd=np.load('pl/birds.npy',mmap_mode='r'); s.c={}
        r=np.random.default_rng(3); s.mt=r.random((150,6)); s.sn=r.random((620,7)); f=ImageFont.truetype('../fontsw/jost.ttf',27); im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); x=0; t='dagg_iq'; sp=15; w=sum(d.textlength(c,font=f)+sp for c in t)-sp; x=(W-w)/2
        for c in t: d.text((x,1640),c,font=f,fill=255); x+=d.textlength(c,font=f)+sp
        s.wm=np.array(im).astype('f4')/255
    def g(s,k,f):
        if k not in s.c: s.c[k]=f()
        return s.c[k]
    def wipe(s,M,x0,x1,p,soft=.22,n=.30):
        """a word written from right to left, with the uneven edge of the surface"""
        if p>=1: return 1.
        u=(x1-M[0])/(x1-x0); return np.clip((p*(1+soft+n)-u-n*s.n1)/soft,0,1)
    # ------------------------------------------------------------ 1 / 7 the room
    def room(s,t,second=False):
        A=s.g('rA',lambda:load('room')); B=s.g('rB',lambda:load('room_b')); D=s.g('rD',lambda:ldepth('room')); DB=s.g('rDB',lambda:ldepth('roomB')); z=(1664,2432); off=(-274.5,0); sc=.78947; q=QT([(400,300),(1080,300),(1080,760),(400,760)],[(400,306),(1080,276),(1080,776),(400,754)])
        T=s.g('rT',lambda:[word(w,k,x,y,z,sc,off,q) for w,k,x,y in (('تُنسى',215,735,440),('كأنّك',122,880,640),('لم',122,735,652),('تكن',122,613,640))]); 
        if not second:
            u=t; sz=kf(t,(0,1.55),(.55,1.02),(2.45,.90),(2.8,.90)); p=ei(t,2.50,2.80,2.4); sz=sz*(1+3.2*p); c=np.array([970,1500])*(1-ss(t,0,.6))+np.array([1066,1200])*ss(t,0,.6); c=c*(1-min(p*2.2,1))+np.array([1160,2060])*min(p*2.2,1); M=vmap(D,c,sz,.10+.10*t/2.8,wob(t,1,10)-20+14*t,wob(t,2,8),wob(t,3,.004),.12); wt=(.33,1.11,1.52,1.77); lit=ss(t,-.05,.22)*(1+1.3*p); a=rm(A,M)
        else:
            u=t-13.3; sz=kf(t,(13.3,1.0),(13.8,.93),(16.2,.87)); c=np.array([1066,1210]); k=ss(t,13.75,14.75); M=vmap(D*(1-k)+DB*k,c,sz,.12,wob(t,5,10)+12-9*u,wob(t,6,8),wob(t,7,.004),.12); a=rm(A,M); b=rm(B,M); f=np.clip((k*1.5-s.dis*.5),0,1)[...,None]; a=a*(1-f)+b*f; wt=(13.38,14.5,14.9,15.05); lit=1.
        L=a.mean(2); leaf=1+.17*np.clip(cv2.remap(s.n2,(s.X*W*.55+140+46*math.sin(u*1.3)+30*u).astype('f4'),(s.Y*H*.5+22*math.sin(u*1.9+1)).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),-2,2); hot=np.clip((L-.45)*3,0,1); a=a*(1+(leaf-1)*hot)[...,None]
        a=a*(.10+.90*lit); d=np.clip(L/(low(L,22)+.02),.55,1.5); m=np.zeros((H,W),'f4')
        for (w,x0,x1),t0 in zip(T,wt):
            k=ss(t,t0-.06,t0+.34)
            if k>0: m+=bl(rm(w,M,cv2.BORDER_CONSTANT),1.9+20*(1-k)**1.6)*k**1.4*(1+.9*math.exp(-max(t-t0,0)*5))
        h=low(m,42)*.11; w=(m*.74+h)*d*(.93+.07*leaf); after=1.
        if second:
            off_=t>=15.29; a=a*(1 if not off_ else .012+.05*math.exp(-(t-15.29)*16)); w=w*(1 if not off_ else .62*math.exp(-(t-15.29)*3.6))
            if off_: w=bl(w,1+7*(t-15.29))
        a=a+(A3(.8,.93,1.)*w[...,None]); a=s.motes(a,t,.55*(lit if not second else float(t<15.29)))
        ex=1+4*ei(t,2.66,2.8,2) if not second else 1.
        return a*ex+ (ei(t,2.7,2.8,2)*.7 if not second else 0),dict(sat=.5,tint=(.96,1.,1.04))
    def motes(s,a,t,g):
        if g<=0: return a
        m=np.zeros((H//2,W//2),'f4')
        for x,y,z,p,q,r in s.mt:
            X=(x*1.3-.15+.030*math.sin(t*.5*(.5+q)+p*6)+.012*t*(q-.5))*W/2; Y=(.25+.62*((y-.014*t*(.4+z)+.02*math.sin(t*.7+q*9))%1.))*H/2; R=.6+3.4*z**4; b=(.35+.65*math.sin(t*1.7*(.5+r)+p*20)**2)*(.5 if z<.8 else .16)
            cv2.circle(m,(int(X*16),int(Y*16)),int(R*16),b,-1,cv2.LINE_AA,4)
        m=cv2.resize(cv2.GaussianBlur(m,(0,0),.8),(W,H)); return a+A3(.72,.86,1.)*(m*g*(.12+low(a.mean(2),60)*1.2))[...,None]
    # ------------------------------------------------------------ 2 the feather
    def feather(s,t):
        def pre():
            A=load('feather').mean(2); B=load('feather_b').mean(2); m=(cv2.imread('pl/feather_m.png',-1)/65535.).astype('f4'); k=cv2.imread('pl/feather_k.png',0)/255.; m=np.clip((m-.04)/.9,0,1); loose=np.clip((A-B-.02)*3.2,0,1)*(cv2.GaussianBlur(k.astype('f4'),(0,0),14)); m=np.maximum(m,loose*(cv2.dilate(m,np.ones((61,61),'u1'))>.3)); m=cv2.GaussianBlur(m,(0,0),1.); sh=np.clip(cv2.GaussianBlur(A,(0,0),2)/(cv2.GaussianBlur(B,(0,0),2)+.02),.12,1.); sh=1-(1-sh)*cv2.GaussianBlur((k>0).astype('f4'),(0,0),9)*(1-m); sh=np.where(m>.5,cv2.blur(sh,(61,61)),sh).astype('f4'); return np.stack([A*m,m],2).astype('f4'),B.astype('f4'),sh
        P,B,sh=s.g('fP',pre); D=s.g('fD',lambda:ldepth('featherB')); z=(1664,2432); off=(-116.8,0); sc=.78947
        T=s.g('fT',lambda:[word(w,k,x,y,z,sc,off) for w,k,x,y in (('تُنسى',178,790,330),('كمصرعِ',185,355,345),('طائرٍ',215,790,1500))]); u=t-2.8
        sz=.835*(1+1.5*(1-eo(t,2.8,3.3,4)))-.045*ss(t,3.0,5.2); g=ei(t,4.42,5.22,2.3); rot=-.035+.035*ss(t,2.8,5.0)-.5*(1-eo(t,2.8,3.2)); M=vmap(D,(832,1216-190*ei(t,4.9,5.25,2)),sz,.25,wob(t,1,14),wob(t,2,10),rot,.25)
        b=rm(B,M); fr=math.sin(t*31)*.007+math.sin(t*47+1)*.004; an=fr*(.4+2*ss(t,3.9,4.5))+1.9*g; k=1+1.9*g; dx,dy=760*g+60*ei(t,4.3,4.8,2),-1500*g; cx,cy=870,1700*(1-g)+1230*g; c,n=math.cos(an)/k,math.sin(an)/k; X,Y=M[0]-cx-dx,M[1]-cy-dy; N=(c*X+n*Y+cx,-n*X+c*Y+cy); f=rm(P,N,cv2.BORDER_CONSTANT); lift=60*g+5*ss(t,4.1,4.5); N2=(N[0]-lift*4,N[1]-lift*3); sw=bl(rm(sh,N2,cv2.BORDER_REPLICATE) if g>0 or lift>0 else rm(sh,N),lift*.5); b=b*(1-(1-sw)*(1-min(g*1.5,1)))
        if g>.02: f=np.dstack([bl(f[...,0],9*g),bl(f[...,1],9*g)])
        L=low(b,3,2)
        for (w,x0,x1),t0,t1 in zip(T,(3.03,3.33,4.13),(9,9,9)):
            p=(t-t0+.05)/.42
            if p>0: m=rm(w,M,cv2.BORDER_CONSTANT)*s.wipe(M,x0,x1,p)*np.clip(1.12-.22*np.clip(rm(s.g('cn',lambda:np.tile(noise(2.0,31),(2,2))[:2432,:1664].copy()),M)-.4,0,2),0,1); m=bl(m,.9)*np.clip(.72+L*1.6,0,1); b=b*(1-m)+.84*np.clip(.55+1.15*b,0,1.25)*m
        a=b*(1-f[...,1])+f[...,0]; a=np.repeat(a[...,None],3,2); ex=1+4*math.exp(-u*16); a=a*ex+.6*math.exp(-u*22); return a,dict(sat=.3,tint=(.9,1.,1.1),gam=1.2,vig=.7)
    # ------------------------------------------------------------ 3 the church
    def church(s,t):
        A=s.g('cA',lambda:load('church')); B=s.g('cB',lambda:load('church_b')); D=s.g('cD',lambda:cv2.GaussianBlur(ldepth('church'),(0,0),9)); z=(1664,2432); off=(-116.8,0); sc=.78947; q=QT([(120,330),(960,330),(960,1000),(120,1000)],[(350,1470),(845,1470),(960,1830),(190,1830)])
        T=s.g('cT',lambda:[word('ككنيسةٍ',250,540,500,z,sc,off,q),word('مهجورةٍ',290,540,800,z,sc,off,q),word('تُنسى',430,540,690,z,sc,off,q)]); u=t-5.25; o=ei(t,8.02,8.62,2.6)
        sz=(.86+1.7*(1-eo(t,5.25,6.05,4))+.05*u/3)*(1+6*o); c=np.array([832,1300.])*(1-ss(t,5.25,5.9))+np.array([832,1216.])*ss(t,5.25,5.9); v=min(o*3,1); c=c*(1-v)+np.array([651,1342.])*v; M=vmap(D,c,sz,.16+.42*ss(t,5.3,8.4),wob(t,1,10)+16-10*u,wob(t,2,8)+26-14*u,wob(t,4,.004)+.10*(1-eo(t,5.25,6.0)),.25)
        k=ss(t,7.05,7.75); a=rm(A,M); 
        if k>0: b=rm(B,M); a=a*(1-k)+b*k
        L=a.mean(2); big=low(L,26); det=np.clip(L/(big+.02),.35,1.8)**1.1; wear=s.g('cw',lambda:np.clip(1-.42*np.clip(.9*np.tile(noise(1.6,9),(2,2))[:2432,:1664]+.8*np.tile(noise(9,10),(2,2))[:2432,:1664]-.4,0,2),0,1))
        for i,((w,x0,x1),t0) in enumerate(zip(T,(5.43,6.12,7.32))):
            p=(t-t0+.05)/.45; e=1-ss(t,7.02,7.34) if i<2 else 1.
            if p>0 and e>0: m=rm(w*1.,M,cv2.BORDER_CONSTANT)*rm(wear,M)*s.wipe(M,x0,x1,p)*np.clip(e*1.6-s.n1*.6,0,1); m=bl(m,.7)*.95; a=a*(1-m[...,None])+A3(2.95,3.05,3.1)*(np.maximum(big,.085)*det*m)[...,None]
        w=np.clip(L-.62,0,1); sh=low(w,70,8)*1.5+low(w,20)*.5; a=a+A3(1.05,1.,.86)*sh[...,None]; a=s.fogl(a,t,s.smk,.20,u*24+10,1.15); a=s.motes(a,t,.5); fl=math.exp(-u*7)*.55; return a*(1+fl*3+6*ei(t,8.3,8.62,2))+fl*.15,dict(sat=.45,tint=(.86,1.,1.06),gam=.95)
    def fogl(s,a,t,V,g,i,z=1.,dx=0,rot=False):
        f0=int(i)%len(V); f1=(f0+1)%len(V); k=i-int(i); v=(V[f0].astype('f4')*(1-k)+V[f1].astype('f4')*k)[...,1]/255
        if rot: v=v[::-1]
        h,w=v.shape; cw=min(int(h*W/H*z*1.6),w); x=int((w-cw)/2+dx)%max(w-cw,1); v=cv2.resize(v[:,x:x+cw],(W,H),interpolation=cv2.INTER_CUBIC); v=np.clip(v,0,1)*g; return a+(1-np.clip(a,0,1))*v[...,None]*A3(1.,.97,.92)
    # ------------------------------------------------------------ 4 the train
    def lov(s,a,t,ws,col=.92):
        L=low(a.mean(2),40); q=np.clip(sum(low(w*k,34) for w,k in ws)*2.1,0,.80); a=a*(1-q[...,None])
        for w,k in ws:
            if k<=0: continue
            m=w*k; h=low(m,26)*.16; a=a*(1-m[...,None]*.96)+A3(.93,.92,.86)*(m*np.clip(.72+.6*L,0,1.2)+h)[...,None]
        return a
    def train(s,t):
        tw=s.g('tw',lambda:[bl(txt(w,'mirza',205,x=790,y=y),.7) for w,y in (('كحبٍّ',340),('عابرٍ',585))]); fl=lambda t0:0. if t<t0-.03 else (1. if t>t0+.16 else (1.,.15,.9,.35,1.)[int((t-t0+.03)/.19*5)%5])
        if t<9.32:
            A=s.g('tA',lambda:load('train')); D=s.g('tD',lambda:ldepth('train')); u=t-8.62; p=eo(t,8.62,9.12,3); c=np.array([823,1300.])*(1-p)+np.array([756,1340.])*p; sz=.80+2.6*(1-p); M=vmap(D,c,sz,.45*u/.7+.1,wob(t,3,10),0,.05*(1-p),.1); a=rm(A,M); L=a.mean(2); k=1+2.6*ss(t,8.7,9.32); r=np.clip(L-.72,0,1); r=r*np.clip((s.Y-.38)*12,0,1); g=low(r,10)*2+low(r,60,8)*5*k; a=a+A3(1.05,1.,.9)*g[...,None]*.8*k; a=a*(1+4*math.exp(-u*11))+.5*math.exp(-u*16); return s.lov(a,t,[(tw[0],fl(8.83)),(tw[1],fl(9.32))]),dict(sat=.6,tint=(.88,1.,1.06),gam=.95)
        u=t-9.32; i=u*30*1.18+16; f=lambda k:s.tr[min(int(k),59)].astype('f4')/255; a=f(i)*(1-i%1)+f(i+1)*(i%1); a=cv2.warpAffine(a,cv2.getRotationMatrix2D((W/2,H/2),2.2+wob(t,1,.9,1.5),1.1),(W,H),borderMode=cv2.BORDER_REFLECT); rr=np.clip((a[...,2]-a[...,1])*2.2,0,1)[...,None]; a=a*(1-rr*A3(.55,.72,.12)); a=a**1.35*1.12; a=cv2.blur(a,(41,1)); lm=.62+.5*(math.sin(t*41)*math.sin(t*17)>.1); a=a*lm; a=a*(1-.25*ei(t,10.2,10.47,2)); return s.lov(a,t,[(tw[0],1.),(tw[1],fl(9.32))]),dict(sat=.42,tint=(.86,1.,1.08),gam=1.,redkeep=.8,vig=.6)
    # ------------------------------------------------------------ 5 the roses
    def snowf(s,a,t,g=1.,wind=.10,n=620,sp=1.):
        for lo,hi,bs in ((0,.72,.7),(.72,.93,2.2),(.93,1.,8.)):
            m=np.zeros((H//2,W//2),'f4')
            for x,y,z,p,q,r,o in s.sn[:n]:
                if not lo<=z<hi: continue
                v=(.10+.55*z**3)*sp; X=((x+wind*t*(.5+z)+.02*math.sin(t*1.6*(.5+q)+p*7))%1.1-.05)*W/2; Y=((y+v*t)%1.1-.05)*H/2; R=.7+1.1*z+(3.5*r if z>.72 else 0)+(8*r if z>.93 else 0); L=v*H/2/FPS*.5; cv2.line(m,(int(X*16),int((Y-L)*16)),(int((X+wind*W/4/FPS)*16),int((Y+L)*16)),(.35+.6*o)*(1. if z<.72 else .7 if z<.93 else .20),max(int(R*1.5),1),cv2.LINE_AA,4)
            a=a+(1-np.clip(a,0,1))*(cv2.resize(cv2.GaussianBlur(m,(0,0),bs),(W,H))*g)[...,None]*A3(.97,.95,.92)
        return a
    def rose(s,t):
        A=s.g('oA',lambda:load('rose')); B=s.g('oB',lambda:load('rose_b')); D=s.g('oD',lambda:cv2.GaussianBlur(np.repeat(np.interp(np.arange(608)*4.,[0,900,1550,2432],[.0,.05,.25,.75]).astype('f4')[:,None],416,1),(0,0),14)); DF=s.g('oF',lambda:np.full((608,416),.62,'f4')); al=s.g('oA2',lambda:cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx((cv2.imread('pl/rose_m.png',-1)>5000).astype('u1'),cv2.MORPH_CLOSE,np.ones((45,45),'u1')),np.ones((15,15),'u1')).astype('f4'),(0,0),5)); z=(1664,2432); off=(-182.5,0); sc=.78947; u=t-10.47; T=s.g('oT',lambda:[word(w,k,x,y,z,sc,off) for w,k,x,y in (('وكوردةٍ',185,760,1010),('في',185,925,1190),('الثلج',185,690,1190))])
        p=eo(t,10.47,11.35,4); c=np.array([1270,790.])*(1-p)+np.array([962,1190.])*p; sz=.835+1.76*(1-p)+.034*u; M=vmap(D,c,sz,.05+.05*u,wob(t,2,12)+80-62*u,wob(t,5,8),wob(t,3,.004)-.12*(1-p),.12); MF=vmap(DF,c,sz,.05+.05*u,wob(t,2,12)+80-62*u,wob(t,5,8),wob(t,3,.004)-.12*(1-p),.12); a=rm(B,M); fa=rm(al,MF)[...,None]; ff=rm(A,MF); red=np.clip((a[...,2]-np.maximum(a[...,1],a[...,0]))*5,0,1); 
        for (w,x0,x1),t0 in zip(T,(10.71,11.62,11.84)):
            k=ss(t,t0-.06,t0+.36)
            if k>0: m=bl(rm(w,M,cv2.BORDER_CONSTANT),.9+16*(1-k)**1.6)*k; m=m*(1-red*.0); a=a*(1-m[...,None]*.95)+A3(.92,.94,.95)*(m*.95)[...,None]
        a=a*(1-fa)+ff*fa
        a=s.snowf(a,t,.9); dr=ss(t,12.35,12.98); a=a*(1+.35*math.exp(-u*9)); return a*(1-.35*dr),dict(sat=.35*(1-dr),tint=(.86,.98,1.1),redkeep=1-dr,gam=1.05)
    def rew(s,t):
        k=int((t-13.0)*FPS+1e-3); f,q=((s.rose,11.3),(s.rose,10.6),(s.train,9.9),(s.train,9.0),(s.church,6.9),(s.church,5.7),(s.feather,4.3),(s.feather,3.3),(s.room,1.2))[min(k,8)]; a,g=f(q); a=cv2.GaussianBlur(np.roll(a,(37*k*k)%190-95,0),(1,0) and (0,0),sigmaX=.8,sigmaY=26); g=dict(g,sat=.12,redkeep=0.); return a*1.25,g
    # ------------------------------------------------------------ 8 the man
    def ph(s,k,D=True):
        def f():
            Z=np.load(f'../v5/g/ph{k}.npz'); r=lambda a:cv2.resize(a.astype('f4'),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA); return np.dstack([r(Z['L']),r(Z['A'])]),cv2.GaussianBlur(cv2.resize(r(Z['D']),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),2)
        return s.g(f'p{k}',f)
    def man(s,t):
        P,D=s.ph(3); D=s.g('pD',lambda:cv2.GaussianBlur(cv2.dilate(D,np.ones((41,41),'u1')),(0,0),16)); u=t-16.25; h,w=P.shape[:2]; e=1-eo(t,16.25,16.95,4); g=ss(t,18.2,19.7); sz=(.735+.030*u)*(1+1.55*e)*(1+.13*g); gx,gy=w*.655,h*.365; c=(w/2+66,h/2-120); v=min(e*1.5,1); c=(c[0]*(1-v)+gx*v-7*u,c[1]*(1-v)+gy*v-12*u); M=vmap(D,c,sz,.20,62*math.cos(u*.95)-10,16*math.sin(u*1.2)+wob(t,3,5),.020*math.sin(u*.9)-.10*e,.5); p=rm(P,M,cv2.BORDER_CONSTANT)
        low_=np.clip((M[1]-(h-4))/3,0,1); p[...,0]=p[...,0]*(1-low_); p[...,1]=np.maximum(p[...,1],low_*((M[0]>w*.03)&(M[0]<1908+np.maximum(M[1]-h+4,0)*.43))); L,A=np.clip((p[...,0]-.05)*1.12,0,1)**1.2,p[...,1]
        gb=s.g('gb',lambda:(lambda z:(cv2.rectangle(z,(-400,0),(-60,2600),1.,-1),[cv2.rectangle(z,(60+k*250,0),(270+k*250,2600),1.,-1) for k in range(12)],[cv2.line(z,(0,500+k*640),(3200,380+k*640),0.,34) for k in range(4)],bl(cv2.warpAffine(z,np.float32([[1,-.42,520],[0,1,0]]),(3200,2600)),17))[-1])(np.zeros((2600,3200),'f4')))
        sh=cv2.remap(gb,(s.X*W+300+430*u).astype('f4'),(s.Y*H+300+20*math.sin(u)).astype('f4'),cv2.INTER_LINEAR); lf=np.clip(cv2.remap(s.n2,(s.X*W*.5+90+40*math.sin(u*1.7)+60*u).astype('f4'),(s.Y*H*.5+200+30*math.sin(u*2.1)).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*.22+.86,0,1); lf=low(lf,14); q=1-ss(t,18.36,19.0); bg=.93*(1-(1-(.52+.48*sh*lf))*q); L=np.clip(L*(1-(1-(.66+.34*sh))*q)*1.13,0,1)
        gl=s.g('gl',lambda:s.glass(P)); G=rm(gl,M,cv2.BORDER_CONSTANT); f=ss(t,18.36,19.14); f2=ss(t,19.60,19.79); Lb=low(p[...,0]*A,5,2); k=np.clip((f*1.75-.62*(1-Lb)-.34*s.n1-.14*s.dis)/.65,0,1); k2=np.clip(f2*1.3-s.n1*.3,0,1); al=A*(1-k); a=bg*(1-al)+L*al; r=G*k*(1-k2); a=a*(1-r)+.05*r
        d=low(a,7,2); inv=np.where(d>.5,.045,.95).astype('f4'); inv=bl(inv,.6); T=s.g('mT',lambda:[bl(txt(q,'mirza',215,x=x,y=y),.5) for q,x,y in (('شخصاً',700,430),('ولا',745,1570),('نصّاً',470,1570))])
        for i,(m,t0) in enumerate(zip(T,(16.75,17.94,18.30))):
            q=eo(t,t0-.05,t0+.30,3)
            if q>0:
                x=(1-q)*(130 if i else -130); m=cv2.warpAffine(m,np.float32([[1,0,x+(9 if i else -9)*(t-t0)],[0,1,0]]),(W,H)); m=cv2.blur(m,(max(int(60*(1-q)),1),1))*min(q*1.6,1); m=m*np.clip(1.6-ss(t,18.62+.10*i,19.2+.10*i)*1.6-s.n1*.6*float(t>18.62),0,1); a=a*(1-m)+inv*m
        a=a*(1-.6*max(0,1-u*10)); a=np.repeat(a[...,None],3,2); w=ss(t,19.5,19.78); return a*(1-w)+w*1.0,dict(sat=0,tint=(.98,1.,1.01),con=1.08,gam=1.,vig=.12*(1-w),hal=0,grain=.02)
    def glass(s,P):
        """only the thin dark wire of his spectacles, taken from the photograph itself"""
        L=P[...,0]; h,w=L.shape; bh=cv2.morphologyEx(cv2.GaussianBlur(L,(0,0),1.2),cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31))); z=np.zeros((h,w),'f4'); s.gb=bh; _=0
        u=lambda q:np.int32([[(1000+(x-524)/.87)*w/1980,(500+(y-173)/.87)*h/2010] for x,y in q])
        el=[(705+84*math.cos(a)*math.cos(.17)-58*math.sin(a)*math.sin(.17),370+84*math.cos(a)*math.sin(.17)+58*math.sin(a)*math.cos(.17)) for a in np.linspace(0,6.2832,60)]
        for q in ([(524,200),(645,305),(657,311)],el,[(785,368),(820,366),(858,385)],[(858,385),(895,379),(940,384),(966,408),(972,428),(952,460),(915,484),(875,489),(840,475),(826,445),(826,405),(858,385)],[(948,350),(985,410),(1002,447)]): cv2.polylines(z,[u(q)],False,1.,17,cv2.LINE_AA)
        return cv2.GaussianBlur(np.clip((bh-.028)*11,0,1)*cv2.GaussianBlur(z,(0,0),3),(0,0),.8)
    # ------------------------------------------------------------ 9 the snow
    def snow(s,t):
        A=s.g('sA',lambda:load('snow')); B=s.g('sB',lambda:load('snow_b')); D=s.g('sD',lambda:cv2.GaussianBlur(np.repeat(np.interp(np.arange(608)*4.,[0,700,860,2432],[.02,.02,.06,1.]).astype('f4')[:,None],416,1),(0,0),14)); z=(1664,2432); off=(-116.8,-0.); sc=.78947; q=QT([(0,100),(840,100),(840,800),(0,800)],[(250,700),(790,700),(700,1360),(-40,1360)]); T=s.g('sT',lambda:[(bl(m,2.2),a,b) for m,a,b in (word(w,k,x,y,z,sc,off,q) for w,k,x,y in (('خبراً',250,330,300),('ولا',270,650,600),('أثراً',270,320,600)))])
        u=t-19.78; sz=.86+.155*u/3.2+.5*(1-eo(t,19.78,20.5)); M=vmap(D,(832,1200+22*u),sz,.10+.07*u,wob(t,2,9)+44-28*u,wob(t,5,7)+20-14*u,wob(t,3,.004),.4); a=rm(A,M); K=(M[1]-900)/1500; v=ss(t,21.95,22.95)*1.5; k=np.clip((v-(1-K)*.9-s.dis*.35)/.22,0,1)
        if v>0: b=rm(B,M); a=a*(1-k[...,None])+b*k[...,None]
        for i,((w,x0,x1),t0) in enumerate(zip(T,(20.2,21.4,21.79))):
            q=ss(t,t0-.06,t0+.16)
            if q<=0: continue
            m=rm(w,M,cv2.BORDER_CONSTANT)*q*np.clip(1.5-1.5*ss(t,22.35,23.0)-.5*s.dis*float(t>22.35),0,1); y=np.float32([[1,0,5],[0,1,9]]); e=m-cv2.warpAffine(m,y,(W,H)); a=a*(1-.62*m[...,None])*A3(1.06,1.,.93)**m[...,None]+(np.clip(-e,0,1)*.35-np.clip(e,0,1)*.25)[...,None]
        a=s.fogl(a,t,s.fog,.55*ss(t,21.7,23.0),u*20,1.,40*u); a=s.snowf(a,t*1.,.6*ss(t,21.3,22.6),.55,620,1.3); w=(1-eo(t,19.78,20.35,2)); w2=ei(t,22.55,23.0,2); return a*(1-w)*(1-w2)+1.25*w+.86*w2,dict(sat=.5,tint=(.88,1.,1.06),gam=1.35-.35*max(w,w2),con=1.2,vig=.45*(1-w))
    # ------------------------------------------------------------ 10 the road
    def road(s,t):
        A=s.g('dA',lambda:load('road')); B=s.g('dB',lambda:load('road_b')); D=s.g('dD',lambda:ldepth('road')); z=(1664,2432); off=(-248.2,0); sc=.78947; T=s.g('dT',lambda:word('وتُنسى',270,570,560,z,sc,off)); u=t-23; sz=.84+.10*u/3+.25*(1-eo(t,23,23.8)); M=vmap(D,(968,1180),sz,.10+.18*u/3,wob(t,2,9),wob(t,5,7),wob(t,3,.004),.2); k=ss(t,24.05,24.95); a=rm(A,M)
        if k>0: a=a*(1-k)+rm(B,M)*k
        m=rm(T[0],M,cv2.BORDER_CONSTANT); q=ss(t,23.2,23.6); m=bl(m,.8+18*(1-q)**1.6)*q; e=ss(t,24.6,25.45)
        if e>0: x=cv2.remap(m,(s.X*W-170*e*s.dis-60*e).astype('f4'),(s.Y*H+26*e*(s.n1-.5)).astype('f4'),cv2.INTER_LINEAR); m=cv2.blur(x,(1+int(110*e),1))*np.clip(1.5-e*1.6-.5*s.dis,0,1)
        a=a*(1-m[...,None]*.85)+A3(.80,.83,.82)*(m*.84)[...,None]; pk=math.exp(-((t-24.45)/.42)**2); a=s.fogl(a,t,s.fog,.16+.40*pk,60+u*26,1.,60*u); a=s.snowf(a,t,.75,1.1,620,1.); w=1-eo(t,23.0,23.55,2); d=1-ss(t,24.9,25.85); return (a*(1-w)+.86*w)*d,dict(sat=.5,tint=(.88,1.,1.06),gam=.95)
    # ------------------------------------------------------------ 11 the voice
    def voice(s,t):
        P,D=s.ph(1); h,w=P.shape[:2]; f=t>=28.86; u=t-25.95; SH=s.g('kA',lambda:load('shore').mean(2)); SD=s.g('kD',lambda:ldepth('shore'))
        if not f: sz=1.02+.045*u/2.9; c=(w*.455,h*.36)
        else: v=t-28.86; sz=.93-.10*eo(t,28.86,31.5,2)+.030*max(t-31.0,0); c=(w*(.40+.006*max(t-31,0)),h*.30)
        M=vmap(D,c,sz,.10,wob(t,2,7)+(18-9*u if not f else 14-4*(t-28.86)),wob(t,4,5),wob(t,3,.003),.4); p=rm(P,M,cv2.BORDER_CONSTANT); lo=np.clip((M[1]-(h-6))/4,0,1); L,A=np.clip(p[...,0],0,1)**1.15,p[...,1]
        if not f:
            g=ss(t,26.05,28.7); sx=1.15-1.0*ss(t,26.0,28.4); lt=np.clip(1.25-np.hypot((s.X-(.22+.30*g))/.62,(s.Y-.60)/.42),0,1)**1.3; a=L*A*lt*(.10+1.05*g); a=np.repeat(a[...,None],3,2); a=s.fogl(a,t,s.smk,.16*g,u*22+40,1.2); T=s.g('vT',lambda:[bl(txt(q,'mirza',190,x=x,y=360),.6) for q,x in (('فأشهدُ',745),('أنّني',375))])
            for m,t0 in zip(T,(26.16,27.62)):
                q=ss(t,t0-.06,t0+.4)
                if q>0: a=a+A3(.86,.90,.90)*(bl(m,.4+16*(1-q)**1.6)*q)[...,None]
            a=s.motes(a,t,.9*g); r=ei(t,28.45,28.86,3); return a*(1+2.5*r)+.25*r,dict(sat=.4,tint=(.93,1.,1.05),con=1.12,vig=.3)
        v=t-28.86; N=vmap(SD,(832,1190),.86-.03*eo(t,28.86,32)+.012*v,.12,24-11*v+wob(t,2,7),wob(t,4,5),wob(t,3,.003),.1); b=rm(SH,N); b=np.clip(b*1.10+.03,0,1); sh=.5+.5*np.sin(M[0]*0); 
        def bird(b,i,sc,x,y,fl,op):
            i=177.9-abs(i%355.8-177.9); i=min(i,177.9); i0=int(i); k=i-i0; m=(s.bd[i0].astype('f4')*(1-k)+s.bd[i0+1].astype('f4')*k)/255; 
            if fl: m=m[:,::-1]
            m=cv2.warpAffine(m,np.float32([[sc,0,x],[0,sc,y]]),(W,H),flags=cv2.INTER_CUBIC); return b*(1-np.clip(m,0,1)*op*np.clip((s.Y*H-735)/60,0,1))
        for i,sc,x,y,fl,op in ((v*30+8,2.3,-2290-125*v,190-26*v,1,.93),(v*30+40,1.35,-1230-62*v,520-14*v,1,.75),(v*26+90,3.2,-3150-330*v,20-45*v,1,.95)): b=bird(b,i,sc,x,y,fl,op)
        sil=np.clip(L*1.0,0,1); fade=np.clip((M[1]/h-.80)/.20,0,1); A=A*(1-fade*fade*(3-2*fade)); a=b*(1-A)+sil*A; T=s.g('wT',lambda:[bl(txt(q,'mirza',k,x=x,y=y),.6) for q,k,x,y in (('حُرٌّ',250,765,385),('وحيٌّ',250,420,385),('حين',165,712,625),('أُنسى',165,425,625))])
        for m,t0 in zip(T,(28.86,29.51,30.68,31.12)):
            q=ss(t,t0-.05,t0+.26)
            if q>0: m=bl(m,.3+12*(1-q)**1.6)*q; a=a*(1-m)+.045*m
        a=np.repeat(a[...,None],3,2); e=math.exp(-v*4.2); a=a*(1+2.0*e)+.9*e; fo=1-ss(t,34.45,35.42); return a*fo,dict(sat=0,tint=(1.,.995,.97),con=1.1,vig=.34)
    def scene(s,t):
        i=max(k for k in range(13) if t>=S0[k]-1e-6); return (s.room,s.feather,s.church,s.train,s.train,s.rose,s.rew,lambda t:s.room(t,True),s.man,s.snow,s.road,s.voice,s.voice)[i](t)
    # ------------------------------------------------------------ the print
    def grade(s,a,i,sat=.55,tint=(.93,1.,1.06),con=1.15,gam=1.1,vig=.45,redkeep=0.,grain=.014,hal=.12):
        a=np.clip(np.nan_to_num(a),0,6).astype('f4'); L=(a@A3(.114,.587,.299))[...,None]
        if redkeep>0: r=np.clip((a[...,2:]-np.maximum(a[...,1:2],a[...,:1]))*4,0,1)*redkeep; q=sat*(1-r)+r*1.05
        else: r=0.; q=sat
        a=np.clip(L+(a-L)*q,0,None); a=a**gam if abs(gam-1)>.01 else a; a=np.clip((a-.18)*con+.18,0,None); tn=np.array(tint[::-1],'f4'); a=a*tn*(1-r)+a*r
        if hal: a=a+hal*3*low(np.clip(a-.62,0,1.2),30)*A3(.6,.85,1.2)
        a=a*(1-vig*s.vg)[...,None]; a=a/(1+np.clip(a-.75,0,None)*.8); L=a.mean(2); w=s.wm*.27; a=a*(1-w[...,None])+w[...,None]*np.where(low(L,20)>.55,.12,.95)[...,None]
        g=np.roll(s.gr[i%6],((i*397)%H,(i*211)%W),(0,1)); a=a+(grain*g*(.45+1.2*np.sqrt(np.clip(L,0,1))))[...,None]; return np.clip(a,0,1)
    FAST=((0,.6),(2.5,3.3),(4.4,6.1),(8.0,9.2),(10.47,11.3),(13.3,13.7),(16.25,16.95),(19.78,20.3))
    def frame(s,t,i=0,n=None):
        fast=any(a<=t<b for a,b in s.FAST); n=(n or 14) if fast else 1; c=[max(x for x in S0 if x<=t+1e-6),min(x for x in S0 if x>t+1e-6)]; A=0; 
        for j in range(n): q=min(max(t+(j/n-.5+.5/n)*.55/FPS,c[0]),c[1]-1e-4) if n>1 else t; a,g=s.scene(q); A=A+np.clip(a,0,6)/n
        return (s.grade(A,i,**g)*255+.5).astype('u1')
if __name__=='__main__':
    import sys,time
    o,w,ts=sys.argv[1],int(sys.argv[2]),[float(x) for x in sys.argv[3].split(',')]; F=Film(); L=[]
    for t in ts: a=time.time(); L.append(cv2.resize(F.frame(t,int(t*30),int(sys.argv[4]) if len(sys.argv)>4 else 3),(w,w*16//9),interpolation=cv2.INTER_AREA)); cv2.putText(L[-1],f'{t:.2f}',(4,14),0,.45,(0,255,255),1); print(t,round(time.time()-a,1),end=' ',flush=True)
    c=int(sys.argv[5]) if len(sys.argv)>5 else 9
    while len(L)%c: L.append(np.zeros_like(L[0]))
    cv2.imwrite(o,np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)]))
