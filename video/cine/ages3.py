"""الأعمار بلا إطارات: عند الموت ينطفئ الضوء عن الشخص فيصير ظلاً، والكاميرا تدخل ظلّه وتجد العمر التالي داخله."""
from kit import *
import kit,ages as G_,ages2 as A2
A=G_.A;WD=A2.WD
WD[1][0]=WD[1][0][:2]+(8.38,)+WD[1][0][3:];WD[2][0]=WD[2][0][:2]+(11.98,)+WD[2][0][3:]   # كلمة تخرج قبل دخول التالية
T=((4.66,5.60),(9.62,10.36),(13.20,13.88))               # دخول الظل
FC=((.235,.60),(.60,.70),(.50,.44),(.60,.70))             # نقطة الدخول: صدر الشخص على الشاشة
FOG=f32([.172,.180,.196])
def base(k,t):                                            # اللقطة كاملة: ضوء دافئ، ثم موت الضوء
    s=A[k];tt=min(t,s['d']+.0);G,M=A2.shot(k,t);M=np.maximum(M,BODY()*ss(t,s['d']+.05,s['d']+.35)) if k==2 and t>s['d'] else M;d=max(0,t-s['d']);cold=out(t,s['d'],s['d']+.30,2);off=ss(d,.02,.52)
    q=cv2.resize(M,(W//8,H//8),interpolation=cv2.INTER_AREA);sh=cv2.resize(cv2.GaussianBlur(q,(0,0),7),(W,H));B=cv2.GaussianBlur(G,(0,0),2.2)
    bg=grade(B*.74,cold)*(1-.26*sh)[...,None];p=grade(G*1.06,cold);ray=np.exp(-(((GX/W-.80)+(GY/H)*.55)/.16)**2)*(1-GY/H)**.7;bg=bg+(ray*.17*(1-off))[...,None]*f32([1,.80,.52])
    rim=cl(M-cv2.GaussianBlur(np.roll(M,(5,-8),(0,1)),(0,0),4))*M;p=p+(rim*.09)[...,None]*(AMB*(1-cold)+f32([.5,.55,.6])*cold)
    if off>0:                                             # ضباب بارد يضيء خلف الظل
        n=fog(t);h=(np.exp(-(((GX/W-FC[k][0])/.42)**2+((GY/H-.36)/.50)**2))*(.72+.42*n))[...,None]*FOG*2.1;bg=bg*(1-.62*off)+h*off;p=p*(1-.965*off)+(rim*.26*off)[...,None]*f32([.62,.72,.88])
    if k: bg=bg*A2.LOW;p=p*A2.LOW
    if d<=0 and k==0: e=ss(t,s['d']-.17,s['d']-.045);bg=bg*e+A2.words(bg.copy(),k,tt,0)*(1-e)
    a=bg*(1-M[...,None])+p*M[...,None]
    if k and t<s['d']+.12*(k==3): a=ageword(a,k,t)
    return a,M
@functools.lru_cache(1)
def BODY():                                               # كتفا الرجل: القناع الأصلي وجه فقط
    m=np.zeros((H,W),f32);cv2.fillPoly(m,[np.int32([(.42*W,.66*H),(.30*W,.665*H),(.18*W,.72*H),(.08*W,.86*H),(.03*W,1.05*H),(.93*W,1.05*H),(.88*W,.92*H),(.74*W,.80*H),(.66*W,.72*H)])],1.);return cv2.GaussianBlur(m,(0,0),9)
def ageword(a,k,t):                                       # كلمة العمر تختفي تماماً لحظة «مات»: لا تراكب
    s=A[k];tt=min(t,s['d']-1e-3);w=A2.words(a.copy(),k,tt,0);e=ss(t,s['d']-.17,s['d']-.045) if s['hit'] else ss(t,s['d']-.06,s['d']+.06);return w*(1-e)+a*e
_FG=None
def fog(t,v=1.,seed=31):                                  # ضباب حيّ: طبقتان تنزلقان
    global _FG
    if _FG is None: n=cv2.GaussianBlur(noise(31),(0,0),70);n=(n-n.min())/(n.max()-n.min());_FG=np.hstack([n,n[:,::-1]]).astype(f32)
    a=np.roll(_FG,int(t*46*v),1)[:,:W];b=np.roll(_FG[::-1],-int(t*74*v),1)[:,W//2:W//2+W];x=cl(1.9*a*b+.35*a-.05);return (.72*np.tanh(x/.72)).astype(f32)
@functools.lru_cache(3)
def hole(k):                                              # قناع الشخص الرئيسي وحده + نقطة الدخول
    M=base(k,A[k]['d']+.6)[1];M=M.copy()
    if k in(1,): M[:,:int(W*.335)]*=0
    if k==2: M=np.maximum(M*cl((GX/W-.34)/.04),BODY())
    y=cl((GY/H-.80)/.2);x=np.exp(-((GX/W-FC[k][0])/.26)**4);M=np.maximum(M,(y*x>.5)*0);fx,fy=FC[k][0]*W,FC[k][1]*H
    d=cv2.distanceTransform((M>.5).astype(np.uint8),cv2.DIST_L2,3);w=d*np.exp(-(((GX-fx)/260)**2+((GY-fy)/260)**2));i=int(np.argmax(w));fy,fx=divmod(i,W);return M,float(fx),float(fy),max(90.,float(d[fy,fx]))
def zoomat(im,z,fx,fy,cx,cy): return cv2.warpAffine(im,f32([[z,0,cx-z*fx],[0,z,cy-z*fy]]),(im.shape[1],im.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def world(t):
    k=next((i for i in range(3) if t<T[i][1]),3)
    if k==3 or t<T[k][0]: return base(k,t)[0],0.
    a,b=T[k];o,_=base(k,t);M,fx,fy,r=hole(k);N,_=base(k+1,t);u=(t-a)/(b-a);Z=np.log(1420/r)
    zz=lambda t_:np.exp(Z*np.clip((t_-a)/(b-a),0,1)**2.1);x0=.5-.5*np.cos(np.pi*min(1,u*1.15))
    lit_=ss(u,.02,.62);inn=zoomat(N,1.22-.22*out(u,0,1,3),W*.55,H*.42,W*.55,H*.42)*lit_
    sp=(zz(t+.011)-zz(t-.011))/zz(t)*900;n=int(min(28,max(1,sp/3.5)));A_=np.zeros((H//2,W//2,4),f32);src=cv2.resize(np.dstack([o,M]),(W//2,H//2),interpolation=cv2.INTER_AREA)
    f=lambda z,u_:zoomat(src,z,fx/2,fy/2,(fx+(W/2-fx)*x0)/2,(fy+(H/2-fy)*x0)/2)
    if n==1: z=zz(t);R=zoomat(np.dstack([o,M]),z,fx,fy,fx+(W/2-fx)*x0,fy+(H/2-fy)*x0)
    else:                                                 # ضبابية حركة حقيقية: عيّنات كثيرة بلا درجات
        for j in range(n): A_+=f(zz(t+((j+.5)/n-.5)*.024),0)
        R=cv2.resize(A_/n,(W,H),interpolation=cv2.INTER_LINEAR)
    m=R[...,3];m=cv2.GaussianBlur(m,(0,0),1.5+16*u**2);rv=m*ss(u,0,.30);g=cv2.resize(cv2.GaussianBlur(cv2.resize(inn*m[...,None],(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),12),(W,H))   # ضوء العمر التالي يتسرّب من حافة الظل
    res=R[...,:3]*(1-rv)[...,None]+inn*rv[...,None]+g*.42*(1-m[...,None])
    return res,u
def farewell(t):                                          # «عندما نغادر الحياة»: ينطفئ، يصير ظلاً، ويذوب الظل في الضباب ويبقى المكان
    G,M=A2.shot(3,16.85);E=emp();cold=out(t,16.85,17.15,2);off=ss(t,16.95,17.55);go=max(0,(t-17.95)/1.45);n=fog(t);z=1+.05*(t-16.85)
    bg=grade(cv2.GaussianBlur(G,(0,0),2.2)*.62,cold)*(1-off)+grade(E*.55,1.)*off;h=np.exp(-(((GX/W-.55)/.40)**2+((GY/H-.40)/.52)**2))*(.72+.42*n);bg=bg+(h*off)[...,None]*FOG*(1.75+.5*ss(t,18.2,19.4))
    ray=np.exp(-(((GX/W-.80)+(GY/H)*.55)/.17)**2)*(1-GY/H)**.7;bg=bg+(ray*.20*ss(t,17.6,19.0)*(.8+.4*n))[...,None]*f32([.95,.90,.80])
    rim=cl(M-cv2.GaussianBlur(np.roll(M,(5,-8),(0,1)),(0,0),4))*M;p=grade(G*1.06,cold)*(1-.975*off)+(rim*.24*off)[...,None]*f32([.68,.74,.84])
    m=M
    if go>0:                                              # يتلاشى من الحواف إلى الداخل مع سحبة هواء
        d=core_(M);k=cl((go*1.35-d*.62-.38*n)/.34);m=M*(1-k*k*(3-2*k));s_=1+26*min(go,1);m=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),max(.4,s_/4)),(W,H))
    a=bg*(1-m[...,None])+p*m[...,None];lo=(cl((GY/H-.55)/.45)**1.5*n*.20*off)[...,None]*FOG*3;return zoomat(a*(A2.LOW*.6+.4)+lo,z,W*.55,H*.45,W*.55,H*.45)
_CR=None
def core_(M):
    global _CR
    if _CR is None: d=cv2.distanceTransform((M>.5).astype(np.uint8),cv2.DIST_L2,3);_CR=cv2.GaussianBlur(cl(d/300),(0,0),12).astype(f32)
    return _CR
@functools.lru_cache(1)
def emp():
    G,M=A2.shot(3,16.85);w=cv2.resize(1-cl(cv2.dilate(M,np.ones((41,41)))),(240,135),interpolation=cv2.INTER_AREA)**2;g=cv2.resize(G,(240,135),interpolation=cv2.INTER_AREA);n=0;d=1e-6
    for s,q in((4,1),(12,.1),(40,.01)): n=n+q*cv2.GaussianBlur(g*w,(0,0),s);d=d+q*cv2.GaussianBlur(w,(0,0),s)
    return cv2.GaussianBlur(cv2.resize((n/d).astype(f32),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),14)
def text(a,t):
    for k,s in enumerate(A):
        if s['sm'] and s['sm'][0][1]-.05<=t<s['d']-.55:
            y=.585 if k!=1 else .635;x=.30 if k==2 else WD[k][0][3]+WD[k][0][5]/2+(.17 if k==3 else 0);a=small(a,t,s['sm'],x,y,74,WD[k][0][2]-.05)
        if s['hit'] and s['d']-.05<=t<s['d']+.75:
            q=t-s['d'];cx=(.635,.5,.5)[k];cy=(.60,.765,.79)[k];a=big(a,'matat' if k==0 else 'mat',t,s['d'],cx,cy,(.50,.36,.35)[k],T[k][0]-.10+.05*(k==0),gl=.12,col=RED,slam=True,l=.2+q*1.1,push=.08)
    if t>=16.78:
        a=a*(1-.35*ss(t,16.8,16.9)*(1-ss(t,17.25,17.5)));a=big(a,'sanamut',t,16.83,.5,.5,.78,17.24,gl=.22,col=RED,slam=True,push=.10,l=.1+(t-16.8)*1.4)
        if t>17.40: a=small(a,t,[('عندما',17.52),('نغادر',17.84)],.5,.300,104,19.7,center=True,k='a');a=big(a,'hayat',t,18.20,.5,.555,.36,19.7,gl=.16)
    return a
def scene(t):
    u=0.
    if t<16.85: a,u=world(t)
    else: a=farewell(t)
    a=text(a,t);a=a*(1-ss(t,19.8,21.0));ab=fl=sh=0
    for d in(4.18,9.47,13.02,16.85):
        if t>=d-.02: q=t-d;ab=max(ab,14*np.exp(-q*5));fl=max(fl,.16*np.exp(-q*14));sh=max(sh,14*np.exp(-q*8))
    return a,dict(ab=ab+1.4+7*np.sin(np.pi*u)**2,flash=fl,shake=sh)
