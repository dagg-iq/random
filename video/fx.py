"""محرك المؤثرات: كل صورة float32 RGB 0..1"""
import numpy as np,cv2,functools,os
from PIL import Image,ImageDraw,ImageFont
from cues import W,H
cv2.setNumThreads(1)
HERE=os.path.dirname(os.path.abspath(__file__))
RED=np.array([.76,.045,.12],np.float32);YEL=np.array([.96,.77,.09],np.float32);CREAM=np.array([.91,.85,.75],np.float32);INK=np.array([.05,.11,.11],np.float32);WHITE=np.array([.97,.96,.93],np.float32)
_rng=np.random.default_rng(3)
_grain=[cv2.GaussianBlur(_rng.normal(size=(H,W)).astype(np.float32),(0,0),.9)*1.9 for _ in range(6)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);U=(xx-W/2)/(W/2);V=(yy-H/2)/(H/2)
VIG=np.clip(1.12-.42*(U*U*.8+V*V*.7)**1.1,0,1)[...,None]
def ease(x): x=np.clip(x,0,1);return x*x*(3-2*x)
def out(x): return 1-(1-np.clip(x,0,1))**3
def lum(a): return a@np.array([.3,.59,.11],np.float32)
def solid(c): return np.broadcast_to(np.asarray(c,np.float32),(H,W,3)).copy()
def cover(img,z=1.,cx=.5,cy=.5,rot=0.,w=W,h=H):
    """يملأ الإطار حول نقطة تركيز (cx,cy) مع تكبير z"""
    ih,iw=img.shape[:2];s=max(w/iw,h/ih)*z;vw,vh=w/s/2,h/s/2
    x=np.clip(cx*iw,vw,iw-vw) if vw*2<=iw else iw/2;y=np.clip(cy*ih,vh,ih-vh) if vh*2<=ih else ih/2
    M=cv2.getRotationMatrix2D((float(x),float(y)),rot,s);M[0,2]+=w/2-x;M[1,2]+=h/2-y
    r=cv2.warpAffine(img,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return np.clip(r,0,1)
def crv(x,c=1.25,g=1.,b=0.): return np.clip((np.clip(x,0,1)**g-.5)*c+.5+b,0,1)
def bw(a,c=1.35,g=1.,b=0.): return np.repeat(crv(lum(a),c,g,b)[...,None],3,2)
def duo(a,lo,hi,c=1.3,g=1.): l=crv(lum(a),c,g)[...,None];return np.asarray(lo,np.float32)*(1-l)+np.asarray(hi,np.float32)*l
def tri(a,lo,mid,hi,c=1.25,g=1.):
    l=crv(lum(a),c,g)[...,None];lo,mid,hi=[np.asarray(v,np.float32) for v in(lo,mid,hi)]
    return np.where(l<.5,lo+(mid-lo)*l*2,mid+(hi-mid)*(l*2-1)).astype(np.float32)
def warm(a,c=1.3,g=1.05): return tri(a,(.03,.035,.03),(.62,.36,.10),(1,.90,.66),c,g)
def teal(a,c=1.3,g=1.): return tri(a,(.01,.05,.06),(.12,.42,.46),(.93,.92,.82),c,g)
def redd(a,c=1.4,g=1.): return tri(a,(.02,0,.005),(.68,.03,.10),(1,.55,.45),c,g)
def neg(a,c=1.35): return tri(1-a,(.01,.02,.05),(.33,.50,.68),(.97,.99,1),c)
def rgbsplit(a,d,rad=0.):
    if rad: 
        o=a.copy()
        for ch,k in((0,1+rad),(2,1-rad)): o[...,ch]=cv2.warpAffine(a[...,ch],np.float32([[k,0,W/2*(1-k)],[0,k,H/2*(1-k)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
        a=o
    if d: a=np.stack([np.roll(a[...,0],int(d),1),a[...,1],np.roll(a[...,2],-int(d),1)],2)
    return a
@functools.lru_cache(8)
def _barrel(k,s):
    r2=U*U*.9+V*V*.55;f=(1+k*r2)*s;mx=(U*f+1)*W/2;my=(V*f+1)*H/2
    e=np.maximum(np.abs(U*f),np.abs(V*f));m=np.clip((1.0-e)/.02,0,1)
    return mx.astype(np.float32),my.astype(np.float32),m.astype(np.float32)[...,None]
def crt(a,k=.16,s=1.0,lines=.10,split=4):
    mx,my,m=_barrel(k,s);o=rgbsplit(a,split);o=cv2.remap(o,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*m
    return o*(1-lines*(.5+.5*np.sin(yy*np.pi/2)))[...,None]
@functools.lru_cache(4)
def _dots(p,ang,w,h):
    y,x=np.mgrid[0:h,0:w].astype(np.float32);c,s=np.cos(ang),np.sin(ang)
    return ((np.cos(2*np.pi*(x*c+y*s)/p)+np.cos(2*np.pi*(-x*s+y*c)/p))/4+.5).astype(np.float32)
def halftone(a,p=9,ink=INK,paper=CREAM,c=1.5,g=1.,ang=.6):
    l=crv(lum(a),c,g);l=cv2.GaussianBlur(l,(0,0),p*.22);d=_dots(p,ang,a.shape[1],a.shape[0]);k=np.clip((l-(.04+.92*d))*5+.5,0,1)[...,None]
    return (ink*(1-k)+paper*k).astype(np.float32)
@functools.lru_cache(1)
def paper():
    r=np.random.default_rng(11);p=np.zeros((H,W),np.float32)
    for s,g in((160,.05),(40,.03),(9,.022),(1.2,.02)):
        n=cv2.GaussianBlur(cv2.resize(r.normal(size=(H//4,W//4)).astype(np.float32),(W,H)),(0,0),s);p+=n/n.std()*g
    for _ in range(9):   # طيّات
        x,y,a=r.uniform(0,W),r.uniform(0,H),r.uniform(0,3.14);d=(xx-x)*np.cos(a)+(yy-y)*np.sin(a);p+=np.exp(-np.abs(d)/5)*np.sign(d)*.05
    e=np.clip((np.maximum(np.abs(U),np.abs(V))-.72)/.28,0,1)**2
    return np.clip(CREAM*(1+p[...,None])-e[...,None]*np.array([.17,.25,.32],np.float32),0,1).astype(np.float32)
def burn(a,k,side=1,seed=0):
    """احتراق ضوئي بحافة قوس قزح، k من 0 إلى 1"""
    if k<=0: return a
    cx=1.9*side*(1-k*.55);r=np.sqrt((U-cx)**2+((V-.25*np.sin(seed))*.6)**2);e=k*2.35
    o=a.copy()
    for ch,d in((0,.10),(1,.05),(2,0.)): m=np.clip((e+d-r)/.16,0,1);o[...,ch]=o[...,ch]*(1-m)+m*(.93+.07*o[...,ch])
    return o
def dust(a,i):
    r=np.random.default_rng(i//2+900)
    for _ in range(r.integers(0,4)): cv2.circle(a,(int(r.uniform(0,W)),int(r.uniform(0,H))),int(r.integers(1,4)),(float(r.choice([.05,.9])),)*3,-1,cv2.LINE_AA)
    if r.random()<.18: x=int(r.uniform(0,W));cv2.line(a,(x,0),(x+int(r.integers(-9,9)),H),(.75,.75,.72),1,cv2.LINE_AA)
    return a
def finish(a,i,g=.045,vig=True,bars=0.):
    if vig: a=a*VIG
    l=lum(a);a=a+(_grain[(i*5)%6]*np.float32(g)*(.45+1.1*np.sqrt(np.clip(l,0,1))*(1.15-l)))[...,None]
    a=np.roll(a,(i*37)%3-1,0) if g>.05 else a
    if bars>0: b=int(H*bars);a[:b]=0;a[H-b:]=0
    return np.clip(a,0,1)
# ---- النص
@functools.lru_cache(256)
def mask(txt,font,size,feat=None):
    f=ImageFont.truetype(f'{HERE}/assets/fonts/{font}.ttf',size,layout_engine=ImageFont.Layout.RAQM)
    if font=='ReemKufi': f.set_variation_by_axes([700])
    b=f.getbbox(txt,direction='rtl',language='ar');p=30
    im=Image.new('L',(b[2]-b[0]+2*p,b[3]-b[1]+2*p),0);ImageDraw.Draw(im).text((p-b[0],p-b[1]),txt,font=f,fill=255,direction='rtl',language='ar')
    return np.asarray(im,np.float32)/255
def place(m,x,y,s=1.,rot=0.,blur=0.,shear=0.):
    h,w=m.shape;M=cv2.getRotationMatrix2D((w/2,h/2),rot,s);M[0,1]+=shear*s;M[0,2]+=x-w/2-shear*s*h/2;M[1,2]+=y-h/2
    r=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_LINEAR)
    return cv2.GaussianBlur(r,(0,0),blur) if blur>.3 else r
_ink=None
def inked(m,i,k=.35):
    """حواف حبر متآكلة خفيفة حتى يلتصق النص بالصورة"""
    g=_grain[(i//4)%6];return np.clip(m*(1.0+k*.25*g)-np.clip(g-2.0,0,1)*k*m,0,1)
def ink(a,m,col,al=1.,mode='n'):
    m=(m*al)[...,None];c=np.asarray(col,np.float32)
    if mode=='mul': return a*(1-m)+a*c*m
    if mode=='diff': return a*(1-m)+np.abs(c-a)*m
    return a*(1-m)+c*m
def text(a,txt,font,size,x,y,col=WHITE,al=1.,s=1.,rot=0.,blur=0.,shear=0.,mode='n',i=0,shadow=.0,behind=None):
    m=inked(place(mask(txt,font,size),x*W,y*H,s,rot,blur,shear),i)
    if behind is not None: m=m*(1-behind)
    if shadow: a=a*(1-shadow*cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),9),(W,H))[...,None])
    return ink(a,m,col,al,mode)
