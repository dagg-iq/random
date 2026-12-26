"""العين: وجه الفيلم الحقيقي، نغوص بدوران إلى قزحية ماكرو بؤبؤها ساعة، ثم نفق الساعات الثلاثي الأبعاد، ثم الشعلة."""
from kit import *
import kit
IR=88.;PHI=np.radians(-55.)                              # نصف قطر القزحية في الفيلم (بكسل 2560) وميل العين
DR=lambda i:np.interp(i,[0,55,105,112],[0,-10,-4,-4])
@functools.lru_cache(4)
def macro(n):
    a=cv2.imread(f'{kit.P}/3d/ih/{n}.png',-1);a=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2RGB).astype(f32)/255
    h,w=a.shape[:2];u=1/(w/(5. if n=='eye' else 1.05));Y,X=np.mgrid[0:h,0:w].astype(f32);r=np.hypot(X-w/2,Y-h/2)*u;return a,r.astype(f32),u
@functools.lru_cache(2)
def hand(n): a=cv2.cvtColor(cv2.imread(f'{kit.P}/3d/ih/{n}.png',-1),cv2.COLOR_BGRA2RGBA).astype(f32)/255;a[...,:3]*=a[...,3:];return a
def tinted(n,warm):                                      # القزحية باردة مع اللقطة، والساعة تبقى ذهب؛ الدفء يزحف منها
    a,r,u=macro(n);k=cl((r-(.37+.9*warm))/.10)[...,None];l=(a@f32([.35,.5,.15]))[...,None]*f32([.86,.94,1.05]);return a*(1-k)+l*k
_tc={}
def tin(n,w): w=round(w*8)/8;k=(n,w);_tc.setdefault(k,None);_tc[k]=tinted(n,w) if _tc[k] is None else _tc[k];return _tc[k]
def pose(t):                                             # نصف قطر القزحية على الشاشة، مركزها، دوران الكاميرا
    r=74*np.exp(.055*(t-21.4));k=io(t,23.75,24.62,2.6);r=np.exp(np.log(r)*(1-k)+np.log(590)*k)*(1+.05*max(0,t-24.6));z=max(0,(t-25.02)/.32);r*=np.exp(2.9*min(z,1.05)**2)
    return r,W*(.50*(1-k)+.5*k)+(1-k)*96,H*(.40*(1-k)+.5*k),-PHI*k
def aff(sc,rot,sx,sy,cx,cy): c,n=np.cos(rot)*sc,np.sin(rot)*sc;return f32([[c,-n,cx-c*sx+n*sy],[n,c,cy-n*sx-c*sy]])
def withhands(im,M,t,r):                                 # عقربان يدوران داخل البؤبؤ
    for n,a in(('hour',-(t-20)*.5),('minute',-(t-20)*3.4)):
        h=hand(n);s=r*.75/h.shape[1];R=kit._rot+a;im=blendp(im,cv2.warpAffine(h,aff(s,R,h.shape[1]/2,h.shape[0]/2,kit._cx,kit._cy),(W,H),flags=cv2.INTER_AREA if s<.5 else cv2.INTER_LINEAR))
    return im
POLY=np.array([(362,196),(400,212),(418,250),(420,300),(404,338),(366,380),(318,402),(262,398),(240,372),(246,330),(270,284),(300,240)],float)+[1060,420]
def scene(t):
    k=dict(ab=1.2,flash=0,shake=0,grain=.03)
    if t<25.34:
        r,cx,cy,rot=pose(t);i=(t-21.4)*24+1;s=r/IR;ix,iy=1395+DR(i)+3,706.;g=shotf('eye',i);a=np.zeros((H,W,3),f32);mv=max(.0,1-max(0,(r-330)/200))
        if mv>0:
            M=aff(s,rot,ix,iy,cx,cy);G=cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);G=crisp(G) if s<1.6 else G;a=grade(cl(G*1.18-.03),.90)
            pm=np.zeros((H//1,W//1),f32);P_=(POLY+[DR(i),0])@M[:,:2].T+M[:,2];cv2.fillPoly(pm,[np.int32(P_*16)],1.,cv2.LINE_AA,4);pm=cv2.GaussianBlur(pm,(0,0),max(1.,s*7))
            n='eye';m=tin(n,0);w=m.shape[1];q=r/(w/5.);kit._rot,kit._cx,kit._cy=rot+PHI,cx,cy;E=cv2.warpAffine(cv2.resize(m,(w//4,m.shape[0]//4),interpolation=cv2.INTER_AREA) if q<.5 else m,aff(q*4 if q<.5 else q,rot+PHI,w/8 if q<.5 else w/2,m.shape[0]/8 if q<.5 else m.shape[0]/2,cx,cy),(W,H),flags=cv2.INTER_AREA);E=withhands(E,None,t,r)
            d=np.hypot(GX-cx,GY-cy)/r;pm=pm*cl((1.10-d)/.12);hi=cl(G*2.2-1.25)[...,None];al=ss(t,21.7,22.5);a=a*(1-(pm*al)[...,None])+(E*(1.05+.6*cl((.4-d)/.05)[...,None])+hi)*(pm*al)[...,None];a=a+(np.exp(-(d/.62)**2)*.13*al)[...,None]*AMB
        if mv<1:                                             # القزحية تملأ الشاشة
            wm=ss(t,24.3,25.2);n='pupil' if r>1950 else 'eye';m=tin(n,wm);w=m.shape[1];q=r/(w/(5. if n=='eye' else 1.05));kit._rot,kit._cx,kit._cy=rot+PHI,cx,cy;E=cv2.warpAffine(m,aff(q,rot+PHI,w/2,m.shape[0]/2,cx,cy),(W,H),flags=cv2.INTER_AREA if q<.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);E=withhands(E,None,t,r);d=np.hypot(GX-cx,GY-cy)/r;E=cl(E*1.35);E=E+(np.exp(-(d/.5)**2)*.10)[...,None]*AMB;a=a*mv+E*(1-mv)
        a=a*ss(t,21.35,21.9)
        if 22.35<t<23.75:                                     # الأحمر يرمي ضوءه على الخد
            u=ss(t,22.40,22.55)*(1-ss(t,23.2,23.6));L=a.mean(2,keepdims=True);a=a+L*u*1.25*np.exp(-(((GX-W*.45)/W)**2/.05+((GY-H*.74)/H)**2/.09))[...,None]*f32([1.,.045,.02]);a=big(a,'almawt',t,22.42,.335,.715,.56,23.07,al=1.,gl=.14,col=RED,slam=True,push=.05,l=.12+(t-22.4)*.95)
        if t<23.4: a=small(a,t,[('عندما',21.64),('يحضره',22.02)],.468,.405,92,23.05,k='a')
        if 23.3<t<24.6: a=small(a,t,[('يريد',23.38),('أن',24.05)],.5,.84,120,24.40,center=True,k='a')
        if t>24.85: a=a*(1-.72*np.exp(-(((GX/W-.5)/.27)**4+((GY/H-.85)/.15)**4))*ss(t,24.8,25.0))[...,None];a=big(a,'ashtari',t,24.90,.5,.822,.36,25.20,gl=.18)
        if 22.4<t<22.8: k['ab']=1.2+9*np.exp(-(t-22.42)*8);k['shake']=11*np.exp(-(t-22.42)*9)
        if t>25.0: k['ab']=1.2+14*(t-25)/.34;k['flash']=.30*((t-25)/.34)**3
        return a,k
    if t<26.98:
        i=min(801,round(t*30-.003));a=cv2.imread(f'{kit.P}/3d/cl5/{i:05d}.png');a=cv2.cvtColor(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB).astype(f32)/255
        v=max(0,(t-26.70)/.28);z=1+.10*v*v;a=cv2.warpAffine(a,f32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR);a=a*1.12*(1-ss(t,26.76,26.95));   # تنطفئ الساعة، ثم تشتعل الشمعة
        a=a+(np.exp(-((GX-W/2)**2+(GY-H/2)**2)/(W*.20)**2)*.10)[...,None]*AMB*(1-ss(t,26.6,26.9))
        if 26.45<t<26.93: a=small(a,t,[('زيادة',26.52)],.5,.87,150,26.84,center=True,k='a',col=BONE)
        d=min([t-x for x in(25.34,25.55,25.98) if t>=x]);k.update(ab=1.2+8*np.exp(-d*8),shake=7*np.exp(-d*9),flash=.30*np.exp(-(t-25.34)*12),bloom=.55);return a,k
    g=shotf('flame',int(2+(t-26.98)*29));b=max(0,(t-27.78)/.34);h,w=g.shape
    if b>0: yy,xx=np.mgrid[0:h,0:w].astype(f32);s=1-yy/h;g=cv2.remap(g,xx-b*680*s**1.5,yy-(b**2)*240*s,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    p=max(0,1-b)**1.4*(1+.08*np.sin(t*47)+.05*np.sin(t*83));f=fit(g,1.12,.47,.60);dk=1-cl((GX/W-.66)/.10)*.96;f=cl(f*1.25-.13)*dk;a=lut((0,(0,0,0)),(.35,(.42,.10,.015)),(.7,(1.,.55,.14)),(1,(1.,.95,.78)))[(cl(f)*255).astype(np.uint8)]*p
    fx,fy=W*.32,H*.45;L=np.exp(-(((GX-fx)/W)**2/.20+((GY-fy)/H)**2/.55));wd=np.zeros_like(a)
    wd=big(wd,'bikul',t,27.05,.70,.33,.255,gl=0,l=.10);wd=big(wd,'yamlik',t,27.50,.70,.60,.29,gl=0,l=.10);m=(wd.max(2)>.01).astype(f32);m=cv2.GaussianBlur(m,(0,0),1.);a=a*(1-m[...,None])+wd*(L*p*1.75)[...,None]*f32([1.05,.86,.66])
    return (a+(L*.05*p)[...,None]*AMB)*(t<28.13),dict(ab=1.2,flash=.3*np.exp(-(t-26.98)*11),shake=0,bloom=.6,grain=.03)
