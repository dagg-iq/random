"""Third pass: the bird's word is drawn out like a wing; at the end the dust of the light becomes a flock that writes the last line, and leaves."""
import film8
from film8 import *
from birds import Flock
Film8=film8.Film
def tone(L,k=1.):
    """one light for the whole of the last place: slate in the shade, pale gold in the sun"""
    L=np.clip(L,0,1.4)[...,None]; w=np.clip(L*1.25-.12,0,1); return L*((1-w)*A3(1.08,.98,.90)+w*A3(.84,.985,1.08))
class Film(Film8):
    # ---- 2 the bird
    def kash(s):
        m=txt('طائـــــــــــرٍ','mirza',196,x=530,y=1535); c=np.nonzero(m.max(0)>.1)[0]; x0,x1=c.min(),c.max(); col=(m>.5).sum(0); f=np.abs(col-np.median(col[x0:x1]))<=2; run=best=(0,0); a=None
        for x in range(x0,x1+2):
            if f[x] and a is None: a=x
            if (not f[x]) and a is not None:
                if x-a>best[1]-best[0]: best=(a,x)
                a=None
        a,b=best; ys=np.nonzero(m[:,(a+b)//2]>.5)[0]; cy=ys.mean(); gx,gy=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); u=np.clip((gx-a)/(b-a),0,1); d=np.clip(np.sin(np.pi*u),0,1)**1.5*(1-.25*(u-.5)); near=np.exp(-((gy-cy-24*d)/60)**4)      # the stroke bends and swells the way a pen would do it
        return cv2.remap(m,gx,(cy+(gy-cy-24*d*near)/(1+.42*np.sin(np.pi*u)**2*near)).astype('f4'),cv2.INTER_LINEAR)
    def stonep(s,t,cy,sz,h,g):
        P,B,sh,_=s.fpre(); D=s.g('fD',lambda:ldepth('featherB')); z=(1664,2432)
        def mk():
            T=[word(w,k,x,y,z,.78947,(-116.8,0)) for w,k,x,y in (('تُنسى',178,790,420),('كمصرعِ',185,355,435))]; m=cv2.warpAffine(s.kash(),np.float32([[1/.78947,0,116.8/.78947],[0,1/.78947,0]]),z); xs=np.where(m.max(0)>.1)[0]; return T+[(m,xs.min(),xs.max())]
        T=s.g('fT9',mk); rot=-.03+.02*(t-4); M=vmap(D,(832,cy),sz,.22,drift(t,1,9),drift(t,2,7),rot,.25); b=rm(B,M); lf=h+g*1.3
        if lf<1: N2=(M[0]-lf*170,M[1]-lf*130); sw=lens(rm(sh,N2,cv2.BORDER_REPLICATE),lf*34); b=b*(1-(1-sw)*(1-lf)**1.5)
        L=low(b,3,2)
        for i,((w,x0,x1),t0) in enumerate(zip(T,W3['b'])):
            p=(t-t0+.10)/(.46 if i<2 else .72); p=p if i<2 else p**.9 if p>0 else p
            if p>0: m=rm(w,M,cv2.BORDER_CONSTANT)*s.wipe(M,x0,x1,p,soft=.4 if i<2 else .16,n=.30 if i<2 else .06)*np.clip(1.12-.22*np.clip(rm(s.g('cn',lambda:np.tile(noise(2.0,31),(2,2))[:2432,:1664].copy()),M)-.4,0,2),0,1); m=bl(m,.9)*np.clip(.72+L*1.6,0,1); b=b*(1-m)+.84*np.clip(.55+1.15*b,0,1.25)*m
        return s.look(np.repeat(b[...,None],3,2),sat=.3,tint=(.9,1.,1.1),gam=1.2,vig=.6),M
    # ---- 11 the light, the flock
    def cam(s,t):
        P,_=s.ph(1); h,w=P.shape[:2]; u=t-28.4; e=q5(t,30.6,34.2); sz=mix(1.00+.012*u,.86,e)+.016*max(t-33.4,0)*ss(t,33.4,35); return (w*mix(.455,.405,e),h*mix(.36,.305,e)),sz
    def palm(s,t): c,z=s.cam(t); x,y=s.hand(t,c,z); return x,y
    def rise(s,t): return 900*q5(t,32.95,35.25)
    def sky(s,t,dy):
        V=s.g('sky',lambda:np.load('pl/sky.npy',mmap_mode='r')); i=min(max((t-31.1)*23.5,0),178.9); i0=int(i); k=i-i0; a=(V[i0].astype('f4')*(1-k)+V[i0+1].astype('f4')*k)/255; z=1.84*(1+.010*(t-31)); x0=20+4*(t-31); return cv2.warpAffine(a,np.float32([[z,0,-x0*z*.9],[0,z,1130+dy-1080*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    def flock(s): return s.g('flock',lambda:Flock(s.palm))
    def after(s,t):
        P,D=s.ph(1); h,w=P.shape[:2]; SH=s.g('kA',lambda:load('shore').mean(2)); SD=s.g('kD',lambda:cv2.GaussianBlur(ldepth('shore'),(0,0),6)); u=t-28.4; v=t-31.35; dy=s.rise(t); hx,hy=s.palm(t); op=q5(t,31.15,32.75); T2=np.float32([[1,0,0],[0,1,dy]])
        # sky
        a=s.sky(t,dy); L=np.clip(a.mean(2)*1.42-.10,0,1.3); L=L**.86; a=tone(L)*.62+.38*np.clip(a*1.35-.06,0,1.3)*A3(.95,1.,1.03); sx,sy=590,390+dy; g=np.exp(-(((s.X*W-sx)/520)**2+((s.Y*H-sy)/430)**2)); a=a+(g*(.10+.16*ss(t,31.6,34.5)))[...,None]*A3(.76,.95,1.08)+(np.exp(-(((s.X*W-560)/480)**2+((s.Y*H-420)/210)**2))*.20*ss(t,31.5,32.0)*(1-ss(t,33.1,33.7))+np.exp(-(((s.X*W-540)/430)**2+((s.Y*H-760)/380)**2))*.16*ss(t,33.5,34.2))[...,None]*A3(.88,.98,1.05)
        if dy<880:
            N=vmap(SD,(832,1190),.84+.007*v,.12,22-6*v+drift(t,2,5),drift(t,4,4),drift(t,3,.002),.1); b=np.clip(rm(SH,N)*1.10+.03,0,1); ky=N[1]; m=np.clip((ky-1090)/260,0,1); m=m*m*(3-2*m); b,m=[cv2.warpAffine(q,T2,(W,H),borderMode=cv2.BORDER_CONSTANT) for q in (b,m)]; hz=np.exp(-((s.Y*H-1105-dy)/95)**2)
            gl=np.exp(-((s.X*W-560)/330)**2); bc=tone(np.clip(b*(.70+.34*gl),0,1.2)); a=a*(1-m[...,None])+bc*m[...,None]; a=a*(1-.46*hz[...,None])+.46*hz[...,None]*A3(.74,.86,.94)
            c,sz=s.cam(t); M=vmap(D,c,sz,.12,drift(t,2,6)+24-5*u,drift(t,4,5),drift(t,3,.003),.4); p=rm(P,M,cv2.BORDER_CONSTANT); fd=np.clip((M[1]/h-.80)/.20,0,1); A=p[...,1]*(1-fd*fd*(3-2*fd)); Lm=np.clip(p[...,0],0,1)**1.15; T3=np.float32([[1,0,0],[0,1,dy*1.12]]); A,Lm=[cv2.warpAffine(q,T3,(W,H)) for q in (A,Lm)]; Ab=low(A,9,2); rim=np.clip(A-cv2.warpAffine(Ab,np.float32([[1,0,9],[0,1,13]]),(W,H)),0,1)*A
            a=a*(1-A[...,None])+tone(np.clip(Lm*.98+rim*.30*Lm**.5,0,1.1))*A[...,None]
        core=math.exp(-((t-31.75)/.42)**2); R=np.hypot(s.X*W-hx,s.Y*H-hy); a=a+(core*.42*np.exp(-(R/260)**2))[...,None]*A3(.80,.97,1.06)
        a=s.look(a,sat=.86,tint=(.985,.995,1.0),con=1.10,vig=.36,hal=.14); return a
    def birds(s,a,t):
        """dust while it is dark, birds as soon as there is light"""
        F=s.flock(); dy=s.rise(t); m=F.mask(t,dy,3,.15) if 33.1<t<34.95 else F.mask(t,dy,20 if t<32.9 else 12)
        if t<35.2:                                                          # they fly behind him; only round the palm they are in front
            P,D=s.ph(1); h,w=P.shape[:2]; c,sz=s.cam(t); hx,hy=s.palm(t); hy2=hy+dy*1.12; A=cv2.warpAffine(P[...,1],np.float32([[sz,0,540-c[0]*sz+24-5*(t-28.4)],[0,sz,960-c[1]*sz+dy*1.12]]),(W,H)); m=m*(1-A*np.clip(np.maximum((np.hypot(s.X*W-hx,s.Y*H-hy2+40)-150)/70,(s.X*W-hx-150)/40),0,1))
        for w,k,oy in F.body(t):
            if k>0: w=w if abs(oy)<.5 else cv2.warpAffine(w,np.float32([[1,0,0],[0,1,oy]]),(W,H)); m=1-(1-m)*(1-bl(w,2.2)*.52*k)
        if t>36.6: m=m*(1-ss(t,36.6,37.5))
        d=low(a.mean(2),20); ink=np.clip((d-.16)/.16,0,1)[...,None]; far=np.clip((t-36.0)/1.0,0,1)*.25; col=(1-ink)*A3(.80,.93,1.)*.95+ink*(A3(.055,.050,.050)+far*d[...,None]); lit=low(a.mean(2),7)[...,None]; col=col+ink*np.clip(lit-.70,0,.4)*A3(.10,.16,.22); return a*(1-m[...,None]*.96)+col*(m[...,None]*.96)
    def dust(s,a,t):
        """the motes of the beam hear the word, and come to his hand"""
        q=s.g('dst',lambda:np.random.default_rng(9).uniform(0,1,(1100,6))); hx,hy=s.palm(t); m=np.zeros((H//2,W//2),'f4'); f=np.zeros_like(m); T0=30.05+1.0*q[:,0]; u=np.clip((t-T0)/(.75+.35*q[:,1]),0,1); e=u**2.1; th=q[:,2]*6.28+2.6*e; R=(170+760*q[:,3]**.7)*(1-e); X=hx+R*np.cos(th)*.8-150*(1-e)*(q[:,4]-.1); Y=hy-20+R*np.sin(th)*.75-330*(1-e)*q[:,5]; b=np.clip(u*5,0,1)*np.clip((1-u)*5,0,1)*(.35+.65*np.sin(9*t+q[:,1]*40)**2)*(.35+.65*q[:,4])
        for x,y,r,k in zip(X/2,Y/2,.45+1.05*q[:,5]**4,b):
            if k>.02: cv2.circle(m,(int(x*16),int(y*16)),int(r*16),float(k),-1,cv2.LINE_AA,4)
        c=float(ss(t,30.5,31.5)); g=np.exp(-(np.hypot(s.X*W-hx,(s.Y*H-hy+10)*1.1)/(95+60*c))**2)*c*.55*(1-ss(t,31.6,31.9)); m=cv2.resize(m,(W,H),interpolation=1); P,D=s.ph(1); h,w=P.shape[:2]; c2,sz=s.cam(t); u2=t-28.4; A=cv2.warpAffine(P[...,1],np.float32([[sz,0,540-c2[0]*sz],[0,sz,960-c2[1]*sz]]),(W,H)); near=np.exp(-(np.hypot(s.X*W-hx,s.Y*H-hy)/190)**2); m=m*(1-A*.93*(1-near)); return a+((m+low(m,8)*1.6)*1.05+g)[...,None]*A3(.76,.94,1.05)
    def voice(s,t):
        a=Film8.voice(s,t)
        if 30.05<t<32.0: a=s.dust(a,t)
        if t>31.15: a=s.birds(a,t)
        if t>35.6:                                                          # one feather is left; the light goes out round it, and it falls into the first shot again
            a=a*(1-.965*ss(t,36.9,38.05)); g=(t-35.7)/2.95; sw=1-.45*g; x=555+215*sw*math.sin(g*7.0+.6); y=-420+1720*g**.95; an=.20+.60*sw*math.sin(g*7.0+2.0); f=s.feat(x,y,.50+.16*g,an,1-.42*(.5+.5*math.sin(g*7.0-.4)),max(10*(1-g*2.6),0)+.6); al=f[...,1]; al=bl(al,.7)*np.clip((bl(al,12)-.40)/.22,0,1); q=tone(np.clip(f[...,0],0,1)**1.25*(.80+.22*ss(t,37.0,38.0))); a=a*(1-al[...,None])+q*al[...,None]
        return a*(1-ss(t,38.0,38.55))
    FAST=Film8.FAST+((33.15,34.9,4),)
film8.Film=Film; film7.Film=Film
if __name__=='__main__':
    import sys,time
    o,w,ts=sys.argv[1],int(sys.argv[2]),[float(x) for x in sys.argv[3].split(',')]; F=Film(); L=[]; T0=time.time()
    for t in ts: L.append(cv2.resize(F.frame(t,int(t*30),int(sys.argv[4])),(w,w*16//9),interpolation=cv2.INTER_AREA)); cv2.putText(L[-1],f'{t:.2f}',(4,14),0,.45,(0,255,255),1)
    c=int(sys.argv[5]); L+=[L[0]*0]*((-len(L))%c); cv2.imwrite(o,np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)])); print(o,len(ts),round(time.time()-T0))
