import numpy as np,cv2,json,os,sys,math,subprocess
from PIL import Image,ImageDraw,ImageFont
from exr import load
from timeline import *
from sky7 import sunpos,ember
cv2.setNumThreads(1)
W,H=1080,1920; R=os.environ.get('RDIR','../r/'); SM='../r/'; F_=os.path.join('..','fonts','Gulzar.ttf'); STK=5; F2=os.path.join('..','fonts','ArefRuqaa-700.ttf')
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*x
def eo(x,p=3): x=min(max(x,0),1); return 1-(1-x)**p
G=lambda x,s: cv2.GaussianBlur(x,(0,0),s) if s>.15 else x
def gb(x,s):  # large blur, cheap
    k=max(1,int(s/4)); 
    if k<=1: return G(x,s)
    h,w=x.shape[:2]; y=cv2.resize(x,(max(2,w//k),max(2,h//k)),interpolation=cv2.INTER_AREA); return cv2.resize(G(y,s/k),(w,h),interpolation=cv2.INTER_LINEAR)
YY,XX=np.mgrid[0:H,0:W].astype('f'); NX=(XX-W/2)/(H/2); NY=(YY-H/2)/(H/2); RAD=np.hypot(NX,NY)
def noise2(seed,f,oct=5,w=W,h=H,per=.55):
    r=np.random.default_rng(seed); o=np.zeros((h,w),'f'); a=1.
    for k in range(oct): n=int(f*2**k); q=r.random((max(2,n*h//w+2),n+2)).astype('f'); o+=a*(cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC)-.5); a*=per
    return (o-o.min())/(o.max()-o.min())
NB=noise2(1,6); ND=noise2(2,40,4); NF=noise2(3,3,6,2048,2048)
tri=lambda v: (1000+1000*(2/np.pi)*np.arcsin(np.sin(np.asarray(v,'f')*np.pi/2000)*.9999)).astype('f')
# ---------------------------------------------------------------- camera
class Cam:
    def __init__(s,d,f,sub=0.):
        a=json.load(open(f'{d}/{f:04d}.json')); m=np.array(a['m']); l=a['lens']
        p=f'{d}/{f+1:04d}.json'
        if sub and os.path.exists(p): b=json.load(open(p)); m=m*(1-sub)+np.array(b['m'])*sub; l=l*(1-sub)+b['lens']*sub
        s.R=m[:3,:3]; s.p=m[:3,3]; s.f=H*l/36.
    def proj(s,P): q=(np.asarray(P,float)-s.p)@s.R; z=-q[...,2]; return np.stack([W/2+s.f*q[...,0]/z,H/2-s.f*q[...,1]/z],-1),z
def frame(d,f):
    rgb,z=load(f'{d}/{f:04d}.exr'); k=rgb.shape[1]; rgb=np.nan_to_num(rgb); r=cv2.resize(np.maximum(rgb,0),(W,H),interpolation=cv2.INTER_CUBIC); r=np.maximum(r,0); r=np.maximum(r+.55*(r-G(r,W/k*1.1)),r*.6)
    return r,(cv2.resize(np.minimum(z,1e5),(W,H),interpolation=cv2.INTER_LINEAR) if z is not None else None)
# ---------------------------------------------------------------- type
_T={}; _B={}
def word(txt,font=F_,size=420):
    if (txt,font) in _T: return _T[txt,font]
    ft=ImageFont.truetype(font,size); ko=dict(direction='rtl',language='ar',anchor='ls',stroke_width=STK); tx_=txt.replace('ما ','ما   '); b=ft.getbbox(tx_,**ko); pad=110; w=b[2]-b[0]+2*pad; h=b[3]-b[1]+2*pad; im=Image.new('L',(w,h),0); ImageDraw.Draw(im).text((pad-b[0],pad-b[1]),tx_,font=ft,fill=255,**ko); _B[txt,font]=pad-b[1]
    a=np.asarray(im,'f')/255; r=np.random.default_rng(abs(hash(txt))%999); n=noise2(sum(map(ord,txt)),7,5,w,h); fi=noise2(sum(map(ord,txt))+7,60,3,w,h)
    dist=cv2.distanceTransform((a>.5).astype('u1'),cv2.DIST_L2,5); _T[txt,font]=(a,n,fi,dist/max(dist.max(),1),pad,size); return _T[txt,font]
COLD=np.array([.80,.90,1.0],'f'); 
def heatcol(T):  # incandescent ramp
    T=np.clip(T,0,1.4)[...,None]; return np.concatenate([1.0*np.minimum(T*2.6,1.)+T*T*1.6,np.clip(T*1.05-.10,0,2)**1.35*1.25,np.clip(T-.42,0,2)**2*1.15],-1)
def wordlayer(txt,age,out,hot=0.,tau=.50,cold=COLD,lvl=1.0,font=F_):
    """returns premultiplied emissive rgb + alpha of one word at its own resolution. age: s since spoken, out: 0..1 dissolve"""
    a,n,fi,di,pad,sz=word(txt,font); h,w=a.shape; x=np.linspace(1,0,w,dtype='f')[None]
    # written right-to-left, the edge condensing out of breath
    p=eo((age+.05)/.42,2.2)*1.75; rev=np.clip((p-x-(n-.5)*.55)/.16,0,1); rev=rev*rev*(3-2*rev)
    if out>0: k=out*1.25; rev=rev*np.clip((n*.72+fi*.28-k+.12)/.10,0,1)
    m=a*rev
    T=np.exp(-np.maximum(age-.06-.10*(x),0)/tau)*1.05; T=np.maximum(T,hot*(.72+.22*(n-.5)*2+.10*np.sin(age*9+n*14)))
    if out>0: T=np.maximum(T,np.clip(1-np.abs(n*.72+fi*.28-out*1.25+.03)/.07,0,1)*1.0*(out<1))     # edge burns as it goes
    T=T*(.80+.32*di)
    wh=ss(.10,.40,T)[...,None]; col=heatcol(T)*2.1*wh+cold*lvl*(1-wh)*(.80+.20*fi)[...,None]
    bl=max(0,1-(age+.05)/.24)*13; 
    if bl>.3: m=G(m,bl)
    return (col*m[...,None]).astype('f'),m.astype('f')
def warp(L,A,quad):
    h,w=A.shape; M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(quad)); s=np.linalg.norm(quad[1]-quad[0])/w
    if s<.62: k=.5/s*.8; L=G(L,k); A=G(A,k)
    return cv2.warpPerspective(L,M,(W,H),flags=cv2.INTER_LINEAR),cv2.warpPerspective(A,M,(W,H),flags=cv2.INTER_LINEAR)
class Type:
    def __init__(s): s.C=np.zeros((H,W,3),'f'); s.A=np.zeros((H,W),'f'); s.S=np.zeros((H,W),'f')
    def add(s,L,A,q,mask=None,sh=1.):
        l,a=warp(L,A,q)
        if mask is not None: l=l*mask[...,None]; a=a*mask
        s.C=s.C*(1-a[...,None])+l; s.A=np.maximum(s.A,a); s.S=np.maximum(s.S,a*sh)
    def screen(s,txt,cx,cy,size,t0,t,out=0.,rot=0.,mask=None,dx=0.,dy=0.,tilt=0.,sh=1.,**k):
        """cx,cy = centre in 0..1 of frame; size = em px"""
        age=t-t0
        if age<-.05 or out>=1: return
        L,A=wordlayer(txt,age,out,**k); h,w=A.shape; pad,sz=word(txt,k.get('font',F_))[4:]; g=size/sz*(1.09-.09*eo((age+.05)/.5)+.012*max(age,0)); x=cx*W+dx*max(age,0); y=cy*H+dy*max(age,0)-out*18
        c,s_=math.cos(rot),math.sin(rot); P=np.array([[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]])*g
        if tilt: d=1+P[:,0]*tilt/W; P=P/d[:,None]
        q=np.stack([P[:,0]*c-P[:,1]*s_+x,P[:,0]*s_+P[:,1]*c+y],-1); s.add(L,A,q,mask,sh)
    def line(s,ws,cy,t,cx=.5,gap=.20,maxw=.85,**com):
        """ws: [(text,t0,size,extra)] in reading order"""
        inf=[]; 
        for x,t0,sz,ex in ws: a,_,_,_,pad,z=word(x,com.get('font',F_)); inf.append(((a.shape[1]-2*pad)*sz/z,sz))
        g=[gap*min(inf[i][1],inf[i+1][1]) for i in range(len(inf)-1)]; tot=sum(i[0] for i in inf)+sum(g); k=min(1,maxw*W/tot); x=cx*W+tot*k/2
        fo=com.get('font',F_); ed=[(-(_B[a[0],fo]-110)*a[2]*k/420,(_T[a[0],fo][0].shape[0]-110-_B[a[0],fo])*a[2]*k/420) for a in ws]; bl=cy*H-(min(e[0] for e in ed)+max(e[1] for e in ed))/2
        for i,((tx,t0,sz,ex),(w_,_)) in enumerate(zip(ws,inf)): s.screen(tx,(x-w_*k/2)/W,(bl+(_T[tx,fo][0].shape[0]/2-_B[tx,fo])*sz*k/420)/H+ex.get('off',0),sz*k,t0,t,**{**com,**{a:b for a,b in ex.items() if a!='off'}}); x-=w_*k+(g[i]*k if i<len(g) else 0)
    def world(s,txt,P,Rv,Uv,em,t0,t,cam,out=0.,mask=None,sh=1.,**k):
        age=t-t0
        if age<-.05 or out>=1: return
        L,A=wordlayer(txt,age,out,**k); h,w=A.shape; pad,sz=word(txt,k.get('font',F_))[4:]; g=em/sz*(1.05-.05*eo((age+.05)/.5)); P=np.asarray(P,float);Rv=np.asarray(Rv,float);Uv=np.asarray(Uv,float); P=P-Uv*((h/2-_B[txt,k.get('font',F_)])*g)
        C=np.stack([P+Rv*(a*w/2*g)+Uv*(b*h/2*g) for a,b in ((-1,1),(1,1),(1,-1),(-1,-1))]); q,z=cam.proj(C)
        if z.min()<=.01: return
        s.add(L,A,q,mask,sh)
    def comp(s,I,shade=.55,rad=26):
        if s.A.max()<=0: return I
        d=gb(s.S,rad); d=np.clip(d*1.25,0,1)*shade; I=I*(1-d[...,None]); I=I*(1-s.A[...,None])+s.C; return I
# ---------------------------------------------------------------- lens + film
def aces(x): return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
def finish(I,f,ex=1.,bloom=.16,hal=.10,ca=.0016,vig=.62,cool=0.,grain=.030,lift=0.,flash=0.):
    I=np.maximum(I*ex,0); 
    br=np.minimum(np.maximum(I-.55,0),14.); b=gb(br,9)*.42+gb(br,32)*.30+gb(br,110)*.30; I=I+b*bloom*2.4+gb(np.maximum(br-.55,0),20)*np.array([1.,.22,.04],'f')*hal
    # soft glow of the whole negative
    I=I*.94+gb(np.minimum(I,3),5)*.06
    if ca: # lateral colour, grows to the corners
        for c,s in ((0,1+ca),(2,1-ca)): M=np.float32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]); I[...,c]=cv2.warpAffine(I[...,c],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    I=I*(1-vig*np.clip(RAD/1.10,0,1.2)**2.6*.8)[...,None]
    x=aces(np.maximum(I,0)*.92)**(1/2.2)
    l=x@np.array([.25,.62,.13],'f'); sh=(1-ss(0,.45,l))[...,None]; x=x+sh*np.array([-.006,.004,.016],'f')*(1+cool)+lift     # cold shadows
    x=np.clip(x,0,1); x=x+(x-.5)*x*(1-x)*.35
    r=np.random.default_rng(f*7+3); g=r.standard_normal((H//2,W//2,1)).astype('f'); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]*.75+r.standard_normal((H,W,1)).astype('f')*.6+r.standard_normal((H,W,3)).astype('f')*.18
    x=x+g*grain*(.35+.9*np.sqrt(np.clip(l,0,1))*(1-l*.55))[...,None]
    if flash: x=x*(1-flash)+flash
    return (np.clip(x,0,1)*255+r.random((H,W,1))).clip(0,255).astype('u1')
def outp(c,t,t1,d=.5): return float(np.clip((t-t1)/d,0,1))
def smoke(I,name,t0,t,quad,col,op,occ=None,add=0.):
    A=_npy(name); i=(t-t0)*24; 
    if i<0 or i>=len(A)-1: return I
    k=int(i+1e-4); s=A[k].astype('f'); s=cv2.resize(s,(s.shape[1]*3,s.shape[0]*3),interpolation=cv2.INTER_CUBIC); h,w=s.shape; e=np.minimum(np.minimum(np.linspace(0,8,w),np.linspace(8,0,w))[None],np.minimum(np.linspace(0,9,h),np.linspace(400,0,h))[:,None]).clip(0,1); s=s*e.astype('f')
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(quad)); s=np.maximum(cv2.warpPerspective(s,M,(W,H),flags=cv2.INTER_LINEAR),0)
    if occ is not None: s=s*occ
    a=(1-np.exp(-s*op))[...,None]; c=col(s) if callable(col) else np.asarray(col,'f'); return I*(1-a*(1-add))+a*c
_N={}
def _npy(n):
    if n not in _N: _N[n]=np.load(f'{SM}{n}.npy',mmap_mode='r')
    return _N[n]
def dots(I,x,y,r,c):
    """additive soft dots"""
    for X,Y_,q,k in zip(x,y,r,c):
        s=int(q*3+2); X0=int(X);Y0=int(Y_)
        if X0-s<0 or Y0-s<0 or X0+s>=W or Y0+s>=H: continue
        g=np.exp(-((np.arange(-s,s+1)+X0-X)[None]**2+(np.arange(-s,s+1)+Y0-Y_)[:,None]**2)/(2*q*q)).astype('f'); I[Y0-s:Y0+s+1,X0-s:X0+s+1]+=g[...,None]*k
# ================================================================ SHOTS
def shot1(f,t):
    d=R+('s1' if f>=87 else 's1b'); I,z=frame(d,f); cam=Cam(d,f); T=Type(); TB=1.13
    I*=ss(-1.5,9,f)
    if t<1.10: I=np.maximum(I-.011,0)*1.25
    if t<3.72: I=I*lerp(1.5,1.65,ss(1.6,3.,t))
    else: I=I*1.45
    # sparks: unburnt powder streaming past the lens after the shot
    r=np.random.default_rng(11); n=230; an=r.uniform(0,2*np.pi,n); rr=r.uniform(.05,.46,n); z0=r.uniform(2,46,n); sp=r.uniform(9,30,n); sz=r.uniform(.5,1.6,n); S=np.zeros_like(I)
    if t>TB-.02 and t<4.2:
        a=t-TB
        for i in range(n):
            zz=z0[i]-sp[i]*(1-math.exp(-a*1.1))/1.1; b=math.exp(-a*(.8+1.2*(i%7)/7))
            if zz<.35 or b<.03: continue
            th=an[i]+a*.7; vz=sp[i]*math.exp(-a*1.1)/24*.55; f_=cam.f; p1=(W/2+f_*rr[i]*math.cos(th)/zz,H/2+f_*rr[i]*math.sin(th)/zz); z2=zz+vz; p2=(W/2+f_*rr[i]*math.cos(th-.02)/z2,H/2+f_*rr[i]*math.sin(th-.02)/z2)
            c=np.array([1.,.34+.3*b,.07+.2*b])*b*3.2*min(1,3/zz+.25); cv2.line(S,(int(p1[0]*8),int(p1[1]*8)),(int(p2[0]*8),int(p2[1]*8)),c.tolist(),max(1,int(sz[i]*3.4/max(zz,.8)**.8)),cv2.LINE_AA,3)
        I=I+G(S,.8)+gb(S,7)*.5
    if t>3.5: # silk from the bore
        U=np.array([0,0,1.]); X=np.array([1.,0,0]); c=np.array([0,-.62,0]); hw=4.; hh=7.; bot=(1-.70)*14
        q,zz=cam.proj(np.stack([c-X*hw+U*(14-bot),c+X*hw+U*(14-bot),c+X*hw-U*bot,c-X*hw-U*bot]))
        if zz.min()>.05:
            hp,_=cam.proj(np.array([0,-.3,0])); hd=np.exp(-np.hypot(XX-hp[0],YY-hp[1])/(H*.10)); L=ss(3.4,4.6,t)*(1-ss(6.1,6.8,t)); hd=hd[...,None]; cc=np.array([.26,.36,.50],'f')*1.05*L*(1-.85*hd)+hd*np.array([1.5,.36,.06],'f')*(.35+.65*ss(4.7,5.2,t))*(1-ss(6.4,6.95,t)); I=smoke(I,'sm_muz',3.4,t,q,cc,1.5)
    # --- type A : before the shot nothing. words float in the tunnel
    w=WT['A']; o=outp(0,t,3.55,.42); k=dict(tau=.55,out=o)
    e=lambda i,s,**x:(w[i][0],w[i][1],s,x)
    T.line([e(0,185),e(1,205)],.185,t,dy=5,**k); T.line([e(2,190)],.648,t,cx=.70,dy=-3,**k); T.line([e(3,250)],.808,t,cx=.44,dy=-3,**k)
    w=WT['B']; o=outp(0,t,6.45,.5); k=dict(out=o)
    T.line([e(0,150),e(1,160)],.700,t,**k); T.line([e(2,275,hot=.80),e(3,215)],.838,t,gap=.16,**k)
    I=T.comp(I,.62); fl=max(0,1-abs(t-TB-.02)/.035)*.0; return finish(I,f,ex=1.*(1-ss(6.75,6.98,t)),bloom=.17,grain=.032,ca=.002+.006*math.exp(-max(t-TB,0)*5)*(t>TB))
def shot3(f,t):
    d=R+'s3'; I,z=frame(d,f); I*=1.55; cam=Cam(d,f); T=Type(); X=np.array([1.,0,0]);Y=np.array([0,1.,0]); o=outp(0,t,9.40,.42); w=WT['C']; zt=.006
    k=dict(cam=cam,t=t,out=o)
    T.world(w[0][0],(.030,.302,zt),X,Y,.112,w[0][1],**k); T.world(w[1][0],(.004,.126,zt),X,Y,.142,w[1][1],cold=np.array([.72,.89,1.08],'f'),lvl=1.15,**k)
    T.world(w[2][0],(.123,-.262,zt),X,Y,.088,w[2][1],**k); T.world(w[3][0],(-.068,-.262,zt),X,Y,.088,w[3][1],**k)
    # frost motes drifting off the lid
    r=np.random.default_rng(3); n=90; S=np.zeros_like(I); L=ss(7.45,8.4,t)*(1-ss(9.4,9.9,t)); px=(r.random(n)+.012*np.sin(t*1.1+np.arange(n)))*W; py=((r.random(n)-(t-7)*.035*(1+r.random(n)))%1)*H; q=r.uniform(.9,4.2,n); dots(S,px,py,q,(np.array([.35,.52,.75])[None]*(L*.55/q**.9*(.6+.4*np.sin(t*5+np.arange(n)*2)))[:,None]))
    I=T.comp(I+S,.50,20); return finish(I,f,ex=1-ss(9.62,9.93,t),bloom=.15,cool=.4,grain=.030)
def shot4(f,t):
    d=R+'s4'; I,z=frame(d,f); I*=1.75; cam=Cam(d,f); T=Type(); X=np.array([1.,0,0]);Y=np.array([0,1.,0])
    # light shaft: radial smear of the opening towards us, full of dust
    m=np.minimum(I,1.6)*np.clip((I.mean(-1)-.12)/.3,0,1)[...,None]; sm=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA); acc=np.zeros_like(sm); wt=0
    for i in range(18): s=1+i*.045; M=np.float32([[s,0,W/8*(1-s)],[0,s,H/8*(1-s)]]); acc+=cv2.warpAffine(sm,M,(W//4,H//4))*.90**i; wt+=.90**i
    ray=cv2.resize(G(acc/wt,2.),(W,H),interpolation=cv2.INTER_CUBIC); du=.65+.7*cv2.resize(NF[int(t*22)%400:int(t*22)%400+960,300:840],(W,H)); I=I+np.maximum(ray,0)*.42*du[...,None]
    r=np.random.default_rng(9); n=170; px=(r.random(n)*1.1-.05+.02*np.sin(t*.9+np.arange(n)*1.7))*W; py=((r.random(n)+(t-9)*.03*(1+r.random(n)))%1)*H; q=r.uniform(.8,3.4,n); lum=np.array([ray[min(H-1,int(b)),min(W-1,max(0,int(a)))].mean() for a,b in zip(px,py)]); S=np.zeros_like(I); dots(S,px,py,q,np.array([.75,.88,1.])[None]*(lum*3.0/q**.7)[:,None]); I=I+S
    if t>12.68: # earth sifting through the cracks
        a0=max(1-ss(13.3,13.9,t),0); q_=np.array([[0,0],[W,0],[W,H],[0,H]],float); I=smoke(I,'sm_dust',12.7,t,q_,np.array([.10,.135,.18],'f')*a0,.15)
        r=np.random.default_rng(21); S=np.zeros_like(I)
        for ta,xs in ((12.80,(.30,.50,.74)),(13.02,(.30,)),(13.2,(.74,)),(13.36,(.50,)),(13.5,(.62,))):
            for x0 in xs:
                for i in range(46):
                    a=t-ta-r.uniform(0,.18); xx=x0+r.normal(0,.012); vx=r.normal(0,.05); v0=r.uniform(.1,.6); y0=r.random(); sz=r.uniform(.8,2.6)
                    if a<0: continue
                    y=y0+v0*a*.4+2.0*a*a*.6; x=.5+(xx+vx*a-.5)*(1+1.2*a*a); 
                    if y<1.05: y2=y-.03-.05*a; cv2.line(S,(int(x*W),int(y2*H)),(int(x*W),int(y*H)),(np.array([.20,.27,.36])*math.exp(-a*2.2)*.75).tolist(),max(1,int(sz)),cv2.LINE_AA)
        I=I+G(S,.9)*a0
    occ=None
    a1=.50-.26*ss(9.95,10.6,t)-.26*ss(10.75,11.5,t); ye=a1-.20*ss(11.70,12.20,t)-.80*ss(12.14,12.80,t)**1.35; yp=cam.proj(np.array([0,ye,.53]))[0][1]; occ=np.clip((YY-yp-4)/9,0,1)
    X=-X; w=WT['D']; zt=.60; k=dict(cam=cam,t=t); o=outp(0,t,12.05,.35)
    T.world(w[0][0],(-.088,.035,zt),X,Y,.128,w[0][1],mask=occ,out=o,**k); T.world(w[1][0],(.104,.035,zt),X,Y,.128,w[1][1],mask=occ,out=o,**k)
    T.world(w[2][0],(-.126,-.292,zt),X,Y,.116,w[2][1]-.04,mask=occ,out=outp(0,t,12.08,.20),**k); T.world(w[3][0],(.078,-.292,zt),X,Y,.124,w[3][1]-.07,mask=occ,out=outp(0,t,12.08,.20),**k)
    sl=0 if t<12.80 else 1; k4=dict(out=outp(0,t,12.98,.55)); T.screen(w[4][0],.5+.004*sl*math.sin(t*140)*math.exp(-(t-12.8)*12),.835,310,w[4][1],t,**k4)
    I=T.comp(I,.82,40); sk=math.exp(-max(t-12.80,0)*13)*(t>=12.80); 
    if sk>.02: M=np.float32([[1,0,7*sk*math.sin(t*150)],[0,1,16*sk*math.cos(t*131)]]); I=cv2.warpAffine(I,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    return finish(I,f,ex=1-ss(13.50,13.62,t),bloom=.15,cool=.6,grain=.036)
def shot5(f,t):
    d=R+'s5'; I,z=frame(d,f); I=np.maximum(I*1.18-.018,0)**1.12*1.05; cam=Cam(d,f); T=Type()
    I=I*np.array([.90,.98,1.10],'f'); k_=1-ss(15.1,15.35,t); I=I*(1-k_*.62*np.clip(RAD-.12,0,1)[...,None])
    if t>15.2 and t<17:
        L=.30; q,_=cam.proj(np.array([[-L,L*1.75,.2],[L,L*1.75,.2],[L,-L*1.75,.2],[-L,-L*1.75,.2]])); I=smoke(I,'sm_puff',15.2,t,q,np.array([.15,.19,.24],'f'),.8)
    w=WT['E']; o=outp(0,t,16.02,.36); k=dict(out=o)
    e=lambda i,s,**x:(w[i][0],w[i][1],s,x)
    T.line([e(0,175)],.122,t,cx=.72,dy=3,**k); T.line([e(1,270,tau=.8)],.258,t,cx=.42,dy=3,**k); T.line([e(2,180)],.678,t,cx=.72,**k); T.line([e(3,280)],.840,t,cx=.45,**k)
    w=WT['F']; o=outp(0,t,18.42,.36); k=dict(out=o)
    T.line([e(0,190),e(1,215)],.112,t,dy=2,**k); T.line([e(2,250)],.285,t,cx=.44,dy=2,**k); T.line([e(3,215)],.682,t,cx=.66,**k); T.line([e(4,260)],.850,t,cx=.45,**k)
    I=T.comp(I,.62)
    fg=ss(18.35,18.98,t); 
    if fg>0: n=cv2.resize(NF[200:1160,int(100+(t-18)*300):int(100+(t-18)*300)+540],(W,H)); I=lerp(I,np.array([.085,.125,.18],'f')*(.55+.9*n)[...,None],np.clip(fg*(.7+.9*n)*1.05,0,1)[...,None])
    return finish(I,f,bloom=.14,cool=.25,grain=.032)
def shot7(f,t,pre=False):
    d=R+'s7'; I,z=frame(d,f); I*=1.35*np.prod([1-.62*.6**(f-q) for q in (479,497) if q<=f<q+7]); cam=Cam(d,f); T=Type(); dv,el,az=sunpos(t); e=ember(t); sky=z>900
    dirs=np.stack([(XX-W/2)/cam.f,-(YY-H/2)/cam.f,-np.ones_like(XX)],-1)@cam.R.T.astype('f'); zz=np.minimum(z,260.); P=cam.p.astype('f')+dirs*zz[...,None]; dl=np.linalg.norm(dirs,axis=-1); dist=zz*dl
    u=dirs[...,2]/dl; hor=np.array([.115,.165,.225],'f')*(.35+1.0*dv); top=np.array([.010,.020,.040],'f')*(.6+.9*dv); g=np.exp(-np.maximum(u,0)*4.2)[...,None]; S=top*(1-g)+hor*g
    # slow banks of cloud
    az_=np.arctan2(dirs[...,0],dirs[...,1]); cx=(az_*520+t*(6+60*(ss(19.4,20,t)-ss(21,21.6,t)))+700).astype('f'); cy=((1/(np.maximum(u,0)+.16))*210).astype('f'); c=cv2.remap(NF,tri(cx),tri(cy),cv2.INTER_LINEAR); S=S*(.55+.95*c)[...,None]
    sk=G(sky.astype('f'),1.)[...,None]; I=I*(1-sk)+S*sk
    # height fog with drifting density
    hgt=np.clip(P[...,2],-1,12); nx=tri(P[...,0]*26+t*38); ny=tri(P[...,1]*16+t*9); n=cv2.remap(NF,nx,ny,cv2.INTER_LINEAR); den=.030*(.45+1.3*n)*np.exp(-hgt/3.2); fg=1-np.exp(-dist*den); fg=np.where(sky,np.exp(-np.maximum(u,0)*16)*.92,fg)
    fc=hor*.92; 
    I=I*(1-fg[...,None])+fc*fg[...,None]
    # airlight around the only warm thing in the world
    Q=np.array([0,-.1,.32],'f')-cam.p.astype('f'); dn=dirs/dl[...,None]; s0=dn@Q; b=np.sqrt(np.maximum((Q@Q)-s0*s0,1e-4)); air=(np.arctan((dist-s0)/b)-np.arctan(-s0/b))/b; air=26*(1-np.exp(-np.maximum(air,0)/26)); bq=ss(24.46,24.6,t); air=air if bq<=0 else air*(1-bq)+gb(air.astype('f'),34)*bq; I=I+air[...,None]*np.array([1.,.27,.05],'f')*(.0125*min(e,1.15)+.004*(e>.0)*(1-ss(22.4,23.4,t)))
    # its breath
    ctr=np.array([0,-.12,.0]); rt=np.array([1.,0,0]); up=np.array([0,0,1.]); hh=2.9; hw=hh*288/504/1; bot=.14*hh; q,_=cam.proj(np.stack([ctr-rt*hw/2+up*(hh-bot),ctr+rt*hw/2+up*(hh-bot),ctr+rt*hw/2-up*bot,ctr-rt*hw/2-up*bot]))
    dz=np.linalg.norm(cam.p-ctr); bs=ss(24.50,24.66,t); occ=G((z>dz*.93).astype('f'),1.5+16*bs); base,_=cam.proj(np.array([0,-.1,.25])); hd=np.exp(-np.hypot((XX-base[0])*1.2,YY-base[1])/(cam.f*.42/dz)); cc=hd[...,None]*np.array([2.2,.62,.13],'f')*(.30+.8*min(e,2.5))+np.array([.26,.32,.40],'f')*(.45+.5*dv); I=smoke(I,'sm_grave',18.8,t,q,cc,.85*(1-.86*bs),occ)
    far=ss(18.85,19.3,t); w=WT['G']; o=outp(0,t,21.75,.4); k=dict(out=o)
    e=lambda i,s,**x:(w[i][0],w[i][1],s,x)
    T.line([e(0,180),e(1,200)],.102,t,dy=2,**k); T.line([e(2,225)],.290,t,cx=.40,dy=2,**k); T.line([e(3,165,lvl=.82)],.386,t,cx=.70,dy=2,**k)
    w=WT['H']; o=outp(0,t,24.56,.14); k=dict(out=o)
    T.line([e(0,175),e(1,175)],.112,t,dy=2,**k); T.line([e(2,225,hot=.82)],.212,t,cx=.70,dy=1,**k); T.line([e(3,370,hot=1.0)],.384,t,cx=.48,dy=1,**k)
    I=T.comp(I,.40,34)
    fi=1-ss(18.75,19.22,t); 
    if fi>0: nn=cv2.resize(NF[200:1160,int(100+(t-18)*300):int(100+(t-18)*300)+540],(W,H)); I=lerp(I,np.array([.085,.125,.18],'f')*(.55+.9*nn)[...,None],np.clip(fi*(.7+.9*nn)*1.05,0,1)[...,None])
    b=ss(24.50,24.80,t)
    if b>0: r_=np.hypot(XX-base[0],(YY-base[1]))/H; I=I*(1-.55*ss(24.72,25.0,t))*(1-.72*ss(24.50,24.64,t)*ss(.05,.42,r_))[...,None]+(np.exp(-r_/(.05+.11*b))*b)[...,None]*np.array([2.6,.72,.13],'f')*1.15
    hush=1-.52*ss(23.55,24.2,t)*(1-ss(24.48,24.58,t)); return I if pre else finish(I,f,ex=hush,bloom=.16,cool=.2,grain=.032)
# ---------------------------------------------------------------- portrait of embers
_P=None
def portrait():
    global _P
    if _P: return _P
    a=cv2.imread('../ref/f5.png'); a=a[4:372,196:486].astype('f')/255; g=a.mean(-1)   # face, hair, neck
    k=5; g=cv2.resize(g,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4); g=np.clip(g+.9*(g-G(g,6)),0,1); h,w=g.shape
    bg=(G(g,2.)>.955).astype('u1'); lab=bg.copy(); m=np.zeros((h+2,w+2),'u1'); 
    for x,y in ((2,2),(w-3,2),(2,h//3),(w-3,h//3)): 
        if lab[y,x]==1: cv2.floodFill(lab,m,(x,y),2)
    mat=1-(lab==2).astype('f'); mat=cv2.erode(mat,np.ones((13,13))); mat=np.clip(G(mat,7)*1.25-.12,0,1); yy=np.linspace(0,1,h)[:,None]; xx=np.linspace(-1,1,w)[None]; dt=cv2.distanceTransform((mat>.5).astype('u1'),cv2.DIST_L2,5); mat=mat*ss(2,46,dt)**.9; mat=mat*(1-ss(.70,.93,yy))*(1-ss(.72,1.0,np.abs(xx)))
    cl=cv2.createCLAHE(2.0,(4,4)).apply((g*255).astype('u1')).astype('f')/255; L=np.clip((cl*.55+g*.45-.10)/.80,0,1)**1.55*mat
    hair=mat*.05*np.clip(1-L*4,0,1); _P=(L+hair,mat); return _P
def field():
    L,m=portrait(); h,w=L.shape; r=np.random.default_rng(8); n=150000; p=(L**.95+.012*m).ravel(); p/=p.sum(); i=r.choice(h*w,n,p=p); y,x=np.divmod(i,w); return x+r.random(n),y+r.random(n),L.ravel()[i],r.random((n,6))
_F=None
def shot8(f,t,under=None):
    global _F
    if _F is None: _F=field()
    L,m=portrait(); h,w=L.shape; x,y,l,r=_F; sc=.80*(1+.012*(t-25)); ox=W/2-w/2*sc+8; oy=H*.365-h/2*sc
    a=np.clip((t-24.56-r[:,0]*.55)/(1.15+.5*r[:,1]),0,1); a=1-(1-a)**3.2; X1=ox+x*sc; Y1=oy+y*sc; ang=r[:,2]*2*np.pi; rad=(r[:,3]**.6)*W*.62*(.30+.70*r[:,5]**.7); X0=W/2+rad*np.cos(ang)*.9; Y0=H*.60+rad*np.sin(ang)*.75+130*r[:,4]
    sw=(1-a)*2.4; dx=X0-W/2;dy=Y0-H*.60; X0=W/2+dx*np.cos(sw)-dy*np.sin(sw); Y0=H*.60+dx*np.sin(sw)+dy*np.cos(sw); px=X0*(1-a)+X1*a; py=Y0*(1-a)+Y1*a
    fl=1.6*(1-a)+.55; px=px+fl*np.sin(t*3.1+r[:,5]*40+y*.02)*1.3; py=py+fl*np.cos(t*2.7+r[:,4]*40+x*.02)*1.3
    fd=1-ss(27.60,28.42,t); lv=np.clip((t-27.45-r[:,1]*.5)/.95,0,1)*(r[:,3]<.07); py=py-lv**1.5*520*(.2+r[:,2]); px=px+lv*50*np.sin(py*.009+t*2+r[:,3]*8); al=ss(24.56,24.85,t)*np.where(r[:,3]<.07,(1-lv)**1.3,fd)*(.65+.35*np.sin(t*(4+6*r[:,2])+r[:,0]*50))
    T=np.clip(.30+.62*l**.8+.55*(1-a)*.6-.0*lv,0,1.1); cool=ss(25.9,27.2,t)*.42; c=heatcol(T)*(1-cool)+np.array([.86,.80,.74],'f')*l[:,None]*cool*1.5; b=(al*(.20+1.25*l))[:,None]*c*1.05
    A=np.zeros((H,W,3),'f'); ix=px.astype(int); iy=py.astype(int); ok=(ix>1)&(iy>1)&(ix<W-3)&(iy<H-3); ix,iy,b=ix[ok],iy[ok],b[ok].astype('f'); fx=(px[ok]-ix)[:,None].astype('f'); fy=(py[ok]-iy)[:,None].astype('f')
    for oy_,ox_,wt in ((0,0,(1-fx)*(1-fy)),(0,1,fx*(1-fy)),(1,0,(1-fx)*fy),(1,1,fx*fy)): np.add.at(A,(iy+oy_,ix+ox_),b*wt)
    A=G(A,.85)*1.9+G(A,2.6)*1.5
    # the man himself, quietly, beneath the embers
    M=np.float32([[sc,0,ox],[0,sc,oy]]); ph=cv2.warpAffine(L.astype('f'),M,(W,H),flags=cv2.INTER_CUBIC); k=(ss(25.15,25.95,t)*fd); A=A*.62+np.maximum(ph,0)[...,None]*k*(np.array([.78,.43,.23],'f')*(1-cool)+np.array([.62,.58,.55],'f')*cool)*.62
    I=A; 
    if under is not None: q=ss(24.72,25.05,t); I=I*q+under*(1-q)
    # drifting embers all around
    rr=np.random.default_rng(31); n=70; S=np.zeros_like(I); ex=(rr.random(n)+.03*np.sin(t*1.3+np.arange(n)))*W; ey=((rr.random(n)-(t-24)*(.05+.10*rr.random(n)))%1)*H; dots(S,ex,ey,rr.uniform(.9,2.8,n),np.array([1.,.33,.07])[None]*((.8*ss(24.7,25.3,t)*(1-ss(27.8,28.6,t)))*(.5+.5*np.sin(t*4+np.arange(n)*3)))[:,None]); I=I+S
    T_=Type(); o=outp(0,t,28.22,.60); kw=dict(out=o); T_.line([('الشاعر',25.40,98,{}),('الشهيد',25.60,98,{})],.668,t,cx=.70,gap=.3,tau=.6,cold=np.array([.80,.74,.70],'f'),lvl=.70,**kw); T_.line([('علي',25.80,225,{}),('رشم',26.05,225,{})],.792,t,gap=.14,tau=.9,cold=np.array([1.0,.95,.90],'f'),lvl=.95,**kw); T_.line([('١٩٨٨ — ٢٠١٤',26.45,66,{})],.934,t,tau=.6,cold=np.array([.80,.74,.70],'f'),lvl=.62,**kw)
    I=T_.comp(I,.35); return finish(I,f,ex=1-ss(28.55,28.95,t),bloom=.13,hal=.06,grain=.028,vig=.4)
def render(f):
    t=f/FPS
    if t<6.98 and f<167: return shot1(f,t)
    if f<163+0: return shot1(f,t)
    if f<238: return shot3(f,t) if f>=167 else np.zeros((H,W,3),'u1')
    if f<328: return shot4(f,t)
    if f<454: return shot5(f,t)
    if f<590: return shot7(f,t)
    if f<602: return shot8(f,t,shot7(f,t,True))
    return shot8(f,t)
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); fs=sys.argv[2]; force=len(sys.argv)>3
    fs=[int(q) for q in fs.split(',')] if ',' in fs else range(*map(int,fs.split(':')))
    for f in fs:
        p=f'{out}/{f:04d}.png'
        if os.path.exists(p) and not force: continue
        try: im=render(f)
        except (FileNotFoundError,OSError,RuntimeError) as e: print('MISS',f,str(e)[:90],flush=True); continue
        cv2.imwrite(p,im[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])
