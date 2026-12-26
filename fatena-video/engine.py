"""محرك 2.5D: طبقات (خلفية / نص / ضباب / شخص) + كاميرا + معالجة سينمائية."""
import os, math, functools
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, int(os.environ.get('FATENA_FPS',30))
WORK = os.environ.get('FATENA_WORK', 'work'); FONTS = os.environ.get('FATENA_FONTS', 'models')
FACE = {1:(1236,270,155),2:(1275,360,195),3:(1320,316,175),4:(1249,444,150),5:(1217,393,125),
        6:(1224,444,150),7:(1217,399,200),8:(1204,270,200),9:(1217,322,190)}   # مركز الوجه، ارتفاع الرأس
GOLD = np.float32([70,170,245]); S0 = H/1345
ease = lambda x: (lambda x: x*x*(3-2*x))(min(1,max(0,x)))
eout = lambda x: 1-(1-min(1,max(0,x)))**3
lerp = lambda a,b,t: a+(b-a)*t
rng = np.random.default_rng(7)

def _grade_bw(g):
    x=g.astype(np.float32)/255; x=x+.16*np.sin(2*np.pi*(x-.5))*.5; x=(x*1.04-.02).clip(0,1)
    o=np.dstack([x*1.0+.012*(1-x),x*.985,x*.965+.02*x]); return (o.clip(0,1)*255).astype(np.uint8)
def _grade_col(g,ab,person=None):
    L=g.astype(np.float32)/255; ab=cv2.resize(ab,g.shape[::-1],interpolation=cv2.INTER_CUBIC); ab=cv2.GaussianBlur(ab,(0,0),6)
    a,b=ab[:,:,0],ab[:,:,1]; soft=lambda v,m:m*np.tanh(v/m)
    a=soft(a,15); b=soft(b,20); a=np.where((b<0)&(a>0),a*.25,a)      # كبح البقع البنفسجية
    if person is not None:                                             # توحيد لون المعطف مع ابقاء البشرة طبيعية
        sk=np.clip((a-7)/8,0,1)*np.clip((b-5)/8,0,1); a=a*sk+(1-sk)*1.5; b=b*sk+(1-sk)*5
    a=a*1.0+2.5*L**1.2-3*(1-L)**2; b=b*1.05+6.5*L**1.2-6*(1-L)**2
    L=L+.10*np.sin(2*np.pi*(L-.5))*.5+.01
    o=cv2.cvtColor(np.dstack([L.clip(0,1)*100,a,b]).astype(np.float32),cv2.COLOR_LAB2BGR); return (o.clip(0,1)*255).astype(np.uint8)

class Photo: pass
@functools.lru_cache(None)
def photo(i):
    p=Photo(); rd=lambda n:cv2.imread(f'{WORK}/{n}{i}.png',0); c,b,m=rd('c'),rd('b'),rd('m')
    a=((m.astype(np.float32)/255-.06)/.90).clip(0,1); a[-6:]=a[-7]
    norm=lambda d:((d-np.percentile(d,1))/(np.percentile(d,99)-np.percentile(d,1))).clip(0,1)
    dc=norm(np.load(f'{WORK}/d_c{i}.npy')); db=norm(np.load(f'{WORK}/d_b{i}.npy')); h,w=c.shape
    p.P=float(np.median(cv2.resize(dc,(w,h))[a>.9])); p.P=max(p.P,.75)
    p.d=cv2.GaussianBlur(cv2.resize(db,(618,336)),(0,0),3)
    p.bg=[_grade_bw(b),_grade_col(b,np.load(f'{WORK}/ab_b{i}.npy'))]
    p.fg=[_grade_bw(c),_grade_col(c,np.load(f'{WORK}/ab_c{i}.npy'),1)]
    p.a=(a*255).astype(np.uint8); p.fg4=[np.dstack([(f*a[:,:,None]).astype(np.uint8),p.a]) for f in p.fg]
    cs,_=cv2.findContours((cv2.GaussianBlur(a,(0,0),2)>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    p.contour=max(cs,key=len)[:,0].astype(np.float32); p.contour=p.contour[p.contour[:,1]<h-9]
    p.w,p.h=w,h; return p

FR={'wide':(None,672,1.08),'full':(0,None,1.3),'low':(0,-200,1.4),'med':(0,160,1.62),'close':(0,85,2.15),'face':(0,30,2.75),
    'hands':(0,560,1.9),'left':(-420,150,1.6),'right':(420,150,1.6),'L3':(-300,165,1.5),'R3':(300,165,1.5),'Q':(370,165,1.5)}
def framing(i,name):
    fx,fy,hh=FACE[i]; dx,dy,z=FR[name]; k=(175/hh)**.6 if name in('med','close','face','hands') else 1
    if name=='wide': return fx*.5+618,min(672,fy+330),z
    if name=='full': return fx,fy+240,z
    return fx+dx, fy+dy/k, z*k
# حركات الكاميرا: (zoom0,zoom1, T0x,T1x, T0y,T1y, dz0,dz1, pan0,pan1)
MV={'push':(1,1.16,0,0,0,18,-.02,-.16,0,0),'pull':(1.17,1,0,0,18,0,-.18,-.02,0,0),
    'orbL':(1.05,1.10,-95,95,0,0,-.10,-.12,0,0),'orbR':(1.10,1.05,95,-95,0,0,-.12,-.10,0,0),
    'truckL':(1.07,1.07,-60,60,0,0,-.08,-.08,-70,70),'truckR':(1.07,1.07,60,-60,0,0,-.08,-.08,70,-70),
    'crane':(1.12,1.04,20,-20,-70,50,-.10,-.06,0,0),'vertigo':(1,1.10,0,0,0,0,.02,-.34,0,0),
    'fast':(1,1.34,-30,30,0,0,0,-.2,0,0),'still':(1.03,1.06,-25,25,0,0,-.05,-.07,0,0)}
_u,_v=np.meshgrid((np.arange(0,W,4)+1.5-W/2).astype(np.float32),(np.arange(0,H,4)+1.5-H/2).astype(np.float32))

class Cam:
    def __init__(s,i,fr,mv,t,size=(W,H),punch=0,rot=0):
        c=framing(i,fr); m=MV[mv]; p=photo(i); s.size=size; k=1/max(1,(c[2]/1.3)**.7)
        s.z=c[2]*lerp(m[0],m[1],t)*(1+punch); s.S=S0*s.z*max(size[1]/H,1e-3); s.dz=lerp(m[6],m[7],t)
        s.T=(lerp(m[2],m[3],t)*k,lerp(m[4],m[5],t)*k); s.rot=rot
        hw,hh=size[0]/2/s.S,size[1]/2/s.S; cl=lambda v,h,n:n/2 if 2*h>=n else min(n-h,max(h,v))
        s.cx=cl(c[0]+lerp(m[8],m[9],t)*k,hw,p.w); s.cy=cl(c[1],hh,p.h)
    def fgM(s,ox=0,sc=1):
        S=s.S*sc; c,n=math.cos(s.rot)*S,math.sin(s.rot)*S
        return np.float32([[c,-n,s.size[0]/2-c*s.cx+n*s.cy+ox],[n,c,s.size[1]/2-n*s.cx-c*s.cy]])
    def pt(s,x,y): M=s.fgM(); return M@np.float32([x,y,1])

def mix(a,b,k): return a if k<=0 else b if k>=1 else cv2.addWeighted(a,1-k,b,k,0)
def render_bg(p,cam,k=0,blur=0):
    w,h=cam.size
    if (w,h)==(W,H): u,v=_u,_v
    else: u,v=np.meshgrid((np.arange(0,w,4)+1.5-w/2).astype(np.float32),(np.arange(0,h,4)+1.5-h/2).astype(np.float32))
    c,n=math.cos(cam.rot),math.sin(cam.rot); X=(u*c+v*n)/cam.S; Y=(-u*n+v*c)/cam.S
    d=cv2.remap(p.d,(X+cam.cx)/4,(Y+cam.cy)/4,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-p.P
    f=1/(1+cam.dz*np.minimum(d,.1)); mx=cam.cx+X*f+cam.T[0]*d; my=cam.cy+Y*f+cam.T[1]*d
    mx=cv2.resize(mx,(w,h)); my=cv2.resize(my,(w,h))
    r=lambda s:cv2.remap(s,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    o=r(p.bg[0]) if k<=0 else r(p.bg[1]) if k>=1 else mix(r(p.bg[0]),r(p.bg[1]),k)
    if blur>.5:
        q=cv2.resize(o,(w//4,h//4),interpolation=cv2.INTER_AREA); o=mix(o,cv2.resize(cv2.GaussianBlur(q,(0,0),blur/4+.3),(w,h)),min(1,blur/4))
    return o.astype(np.float32)
def render_fg(p,cam,k=0,ox=0,sc=1):
    M=cam.fgM(ox,sc); r=lambda s:cv2.warpAffine(s,M,cam.size,flags=cv2.INTER_CUBIC if cam.S>1.3 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    o=r(p.fg4[0]) if k<=0 else r(p.fg4[1]) if k>=1 else mix(r(p.fg4[0]),r(p.fg4[1]),k)
    return o[:,:,:3].astype(np.float32),o[:,:,3:].astype(np.float32)/255
def over(b,fg,op=1): f,a=fg; return b*(1-a*op)+f*op

# ---------- جو: ضباب، اشعة، غبار ذهبي، تسرب ضوء ----------
def _noise(n,octs,seed):
    r=np.random.default_rng(seed); o=np.zeros((n,n),np.float32)
    for k,a in octs:
        s=r.random((k,k)).astype(np.float32); s=np.tile(s,(3,3)); o+=a*cv2.resize(s,(3*n,3*n),interpolation=cv2.INTER_CUBIC)[n:2*n,n:2*n]
    return (o-o.min())/(o.max()-o.min())
NOI=_noise(512,[(4,1),(8,.6),(16,.35),(32,.2),(64,.1)],1); NO3=np.tile(NOI,(3,3))
INK=cv2.resize(_noise(512,[(3,1),(7,.6),(20,.35),(60,.18),(128,.08)],5),(W,W))[:H]
def fogmap(t):
    x=int(t*22)%512; y=int(t*5)%512; x2=int(t*37+200)%512
    a=NO3[y:y+270,x:x+480]*NO3[200:470,1536-480-x2:1536-x2]; r=np.linspace(.25,1.25,270,dtype=np.float32)[:,None]
    return cv2.resize((a*1.9-.35).clip(0,1)*r,(W,H))[:,:,None]
RAY=np.convolve(np.tile(rng.random(720),3),np.ones(9)/9,'same')[720:1440].astype(np.float32); RAY=((RAY-.42)*4).clip(0,1)
def rays(t,x=.75,y=-.15):
    g,h=np.meshgrid(np.linspace(0,1.78,240,dtype=np.float32),np.linspace(0,1,135,dtype=np.float32)); dx,dy=g-x*1.78,h-y
    th=(np.arctan2(dy,dx)*160/np.pi*2); r=np.sqrt(dx*dx+dy*dy)
    v=RAY[(th+t*3).astype(int)%720]*.6+RAY[(th*1.7-t*4).astype(int)%720]*.5
    return cv2.resize(cv2.GaussianBlur(v*np.exp(-r*1.5),(0,0),1.6),(W,H),interpolation=cv2.INTER_CUBIC)[:,:,None]
PT=rng.random((420,6))
def dust(t,n=130,energy=0,col=GOLD):
    c=np.zeros((H//2,W//2),np.float32); f=np.zeros((H//4,W//4),np.float32)
    for q in PT[:n]:
        z=.35+q[2]**2*1.9; x=((q[0]+t*.012*z*(1 if q[5]>.4 else -1)+.012*math.sin(t*q[3]*1.6+q[4]*9))%1.1-.05); y=((q[1]-t*(.016+.03*energy)*z+.01*math.sin(t*1.1+q[5]*9))%1.1-.05)
        b=(.45+.55*math.sin(t*(1+3*q[4])+q[3]*20))*(.5+.5*q[5]); b=max(b,.05)
        if z<1.5: cv2.circle(c,(int(x*W*4),int(y*H*4)),max(4,int(z*9)),float(b),-1,cv2.LINE_AA,3)
        else: cv2.circle(f,(int(x*W*2),int(y*H*2)),int(z*26),float(b*.22),-1,cv2.LINE_AA,3)
    c=c+cv2.GaussianBlur(c,(0,0),3)*2.2; o=cv2.resize(c,(W,H))+cv2.resize(cv2.GaussianBlur(f,(0,0),1),(W,H))
    return o[:,:,None]*col
def leak(t,s=1):
    g,h=np.meshgrid(np.linspace(0,1,96,dtype=np.float32),np.linspace(0,1,54,dtype=np.float32)); o=np.zeros((54,96,3),np.float32)
    for k,(cx,cy,r,c) in enumerate([(.02,.3,.38,(30,90,255)),(1.0,.75,.42,(20,130,255)),(.85,0,.3,(90,60,230))]):
        e=np.exp(-((g-cx-.08*math.sin(t*.7+k*2))**2+(h-cy-.1*math.cos(t*.5+k))**2)/(r*r)*2.2); o+=e[:,:,None]*np.float32(c)*(.35+.3*math.sin(t*.9+k*2.1))
    return cv2.resize(o,(W,H))*s
def screen(a,b): return 255-(255-a)*(255-b.clip(0,255))/255

# ---------- نص عربي ----------
FN={'ruqaa':'ArefRuqaa-Bold.ttf','kufi':'ReemKufi.ttf','amiri':'Amiri-Bold.ttf','lale':'Lalezar.ttf'}
@functools.lru_cache(None)
def text(s,size,font='ruqaa'):
    f=ImageFont.truetype(f'{FONTS}/{FN[font]}',size); ar=any('\u0600'<=c<='\u06ff' for c in s)
    kw=dict(direction='rtl',language='ar') if ar else {}
    x0,y0,x1,y1=f.getbbox(s,**kw); q=60; im=Image.new('L',(int(x1-x0)+2*q,int(y1-y0)+2*q)); ImageDraw.Draw(im).text((q-x0,q-y0),s,font=f,fill=255,**kw)
    a=np.asarray(im,np.float32)/255; g=np.linspace(0,1,a.shape[0],dtype=np.float32)[:,None,None]
    c=np.float32([150,215,255])*(1-g)+np.float32([45,135,225])*g; c=c+60*np.exp(-((g-.46)/.05)**2)
    return a,np.broadcast_to(c,a.shape+(3,)).copy(),cv2.GaussianBlur(a,(0,0),16)
def put(img,s,x,y,size,font='ruqaa',rev=1,op=1,white=0,glow=.8,sc=1,t=0):
    a,c,g=text(s,size,font)
    if sc!=1: a,c,g=[cv2.resize(v,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR) for v in(a,c,g)]
    h,w=a.shape; X=np.linspace(1,0,w,dtype=np.float32)[None]                       # كشف من اليمين لليسار
    m=((rev*1.25-X)/.25).clip(0,1)*op; edge=np.exp(-((rev*1.25-X-.1)/.05)**2)*(0<rev<1)
    col=c*(1-white)+255*white; sh=np.exp(-((X-((t*.35)%1.6-.3))/.05)**2)[:,:,None]; col=col+sh*120
    x0,y0=int(x-w/2),int(y-h/2); a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h)
    if a1<=a0 or b1<=b0: return img
    sl=np.s_[b0-y0:b1-y0,a0-x0:a1-x0]; r=img[b0:b1,a0:a1]; A=(a*m)[sl][:,:,None]; G=((g*m)*glow)[sl][:,:,None]
    r=r*(1-.35*G)+G*GOLD*.42*(1-white*.6); r=r*(1-A)+col.clip(0,255)[sl]*A; r=r+(np.broadcast_to(edge,a.shape)*g)[sl][:,:,None]*GOLD
    img[b0:b1,a0:a1]=r; return img

# ---------- المعالجة النهائية ----------
_x,_y=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32),np.linspace(-1,1,H,dtype=np.float32)); R2=(_x*_x+_y*_y*.8)
VIG=(1-.42*np.clip(R2-.25,0,None)**1.1)[:,:,None].clip(.2,1)
GR=[cv2.GaussianBlur(np.random.default_rng(k).normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[:,:,None]*1.9 for k in range(6)]
def warp(img,sc=1,dx=0,dy=0,rot=0):
    c,n=math.cos(rot)*sc,math.sin(rot)*sc; return cv2.warpAffine(img,np.float32([[c,-n,W/2-c*W/2+n*H/2+dx],[n,c,H/2-n*W/2-c*H/2+dy]]),(W,H),borderMode=cv2.BORDER_REFLECT_101)
def zoomblur(img,s,n=7):
    q=cv2.resize(img,(W//2,H//2),interpolation=cv2.INTER_AREA); o=np.zeros_like(q)
    for k in range(n):
        z=1+s*k/(n-1); o+=cv2.warpAffine(q,np.float32([[z,0,W/4*(1-z)],[0,z,H/4*(1-z)]]),(W//2,H//2),borderMode=cv2.BORDER_REFLECT_101)
    return cv2.resize(o/n,(W,H))
def ca(img,k):
    if k<.6: return img
    b,g,r=cv2.split(img); z=1+k/960; f=lambda c,z,d:cv2.warpAffine(c,np.float32([[z,0,W/2*(1-z)+d],[0,z,H/2*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return cv2.merge([f(b,z,0),g,f(r,2-z,0) if z<1.02 else f(r,1,k*.6)])
def glitch(img,k,seed):
    r=np.random.default_rng(seed); o=img.copy()
    for _ in range(int(4+10*k)):
        y=r.integers(0,H-40); h=r.integers(6,90); d=int(r.normal(0,110*k)); o[y:y+h]=np.roll(o[y:y+h],d,1)
    b,g,rr=cv2.split(o); s=int(26*k); return cv2.merge([np.roll(b,-s,1),g,np.roll(rr,s,1)])
def finish(img,n,bars=0,flash=0,bloom=.35,grain=1,fade=1,expo=1):
    if bloom:
        q=cv2.resize(img,(W//8,H//8),interpolation=cv2.INTER_AREA); q=np.maximum(q-150,0)*1.5; q=cv2.GaussianBlur(q,(0,0),7)*np.float32([.75,.92,1.12])
        img=img+cv2.resize(q,(W,H))*bloom
    img=img*VIG*expo
    if flash>.01: img=img+(255-img)*flash
    img=img+GR[n%6]*3.0*grain*(1 if n%2 else -1)
    if fade<1: img=img*fade
    if bars>.5: b=int(bars); img[:b]=0; img[H-b:]=0
    return img.clip(0,255).astype(np.uint8)
