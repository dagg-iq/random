import numpy as np,cv2,sys
from ex import rd
import win as Wn, sil
from win import *
D=np.load('occ.npz')
def cov(P2,t):
    return sil.raster(P2,t,PPM,box=(X0,X0+CW/PPM,Z1-CH_/PPM,Z1))
def wall(P): return sil.proj(P)
def tone(x):
    # filmic: gentle toe, long shoulder, slight desaturation in the highlights
    x=np.maximum(x,0); l=x@np.array([.25,.62,.13],np.float32); 
    f=lambda v:(v*(2.51*v+.03))/(v*(2.43*v+.59)+.14)
    y=f(x*.62); g=f(l*.62)[...,None]; w=np.clip((l[...,None]-1.6)/6,0,.55); return np.clip(y*(1-w)+g*w,0,1)
def tosrgb(x): return np.where(x<.0031308,12.92*x,1.055*np.power(np.maximum(x,1e-8),1/2.4)-.055)
class Room:
    def __init__(s,d,tea=1):
        s.S,s.A,s.G=[rd(f'{d}/{k}{tea}.exr') for k in'SAG']; P=np.load(f'{d}/pos.npy'); 
        q=sil.proj(P); s.mx=((q[...,0]-X0)*PPM-.5).astype(np.float32); s.my=((Z1-q[...,1])*PPM-.5).astype(np.float32); s.w=(np.abs(P[...,1])<.022).astype(np.float32); s.w=cv2.GaussianBlur(s.w,(3,3),0)
    def comp(s,W,T,es=1.,sun=(1.,.70,.40),eg=1.,ea=1.,sky=(.50,.72,1.),gc=(1.,.74,.48)):
        """W window rgb canvas (all surfaces), T memory shadows rgb canvas (wall only)"""
        w=cv2.remap(W,s.mx,s.my,cv2.INTER_LINEAR,borderValue=(0,0,0)); t=cv2.remap(T,s.mx,s.my,cv2.INTER_LINEAR,borderValue=(1,1,1)); t=1+(t-1)*s.w[...,None]
        return s.S*w*t*(np.array(sun,np.float32)*es)+s.G*(np.array(gc,np.float32)*eg)+s.A*(np.array(sky,np.float32)*ea)
def obj(v,h,x,y,z,flip=1,axis=2):
    v=v.copy(); v[:,0]*=flip; a,b=v.min(0),v.max(0); k=h/(b[2]-a[2]); c=(a+b)/2; v=(v-[c[0],c[1],a[2]])*k; return v+[x,y,z]
def rotz(v,d): a=np.radians(d); c,s=np.cos(a),np.sin(a); return v@np.array([[c,s,0],[-s,c,0],[0,0,1]])
def rosecov():
    v=rotz(D['rose_v'],20); v=obj(v,.44,0,0,0); a=v[v[:,2]<.02].mean(0); v=v-a+[.30,-.56,.725]; return cov(wall(v),D['rose_t'])
def perchcov(k,x,z,h=.215):
    v=D['perch_v']; f0=v[0]; a,b=f0.min(0),f0.max(0); s_=h/(b[2]-a[2]); u=(v[k%60]-[(a[0]+b[0])/2,(a[1]+b[1])/2,a[2]])*s_; P=np.stack([u[:,1]+x,u[:,2]+z],-1); return cov(P,D['perch_t'])
def glasscov(tea=True):
    """RGB transmittance of the istikan seen along the sun, own small canvas centred at 0, z from 0"""
    from scipy.interpolate import PchipInterpolator as Pc
    OUT=[(.0215,0),(.0232,.006),(.0275,.022),(.0262,.036),(.0205,.054),(.0212,.064),(.0262,.084),(.0290,.096)]; k=1.18; n=PPM*3
    xs=np.arange(-.075,.075,1/n); zs=np.arange(.125,-.004,-1/n); R=Pc([o[1] for o in OUT],[o[0] for o in OUT])
    zz=zs/k-.006; r=np.where((zz>=0)&(zz<=.096),R(np.clip(zz,0,.096)),0)*k; s=np.abs(xs[None])/1.127; rr=r[:,None]; u=np.clip(s/np.maximum(rr,1e-5),0,9); T=np.ones((len(zs),len(xs),3))
    ins=u<1; edge=np.where(ins,.92-.80*u**7,1.)
    ch=np.sqrt(np.clip(rr**2-s**2,0,None))*2; ab=np.array([4.,34.,95.]) if tea else np.zeros(3); te=(zz<.083)&(zz>.0075); te=te[:,None]&(u<.93)
    foc=1+.9*np.exp(-(u/.30)**2)*te
    T=np.where(ins[...,None],edge[...,None],T); T=np.where(te[...,None],T*np.exp(-ab*ch[...,None])*foc[...,None],T)
    rim=((zz>.0915)&(zz<.096))[:,None]&ins; T[rim]*=.35; bs=((zz<.0074)&(zz>=0))[:,None]&ins; T[bs]*=.45
    # saucer, edge-on
    sz=zs/k; rs=np.interp(sz,[0,.004,.0145],[.030,.034,.0592],left=0,right=0)*k; sa=(np.abs(xs[None])/1.127<rs[:,None])&(sz>=0)[:,None]&(sz<=.0148)[:,None]; T[sa]=.02
    return cv2.resize(T.astype(np.float32),None,fx=1/3,fy=1/3,interpolation=cv2.INTER_AREA)
def bottlecov():
    from scipy.interpolate import PchipInterpolator as Pc
    n=PPM*3; xs=np.arange(-.05,.05,1/n); zs=np.arange(.205,-.004,-1/n); R=np.interp(zs,[0,.10,.115,.140,.155,.185,.187,.197],[.0325,.0325,.031,.020,.0125,.0118,.014,.0135],left=0,right=0); s=np.abs(xs[None])/1.127; u=s/np.maximum(R[:,None],1e-5); ins=(u<1)&(zs>=0)[:,None]
    e=np.where(ins,.80-.72*np.clip(u,0,1)**6,1); T=np.ones((*e.shape,3)); c=np.array([.80,.95,.86]); T=np.where(ins[...,None],e[...,None]*c,T); T[(ins)&((zs<.007)[:,None])]*=.4; return cv2.resize(T.astype(np.float32),None,fx=1/3,fy=1/3,interpolation=cv2.INTER_AREA)
def stamp(C,T,cx,z0,below=.004):
    """multiply sprite T into canvas C (sub-pixel), sprite bottom row is z0-below"""
    h,w=T.shape[:2]; x,y=pt(cx,z0-below); M=np.float32([[1,0,x-w/2],[0,1,y-h]]); C*=cv2.warpAffine(T,M,(CW,CH_),flags=cv2.INTER_LINEAR,borderValue=(1,1,1)); return C
def gwall(p): return p[0]+.52*-p[1], .70-.21*-p[1]
GA=(.135,-.66); BT=(.30,-.56); GB=(.43,-.60)
