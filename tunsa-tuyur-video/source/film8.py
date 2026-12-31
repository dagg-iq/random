"""Second pass on two places: the trace is written in wet sand and a real wave takes it; the voice starts in his palm."""
from film7 import *
import film7
from film7 import Film as Base7
from scipy.interpolate import PchipInterpolator as PC
J8=W3['j']; W3['j']=(99,99)+J8[2:]                       # the first two words are set here, not in the older version
class Film(Base7):
    nof=1
    # ---- 8 the wave
    WF=PC([21.6,22.0,22.8,23.3,24.3,24.8,25.1,25.4,25.7,26.05,26.4],[118,104,12,3,7,13,25,60,97,124,140])
    def wv(s,f):
        V=s.g('wv',lambda:np.load('pl/wave.npy',mmap_mode='r')); i=int(f); k=f-i; a=np.array(V[i]); i2=min(i+1,149)
        if k<.03: return a.astype('f4')/255
        b=np.array(V[i2])
        if s.__dict__.get('_wi')!=i:                                    # slow motion: every in-between frame is moved along, not cross-faded
            ga,gb=[cv2.cvtColor(cv2.resize(x,(540,960),interpolation=3),6) for x in (a,b)]; d=cv2.DISOpticalFlow_create(1); s._wi=i; s._wf=[cv2.resize(cv2.GaussianBlur(d.calc(p,q,None),(0,0),2),(W,H))*2 for p,q in ((ga,gb),(gb,ga))]
        fa,fb=s._wf; gx,gy=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); w=lambda im,fl,u:cv2.remap(im,gx-fl[...,0]*u,gy-fl[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype('f4')/255
        return w(a,fa,k)*(1-k)+w(b,fb,1-k)*k
    def carve(s):
        """the words are what the last wave left behind: a thin skin of its own foam"""
        V=np.load('pl/wave.npy',mmap_mode='r'); q=np.array(V[0][760:1560,110:330]).astype('f4')/255; q=np.hstack([q,q[:,::-1]]); q=np.vstack([q,q[::-1]]); q=np.tile(q,(2,4,1))[:H,:W]; s.c['foam']=q
        n1,n2,n3,n4=noise(1.5,41),noise(5,42),noise(13,43),noise(13,44); gx,gy=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); O=[]
        for w,k,x,y in (('خبراً',285,785,915),('ولا',265,880,1250),('أثراً',265,588,1250)):
            m=txt(w,'mirza',k,x=x,y=y); xs=np.where(m.max(0)>.1)[0]; m=cv2.remap(m,gx+n3*.6,gy+n4*.6,cv2.INTER_LINEAR); al=np.clip((bl(m,2.0)+.035*n1+.030*n2-.46)/.20,0,1); pit=np.clip((n2*.55+n1*.75-1.75)/.35,0,1)*np.clip(bl(m,4)*3-1.6,0,1); al=al*(1-.7*pit)
            far=bl(m,13); bub=np.clip((n1-1.75)/.4,0,1)*np.clip(far*2.6,0,1)*(1-np.clip(bl(m,3)*3,0,1)); al=np.maximum(al,bub*.75); O.append((al.astype('f4'),xs.min(),xs.max()))
        return O
    def snow(s,t):
        f=float(np.clip(s.WF(np.clip(t,21.6,26.4)),0,149)); a=s.wv(f); R=s.g('wt',lambda:np.load('pl/wavet.npy')); WM=s.g('wm',lambda:np.load('pl/wavem.npy')); i=min(int(f),148); dx,dy=R[i]*(1-f+i)+R[i+1]*(f-i); C=s.g('cv',s.carve); T2=np.float32([[1,0,dx],[0,1,dy]]); mv=lambda x:cv2.warpAffine(x,T2,(W,H),borderMode=cv2.BORDER_REPLICATE)
        if t>22.7:
            wet=lambda j:cv2.resize(WM[j],(W,H),interpolation=cv2.INTER_CUBIC).astype('f4')/255; wm=wet(i)*(1-f+i)+wet(i+1)*(f-i); wm=np.clip(bl(wm,5)*1.6-.10,0,1)
            if t>23.35:                                                    # what the water has touched stays blank
                j0=6; A=s.g('wacc',lambda:np.maximum.accumulate(np.stack([cv2.resize(cv2.warpAffine(WM[j],np.float32([[1,0,-R[j][0]/4],[0,1,-R[j][1]/4]]),(270,480),borderMode=cv2.BORDER_REPLICATE),(270,480)) for j in range(j0,150)]),0)); q=A[max(i-j0,0)].astype('f4')/255*(1-f+i)+A[max(i+1-j0,0)].astype('f4')/255*(f-i); wm=np.maximum(wm,np.clip(mv(cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC))*1.5-.1,0,1))
            dry=1-wm; fo=s.c['foam']; fo=mv(fo)
            for (al,x0,x1),t0 in zip(C,W3['h']):
                p=(t-t0+.14)/.50
                if p<=0: continue
                g=dry
                if p<1: gx=s.X*W; q=np.clip((p*1.55-(x1+20-gx)/(x1-x0+40)-.12*s.n1)/.42,0,1); g=mv((q*np.ones((H,W),'f4')).astype('f4'))*dry
                m=mv(al)*g; sh=cv2.warpAffine(bl(m,6),np.float32([[1,0,1],[0,1,2]]),(W,H)); a=a*(1-.40*sh[...,None]*dry[...,None]); a=a*(1-m[...,None])+fo*(m*1.04)[...,None]
        L=a.mean(2); z=1.035+.012*(t-22); M=cv2.getRotationMatrix2D((620,1010),drift(t,3,.18),z); M[0,2]+=drift(t,2,4); M[1,2]+=drift(t,5,4); a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        return s.look(a,sat=.30,tint=(.90,1.,1.07),gam=1.42,con=1.20,vig=.42,hal=.05)
    # ---- 10 the voice, before the light
    def mic(s):
        m=np.zeros((1896,1536),'f4'); q=lambda *p:np.int32([[x*1.789,y*1.789] for x,y in p]); cv2.circle(m,(666,1000),64,1.,-1); cv2.fillPoly(m,[q((108,636),(206,596),(250,640),(128,662))],1.); cv2.polylines(m,[q((116,652),(84,668),(62,694),(48,730),(40,775),(37,830))],False,.8,13); m=m*np.clip(np.hypot(np.arange(1536)[None]-190,np.arange(1896)[:,None]-1160)/110-.1,0,1).astype('f4'); return bl(cv2.resize(m,None,fx=.75,fy=.75,interpolation=3),1.3)
    def voice(s,t):
        op=q5(t,31.15,32.75)
        if t>=32.35: return s.after(t)
        P,D=s.ph(1); h,w=P.shape[:2]; u=t-28.4; e=q5(t,30.6,34.2); z1=mix(1.00+.012*u,.86,e)+.016*max(t-33.4,0)*ss(t,33.4,35); c1=(w*mix(.455,.405,e),h*mix(.36,.305,e)); b=q5(t,28.0,31.55); b=1-b; sz=z1*math.exp(.58*b); c=(mix(c1[0],470,b),mix(c1[1],730,b)); M=vmap(D,c,sz,.12,drift(t,2,6)+24-5*u,drift(t,4,5),drift(t,3,.003),.4); p=rm(P,M,cv2.BORDER_CONSTANT); mic=rm(s.g('mic',s.mic),M,cv2.BORDER_CONSTANT); fd=np.clip((M[1]/h-.80)/.20,0,1); L,A=np.clip(p[...,0],0,1),p[...,1]*(1-fd*fd*(3-2*fd)); A=np.maximum(A,mic); L=L*A
        hx,hy=s.hand(t,c,sz); px,py=s.X*W,s.Y*H; on=ss(t,28.3,29.5); fc=ss(t,29.7,31.0)
        # the beam comes from above on the left and lands in the palm
        bx,by=hx-430*sz**.3,-260.; vx,vy=hx-bx,hy-by; n=math.hypot(vx,vy); al=((px-bx)*vx+(py-by)*vy)/n; pr=np.abs((px-bx)*vy-(py-by)*vx)/n; wd=60+.135*np.clip(al,0,None); beam=np.exp(-(pr/wd)**2.4)*np.clip(1.15-np.clip(al-n*1.0,0,None)/(560*sz),0,1)
        rx,ry=(px-hx)/(430*sz),(py-hy)/(400*sz); lt=np.exp(-(rx*rx+ry*ry)*1.05); fx,fy=540+(640-c[0])*sz,960+(500-c[1])*sz; lf=np.exp(-(((px-fx)/(330*sz))**2+((py-fy)/(420*sz))**2))
        li=on*(.10*lt+.74*lt*(.35+.65*beam))+fc*.92*lf; Lc=np.clip(L*1.12-.05,0,1)**1.45; Ab=low(A,10,2); rl=np.clip(A-cv2.warpAffine(Ab,np.float32([[1,0,20],[0,1,24]]),(W,H)),0,1)*A; body=Lc*li+rl*(.55*Lc+.05)*(on*lt+fc*lf)*1.1
        sm=np.zeros((H,W,3),'f4'); sm=s.fogl(sm,t,s.smk,1.,u*15+40,1.1)[...,0]; sm2=s.fogl(np.zeros((H,W,3),'f4'),t,s.fog,1.,60+u*12,1.,30*u)[...,0]; v=on*(beam*(.20+.55*low(sm,3,2)+.42*low(sm2,3,2))*np.clip(1.1-al/(n*1.7),.15,1)); amb=(.030+.05*sm)*on
        warm,cool=A3(1.07,.985,.86),A3(.62,.82,1.12); a=(amb*(1-A*.8))[...,None]*cool+(v*(1-.80*A))[...,None]*A3(1.03,.99,.91)+body[...,None]*warm; a=a+(v*A*.16)[...,None]*warm
        # dust turning in the beam
        ms=s.motes(np.zeros((H,W,3),'f4'),t,1.)[...,1]; a=a+(ms*(.22+1.9*beam)*on)[...,None]*A3(1.,.96,.88)
        T=s.g('vT8',lambda:[bl(txt(q,'mirza',k,x=x,y=y),.6) for q,k,x,y in (('فأشهدُ',235,712,345),('أنّني',235,278,345),('حُرٌّ',250,765,385))])
        for i,(m,t0) in enumerate(zip(T[:2],J8)):
            q=ss(t,t0-.08,t0+.50); f=1-ss(t,31.18,31.60)
            if q*f>0: m=bl(m,.4+16*(1-q)**1.6)*q*f; g=low(m,34)*.20; a=a*(1-.9*m[...,None])+((m*(.80+.16*np.clip(beam*1.4,0,1)))[...,None]*A3(1.,.975,.92))+(g*q)[...,None]*A3(1.,.93,.82)
        # the feather again, right in front of the lens
        g=(t-28.45)/1.75
        if 0<g<1:
            f=s.feat(60+130*math.sin(g*3.1),-760+3300*g**1.08,1.35,.75-.9*g,.9,11); lum=(f[...,0]*(.18+.75*np.exp(-((py-620)/520)**2)))[...,None]; a=a*(1-f[...,1:]*.97)+lum*warm*on
        a=s.look(a,sat=.80,tint=(1.,1.,1.),con=1.10,vig=.30,hal=.12)
        if op>0: R=np.hypot(s.X*W-hx,(s.Y*H-hy)*.86); lm=np.clip((op*2350-R)/760+.35*op,0,1); k=np.maximum(lm*lm*(3-2*lm),ss(t,31.85,32.3))[...,None]; a=a*(1-k)+s.after(t)*k
        return a
    def after(s,t): return Base7.voice(s,t)
    def shot(s,t):
        if 21.6<=t<23.2:
            m=s.man(min(t,22.99)) if t<23.0 else None
            if m is None: return s.snow(t)
            q=ss(t,22.0,23.0); m=cv2.warpAffine(m,np.float32([[1,0,-300*q*q],[0,1,-460*q*q]]),(W,H),borderMode=cv2.BORDER_REPLICATE); k=ss(t,21.75,22.55)
            if k<=0: return m
            a=s.snow(t); gl=np.clip(m.mean(2)/.86,0,1)[...,None]; return m*(1-k)+a*(gl**1.0)*k
        if 23.2<=t<25.60: return s.snow(t)
        if 25.60<=t<26.40:
            k=ss(t,25.60,26.40); hz=np.exp(-((s.Y*H-600)/560)**2)[...,None]; q=math.sin(math.pi*k); a=lens(s.snow(t).astype('f4'),60*ss(t,25.6,26.15))*(1-k)+s.road(t)*k; f=q*(.34+.58*hz); return a*(1-f)+A3(.755,.74,.70)*f
        return super().shot(t)
    FAST=Base7.FAST+((22.0,22.85,4),(25.05,25.95,5),(28.45,30.15,8))
film7.Film=Film
if __name__=='__main__':
    import sys,time
    o,w,ts=sys.argv[1],int(sys.argv[2]),[float(x) for x in sys.argv[3].split(',')]; F=Film(); L=[]; T0=time.time()
    for t in ts: L.append(cv2.resize(F.frame(t,int(t*30),int(sys.argv[4])),(w,w*16//9),interpolation=cv2.INTER_AREA)); cv2.putText(L[-1],f'{t:.2f}',(4,14),0,.45,(0,255,255),1)
    c=int(sys.argv[5]); L+=[L[0]*0]*((-len(L))%c); cv2.imwrite(o,np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)])); print(o,len(ts),round(time.time()-T0))
