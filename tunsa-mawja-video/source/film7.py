"""One unbroken camera: every place opens from inside the one before it."""
import cv2,numpy as np,math
from film6 import *
from film6 import Film as Base
DUR=38.6
q5=lambda t,a,b:(lambda x:x*x*x*(x*(6*x-15)+10))(min(max((t-a)/(b-a),0.),1.))
mix=lambda a,b,k:a*(1-k)+b*k
drift=lambda t,s,a:a*(math.sin(t*1.05+s)+.45*math.sin(t*2.3+s*2.1))
def disc(r):
    n=int(math.ceil(r)); y,x=np.mgrid[-n:n+1,-n:n+1]; k=np.clip(r+.5-np.hypot(x,y),0,1).astype('f4'); return k/k.sum()
def lens(a,r):
    """out of focus the way glass does it: round, not foggy"""
    if r<.7: return a
    k=1 if r<5 else 2 if r<12 else 4 if r<30 else 8; h,w=a.shape[:2]
    if k==1: return cv2.filter2D(a,-1,disc(r),borderType=cv2.BORDER_REFLECT)
    s=cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA); s=cv2.filter2D(s,-1,disc(r/k),borderType=cv2.BORDER_REFLECT); s=cv2.GaussianBlur(s,(0,0),.8); return cv2.resize(s,(w,h),interpolation=cv2.INTER_CUBIC)
W3=dict(a=(.53,1.31,1.72,1.97),b=(3.70,3.98,4.73),c=(6.53,7.22,8.42),d=(10.43,10.92),e=(12.80,13.67,13.89),f=(15.83,16.95,17.35,17.50),g=(19.20,20.39,20.75),h=(22.85,24.05,24.44),i=25.91,j=(29.01,30.47,31.71,32.36,33.53,33.97))
class Film(Base):
    def __init__(s):
        super().__init__(); s.fe=None
    def look(s,a,sat=.55,tint=(.93,1.,1.06),con=1.15,gam=1.1,vig=.45,redkeep=0.,grain=0,hal=.10):
        a=np.clip(np.nan_to_num(a),0,5).astype('f4'); L=(a@A3(.114,.587,.299))[...,None]; r=np.clip((a[...,2:]-np.maximum(a[...,1:2],a[...,:1]))*4,0,1)*redkeep if redkeep>0 else 0.; q=sat*(1-r)+r*1.05
        a=np.clip(L+(a-L)*q,0,None); a=a**gam if abs(gam-1)>.01 else a; a=np.clip((a-.18)*con+.18,0,None); tn=np.array(tint[::-1],'f4'); a=a*tn*(1-r)+a*r
        if hal: a=a+hal*3*low(np.clip(a-.62,0,1.2),30)*A3(.75,.9,1.1)
        return a*(1-vig*s.vg)[...,None]
    def finish(s,a,i):
        a=np.clip(a,0,4); a=a/(1+np.clip(a-.75,0,None)*.8); L=a.mean(2); w=s.wm*.27; a=a*(1-w[...,None])+w[...,None]*np.where(low(L,20)>.55,.12,.95)[...,None]
        g=np.roll(s.gr[i%6],((i*397)%H,(i*211)%W),(0,1)); return np.clip(a+(.013*g*(.45+1.1*np.sqrt(np.clip(L,0,1))))[...,None],0,1)
    # ---- the feather, the thread of the film
    def fpre(s):
        def pre():
            A=load('feather').mean(2); B=load('feather_b').mean(2); m=(cv2.imread('pl/feather_m.png',-1)/65535.).astype('f4'); k=cv2.imread('pl/feather_k.png',0)/255.; m=np.clip((m-.04)/.9,0,1); loose=np.clip((A-B-.02)*3.2,0,1)*(cv2.GaussianBlur(k.astype('f4'),(0,0),14)); m=np.maximum(m,loose*(cv2.dilate(m,np.ones((61,61),'u1'))>.3)); m=cv2.GaussianBlur(m,(0,0),1.); sh=np.clip(cv2.GaussianBlur(A,(0,0),2)/(cv2.GaussianBlur(B,(0,0),2)+.02),.12,1.); sh=1-(1-sh)*cv2.GaussianBlur((k>0).astype('f4'),(0,0),9)*(1-m); sh=np.where(m>.5,cv2.blur(sh,(61,61)),sh).astype('f4'); q=np.clip((cv2.GaussianBlur(A,(0,0),1.5)-.15)/.17,0,1); q=np.maximum(q,cv2.erode(cv2.GaussianBlur((m>.9).astype('f4'),(0,0),6),np.ones((31,31),'u1'))); m=m*q; P=np.stack([A*m,m],2).astype('f4'); return P,B.astype('f4'),sh,cv2.resize(P,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
        return s.g('fP',pre)
    def feat(s,x,y,k,an,tilt=1.,r=0.,p0=(880,1330)):
        """returns light and cover of the feather at a place on the screen"""
        P,_,_,P4=s.fpre(); q=4 if k<.45 else 1; src=P4 if q==4 else P; kk=k*q; c,n=math.cos(an),math.sin(an); px,py=p0[0]/q,p0[1]/q
        M=np.float32([[c*kk*tilt,-n*kk,0],[n*kk*tilt,c*kk,0]]); M[0,2]=x-M[0,0]*px-M[0,1]*py; M[1,2]=y-M[1,0]*px-M[1,1]*py; f=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_LINEAR); return lens(f,r)
    # ---- 1 the room (twice)
    def roomp(s,t,M,wt,lit,k,hole=None,blur=0.,wfade=1.):
        A=s.g('rA',lambda:load('room')); B=s.g('rB',lambda:load('room_b')); z=(1664,2432); q=QT([(400,300),(1080,300),(1080,760),(400,760)],[(400,306),(1080,276),(1080,776),(400,754)]); T=s.g('rT',lambda:[word(w,k_,x,y,z,.78947,(-274.5,0),q) for w,k_,x,y in (('تُنسى',215,735,440),('كأنّك',122,880,640),('لم',122,735,652),('تكن',122,613,640))])
        a=rm(A,M) if k<1 else rm(B,M)
        if 0<k<1: f=np.clip(k*1.6-s.dis*.6,0,1)[...,None]; f=f*f*(3-2*f); a=a*(1-f)+rm(B,M)*f
        L=a.mean(2); leaf=1+.15*np.clip(cv2.remap(s.n2,(s.X*W*.55+140+46*math.sin(t*1.0)+22*t%300).astype('f4'),(s.Y*H*.5+22*math.sin(t*1.4+1)).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),-2,2); hot=np.clip((L-.45)*3,0,1); a=a*(1+(leaf-1)*hot)[...,None]*lit
        d=np.clip(L/(low(L,22)+.02),.55,1.5); m=np.zeros((H,W),'f4')
        for (w,x0,x1),t0 in zip(T,wt):
            e=ss(t,t0-.08,t0+.42)
            if e>0: m+=bl(rm(w,M,cv2.BORDER_CONSTANT),1.9+18*(1-e)**1.6)*e**1.4*(1+.6*math.exp(-max(t-t0,0)*4))
        if m.max()>0: h=low(m,42)*.11; a=a+(A3(.8,.93,1.)*((m*.74+h)*d*(.93+.07*leaf)*wfade)[...,None])
        a=s.look(s.motes(a,t,.55*lit),sat=.5,tint=(.96,1.,1.04))
        if hole is not None:
            hm=s.g('rh',lambda:cv2.GaussianBlur(cv2.rectangle(np.zeros((2432,1664),'f4'),(121,-9),(329,1046),1.,-1),(0,0),2.2)); h=rm(hm,M,cv2.BORDER_REPLICATE); h=np.where(M[1]<2,rm(hm[2:3].repeat(9,0),(M[0],M[1]*0+4)),h).astype('f4')
            a=np.dstack([a*(1-h[...,None]),h]); a=lens(a,blur); return a[...,:3]+hole*a[...,3:]
        return lens(a,blur)
    def camA(s,t):
        e=q5(t,-.6,2.9); d=q5(t,2.70,4.45); c=mix(np.array([985,1125.]),np.array([1066,1200.]),e); sz=mix(1.0,.90,e); return c,sz,d
    def A(s,t):
        D=s.g('rD',lambda:cv2.GaussianBlur(ldepth('room'),(0,0),3)); c,sz,d=s.camA(t); M=vmap(D*(1-.8*d),(c[0],c[1]+2400*d/sz),sz,.12,drift(t,1,8)-16+10*t,drift(t,2,6),drift(t,3,.003),.12); lit=ss(t,-.1,.75); return s.roomp(t,M,W3['a'],lit,0.)
    # ---- 2 the stone
    def stonep(s,t,cy,sz,h,g):
        P,B,sh,_=s.fpre(); D=s.g('fD',lambda:ldepth('featherB')); z=(1664,2432); T=s.g('fT',lambda:[word(w,k,x,y,z,.78947,(-116.8,0)) for w,k,x,y in (('تُنسى',178,790,420),('كمصرعِ',185,355,435),('طائرٍ',215,790,1500))])
        rot=-.03+.02*(t-4); M=vmap(D,(832,cy),sz,.22,drift(t,1,9),drift(t,2,7),rot,.25); b=rm(B,M); lf=h+g*1.3
        if lf<1: N2=(M[0]-lf*170,M[1]-lf*130); sw=lens(rm(sh,N2,cv2.BORDER_REPLICATE),lf*34); b=b*(1-(1-sw)*(1-lf)**1.5)
        L=low(b,3,2)
        for (w,x0,x1),t0 in zip(T,W3['b']):
            p=(t-t0+.10)/.46
            if p>0: m=rm(w,M,cv2.BORDER_CONSTANT)*s.wipe(M,x0,x1,p,soft=.4)*np.clip(1.12-.22*np.clip(rm(s.g('cn',lambda:np.tile(noise(2.0,31),(2,2))[:2432,:1664].copy()),M)-.4,0,2),0,1); m=bl(m,.9)*np.clip(.72+L*1.6,0,1); b=b*(1-m)+.84*np.clip(.55+1.15*b,0,1.25)*m
        return s.look(np.repeat(b[...,None],3,2),sat=.3,tint=(.9,1.,1.1),gam=1.2,vig=.6),M
    def stone(s,t):
        _,_,d=s.camA(t); sz=.835+.030*ss(t,3.4,6.4); h=1-q5(t,2.6,4.78); g=ei(t,5.30,6.45,2.6); cy=1216-2400*(1-d)/sz; return s.stonep(t,cy,sz,min(h*1.15,1),g)+(sz,cy,d)
    def fall(s,t,sz,cy,M0=None):
        """the feather comes down through the room, and lies down on the word"""
        u=min(max((t-1.75)/(4.78-1.75),0),1); v=u**.92; e=1-(1-v)**1.55; X0,Y0=540+(880-832)*sz,960+(1330-1216)*sz; sw=(1-u)**.8; x=X0-120*sw+sw*235*math.sin(u*9.2-2.0); y=-760+(Y0+760)*e+26*sw*math.sin(u*18.4); an=.03+sw*(.55*math.sin(u*9.2-.5)-.12); tl=1-.45*sw*(.5+.5*math.sin(u*9.2+3.4)); k=sz*(1+.42*sw); r=30*max(1-u*1.12,0)**1.25
        f=s.feat(x+drift(t,1,3),y,k,an-.03+.02*(t-4),tl,r); warm=1-q5(t,3.0,4.3); return s.feo(f,warm,.92+.1*u)
    def feo(s,f,warm,lum): c=mix(A3(1.06,1.0,.93),A3(.84,.93,1.),warm); return (np.clip(f[...,0],0,1)**1.32*lum*1.04)[...,None]*c,f[...,1][...,None]
    def fly(s,t,sz):
        """the wind lifts it, it crosses the lens; behind it, the next place"""
        g=min(max((t-5.18)/(6.62-5.18),0),1); a=g**2.3; X0,Y0=540+(880-832)*sz,960+(1330-1216)*sz; k=sz*math.exp(2.05*(1-(1-min(g/.62,1))**2)*min(g/.62,1)) ; out=max((g-.56)/.44,0)**1.7; x=X0+30*math.sin(g*7)-40*min(g/.6,1)+1900*out; y=Y0-90*min(g/.6,1)-3300*out; an=.03+.42*ss(g,0,.7)+.5*out; r=46*ss(g,.10,.60); fl=math.sin(t*23)*.006*(1-g)*ss(t,4.9,5.25)
        return s.feat(x,y,k,an+fl,1.,r),g
    # ---- 3 the church, and through its arch
    def church(s,t):
        A=s.g('cA',lambda:load('church')); B=s.g('cB',lambda:load('church_b')); D=s.g('cD',lambda:cv2.GaussianBlur(ldepth('church'),(0,0),11)); z=(1664,2432); sc=.78947; q=QT([(120,330),(960,330),(960,1000),(120,1000)],[(350,1470),(845,1470),(960,1830),(190,1830)]); T=s.g('cT',lambda:[word(w,k,540,y,z,sc,(-116.8,0),q) for w,k,y in (('ككنيسةٍ',250,500),('مهجورةٍ',290,800),('تُنسى',430,690))])
        u=t-6.0; e=q5(t,8.75,10.75); sz=math.exp(mix(math.log(.84+.028*u),math.log(7.2),e)); w=(1-math.exp(-3.2*e))/(1-math.exp(-3.2)); c=mix(np.array([832,1216.]),np.array([660,1352.]),w); M=vmap(D,c,sz,(.16+.10*u/3)*(1-e),drift(t,1,8)+14-8*u*(1-e),drift(t,2,6),drift(t,4,.003)*(1-e),.25)
        k=q5(t,8.05,9.15); a=rm(A,M) if k<1 else rm(B,M)
        if 0<k<1: a=a*(1-k)+rm(B,M)*k
        L=a.mean(2); big=low(L,26); det=np.clip(L/(big+.02),.35,1.8)**1.1; wear=s.g('cw',lambda:np.clip(1-.42*np.clip(.9*np.tile(noise(1.6,9),(2,2))[:2432,:1664]+.8*np.tile(noise(9,10),(2,2))[:2432,:1664]-.4,0,2),0,1))
        for i,((w_,x0,x1),t0) in enumerate(zip(T,W3['c'])):
            p=(t-t0+.10)/.62; f=1-ss(t,7.98,8.42) if i<2 else 1-ss(t,9.35,9.9)
            if p>0 and f>0: m=rm(w_,M,cv2.BORDER_CONSTANT)*rm(wear,M)*s.wipe(M,x0,x1,p,soft=.4)*np.clip(f*1.6-s.n1*.6,0,1); m=bl(m,.7)*.95; a=a*(1-m[...,None])+A3(2.95,3.05,3.1)*(np.maximum(big,.085)*det*m)[...,None]
        w_=np.clip(L-.62,0,1); a=a+A3(1.05,1.,.86)*(low(w_,70,8)*1.2+low(w_,20)*.4)[...,None]*(1-e); a=s.fogl(a,t,s.smk,.16*(1-e),u*18+10,1.15); a=s.motes(a,t,.5*(1-e)); a=s.look(a*(1-.55*ss(t,9.5,10.4)),sat=.45,tint=(.86,1.,1.06),gam=.95)
        o=ss(t,8.7,9.55)
        if o<=0: return a
        hm=s.g('ch',lambda:cv2.GaussianBlur(cv2.rectangle(cv2.ellipse(np.zeros((2432,1664),'f4'),(662,1290),(172,186),0,180,360,1.,-1),(490,1288),(834,1590),1.,-1),(0,0),3.)); h=rm(hm,M,cv2.BORDER_CONSTANT)*o; a=np.dstack([a*(1-h[...,None]),h]); a=lens(a,40*ss(t,9.35,10.3)); xh,yh=540+(660-c[0])*sz,960+(1352-c[1])*sz; xh,yh=mix(xh,540,e),mix(yh,935,e)
        return a[...,:3]+s.station(t,.80*(sz/7.2)**.42,(xh,yh),18*(1-ss(t,9.2,10.2)))*a[...,3:]
    # ---- 4 the platform, and the train that passes in front of us
    def station(s,t,sz,at,r=0.):
        A=s.g('tA',lambda:load('train')); D=s.g('tD',lambda:cv2.GaussianBlur(ldepth('train'),(0,0),6)); sz=sz*(1+.045*max(t-9.6,0)); c=(825-(at[0]-540)/sz,1200-(at[1]-960)/sz); M=vmap(D,c,sz,.10+.16*max(t-9.4,0),drift(t,3,6),0,drift(t,5,.002),.1); a=rm(A,M); L=a.mean(2); k=.8+1.6*ss(t,9.0,11.2); q=np.clip(L-.72,0,1)*np.clip((M[1]-900)/60,0,1); a=a+A3(1.05,1.,.9)*(low(q,10)*2+low(q,60,8)*5)[...,None]*.7*k; a=lens(a,r)
        return s.look(s.lov(a,t,s.tw(t)),sat=.6,tint=(.88,1.,1.06),gam=.95)
    def tw(s,t): T=s.g('tw7',lambda:[bl(txt(w,'mirza',205,x=790,y=y),.7) for w,y in (('كحبٍّ',340),('عابرٍ',585))]); return [(bl(m,16*(1-e)**1.6),e) for m,e in ((m,ss(t,t0-.08,t0+.36)) for m,t0 in zip(T,W3['d'])) if e>0]
    def train(s,t):
        i=min(max((t-10.6)*30*.80+4,0),58.9); f=lambda k:s.tr[int(k)].astype('f4')/255; a=f(i)*(1-i%1)+f(min(i+1,59))*(i%1); a=cv2.warpAffine(a,cv2.getRotationMatrix2D((W/2,H/2),2.2+drift(t,1,.3),1.12),(W,H),borderMode=cv2.BORDER_REFLECT); rr=np.clip((a[...,2]-a[...,1])*2.2,0,1)[...,None]; a=a*(1-rr*A3(.62,.78,.52)); a=a**1.35*1.05; a=cv2.blur(a,(61,1)); return s.look(s.lov(a,t,s.tw(t)),sat=.42,tint=(.86,1.,1.08),gam=1.,redkeep=.8,vig=.6)
    def edge(s,X,w): x=np.clip((s.X[0]*W+.02*(s.Y[:,:1]*H-960)-X)/w+.5,0,1) if 0 else np.clip(((s.X*W)+.06*(s.Y*H-960)-X)/w+.5,0,1); return (x*x*(3-2*x))[...,None]
    # ---- 5 the roses
    def rose(s,t,sc=1.,at=(0.,0.)):
        A=s.g('oA',lambda:load('rose')); B=s.g('oB',lambda:load('rose_b')); D=s.g('oD',lambda:cv2.GaussianBlur(np.repeat(np.interp(np.arange(608)*4.,[0,900,1550,2432],[.0,.05,.25,.75]).astype('f4')[:,None],416,1),(0,0),14)); DF=s.g('oF',lambda:np.full((608,416),.62,'f4')); al=s.g('oA2',lambda:cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx((cv2.imread('pl/rose_m.png',-1)>5000).astype('u1'),cv2.MORPH_CLOSE,np.ones((45,45),'u1')),np.ones((15,15),'u1')).astype('f4'),(0,0),5))
        z=(1664,2432); T=s.g('oT',lambda:[word(w,k,x,y,z,.78947,(-182.5,0)) for w,k,x,y in (('وكوردةٍ',185,760,1010),('في',185,925,1190),('الثلج',185,690,1190))]); u=t-12.3; e=q5(t,11.6,13.6); c=mix(np.array([985,1000.]),np.array([945,1190.]),e); sz=mix(1.08,.86,e)*(1+.012*u)*sc; c=(c[0]-at[0]/sz,c[1]-at[1]/sz); ar=(c,sz,.05+.04*u,(drift(t,2,8)+58-40*u)*sc,drift(t,5,6)*sc,drift(t,3,.003),.12); M=vmap(D,*ar); MF=vmap(DF,*ar); a=rm(B,M); fa=rm(al,MF)[...,None]; ff=rm(A,MF)
        for (w,x0,x1),t0 in zip(T,W3['e']):
            k=ss(t,t0-.08,t0+.42)
            if k>0: m=bl(rm(w,M,cv2.BORDER_CONSTANT),.9+15*(1-k)**1.6)*k; a=a*(1-m[...,None]*.95)+A3(.92,.94,.95)*(m*.95)[...,None]
        a=a*(1-fa)+ff*fa; a=s.snowf(a,t,.9,.07,620,.72); dr=ss(t,14.0,14.85); return s.look(a*(1-.25*dr),sat=.35*(1-dr)+.05,tint=(.86,.98,1.1),redkeep=1-dr,gam=1.05)
    # ---- 6 back, out of the window, into the room
    def back(s,t):
        D=s.g('rD',lambda:cv2.GaussianBlur(ldepth('room'),(0,0),3)); DB=s.g('rDB',lambda:cv2.GaussianBlur(ldepth('roomB'),(0,0),3)); e=q5(t,14.15,16.12); s1=.92-.025*max(t-16,0); sz=math.exp(mix(math.log(6.2),math.log(s1),e)); w=(1-math.exp(-2.6*(1-e)))/(1-math.exp(-2.6)); w=1-w; w=mix(w,e,.35); c=mix(np.array([225,560.]),np.array([1066,1210.]),w); k=q5(t,16.45,17.45); M=vmap(D*(1-k)+DB*k,c,sz,.12*e,(drift(t,5,8)+10-7*(t-16))*e,drift(t,6,6)*e,drift(t,7,.003)*e,.12)
        lit=1-q5(t,17.72,18.30); hole=None
        xw,yw=540+(225-c[0])*sz,960+(560-c[1])*sz
        if e<1 and xw+104*sz>-60: hole=s.rose(t,mix(1.,.55,e),((xw-540)*.96,(yw-960)*.5))
        wf=1-ss(t,17.95,18.75); r=44*(1-ss(t,14.7,15.75)); return s.roomp(t,M,W3['f'],.004+.996*lit,k,hole,r,wf)
    # ---- 7 the man
    def man(s,t):
        P,D=s.ph(3); D=s.g('pD',lambda:cv2.GaussianBlur(cv2.dilate(D,np.ones((41,41),'u1')),(0,0),16)); u=t-18.4; h,w=P.shape[:2]; g=q5(t,20.6,22.9); sz=.725+.022*u+.10*g; gx,gy=w*.655,h*.365; c=(w/2+66-9*u,h/2-170-9*u); c=(mix(c[0],gx-40,g*.45),mix(c[1],gy+60,g*.35)); M=vmap(D,c,sz,.20,58*math.cos(u*.62)-10,14*math.sin(u*.8)+drift(t,3,4),.016*math.sin(u*.6),.5); p=rm(P,M,cv2.BORDER_CONSTANT)
        lo=np.clip((M[1]-(h-4))/3,0,1); p[...,0]=p[...,0]*(1-lo); p[...,1]=np.maximum(p[...,1],lo*((M[0]>w*.03)&(M[0]<1908+np.maximum(M[1]-h+4,0)*.43))); L,A=np.clip((p[...,0]-.05)*1.12,0,1)**1.2,p[...,1]
        gb=s.g('gb',lambda:(lambda z:(cv2.rectangle(z,(-400,0),(-60,2600),1.,-1),[cv2.rectangle(z,(60+k*250,0),(270+k*250,2600),1.,-1) for k in range(12)],[cv2.line(z,(0,500+k*640),(3200,380+k*640),0.,34) for k in range(4)],bl(cv2.warpAffine(z,np.float32([[1,-.42,520],[0,1,0]]),(3200,2600)),17))[-1])(np.zeros((2600,3200),'f4')))
        sh=cv2.remap(gb,(s.X*W+300+210*u).astype('f4'),(s.Y*H+300+20*math.sin(u*.6)).astype('f4'),cv2.INTER_LINEAR); q=1-ss(t,20.75,21.5)
        op=np.clip(q5(t,18.35,19.75)*2.1-(s.X*.75+.35*(1-s.Y))*.95,0,1); op=op*op*(3-2*op); bg=.93*(1-(1-(.52+.48*sh))*q)*op; L=np.clip(L*(1-(1-(.66+.34*sh))*q)*1.13,0,1)*op
        gl=s.g('gl',lambda:s.glass(P)); G=rm(gl,M,cv2.BORDER_CONSTANT); f=ss(t,20.70,21.95); f2=ss(t,22.42,22.95); Lb=low(p[...,0]*A,5,2); k=np.clip((f*2.0-.60*(1-np.clip(Lb*1.4,0,1))-.45*s.Y)/.95,0,1); k=k*k*(3-2*k); k2=np.clip(f2*1.3-s.n1*.3,0,1); al=A*(1-k); a=bg*(1-al)+L*al; r=G*k*(1-k2); a=a*(1-r)+.05*r
        d=low(a,7,2); inv=bl(np.where(d>.5,.045,.95).astype('f4'),.6); T=s.g('mT',lambda:[bl(txt(q_,'mirza',215,x=x,y=y),.5) for q_,x,y in (('شخصاً',700,335),('ولا',745,1570),('نصّاً',470,1570))])
        for i,(m,t0) in enumerate(zip(T,W3['g'])):
            e=ss(t,t0-.08,t0+.42)
            if e>0: x=(5 if i else -5)*(t-t0); m=cv2.warpAffine(m,np.float32([[1,0,x],[0,1,0]]),(W,H)); m=bl(m,15*(1-e)**1.6+9*ss(t,21.0+.12*i,21.75+.12*i))*e*np.clip(1.6-ss(t,21.0+.12*i,21.75+.12*i)*1.6,0,1); a=a*(1-m)+inv*m if i==0 else a*(1-.62*np.clip(low(m,16)*1.7,0,1)*(1-ss(t,21.1,21.45)))*(1-m)+.94*m
        return s.look(np.repeat(a[...,None],3,2),sat=0,tint=(.98,1.,1.01),con=1.08,gam=1.,vig=.12,hal=0)
    # ---- 8 the snow
    def snow(s,t):
        A=s.g('sA',lambda:load('snow')); B=s.g('sB',lambda:load('snow_b')); D=s.g('sD',lambda:cv2.GaussianBlur(np.repeat(np.interp(np.arange(608)*4.,[0,700,860,2432],[.02,.02,.06,1.]).astype('f4')[:,None],416,1),(0,0),14)); z=(1664,2432); q=QT([(0,100),(840,100),(840,800),(0,800)],[(250,700),(790,700),(700,1360),(-40,1360)]); T=s.g('sT',lambda:[(bl(m,2.2),a,b) for m,a,b in (word(w,k,x,y,z,.78947,(-116.8,0.),q) for w,k,x,y in (('خبراً',250,330,300),('ولا',270,650,600),('أثراً',270,320,600)))])
        u=t-21.9; e=q5(t,24.55,26.45); sz=(.845+.030*u)*math.exp(.50*e); c=(832,mix(1225+8*u,730+175/sz,e)); M=vmap(D,c,sz,.10+.06*u,drift(t,2,7)+30-14*u,drift(t,5,5)+16-8*u,drift(t,3,.003),.4); a=rm(A,M); K=(M[1]-900)/1500; v=q5(t,24.55,26.0)*1.5
        if v>0: k=np.clip((v-(1-K)*.9-s.dis*.35)/.30,0,1)[...,None]; a=a*(1-k)+rm(B,M)*k
        for i,((w,x0,x1),t0) in enumerate(zip(T,W3['h'])):
            q_=ss(t,t0-.08,t0+.36)
            if q_<=0: continue
            m=rm(w,M,cv2.BORDER_CONSTANT)*q_*np.clip(1.5-1.5*ss(t,25.0,25.8)-.5*s.dis*float(t>25.0),0,1); e_=m-cv2.warpAffine(m,np.float32([[1,0,5],[0,1,9]]),(W,H)); a=a*(1-.62*m[...,None])*A3(1.06,1.,.93)**m[...,None]+(np.clip(-e_,0,1)*.35-np.clip(e_,0,1)*.25)[...,None]
        a=s.fogl(a,t,s.fog,.60*ss(t,24.3,26.0),u*16,1.,30*u); a=s.snowf(a,t,.65*ss(t,22.6,24.6),.30,620,.95); return s.look(a,sat=.5,tint=(.88,1.,1.06),gam=1.35,con=1.2,vig=.45)
    # ---- 9 the road
    def road(s,t):
        A=s.g('dA',lambda:load('road')); B=s.g('dB',lambda:load('road_b')); D=s.g('dD',lambda:cv2.GaussianBlur(ldepth('road'),(0,0),6)); z=(1664,2432); T=s.g('dT',lambda:word('وتُنسى',270,570,560,z,.78947,(-248.2,0))); u=t-25.4; sz=.80+.040*u; M=vmap(D,(968,1180),sz,.10+.07*u,drift(t,2,7),drift(t,5,5),drift(t,3,.003),.2); k=q5(t,26.55,27.75); a=rm(A,M) if k<1 else rm(B,M)
        if 0<k<1: a=a*(1-k)+rm(B,M)*k
        m=rm(T[0],M,cv2.BORDER_CONSTANT); q=ss(t,25.85,26.4); m=bl(m,.8+16*(1-q)**1.6)*q; e=ss(t,27.2,28.2)
        if e>0: x=cv2.remap(m,(s.X*W-170*e*s.dis-60*e).astype('f4'),(s.Y*H+26*e*(s.n1-.5)).astype('f4'),cv2.INTER_LINEAR); m=cv2.blur(x,(1+int(110*e),1))*np.clip(1.5-e*1.6-.5*s.dis,0,1)
        a=a*(1-m[...,None]*.85)+A3(.80,.83,.82)*(m*.84)[...,None]; pk=math.exp(-((t-27.0)/.55)**2); a=s.fogl(a,t,s.fog,.16+.34*pk,60+u*18,1.,40*u); a=s.snowf(a,t,.75,.7,620,.9); return s.look(a,sat=.5,tint=(.88,1.,1.06),gam=.95)
    # ---- 10 the voice: one shot, from the dark to the birds
    HAND=(350,790)
    def voice(s,t):
        P,D=s.ph(1); h,w=P.shape[:2]; SH=s.g('kA',lambda:load('shore').mean(2)); SD=s.g('kD',lambda:cv2.GaussianBlur(ldepth('shore'),(0,0),6)); u=t-28.4; e=q5(t,30.6,34.2); sz=mix(1.00+.012*u,.86,e)+.016*max(t-33.4,0)*ss(t,33.4,35); c=(w*mix(.455,.405,e),h*mix(.36,.305,e)); M=vmap(D,c,sz,.12,drift(t,2,6)+24-5*u,drift(t,4,5),drift(t,3,.003),.4); p=rm(P,M,cv2.BORDER_CONSTANT); L,A=np.clip(p[...,0],0,1)**1.15,p[...,1]
        hx,hy=s.hand(t,c,sz); g=ss(t,28.7,31.2); lt=np.clip(1.25-np.hypot((s.X-(.22+.30*g))/.62,(s.Y-.60)/.42),0,1)**1.3; dk=L*A*lt*(.10+1.0*g)*ss(t,28.35,29.2)
        op=q5(t,31.15,32.75); R=np.hypot(s.X*W-hx,(s.Y*H-hy)*.86); lm=np.clip((op*2350-R)/760+.35*op,0,1); lm=lm*lm*(3-2*lm) if op>0 else np.zeros_like(R); core=np.exp(-(R/(60+420*op))**2)*math.sin(math.pi*min(op*1.05,1))**1.0 if op>0 else 0.
        a=np.repeat(dk[...,None],3,2); a=s.fogl(a,t,s.smk,.14*g*(1-op),u*18+40,1.2)
        if op>0:
            v=t-31.35; N=vmap(SD,(832,1190),.84+.007*v,.12,22-6*v+drift(t,2,5),drift(t,4,4),drift(t,3,.002),.1); b=np.clip(rm(SH,N)*1.10+.03,0,1)
            for i,sc,ox,oy,fv,op_ in s.flocks(v):
                i=177.9-abs(i%355.8-177.9); i0=min(int(i),176); k=min(i-i0,1.); m=(s.bd[i0].astype('f4')*(1-k)+s.bd[i0+1].astype('f4')*k)[:,::-1]/255; m=cv2.warpAffine(m,np.float32([[sc,0,ox],[0,sc,oy]]),(W,H),flags=cv2.INTER_CUBIC); b=b*(1-np.clip(m,0,1)*op_*np.clip((s.Y*H-735)/70,0,1)*ss(v,.15,.7))
            fade=np.clip((M[1]/h-.80)/.20,0,1); A2=A*(1-fade*fade*(3-2*fade)); q=b*(1-A2)+np.clip(L,0,1)*A2; a=a*(1-lm[...,None])+(q*lm)[...,None]+(core*.55)[...,None]*A3(.86,.95,1.)
        d=low(a.mean(2),14); ink=np.clip((d-.30)/.2,0,1); T=s.g('vT7',lambda:[bl(txt(q_,'mirza',k,x=x,y=y),.6) for q_,k,x,y in (('فأشهدُ',190,745,360),('أنّني',190,375,360),('حُرٌّ',250,765,385),('وحيٌّ',250,420,385),('حين',165,712,625),('أُنسى',165,425,625))])
        for i,(m,t0) in enumerate(zip(T,W3['j'])):
            q_=ss(t,t0-.08+(.02 if i==2 else 0),t0+.44); f=1-ss(t,31.18,31.60) if i<2 else 1.
            if q_*f>0: m=bl(m,.4+14*(1-q_)**1.6)*q_*f; a=a*(1-m[...,None])+(m*(mix(.90,.045,ink) if i>1 else .90))[...,None]
        fu=min(max((t-28.5)/(31.30-28.5),0),1)
        if 0<fu and op<.6 and not getattr(s,'nof',0):
            e2=1-(1-fu)**1.5; sw=(1-fu)**.8; x=hx+sw*150*math.sin(fu*8.6+2.6)-10*sw; y=-260+(hy+262)*e2; an=1.15*fu+sw*.75*math.sin(fu*8.6+3.9)-.35; f=s.feat(x,y,.235*sz,an,1-.45*sw*(.5+.5*math.sin(fu*8.6)),7*(1-fu)**1.4+7*op); al=(1-ss(op,.05,.55)); lt2=(.30+.70*fu); a=a*(1-f[...,1:]*al)+(f[...,:1]*lt2*al*1.1)*A3(1.,.98,.94)
        a=s.motes(a,t,.8*g*(1-op)); return s.look(a*(1-ss(t,37.35,38.5)),sat=.4*(1-op),tint=(mix(.93,1.,op),1.-.005*op,mix(1.05,.97,op)),con=1.11,vig=.33)
    def hand(s,t,c,sz): return 540+(s.HAND[0]-c[0])*sz,960+(s.HAND[1]-c[1])*sz
    def flocks(s,v): return ((v*30+8,2.3,-2420-105*v,190-30*v,1,.93),(v*30+40,1.35,-1300-52*v,560-18*v,1,.75),(v*26+90,3.2,-3330-250*v,60-50*v,1,.95))
    # ---- the film
    def shot(s,t):
        if t<1.75: return s.A(t)
        if t<5.18:
            y,al=None,None; st,M,sz,cy,d=s.stone(t); f,al=s.fall(t,sz,cy)
            if d<1:
                a=s.A(t); J=960+(0-cy)*sz; m=np.clip((s.Y*H-(J-420))/520,0,1); m=(m*m*(3-2*m))[...,None]; dk=1-.72*np.exp(-((s.Y*H-J+120)/330)**2)[...,None]*min(1,4*d*(1-d)+.4); st=(a*(1-m)+st*m)*dk
            return st*(1-al)+f
        if t<6.62:
            f,g=s.fly(t,.835+.030*ss(t,3.4,6.4)); b=s.stone(t)[0] if g<.60 else s.church(t); f0=np.clip(f[...,1]*(1+.5*ss(g,.3,.55)),0,1); cv=ss(g,.44,.56)*(1-ss(g,.62,.80)); lum=f[...,0]*.92+(f0-f[...,1])*.5; col=lum[...,None]*A3(1.10,1.,.90); a=b*(1-f0[...,None])+col; full=A3(.62,.56,.50)*(.82+.25*low(f[...,0],60)[...,None]); return a*(1-cv)+(b*(1-np.maximum(f0,cv)[...,None])+np.maximum(col,full*cv))*cv
        if t<10.75: return s.church(t)
        if t<11.20:
            a=s.station(t,.80,(540,935))
            if t<10.80: return a
            k=s.edge(mix(1350,-330,ss(t,10.72,11.20)),260); return a*(1-k)+s.train(t)*k
        if t<12.15: return s.train(t)
        if t<12.72: k=s.edge(mix(1350,-330,ss(t,12.12,12.74)),240); return s.train(t)*(1-k)+s.rose(t)*k
        if t<14.15: return s.rose(t)
        if t<18.35: return s.back(t)
        if t<18.80: return s.man(t)+s.back(t)*float(1-ss(t,18.35,18.8))
        if t<21.85: return s.man(t)
        if t<23.05:
            v=ss(t,21.85,23.05); k=np.clip((v*2.0-(1-s.Y)*.80-.12*s.dis)/1.08,0,1); k=(k*k*(3-2*k))[...,None]; return s.man(t)*(1-k)+s.snow(t)*k
        if t<25.35: return s.snow(t)
        if t<26.30: k=ss(t,25.35,26.30); hz=np.exp(-((s.Y*H-600)/560)**2)[...,None]; q=math.sin(math.pi*k); a=s.snow(t)*(1-k)+s.road(t)*k; f=q*(.30+.62*hz); return a*(1-f)+A3(.755,.74,.70)*f
        if t<28.35: return s.road(t)*float(1-ss(t,27.35,28.35))
        return s.voice(t)
    FAST=((2.95,4.35,10),(5.5,6.62,6),(9.1,10.5,9),(10.72,11.2,5),(12.12,12.74,5),(14.45,15.85,10))
    def frame(s,t,i=0,n=None):
        k=next((x[2] for x in s.FAST if x[0]<=t<x[1]),1); k=min(k,n) if n else k; a=0
        for j in range(k): a=a+s.shot(t+((j+.5)/k-.5)*.6/FPS if k>1 else t)/k
        return (s.finish(a,i)*255+.5).astype('u1')
if __name__=='__main__':
    import sys,time
    o,w,ts=sys.argv[1],int(sys.argv[2]),[float(x) for x in sys.argv[3].split(',')]; F=Film(); L=[]; T0=time.time()
    for t in ts: L.append(cv2.resize(F.frame(t,int(t*30),int(sys.argv[4])),(w,w*16//9),interpolation=cv2.INTER_AREA)); cv2.putText(L[-1],f'{t:.2f}',(4,14),0,.45,(0,255,255),1)
    c=int(sys.argv[5]); L+=[L[0]*0]*((-len(L))%c); cv2.imwrite(o,np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)])); print(o,len(ts),round(time.time()-T0))
