import cv2,numpy as np,functools,os
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30
F4=np.float32
P='/tmp/claude-0/s/424887194357/scratchpad/v2/'
Y,X=np.mgrid[0:H,0:W].astype(F4)
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def eo(a,b,x,p=3): x=np.clip((x-a)/(b-a),0,1); return 1-(1-x)**p
def ei(a,b,x,p=3): return np.clip((x-a)/(b-a),0,1)**p
def eio(a,b,x,p=3): x=float(np.clip((x-a)/(b-a),0,1)); return .5*(2*x)**p if x<.5 else 1-.5*(2-2*x)**p
def lerp(a,b,k): return a+(b-a)*k
def blur(a,s): 
    if s<.35: return a
    if s>5:
        k=min(8,int(s/2.5)); h,w=a.shape[:2]; b=cv2.resize(a,(max(2,w//k),max(2,h//k)),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(b,(0,0),s/k),(w,h),interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(a,(0,0),s)
_n=np.random.default_rng(3).standard_normal((64,24))
def wob(t,ch,f=.5):   # smooth handheld noise -1..1
    v=0
    for o,(ff,a) in enumerate(((1,1),(2.1,.45),(4.3,.18))):
        x=t*f*ff+ch*7.3; i=int(np.floor(x)); u=x-i; u=u*u*(3-2*u); r=_n[:,(ch*3+o)%24]; v+=a*(r[i%64]*(1-u)+r[(i+1)%64]*u)
    return v*.6
@functools.lru_cache(None)
def I(n,flag=-1):
    a=cv2.imread(P+'pl/'+n+'.png',flag); return (a.astype(F4)/(65535 if a.dtype==np.uint16 else 255))
class Cam:
    """src = plate pixel coords. base frames plate so that `box`=(cx,cy,w) fills the frame at zoom 1. d0 = pivot depth"""
    def __init__(s,cx,cy,w,zoom=1.,rot=0.,tx=0.,ty=0.,kz=0.,d0=.3,px=0.,py=0.): s.__dict__.update(locals())
    def inv(s,x,y,dep):
        """frame px -> plate px, solving parallax with fixed point on the depth map (or constant)"""
        k=s.w/W; c,sn=np.cos(s.rot),np.sin(s.rot); ux=(x-W/2-s.tx)*k; uy=(y-H/2-s.ty)*k; rx=ux*c+uy*sn; ry=-ux*sn+uy*c
        if not isinstance(dep,np.ndarray):
            z=s.zoom*(1+s.kz*(dep-s.d0)); return s.cx+rx/z-s.px*(dep-s.d0),s.cy+ry/z-s.py*(dep-s.d0)
        d=np.full(x.shape,s.d0,F4)
        for _ in range(5):
            z=s.zoom*(1+s.kz*(d-s.d0)); u=s.cx+rx/z-s.px*(d-s.d0); v=s.cy+ry/z-s.py*(d-s.d0); d=cv2.remap(dep,u.astype(F4),v.astype(F4),1,borderMode=cv2.BORDER_REPLICATE)
        return u,v,d
    def fwd(s,u,v,d):
        k=s.w/W; z=s.zoom*(1+s.kz*(d-s.d0)); rx=(u-s.cx+s.px*(d-s.d0))*z; ry=(v-s.cy+s.py*(d-s.d0))*z; c,sn=np.cos(s.rot),np.sin(s.rot); return (rx*c-ry*sn)/k+W/2+s.tx,(rx*sn+ry*c)/k+H/2+s.ty
def grid(c,dep,q=4):
    x,y=X[::q,::q]+(q-1)/2,Y[::q,::q]+(q-1)/2; r=c.inv(x,y,dep)
    return [cv2.resize(a.astype(F4),(W,H),interpolation=cv2.INTER_LINEAR) for a in r]
def shoot(img,c,dep,q=4,border=cv2.BORDER_REFLECT_101):
    """returns warped image (3ch or premultiplied rgba) and depth"""
    sc=c.w/W/c.zoom
    if isinstance(dep,np.ndarray): u,v,d=grid(c,dep,q)
    else: u,v=c.inv(X,Y,dep); d=np.full((H,W),dep,F4)
    o=cv2.remap(img,u.astype(F4),v.astype(F4),cv2.INTER_CUBIC if sc<1.1 else cv2.INTER_LINEAR,borderMode=border); return np.maximum(o,0),d
def pm(a): b=a.copy(); b[...,:3]*=a[...,3:]; return b
def over(bg,fg): return bg*(1-np.clip(fg[...,3:],0,1))+fg[...,:3]
def dof(img,d,focus,amt,near=1.):
    c=np.clip(np.abs(d-focus)*amt,0,1); a=blur(img,3.5); b=blur(img,11); k1=np.clip(c*2,0,1)[...,None]; k2=np.clip(c*2-1,0,1)[...,None]
    k1=blur(k1[...,0],3)[...,None]; k2=blur(k2[...,0],5)[...,None]; return (img*(1-k1)+a*k1)*(1-k2)+b*k2
def lum(a): return a[...,0]*.12+a[...,1]*.6+a[...,2]*.28
def hx(s): return np.array([int(s[i:i+2],16) for i in (4,2,0)],F4)/255
def duo(img,stops,mix=1.,gamma=1.,lo=0.,hi=1.):
    """tone curve -> gradient map. stops=[(pos,'rrggbb')]"""
    l=np.clip((lum(img)-lo)/(hi-lo),0,1)**gamma; p=[s[0] for s in stops]; C=np.array([hx(s[1]) for s in stops]); xs=np.linspace(0,1,512); T=np.stack([np.interp(xs,p,C[:,i]) for i in range(3)],1).astype(F4)
    g=cv2.remap(T[None],(l*511).astype(F4),np.zeros_like(l),1); return img*(1-mix)+g*mix
def screen(a,b): return 1-(1-np.clip(a,0,1))*(1-np.clip(b,0,1))
def rad(cx,cy,r,p=2.,asp=1.): return np.exp(-(((X-cx)**2+((Y-cy)*asp)**2)/r**2)**(p/2)).astype(F4)
# ---------- live footage ----------
@functools.lru_cache(4)
def clip(name,fps=None,size=(540,960),t0=0.,dur=4.,crop=None,gray=True):
    import subprocess
    vf=(f'crop={crop},' if crop else '')+f'scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase,crop={size[0]}:{size[1]},fps={FPS}'
    r=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(t0),'-t',str(dur),'-i',P+f'vid/{name}_0.mp4','-vf',vf,'-f','rawvideo','-pix_fmt','gray' if gray else 'bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,'u1').reshape((-1,size[1],size[0])+(() if gray else (3,)))
def vframe(c,i): a=c[min(max(int(i),0),len(c)-1)].astype(F4)/255; return cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
# ---------- type ----------
FT=dict(al='Alkalami',am='Amiri-Bold',ar='ArefRuqaaInk',gu='Gulzar',jo='Jomhuria',ka='Katibeh',la='Lalezar',lt='Lateef-ExtraBold',mi='Mirza-Bold',qa='Qahiri',ra='Rakkas',ru='Ruwudu-Bold')
@functools.lru_cache(None)
def fpath(k):
    import glob; r=glob.glob(P+f'../fonts2/{FT[k]}*.ttf') if k in FT else glob.glob(P+f'../fonts/{k}*.ttf'); return r[0]
@functools.lru_cache(400)
def tx(s,font,cap,wt=None):
    """alpha mask of a word; `cap` = target width if >0 else font px"""
    ft=ImageFont.truetype(fpath(font),100)
    if wt:
        try: ft.set_variation_by_axes([wt])
        except Exception: pass
    b=ft.getbbox(s,direction='rtl',language='ar',anchor='ls'); px=100*cap/(b[2]-b[0]) if cap>0 else -cap
    ft=ImageFont.truetype(fpath(font),int(round(px*2)))
    if wt:
        try: ft.set_variation_by_axes([wt])
        except Exception: pass
    b=ft.getbbox(s,direction='rtl',language='ar',anchor='ls'); p=int(px*.9)*2; w,h=b[2]-b[0]+2*p,b[3]-b[1]+2*p; w+=w%2; h+=h%2
    m=Image.new('L',(w,h)); ImageDraw.Draw(m).text((p-b[0],p-b[1]),s,font=ft,fill=255,anchor='ls',direction='rtl',language='ar'); a=np.asarray(m,F4)/255
    return cv2.resize(a,(w//2,h//2),interpolation=cv2.INTER_AREA)
def place(m,cx,cy,sc=1.,rot=0.,bl=0.,shape=(H,W),sy=None):
    """word mask centred at cx,cy in a frame"""
    h,w=m.shape; c,s=np.cos(rot),np.sin(rot); sy=sy or sc; M=np.array([[sc*c,-sy*s,cx-(sc*c*w-sy*s*h)/2],[sc*s,sy*c,cy-(sc*s*w+sy*c*h)/2]],F4)
    o=cv2.warpAffine(m,M,(shape[1],shape[0]),flags=cv2.INTER_LINEAR if sc>.6 else cv2.INTER_AREA); return blur(o,bl) if bl>.35 else o
def glowword(img,m,col='fffaf4',glow='ff3a22',g=.9,a=1.,r=(5,20,60)):
    """crisp core + coloured halo, the way light sits on film"""
    c=hx(glow); h=sum(np.minimum(blur(m,s)*k,1.5) for s,k in zip(r,(.8,1.1,1.0)))[...,None]*c*g*a
    o=screen(img,h); k=np.clip(m*a,0,1)[...,None]; return o*(1-k)+hx(col)*k
def wordamp(t,t0,t1,i=.10,o=.10): return float(ss(t0-.02,t0+i,t)*(1-ss(t1-o,t1,t)))
def words(img,t,L,cx,cy,font='mi',size=-92,col='fffaf4',glow='ff3a22',g=.9,end=None,pos=None,shade=0.,**kw):
    """one word at a time, soft focus-in, tiny drift"""
    for i,(w,t0) in enumerate(L):
        t1=L[i+1][1] if i+1<len(L) else end
        if t0-.03<=t<t1:
            a=wordamp(t,t0,t1,.09,.07); q=t-t0; m=tx(w,font,size); x,y=pos(t) if pos else (cx,cy)
            if shade: img=img*(1-np.clip(blur(place(m,x,y),34)*2.2,0,1)*shade*a)[...,None]
            img=glowword(img,place(m,x,y,.965+.05*eo(0,1.2,q,2),0,9*(1-ss(-.03,.13,q))+6*ss(t1-.07,t1,t)),col,glow,g*(1+1.2*np.exp(-q*7)),a,**kw)
    return img
# ---------- lens ----------
_vig=None
def finish(img,t,vig=.55,ca=1.2,grain=.045,bloom=.22,jit=0,halo='ff6a3a',edge=1.):
    global _vig
    if _vig is None: r=np.sqrt(((X-W/2)/(W*.62))**2+((Y-H/2)/(H*.60))**2); _vig=np.clip(1-ss(.55,1.35,r),0,1).astype(F4)
    img=np.clip(img,0,1.6); hl=np.clip(img-.55,0,1); b=blur(img,26)*.55+blur(hl,60)*1.2; img=screen(img,b*bloom); img=screen(img,blur(hl.max(2),14)[...,None]*hx(halo)*.10)
    r=np.sqrt(((X-W/2)/(W*.62))**2+((Y-H/2)/(H*.60))**2) if edge else None
    if edge: k=ss(.75,1.5,r)[...,None]*edge; img=img*(1-k)+blur(img,6)*k            # soft corners like an old lens
    if ca or jit:
        s=1+ca/540; o=img.copy()
        for ch,sg in ((2,1),(0,-1)): M=np.array([[1+sg*(s-1),0,-sg*(s-1)*W/2+sg*jit],[0,1+sg*(s-1),-sg*(s-1)*H/2]],F4); o[...,ch]=cv2.warpAffine(img[...,ch],M,(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE)
        img=o
    img=img*(1-vig*(1-_vig[...,None])); f=int(round(t*FPS)); rg=np.random.default_rng(1000+f)
    n=rg.standard_normal((H//2,W//2)).astype(F4); n=cv2.resize(cv2.GaussianBlur(n,(0,0),.7),(W,H),interpolation=cv2.INTER_LINEAR)*1.6+rg.standard_normal((H,W)).astype(F4)*.35
    l=lum(img); img=img+(n*grain*(.35+1.1*np.sqrt(np.clip(l,0,1))*(1.15-np.clip(l,0,1))))[...,None]; return np.clip(img,0,1)
def u8(a): return (np.clip(a,0,1)*255+.5).astype('u1')
