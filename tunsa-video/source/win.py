import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, features
PPM=720; X0,X1,Z0,Z1=-.84,1.12,0.,3.0; CW,CH_=int(round((X1-X0)*PPM)),int(round((Z1-Z0)*PPM))
XL,XR=-.46,.90; XM=(XL+XR)/2; HALF=(XR-XL)/2
def pt(x,z,s=1): return ((np.asarray(x)-X0)*PPM*s,(Z1-np.asarray(z))*PPM*s)
def blur(a,sm):
    """gaussian, sigma in metres; big sigmas on a reduced grid"""
    s=sm*PPM
    if s<.3: return a
    k=1
    while s/k>7: k*=2
    if k==1: return cv2.GaussianBlur(a,(0,0),s,borderType=cv2.BORDER_REPLICATE)
    h,w=a.shape[:2]; b=cv2.resize(a,(max(w//k,2),max(h//k,2)),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(b,(0,0),s/k,borderType=cv2.BORDER_REPLICATE); return cv2.resize(b,(w,h),interpolation=cv2.INTER_CUBIC)
def poly(im,P,c,s):
    q=np.stack(pt(P[:,0],P[:,1],s),-1)-.5; cv2.fillPoly(im,[np.round(q*16).astype(np.int32)],c,cv2.LINE_8,4)
RED,AMB,GRN,BLU=(.92,.10,.05),(1.,.60,.10),(.12,.60,.20),(.08,.24,.85)
def fan(col=1.,gain=1.):
    """arched fanlight with coloured panes. col=0 -> colour gone"""
    s=2; im=np.zeros((CH_*s,CW*s,3),np.float32); zc=2.16; rx,rz=HALF-.035,.47; n=5
    grey=np.array([.62,.60,.55])
    cs=[BLU,AMB,RED,GRN,AMB]
    for i in range(n):
        a0,a1=np.pi*i/n,np.pi*(i+1)/n; g=.030
        a=np.linspace(a0,a1,40); ro=np.stack([XM+rx*np.cos(a),zc+rz*np.sin(a)],-1); ri=np.stack([XM+.17*np.cos(a),zc+.135*np.sin(a)],-1)
        c=np.array(cs[i]); c=tuple(float(v) for v in (grey+(c-grey)*col)*gain); poly(im,np.concatenate([ro,ri[::-1]]),c,s)
    a=np.linspace(0,np.pi,40); c=np.array(BLU); c=tuple(float(v) for v in (grey+(c-grey)*col)*gain); poly(im,np.stack([XM+.142*np.cos(a),zc+.108*np.sin(a)],-1),c,s)
    for i in range(1,n):   # leads
        t=np.pi*i/n; d=np.array([np.cos(t)*rx,np.sin(t)*rz]); d/=np.hypot(*d); nrm=np.array([-d[1],d[0]])*.011; A=np.array([XM,zc])+d*.13; B=np.array([XM,zc])+d*.75
        poly(im,np.array([A+nrm,B+nrm,B-nrm,A-nrm]),(0,0,0),s)
    return cv2.resize(im,(CW,CH_),interpolation=cv2.INTER_AREA)
def rect(im,x0,x1,z0,z1,c,s): poly(im,np.array([[x0,z0],[x1,z0],[x1,z1],[x0,z1]]),c,s)
def panes(open_=0.):
    """transom + two leaves. open_ 0..1 swings the leaves (hinged at the jambs) out of the light"""
    s=2; im=np.zeros((CH_*s,CW*s),np.float32)
    rect(im,XL+.035,XR-.035,1.44,2.115,1.,s)
    z0,z1=.20,1.385
    rect(im,XL,XR,z0,z1,1.,s)     # the opening itself
    w=HALF; f=.036; th=np.radians(100)*open_; c=np.cos(th)
    for sg,hx in((1,XL),(-1,XR)):
        X=lambda u: hx+sg*u*c     # u along the leaf; sun is parallel so depth only shifts x a little
        sh=.52*np.sin(th)*0
        for a,b,p,q in((0,f,z0,z1),(w-f*.62,w,z0,z1),(0,w,z0,z0+f*1.2),(0,w,z1-f,z1),):
            xa,xb=sorted((X(a),X(b))); rect(im,xa,xb,p,q,0.,s)
    return cv2.resize(im,(CW,CH_),interpolation=cv2.INTER_AREA)
def wavy(seed=3):
    r=np.random.default_rng(seed); a=r.normal(size=(CH_//8,CW//8)).astype(np.float32); a=cv2.GaussianBlur(a,(0,0),sigmaX=3.2,sigmaY=9); b=cv2.GaussianBlur(r.normal(size=a.shape).astype(np.float32),(0,0),sigmaX=9,sigmaY=4); a=a/a.std()+.8*b/b.std(); a=cv2.resize(a,(CW,CH_),interpolation=cv2.INTER_CUBIC); return 1+.045*a
FT={}
def text(s_,size_m,cx,cz,font='ArefRuqaaInk-Bold.ttf',tr=0):
    """one line of text -> coverage canvas; cx centre, cz baseline (m)"""
    k=(font,round(size_m*PPM*2)); 
    if k not in FT: FT[k]=ImageFont.truetype(font,k[1],layout_engine=ImageFont.Layout.RAQM)
    f=FT[k]; im=Image.new('L',(CW*2,CH_*2)); x,y=pt(cx,cz,2); ImageDraw.Draw(im).text((float(x),float(y)),s_,font=f,fill=255,anchor='ms',direction='rtl',language='ar'); return cv2.resize(np.asarray(im,np.float32)/255,(CW,CH_),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    print(features.check('raqm')); W=(fan()+panes()[...,None])*wavy()[...,None]; W=blur(W,.009); cv2.imwrite('win.png',(np.clip(np.hstack([W,blur((fan(0,.7)+panes(.6)[...,None]),.009)]),0,1)[...,::-1]*255)[::2,::2])
