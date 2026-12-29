import numpy as np
from skimage.measure import marching_cubes
def cap(P,a,b,ra,rb):
    a=np.array(a,'f');b=np.array(b,'f'); d=b-a; h=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)
def ell(P,c,r): r=np.array(r,'f'); q=(P-np.array(c,'f'))/r; k=np.linalg.norm(q,axis=-1); return (k-1)*r.min()
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def build(f,lo,hi,n):
    lo=np.array(lo,'f');hi=np.array(hi,'f'); st=(hi-lo).max()/n; ax=[np.arange(l,h,st) for l,h in zip(lo,hi)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype('f')
    v,t,_,_=marching_cubes(f(P),0.,spacing=(st,)*3); return v+lo,t[:,::-1]
def abaya(P,rng=None):
    """draped mourner, facing +y, feet z=0, 1.68 tall. returns sdf"""
    x,y,z=P[...,0],P[...,1],P[...,2]; an=np.arctan2(y,x)
    # cloth body: elliptic cone, folds deepen toward hem
    w=np.interp(z,[0,.25,.8,1.15,1.34,1.42,1.5],[.36,.33,.265,.235,.215,.13,.10]); fold=np.interp(z,[0,.5,1.1,1.35],[.030,.022,.010,.002])
    r=np.hypot(x,y*1.32); body=(r-w-fold*(np.sin(an*7+z*1.3)+.5*np.sin(an*13-z*2.1+1)))*.72; body=np.maximum(body,np.maximum(z-1.46,-z))
    head=ell(P,(0,.035,1.545),(.108,.132,.145)); veil=cap(P,(0,-.02,1.50),(0,-.055,1.30),.112,.16)
    return smin(smin(body,veil,.07),head,.05)
