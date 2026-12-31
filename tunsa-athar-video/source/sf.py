import cv2,numpy as np,glob
from PIL import Image,ImageDraw,ImageFont,features
W,H=1080,1920; FD='/tmp/claude-0/s/424887194357/scratchpad/'
F=dict(naskh=FD+'fonts/NotoNaskhArabic-700.ttf',markazi=FD+'fonts/MarkaziText-700.ttf',amiri=FD+'fonts2/Amiri-Bold.ttf',mirza=FD+'fonts2/Mirza-Bold.ttf',scheh=FD+'fonts/ScheherazadeNew-700.ttf',messiri=FD+'fonts/ElMessiri-700.ttf',katibeh=FD+'fonts2/Katibeh-Regular.ttf',lateef=FD+'fonts2/Lateef-ExtraBold.ttf')
def P(k): return (glob.glob('im/'+k+'*')+glob.glob('../v2/img/'+k+'*'))[0]
def crop(k,cx,cy,z=1.):
    a=cv2.imread(P(k)).astype('f4')/255; h,w=a.shape[:2]; s=max(W/w,H/h)*z; M=np.float32([[s,0,W/2-cx*w*s],[0,s,H/2-cy*h*s]]); M[0,2]=np.clip(M[0,2],W-w*s,0); M[1,2]=np.clip(M[1,2],H-h*s,0)
    return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
def txt(s,font,size,W_=W,H_=H,x=W/2,y=H/2,lead=1.,anchor='mm'):
    im=Image.new('L',(W_*2,H_*2)); d=ImageDraw.Draw(im); f=ImageFont.truetype(F.get(font,font),size*2)
    for i,l in enumerate(s.split('\n')): d.text((x*2,(y+i*size*lead)*2),l,font=f,fill=255,anchor=anchor,direction='rtl',language='ar')
    return cv2.resize(np.array(im),(W_,H_),interpolation=cv2.INTER_AREA).astype('f4')/255
def noise(sig,seed=0,shape=(H,W)):
    r=np.random.default_rng(seed); n=cv2.GaussianBlur(r.normal(size=shape).astype('f4'),(0,0),sig); return n/n.std()
def warp(m,src,dst): return cv2.warpPerspective(m,cv2.getPerspectiveTransform(np.float32(src),np.float32(dst)),(W,H))
def paint(a,m,col,op=.92,wear=.35,tex=.8,seed=1,soft=.7):
    """opaque paint that takes the light, grain and cracks of the wall it is on"""
    L=a.mean(2); big=cv2.GaussianBlur(L,(0,0),26); det=np.clip(L/(big+.02),.35,1.8)**tex; w=np.clip(1-wear*np.clip(.9*noise(1.6,seed)+.8*noise(9,seed+1)-.4,0,2),0,1); m=cv2.GaussianBlur(m*w,(0,0),soft)*op
    c=np.array(col[::-1],'f4')*(big*det)[...,None]; return a*(1-m[...,None])+c*m[...,None]
def ink(a,m,k=.12,op=.9,soft=.8): m=cv2.GaussianBlur(m,(0,0),soft)*op; return a*(1-m[...,None])+a*k*m[...,None]
def flat(a,m,col,op=1.,soft=.6): m=(cv2.GaussianBlur(m,(0,0),soft)*op)[...,None]; return a*(1-m)+np.array(col[::-1],'f4')*m
def grade(a,sat=.55,tint=(.93,1.,1.06),con=1.15,gam=1.1,black=.0,vig=.45,redkeep=0.,grain=.014,hal=.12):
    """tint is RGB"""
    a=np.clip(a,0,None); L=(a*np.array([.114,.587,.299],'f4')).sum(2,keepdims=True); r=np.clip((a[...,2:]-np.maximum(a[...,1:2],a[...,:1]))*4,0,1)*redkeep; s=sat*(1-r)+r*1.05; a=L+(a-L)*s
    a=np.clip(a,0,None)**gam; a=np.clip((a-.18)*con+.18,0,None); a=a*np.array(tint[::-1],'f4')*(1-r)+a*r; hl=cv2.GaussianBlur(np.clip(a-.62,0,1),(0,0),30); a=a+hal*hl*np.array([.6,.85,1.2],'f4')*3
    y,x=np.mgrid[:H,:W]; v=1-vig*np.clip(np.hypot((x/W-.5)*1.25,(y/H-.5)*1.1)-.25,0,1)*1.6; a=a*v[...,None]; a=a/(1+np.clip(a-.75,0,None)*.8)
    g=noise(.75,5)*.8+noise(1.8,6)*.4; return np.clip(a*(1-black)+black+grain*g[...,None]*(.5+1.2*np.sqrt(np.clip(a.mean(2,keepdims=True),0,1))),0,1)
def save(n,a): cv2.imwrite(n,(np.clip(a,0,1)*255).astype('u1'))
