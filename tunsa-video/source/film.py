import json,sys,os
from look import *
FPS=30; TL=json.load(open('tl.json')); DUR=TL['dur']; NF=int(round(DUR*FPS)); E=TL['ev']
FN='../fonts2/ArefRuqaaInk-Bold.ttf'
def ss(x,a=0,b=1): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def s5(x,a=0,b=1): x=np.clip((x-a)/(b-a),0,1); return x**3*(x*(6*x-15)+10)
def key(t,K):
    """smooth keyframes [(t,v),...] (monotone cubic, no overshoot)"""
    from scipy.interpolate import PchipInterpolator as P
    k=np.array(K,float); return float(P(k[:,0],k[:,1])(np.clip(t,k[0,0],k[-1,0])))
# ---------- text ----------
from functools import lru_cache
WAW=-.035
def paint(s_,k,W_,H_,x,y):
    """draw a word (centre x, baseline y); a leading waw is set tight against its word, as a hand would write it"""
    f=ImageFont.truetype(FN,k,layout_engine=ImageFont.Layout.RAQM); kw=dict(font=f,fill=255,anchor='ms',direction='rtl',language='ar')
    def one(t_,xx): im=Image.new('L',(W_,H_)); ImageDraw.Draw(im).text((float(xx),float(y)),t_,**kw); return np.asarray(im)
    if not(s_.startswith('و') and len(s_)>2): return one(s_,x)
    r=one(s_[1:],x); w=one('و',x); rx=np.nonzero(r.any(0))[0]; wx=np.nonzero(w.any(0))[0]; ys=np.nonzero(w.any(1))[0]; p=int(.05*k); gap=int(.12*k); best=None
    rr=cv2.dilate(r,np.ones((2*p+1,1),np.uint8))>60; ww=w>60          # tuck it under the overhang of the next letter, as far as the ink allows
    for y_ in range(ys[0],ys[-1]+1,2):
        q=np.nonzero(ww[y_])[0]; e=np.nonzero(rr[y_])[0]
        if len(q) and len(e): best=max(best if best is not None else -10**9,e[-1]+gap-q[0])
    best=max(best,rx[-1]-int((.17 if s_[1]=='ك' else -.005)*k)-wx[0]); w=np.roll(w,best,1); o=np.maximum(r,w); X=np.nonzero(o.any(0))[0]; return np.roll(o,int(round(x-(X[0]+X[-1])/2)),1)
@lru_cache(300)
def ink(s_):
    """ink box of a word at size 1: width, left, right, top, bottom (up positive, from the baseline)"""
    a=paint(s_,400,2400,1600,1200,900)>60; ys=np.nonzero(a.any(1))[0]; xs=np.nonzero(a.any(0))[0]; l,r=(xs[0]-1200)/400,(xs[-1]+1-1200)/400; return r-l,l,r,(900-ys[0])/400,(900-ys[-1]-1)/400
@lru_cache(300)
def lay_words(line,cx,cz,wid,hgt):
    """words of a line, right to left, fitted inside a wid x hgt box centred on (cx,cz) by their real ink"""
    ws=line.split(' '); I=[ink(w) for w in ws]; gap=.17; tot=sum(i[0] for i in I)+gap*(len(ws)-1); top=max(i[3] for i in I); bot=min(i[4] for i in I); sz=min(wid/tot,hgt/(top-bot)); base=cz-(top+bot)/2*sz; x=cx+tot*sz/2; o=[]
    for w,(a_,l,r,_,_) in zip(ws,I): o.append((w,x-a_*sz/2-(l+r)/2*sz,base,sz)); x-=(a_+gap)*sz
    return o
@lru_cache(400)
def wordcov(w,cx,cz,sz):
    k=round(sz*PPM*2); x,y=pt(cx,cz,2); a=paint(w,k,CW*2,CH_*2,x,y).astype(np.float32)/255
    a=cv2.resize(a,(CW,CH_),interpolation=cv2.INTER_AREA); ys,xs=np.nonzero(a.max(1)>0)[0],np.nonzero(a.max(0)>0)[0]; return a
def text_T(t):
    """darkness canvas of all words alive at t"""
    out=np.zeros((CH_,CW),np.float32)
    for L in TL['lines']:
        if t<L['w'][0]-.5 or t>L['out']+L.get('od',1.4): continue
        for (w,cx,cz,sz),tw in zip(lay_words(L['t'],L['cx'],L['cz'],L['wid'],L['mx']),L['w']):
            tin=tw-.16; p=s5(t,tin-.18,tin+.42)
            if p<=0: continue
            q=np.clip((t-L['out'])/L.get('od',1.4),0,1); sg=.0030+.055*(1-p)**2+.085*q**1.6; a=.95*p**.8*(1-ss(q,.25,1.))
            if a<.004: continue
            c=wordcov(w,round(cx,4),cz,round(sz,4)); 
            if q>0: M=np.float32([[1,0,0],[0,1,-q*q*14]]); c=cv2.warpAffine(c,M,(CW,CH_))
            out=np.maximum(out,a*blur(c,sg)) if sg<.006 else out+(1-out)*a*np.clip(blur(c,sg),0,1)
    return out
# ---------- moving shapes ----------
MAN=None
def man(t):
    global MAN
    if MAN is None: MAN=dict(np.load('man_seq.npz')); MAN['hg']=(.782,.955)
    k=min(int(round(t*FPS)),len(MAN['c'])-1); x0,y0=MAN['o']; c=np.zeros((CH_,CW),np.float32); m=MAN['c'][k]; c[y0:y0+m.shape[0],x0:x0+m.shape[1]]=m/255.; return c,MAN['g'][k]
def forget(t,t0,d,s0,s1=.075):
    q=np.clip((t-t0)/d,0,1); return s0+s1*q**1.5, 1-ss(q,.12,1.)
def frond(t,wind):
    """date-palm frond hanging into the top right of the light"""
    s=1; im=np.zeros((CH_,CW),np.float32); n=30; sw=wind*(.030*np.sin(t*1.10+.4)+.016*np.sin(t*2.3)+.008*np.sin(t*3.9+1))
    B=np.array([XR+.16,2.62]); a0=np.radians(207)+sw; L=.74; P=[B]; 
    for i in range(n): a=a0+.95*(i/n)**1.35+sw*1.2*(i/n); P.append(P[-1]+np.array([np.cos(a),np.sin(a)])*L/n)
    P=np.array(P)
    for i in range(n): 
        w=.0055*(1-i/n)+.0015; d=P[i+1]-P[i]; d/=np.hypot(*d); m=np.array([-d[1],d[0]])*w; poly(im,np.array([P[i]+m,P[i+1]+m,P[i+1]-m,P[i]-m]),1.,1)
        if i<4: continue
        for sg in(1,-1):
            l=.26*np.sin(np.pi*min(1,(i+3)/(n+4))**.8)+.05; fl=sw*2.2+.05*wind*np.sin(t*2.9+i*.7+sg); ang=np.arctan2(d[1],d[0])+sg*(.72-.30*i/n)+fl; e=P[i]+np.array([np.cos(ang),np.sin(ang)-.22])*l; v=(e-P[i]); v/=np.hypot(*v); nn=np.array([-v[1],v[0]])*.0062; md=P[i]*.55+e*.45; poly(im,np.array([P[i],md+nn,e,md-nn]),1.,1)
    return blur(im,.0095)
PET=[(.02,0.0,1.1,.9),(-.03,.35,.8,-1.2),(.045,.55,1.3,1.5),(-.012,.9,.95,-.8),(.03,1.25,1.2,1.1)]
def petals(t,t0):
    im=np.zeros((CH_,CW),np.float32)
    for dx,dl,sp,ro in PET:
        u=t-t0-dl
        if u<0 or u>3.2: continue
        x=.60+dx+.045*np.sin(u*2.4*sp+dx*90)+.02*u; z=1.035-(.10*u+.16*u*u/(1+.55*u))*sp
        if z<.60: z=.60
        a=ro*u*1.6+dx*40; th=np.linspace(0,2*np.pi,24); r=.0185; sq=.45+.4*abs(np.sin(u*2*sp)); q=np.stack([r*np.cos(th),r*sq*np.sin(th)],-1); c,s=np.cos(a),np.sin(a); poly(im,q@np.array([[c,s],[-s,c]])+[x,z],1.,1)
    return im
def feather(t,t0,x0=.70):
    im=np.zeros((CH_,CW),np.float32); u=t-t0
    if u<0 or u>4.2: return im
    x=x0-.02+.075*np.sin(u*2.1+.3)*min(1,u*1.5)-.012*u; z=1.36-.20*u; a=.75*np.cos(u*2.1+.3); L=.046; th=np.linspace(0,1,14); w=.0105*np.sin(np.pi*th**.7); up=np.stack([(th-.5)*2*L,w+.006*np.sin(np.pi*th)],-1); dn=np.stack([(th-.5)*2*L,-w*.7+.006*np.sin(np.pi*th)],-1); c,s=np.cos(a),np.sin(a); poly(im,np.concatenate([up,dn[::-1]])@np.array([[c,s],[-s,c]])+[x,z],1.,1); return im
_bn={}
def bframe(k,h=.185):
    v=D['perch_v']; a,b=v[0].min(0),v[0].max(0); s_=h/(b[2]-a[2]); u=(v[k]-[(a[0]+b[0])/2,(a[1]+b[1])/2,a[2]])*s_; return np.stack([u[:,1],u[:,2]],-1)
def birdfall(t,t0,x=.43,z=1.418,h=.185):
    if t<t0:   # alive: small quick head moves from the clip's idle frames
        k=(1.9*ss((t+.4)%2.9,.0,.16)*(1-ss((t+.4)%2.9,1.0,1.2))+1.1*ss((t+.4)%2.9,1.9,2.02)*(1-ss((t+.4)%2.9,2.5,2.66)))*(1-ss(t,t0-.4,t0-.06)); i=int(k); f=k-i; P=bframe(i)*(1-f)+bframe(i+1)*f
        return cov(P+[x,z],D['perch_t'])
    q=t-t0; m=s5(q,0,.30); c0=np.array([0.,h*.42]); P0=bframe(0); up=bframe(44); dn=bframe(24); fl=.5+.5*np.sin(q*17); P=P0*(1-m)+(up*(1-.35*fl*m)+dn*.35*fl*m)*m
    P=P-(P.mean(0)-P0.mean(0))*m; an=-.12*ss(q,0,.18)+1.15*max(0,q-.16)+.5*max(0,q-.16)**2; c,s=np.cos(an),np.sin(an); P=(P-c0)@np.array([[c,s],[-s,c]])+c0; g=max(0,q-.14)
    return cov(P+[x-.05*m-.03*g,z+.018*np.sin(np.pi*min(1,q/.24))-.86*g*g-.10*g],D['perch_t'])
def snow(t,t0,t1):
    """flakes passing in front of the sun: soft falling specks"""
    im=np.zeros((CH_,CW),np.float32); r=np.random.default_rng(21); n=170
    for i in range(n):
        x0,ph,sp,sz,am=r.uniform(XL-.1,XR+.1),r.uniform(0,3.2),r.uniform(.42,.78),r.uniform(.0060,.0160),r.uniform(.35,.85); z=2.75-((t-t0)*sp+ph)%3.2
        if (t-t0)*sp+ph<ph+.0 : continue
        x=x0+.045*np.sin(t*1.4+ph*7)+.05*np.sin(t*.6+ph*3); X,Y=pt(x,z); X,Y=int(X),int(Y); 
        if 6<X<CW-6 and 6<Y<CH_-6: cv2.circle(im,(X,Y),max(1,int(round(sz*PPM))),float(max(im[Y,X],am)),-1,cv2.LINE_AA)
    return blur(im,.0075)*ss(t,t0,t0+.7)*(1-ss(t,t1-.9,t1))
def birdfly(t,t0,d=2.3):
    """flapping flight rising across the light, right-to-left"""
    u=(t-t0)/d
    if u<0 or u>1.15: return None
    N=len(D['fly_v']); ph=((t-t0)*4.6*(1-.12*u))%1*N; k=int(ph); fr=ph-k; v=D['fly_v'][k%N]*(1-fr)+D['fly_v'][(k+1)%N]*fr
    v=v-D['fly_v'].reshape(-1,3).mean(0); v=v/62*.66
    # model flies along +x (nose) ; roll shows the spread wings, yaw to the left
    rx,ry=np.radians(-52),np.radians(24); v=v@np.array([[1,0,0],[0,np.cos(rx),np.sin(rx)],[0,-np.sin(rx),np.cos(rx)]]); 
    x,z=-v[:,0],v[:,2]; c,s=np.cos(-ry),np.sin(-ry); P=np.stack([x*c-z*s,x*s+z*c],-1)
    p=np.array([1.12-1.95*u,.92+1.10*u**1.15+.03*np.sin((t-t0)*4.6*2*np.pi)]); return cov(P*(1.10-.25*u)+p,D['fly_t'])
def curtain(t,g):
    """sheer curtain: folds accumulate density. g = how far it is blown into the light"""
    if g<=.001: return None
    h,w=CH_//4,CW//4; u=np.linspace(0,1,900)[None]; z=(Z1-(np.arange(h)+.5)*4/PPM)[:,None]; dn=np.clip((2.13-z)/1.95,0,1.02); live=(z<2.13)&(z>.24+.10*np.sin(u*9+t*1.7)*g)
    wd=.20+.62*g*dn**1.25*(1+.16*np.sin(t*1.9-dn*3.0)); x=XL-.07-.30*(1-s5(g,0,.34))+wd*(u+.055*np.sin(2*np.pi*6.3*u+1.1*np.sin(dn*2.6-t*1.5)+t*.7)+.03*np.sin(2*np.pi*10.7*u-dn*4+t*1.1))+.045*g*np.sin(dn*4.2-t*2.6)*dn
    ix=((x-X0)*PPM/4).astype(int); ok=live&(ix>=0)&(ix<w); r=np.broadcast_to(np.arange(h)[:,None],ix.shape); H=np.bincount((r[ok]*w+ix[ok]),minlength=h*w).reshape(h,w).astype(np.float32); dens=H*.62*PPM/4/900
    dens=cv2.GaussianBlur(dens,(0,0),1.3); return cv2.resize(np.exp(-.42*dens),(CW,CH_),interpolation=cv2.INTER_CUBIC)
_c={}
def cached(k,f):
    if k not in _c:
        if len(_c)>14: _c.clear()
        _c[k]=f()
    return _c[k]
def light(t):
    q=t-E['open']; op=s5(q,0,1.0)+(.05*np.exp(-max(0,q-1.0)*2.2)*np.sin(max(0,q-1.0)*7) if q>0 else 0)+.045*s5(t,E['crack'],E['crack']+.5)*(1-s5(q,0,.4))
    col=1-s5(t,E['church'],E['church']+2.3)*.97+s5(q,-.1,1.3)*.97
    cloud=1-.55*ss(t,E['church']-.1,E['church']+1.8)+.47*ss(t,E['church']+2.6,E['church']+4.4)
    sunset=1-s5(t,E['dusk'],E['dark']); dawn=.34*s5(t,E['crack'],E['crack']+1.9)+.66*s5(q,-.10,.75)
    wind=1-.85*ss(t,E['person'],E['dusk'])+.95*ss(t,E['open'],E['open']+.6)
    wv=cached('wv',wavy)
    F=cached(('f',round(col,3)),lambda:fan(col)); P=cached(('p',round(op,4)),lambda:panes(op)); W=(F+P[...,None]*np.array([.97,1.,.955],np.float32)); W=W*(1+(wv-1)*(1-.8*min(1,op)))[...,None]
    W=blur(W.astype(np.float32),.0085); W=W*(1-.68*frond(t,wind))[...,None]
    c=curtain(t,s5(t,E['open']+.10,E['open']+1.9)*(.72+.28*np.sin((t-E['open'])*1.35)))
    if c is not None: W=W*c[...,None]
    return W,cloud,sunset,dawn,op
SP={}
def sprites():
    if not SP:
        g=glasscov(True); SP['tea']=g; SP['empty']=glasscov(False); SP['bot']=bottlecov(); SP['rose']=rosecov(); 
        h=int(round((.0148*1.18+.004)*PPM)); s=g.copy(); s[:-h]=1; SP['sauc']=s; b=g.copy(); b[-int(round(.0060*1.18*PPM+.004*PPM)):]=1
        sm=(g.max(-1)<.03); gl=g.copy(); gl[-h:]=np.where(sm[-h:,:,None],1,gl[-h:]); SP['cup']=gl
    return SP
def stampr(T,sp,x,z,an):
    h,w=sp.shape[:2]; X,Y=pt(x,z); M=cv2.getRotationMatrix2D((w/2,h/2),an,1); M[0,2]+=X-w/2; M[1,2]+=Y-h/2; T*=cv2.warpAffine(sp,M,(CW,CH_),flags=cv2.INTER_LINEAR,borderValue=(1,1,1))
def memory(t):
    S=sprites(); T=np.ones((CH_,CW,3),np.float32); dark=np.zeros((CH_,CW),np.float32)
    ax,az=.135+.52*.66,.70-.21*.66; bx,bz=.30+.52*.56,.70-.21*.56; cx,cz=.43+.52*.60,.70-.21*.60
    # man
    sg,a=forget(t,E['person'],2.3,.0024,.085)
    if a>.003:
        c,g=man(t); d=a*.97*blur(c,sg); dark=np.maximum(dark,d)
    else: g=None
    # glass A: in his hand, then on its saucer
    if t<E['swap']: cup=S['cup']
    else: cup=S['empty']*1.
    stamp(T,S['sauc'],ax,az)
    if g is not None: gx,gz,an=g[0],g[1],g[2]
    else: gx,gz,an=ax,az,0.
    if t>E['swap']: stamp(T,S['empty'],ax,az)
    else:
        h,w=cup.shape[:2]; x,y=pt(gx,gz-.004); M=cv2.getRotationMatrix2D((w/2,h*.55),an,1); M[0,2]+=x-w/2; M[1,2]+=y-h; T*=cv2.warpAffine(cup,M,(CW,CH_),flags=cv2.INTER_LINEAR,borderValue=(1,1,1))
    # bottle (real) + rose (memory)
    stamp(T,S['bot'],bx,bz); sg,a=forget(t,E['rose']+.35,2.0,.0021,.060)
    if a>.003: dark=np.maximum(dark,a*.97*blur(S['rose'],sg))
    if E['rose']-.2<t<E['rose']+4.6: dark=np.maximum(dark,.95*blur(petals(t,E['rose']-.1),.0026)*(1-ss(t,E['rose']+2.4,E['rose']+3.6)))
    if E['rose']-.6<t<E['snow1']: dark=np.maximum(dark,1.0*snow(t,E['rose']-.6,E['snow1']))
    # the other hand and her glass
    q=t-E['love']; dx=.0 if q<0 else .42*s5(q,0,2.0); sg,a=forget(t,E['love']+.25,1.9,.0024,.05)
    if a>.003:
        dx+=.004*np.sin(t*1.3); c=np.zeros((CH_,CW),np.float32); m=MAN['h']; x0,y0=MAN['ho']; c[y0:y0+m.shape[0],x0:x0+m.shape[1]]=m/255.; M=np.float32([[1,0,dx*PPM],[0,1,-.05*s5(q,0,.9)*PPM if q>0 else 0]]); c=cv2.warpAffine(c,M,(CW,CH_)); dark=np.maximum(dark,.97*a*blur(c,sg))
        k=blur(cup,sg-.0024) if sg>.004 else cup; stamp(T,1+(k-1)*a,0,0) if 0 else stampr(T,1+(k-1)*a,MAN['hg'][0]-.016+dx,MAN['hg'][1]-.02-.05*(s5(q,0,.9) if q>0 else 0),-10+8*(s5(q,0,1.2) if q>0 else 0))
    # bird
    if t<E['bird']+1.3: qb=ss(t,E['bird']+.80,E['bird']+1.28); dark=np.maximum(dark,.96*(1-qb)*blur(birdfall(t,E['bird']),.0044+.03*qb))
    dark=np.maximum(dark,.85*blur(feather(t,E['bird']+.38,.42),.0035))
    f=birdfly(t,E['fly'])
    if f is not None: dark=np.maximum(dark,.93*blur(f,.0062))
    tx=text_T(t); dark=1-(1-dark)*(1-tx)
    return T*(1-dark)[...,None]
