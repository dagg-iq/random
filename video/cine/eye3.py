"""العين: صورة ماكرو حقيقية (Pexels 2609925). رفّة نظر، بؤبؤ يتوسّع عند «الموت»، ثم غوص في سواده حيث تظهر الساعة من العمق."""
from kit import *
import kit,eye2 as E2
PX,PY,PR,IR=1191.,753.,73.,345.                            # مركز البؤبؤ ونصف قطره ونصف قطر القزحية (بكسل الصورة)
OX,OY=820,520                                              # أصل قصاصة القزحية المرفوعة 4x
@functools.lru_cache(1)
def img():
    r=lambda p:cv2.cvtColor(cv2.imread(f'{kit.P}/eyesrc/{p}'),cv2.COLOR_BGR2RGB).astype(f32)/255
    def g(a): l=(a@f32([.35,.5,.15]))[...,None];l=cl((l-.055)/.945);a=cl((a-.055)/.945);return (l*f32([.90,.97,1.06])*.50+a*.50)**1.06      # تبريد خفيف مع بقاء لون الجلد
    a=g(r('eye29.png'));return a,cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),g(r('iris4.png'))
def dil(t): return 1+.05*np.sin(t*2.1)+.34*ss(t,22.42,23.3)-.06*np.exp(-max(0,t-22.42)*9)*(t>22.42)
def gaze(t): return np.array([-7*ss(t,21.95,22.02)+10*ss(t,22.45,22.52)-4*ss(t,23.30,23.37),-3*ss(t,22.45,22.52)+2*ss(t,23.3,23.37)])
def pose(t):
    k=io(t,23.70,25.36,2.4);s=np.exp(np.log(.60*np.exp(.045*(t-21.4)))*(1-k)+np.log(13.5)*k);q=min(1,io(t,23.70,24.75,2.2));h=(1-q);return s,(W*.745+5*np.sin(t*.9))*h+W/2*q,(H*.425+4*np.sin(t*1.3+1))*h+H/2*q,.05*np.sin(np.pi*q)
def look(t,sub=1,s=None):                                  # يرسم الصورة مع توسّع البؤبؤ وحركة النظر
    s0,cx,cy,rt=pose(t);s=s or s0;a,ah,ir=img();gx,gy=(GX[::sub,::sub]-cx)/s,(GY[::sub,::sub]-cy)/s;c,n=np.cos(rt),np.sin(rt);x,y=c*gx+n*gy,-n*gx+c*gy
    r=np.sqrt(x*x+y*y)+1e-3;p1=PR*dil(t);src=np.where(r<p1,r*PR/p1,np.where(r<IR,PR+(r-p1)*(IR-PR)/(IR-p1),r));lid=cl((y+88)/34);lid=lid*lid*(3-2*lid);m=lid*cl((IR*1.25-r)/90);f=1+(src/r-1)*lid;g=gaze(t)
    sx,sy=(x*f-g[0]*m).astype(f32),(y*f-g[1]*m).astype(f32)
    if s<.9: o=cv2.remap(ah,(sx+PX)*f32(.5),(sy+PY)*f32(.5),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) if s/sub<.5 else cv2.remap(a,sx+f32(PX),sy+f32(PY),cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    else: o=cv2.remap(a,sx+f32(PX),sy+f32(PY),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if s>.85:
        X,Y=(sx+PX-OX)*4,(sy+PY-OY)*4;e=np.minimum(np.minimum(X,3200-X),np.minimum(Y,2560-Y));w=cl(e/320)*cl((s-.85)/.35)
        if w.max()>0: o=o*(1-w[...,None])+cv2.remap(ir,X.astype(f32),Y.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*w[...,None]
    fd=cl((sx+PX-10)/330)*cl((2345-sx-PX)/200)*cl((2345-sy-PY)/160);fd=fd*fd*(3-2*fd);return cl(o)*fd[...,None],x,y,r/p1,s,cx,cy
def dial(t,rd,cx,cy,rt):                                   # وجه الساعة بعمق البؤبؤ
    big_=rd>1900;m,_,_=E2.macro('pupil' if big_ else 'eye');w=m.shape[1];q=rd/(w/(1.05 if big_ else 5.));q0=q
    if q<.5: m=cv2.resize(m,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);q*=4
    e=cv2.warpAffine(m,E2.aff(q,rt,m.shape[1]/2,m.shape[0]/2,cx,cy),(W,H),flags=cv2.INTER_AREA if q<.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);kit._rot,kit._cx,kit._cy=rt,cx,cy;e=E2.withhands(e,None,t,rd);d=np.hypot(GX-cx,GY-cy)/rd;return e*(cl((.365-d)/.02))[...,None],d
def scene(t):
    if t>=25.34: return E2.scene(t)
    k=dict(ab=1.2,flash=0,shake=0,grain=.030,bloom=.20);a,x,y,rp,s,cx,cy=look(t);v=np.log(pose(t+.012)[0]/pose(t-.012)[0])*700
    if v>14:                                               # اندفاع: ضبابية قطرية ناعمة
        n=int(min(12,v/5));z=0
        for j in range(n): z=z+look(t,2,s*np.exp(((j+.5)/n-.5)*v/700))[0]
        z=cv2.resize(z/n,(W,H),interpolation=cv2.INTER_LINEAR);w=cl(np.hypot(GX-cx,GY-cy)/W*2.2)[...,None]*min(1,(v-14)/16);a=a*(1-w)+z*w
    a=.99*a**1.10*(1-.10*cl((a.mean(2,keepdims=True)-.6)/.4))*(1+.025*np.sin(t*9.7)*np.sin(t*4.1));g=ss(t,24.05,24.85)
    if g>0:                                                # الساعة تطلع من السواد
        rt=pose(t)[3];R=PR*dil(t)*s;dp=.52+.62*ss(t,24.3,25.30);e,d=dial(t,R/.365*dp,cx,cy,rt);ins=cl((1.0-rp)/.10);ins=ins*ins*(3-2*ins);sh=.35+.65*np.exp(-(d/.36)**2*1.1);a=a+e*(ins*sh*g*1.25)[...,None];a=a+(np.exp(-(rp/.8)**2)*.10*g)[...,None]*AMB
        a=a+(np.exp(-((rp-1.0)/.30)**2)*(rp>.9)*g*.30)[...,None]*a*AMB*2.5             # ضوء الذهب على حافة القزحية
    a=a*ss(t,21.35,21.95)
    if 22.35<t<23.9:                                       # الأحمر يرمي ضوءه على الجلد وعلى القرنية
        u=ss(t,22.40,22.52)*(1-ss(t,23.2,23.7));L=a.mean(2,keepdims=True);a=a*(1-.28*u)+L**1.25*u*.95*np.exp(-(((GX-W*.47)/W)**2/.040+((GY-H*.84)/H)**2/.12))[...,None]*f32([1.,.05,.025])
        X,Y=(x+150)/62,(y-95)/30;c=np.exp(-(X*X+Y*Y)**2)*(.75+.25*np.sin(X*7));a=a+(c*u*.15)[...,None]*f32([1.,.10,.05])
        a=big(a,'almawt',t,22.42,.265,.69,.43,23.07,al=1.,gl=.12,col=RED,slam=True,push=.05,l=.12+(t-22.4)*.95)
    if t<23.4: a=small(a,t,[('عندما',21.64),('يحضره',22.02)],.395,.44,84,23.05,k='a')
    if 23.3<t<24.6: a=small(a,t,[('يريد',23.38),('أن',24.05)],.5,.86,120,24.40,center=True,k='a')
    if t>24.85: a=a*(1-.72*np.exp(-(((GX/W-.5)/.27)**4+((GY/H-.85)/.15)**4))*ss(t,24.8,25.0))[...,None];a=big(a,'ashtari',t,24.90,.5,.822,.36,25.20,gl=.18)
    if 22.4<t<22.9: k['ab']=1.2+7*np.exp(-(t-22.42)*8);k['shake']=9*np.exp(-(t-22.42)*9)
    if t>24.6: k['bloom']=.35
    if t>25.0: k['ab']=1.2+10*(t-25)/.34;k['flash']=.22*((t-25)/.34)**3
    return a,k
