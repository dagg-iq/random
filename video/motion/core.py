"""أدوات الموشن: نص عربي، ألوان، كاميرا ثلاثية الأبعاد، تفتّت، إنهاء الصورة."""
import cv2,numpy as np,os,functools
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1920,1080,30;HERE=os.path.dirname(os.path.abspath(__file__));cv2.setNumThreads(1);f32=np.float32
cl=lambda x:np.clip(x,0,1)
def ss(t,a,b): x=min(max((t-a)/(b-a),0),1);return x*x*(3-2*x)
def out(t,a,b,p=4): return 1-(1-min(max((t-a)/(b-a),0),1))**p
def io(t,a,b,p=4): x=min(max((t-a)/(b-a),0),1);return .5*(2*x)**p if x<.5 else 1-.5*(2-2*x)**p
BONE=np.array([.96,.92,.84],f32);AMB=np.array([1.,.70,.30],f32);RED=np.array([.86,.13,.09],f32)
_px=np.linspace(0,1,256)
def lut(*p): return np.stack([np.interp(_px,[q[0] for q in p],[q[1][c] for q in p]) for c in range(3)],1).astype(f32)
WARM=lut((0,(.030,.016,.012)),(.30,(.27,.155,.085)),(.62,(.76,.54,.31)),(1,(1.,.94,.78)))
COLD=lut((0,(.012,.014,.020)),(.35,(.17,.19,.225)),(.7,(.53,.56,.60)),(1,(.90,.92,.93)))
def grade(g,k=0.):                                    # k=0 حياة (ذهبي)، 1 موت (بارد)
    i=(cl(g)*255).astype(np.uint8)
    if k<=0: return WARM[i]
    if k>=1: return COLD[i]
    return WARM[i]*f32(1-k)+COLD[i]*f32(k)
FN={'a':('Alexandria',800),'m':('Alexandria',500),'n':('NotoNastaliqUrdu',600)}
@functools.lru_cache(64)
def font(k,s):
    n,w=FN[k];f=ImageFont.truetype(f'{HERE}/../assets/fonts/{n}.ttf',s,layout_engine=ImageFont.Layout.RAQM);f.set_variation_by_axes([w]);return f
KW=dict(direction='rtl',language='ar')
@functools.lru_cache(64)
def word(s,k,size,pad=60):                            # قناع محكم حول الكلمة
    f=font(k,size);b=f.getbbox(s,**KW);im=Image.new('L',(b[2]-b[0]+2*pad,b[3]-b[1]+2*pad),0);ImageDraw.Draw(im).text((pad-b[0],pad-b[1]),s,font=f,fill=255,**KW);return np.asarray(im,f32)/255
def place(m,cx,cy,sc=1.,rot=0,blur=0,sy=None):        # القناع على شاشة كاملة
    h,w=m.shape;c,s=np.cos(rot),np.sin(rot);sy=sy or sc
    M=f32([[sc*c,-sy*s,cx-sc*c*w/2+sy*s*h/2],[sc*s,sy*c,cy-sc*s*w/2-sy*c*h/2]]);a=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_AREA if sc<.7 else cv2.INTER_LINEAR)
    return cv2.GaussianBlur(a,(0,0),blur) if blur>.4 else a
def over(a,m,col,al=1.): m=(m*al)[...,None];return a*(1-m)+col*m
def glow(m,s=22): d=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.GaussianBlur(d,(0,0),s/4),(W,H))
def fit(g,z=1.,cx=.5,cy=.5,rot=0.):                    # لقطة تملأ الشاشة بلا حواف الفيلم
    h,w=g.shape[:2];s=max(W/(w*.96),H/(h*.95))*z;hx,hy=W/2/s/w,H/2/s/h;cx=min(max(cx,hx+.02),.98-hx);cy=min(max(cy,hy+.012),.962-hy)
    c,n=np.cos(rot)*s,np.sin(rot)*s;x,y=cx*w,cy*h
    return cv2.warpAffine(g,f32([[c,-n,W/2-c*x+n*y],[n,c,H/2-n*x-c*y]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def sharp(g): return cl(g+.55*(g-cv2.GaussianBlur(g,(0,0),3.2)))
def fractal(h,w,sc,oct=4,seed=1):
    r=np.random.default_rng(seed);o=np.zeros((h,w),f32);a=1
    for k in range(oct):
        n=r.random((max(2,int(h/sc*2**k)+2),max(2,int(w/sc*2**k)+2))).astype(f32);o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);a*=.55
    o-=o.min();return o/o.max()
def _uni(n): q=np.quantile(n,np.linspace(0,1,256));return np.interp(n,q,np.linspace(0,1,256)).astype(f32)
@functools.lru_cache(4)
def noise(seed=1): return _uni(fractal(H,W,130,6,seed)+.10*np.random.default_rng(seed).random((H,W)).astype(f32))
GX,GY=np.meshgrid(np.arange(W,dtype=f32),np.arange(H,dtype=f32))
def sand(rgba,p,dx=-520.,dy=-160.,seed=1):             # تفتّت: يرجع الطبقة مبعثرة + حافة لامعة
    if p<=0: return rgba,None
    n=noise(seed);x=GX/W if dx<0 else 1-GX/W
    q=n*.55+.45*(x if dx<0 else x)                       # يبدأ من جهة الريح
    q=1-q if dx<0 else q;e=p*1.25;k=cl((e-q)/.22);d=k**2
    j=noise(seed+7)-.5;mx=GX-dx*d*(.5+1.2*n);my=GY-(dy*(.4+n)+240*j)*d
    o=cv2.remap(rgba,mx.astype(f32),my.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    g=np.random.default_rng(3).random((H,W)).astype(f32);keep=(g>k*1.02).astype(f32);keep=np.where(k>0,cv2.GaussianBlur(keep,(0,0),.7),1)*(1-k)**.5
    o=o*(keep[...,None]);return o,cl(1-np.abs(e-q)/.05)*(k>0)
# ---- كاميرا: مستوى 1920x1080 على بعد F يملأ الشاشة
F=1920.
def quad(pos,yaw,cam,w=W,h=H,roll=0.):
    X=np.array([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]]);c,s=np.cos(roll),np.sin(roll);X=X@np.array([[c,s,0],[-s,c,0],[0,0,1]])
    c,s=np.cos(yaw),np.sin(yaw);X=X@np.array([[c,0,s],[0,1,0],[-s,0,c]])+np.array(pos)
    cx,cy,cz,cyaw,croll=cam;P=X-np.array([cx,cy,cz]);c,s=np.cos(-cyaw),np.sin(-cyaw);P=P@np.array([[c,0,s],[0,1,0],[-s,0,c]])
    c,s=np.cos(croll),np.sin(croll);P=P@np.array([[c,s,0],[-s,c,0],[0,0,1]])
    if P[:,2].min()<60: return None
    return f32(np.stack([P[:,0]*F/P[:,2]+W/2,P[:,1]*F/P[:,2]+H/2],1))
def warp(im,q):
    h,w=im.shape[:2];sc=(np.linalg.norm(q[1]-q[0])+np.linalg.norm(q[3]-q[0]))/(w+h)
    if sc<.55: im=cv2.resize(im,(int(w*max(sc*1.3,.08)),int(h*max(sc*1.3,.08))),interpolation=cv2.INTER_AREA);h,w=im.shape[:2]
    return cv2.warpPerspective(im,cv2.getPerspectiveTransform(f32([[0,0],[w,0],[w,h],[0,h]]),q),(W,H),flags=cv2.INTER_LINEAR)
def blendp(a,rgba): return a*(1-rgba[...,3:])+rgba[...,:3]          # ألوان مضروبة بالألفا
def pre(rgb,m): return np.dstack([rgb*m[...,None],m]).astype(f32)
@functools.lru_cache(1)
def flakes():
    r=np.random.default_rng(8);return r.uniform([-3500,-2500,-2600],[4800,3600,1500],(520,3)),r.uniform(.5,1,520)
def dust(a,cam,t,col=(1,.85,.6),k=1.):                 # ذرات معلقة بالفراغ مع عمق
    P,b=flakes();P=P+np.stack([30*np.sin(t*.5+P[:,1]),-26*t+0*P[:,0],20*np.cos(t*.4+P[:,0])],1)-np.array(cam[:3]);c,s=np.cos(-cam[3]),np.sin(-cam[3]);P=P@np.array([[c,0,s],[0,1,0],[-s,0,c]])
    L=np.zeros((H//2,W//2),f32)
    for (x,y,z),v in zip(P,b):
        if z<150: continue
        u,w=x*F/z/2+W/4,y*F/z/2+H/4
        if -20<u<W/2+20 and -20<w<H/2+20:
            d=abs(z-1900)/1900;r=max(.6,min(11,2600/z*(.4+2.4*d)));cv2.circle(L,(int(u*8),int(w*8)),int(r*8),float(v*.5/(1+r*r*.35)),-1,cv2.LINE_AA,3)
    return a+cv2.resize(cv2.GaussianBlur(L,(0,0),1),(W,H))[...,None]*f32(col)*k
# ---- الإنهاء
_g=np.random.default_rng(9).normal(size=(8,H+64,W+64)).astype(f32);GR=np.stack([cv2.GaussianBlur(g,(0,0),.85) for g in _g]);del _g
VG=(1-.55*cl(((GX/W-.5)**2*1.9+(GY/H-.5)**2*1.5)*1.15))[...,None]
def finish(a,i,ab=0.,flash=0.,shake=0.,bloom=.35,grain=.034):
    r=np.random.default_rng(i)
    if shake>.3:
        x,y=r.normal(size=2)*shake;a=cv2.warpAffine(a,f32([[1.02,0,x-W*.01],[0,1.02,y-H*.01]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if ab>.4:
        k=ab/W;b=a.copy()
        for c,s in((0,1+2*k),(2,1-2*k)): b[...,c]=cv2.warpAffine(a[...,c],f32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
        a=b
    d=cv2.resize(a,(W//6,H//6),interpolation=cv2.INTER_AREA);d=np.maximum(d-.55,0);d=cv2.GaussianBlur(d,(0,0),5)+.6*cv2.GaussianBlur(d,(0,0),18);a=a+cv2.resize(d,(W,H))*f32([1.1,.85,.6])*bloom*1.6
    a=a*VG;l=a.mean(2,keepdims=True);y,x=r.integers(0,64,2);a=a+(GR[i%8,y:y+H,x:x+W]*grain)[...,None]*(.45+cl(l)*.9)
    if flash>0: a=a+flash*f32([1,.96,.88])
    return cl(a)
