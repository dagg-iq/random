# 2-D incompressible smoke (MacCormack advection, vorticity confinement, multigrid-free PCG-ish jacobi) -> density movies
import numpy as np,sys,cv2
from numba import njit,prange
@njit(parallel=False,fastmath=True,cache=True)
def adv(q,u,v,dt,o):
    H,W=q.shape
    for y in range(H):
        for x in range(W):
            a=x-dt*u[y,x]; b=y-dt*v[y,x]; a=min(max(a,0.),W-1.001); b=min(max(b,0.),H-1.001); i=int(a);j=int(b); fx=a-i;fy=b-j
            o[y,x]=(q[j,i]*(1-fx)+q[j,i+1]*fx)*(1-fy)+(q[j+1,i]*(1-fx)+q[j+1,i+1]*fx)*fy
@njit(fastmath=True,cache=True)
def proj(u,v,p,it):
    H,W=u.shape; d=np.zeros((H,W),np.float32)
    for y in range(1,H-1):
        for x in range(1,W-1): d[y,x]=.5*(u[y,x+1]-u[y,x-1]+v[y+1,x]-v[y-1,x])
    for k in range(it):
        for c in (0,1):
            for y in range(1,H-1):
                for x in range(1+(y+c)%2,W-1,2):
                    r=(p[y,x-1]+p[y,x+1]+p[y-1,x]+p[y+1,x]-d[y,x])*.25; p[y,x]+=1.75*(r-p[y,x])
    for y in range(1,H-1):
        for x in range(1,W-1): u[y,x]-=.5*(p[y,x+1]-p[y,x-1]); v[y,x]-=.5*(p[y+1,x]-p[y-1,x])
@njit(fastmath=True,cache=True)
def clampl(q,u,v,dt,c):
    H,W=q.shape
    for y in range(H):
        for x in range(W):
            a=min(max(x-dt*u[y,x],0.),W-1.001); b=min(max(y-dt*v[y,x],0.),H-1.001); i=int(a);j=int(b); w=q[j,i];k=q[j,i+1];m=q[j+1,i];n=q[j+1,i+1]; lo=min(w,k,m,n);hi=max(w,k,m,n); c[y,x]=min(max(c[y,x],lo),hi)
def mac(q,u,v,dt):
    a=np.empty_like(q);b=np.empty_like(q);c=np.empty_like(q); adv(q,u,v,dt,a); adv(a,u,v,-dt,b); c=a+.5*(q-b); clampl(q,u,v,dt,c); return c
def sim(name,t0,t1,src,W=288,H=504,sub=4,buoy=1.,vort=.35,diss=.997,noise=.35,seed=1,wind=0.):
    r=np.random.default_rng(seed); u=np.zeros((H,W),'f');v=u.copy();p=u.copy();d=u.copy();T=u.copy(); out=[]; yy,xx=np.mgrid[0:H,0:W].astype('f')
    for f in range(int(round(t0*24)),int(round(t1*24))):
        for s in range(sub):
            t=(f+s/sub)/24.; S=src(t)
            for (x,y,rad,rate,vy,vx) in S:
                g=np.exp(-((xx-x*W)**2+(yy-y*H)**2)/(2*(rad*W)**2)); n=1+noise*np.sin(t*9+xx*.31)*np.cos(t*7+yy*.23); d+=g*rate*n/sub; T+=g*rate/sub; k=np.clip(g*.5,0,1); v+=k*(vy-v)*(rate>0); u+=k*(vx+1.2*np.sin(t*5.3)+.9*np.sin(t*11.1)-u)*(rate>0)
            v-=buoy*T*.05; u+=wind*.01
            w=np.zeros_like(u); w[1:-1,1:-1]=.5*(v[1:-1,2:]-v[1:-1,:-2]-u[2:,1:-1]+u[:-2,1:-1]); a=np.abs(w); gy,gx=np.gradient(a); m=np.hypot(gx,gy)+1e-4; u+=vort*gy/m*w; v-=vort*gx/m*w
            proj(u,v,p,28); u2=mac(u,u,v,1.);v2=mac(v,u,v,1.); d=mac(d,u,v,1.)*diss; d=.93*d+.07*cv2.GaussianBlur(d,(0,0),1.); T=mac(T,u,v,1.)*(diss-.006); u=cv2.GaussianBlur(u2,(0,0),.75)*.999;v=cv2.GaussianBlur(v2,(0,0),.75)*.999
            for q in (u,v): q[0]=q[-1]=0; q[:,0]=q[:,-1]=0
            d[:3]*=.8; d[:,:3]*=.9; d[:,-3:]*=.9; d=np.maximum(d,0)
        out.append(np.clip(d,0,8).astype('f2'))
    np.save(f'../r/{name}.npy',np.array(out)); print(name,len(out),float(d.max()),flush=True)
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(min(max((x-a)/(b-a),0),1))
if __name__=='__main__':
    only=sys.argv[1:]
    _s=sim
    def sim(n,*a,**k):
        if not only or n in only: _s(n,*a,**k)
    # muzzle: thin silk rising from the bore, domain 8 x 14 units, bore at (.5,.70)
    sim('sm_muz',3.4,7.1,lambda t:[(.5+.010*np.sin(t*3),.70,.020,.62*sm(3.5,4.1,t)*(1-.75*sm(5.6,6.6,t)),-1.7,.0)],buoy=1.1,vort=.035,seed=2)
    # the grave's breath: exhales in slow pulses, holds, then bursts
    def g(t):
        br=max(np.sin((t-19.3)*2*np.pi/1.75),0)**1.5; k=(.16+.42*br)*sm(19.,19.6,t)*(1-sm(23.5,24.0,t)); b=2.6*sm(24.5,24.6,t)
        return [(.5+.02*np.sin(t*2),.86,.045,k+b,-1.1-2.8*(b>0),.1)]
    sim('sm_grave',18.8,25.2,g,buoy=.8,vort=.05,seed=5,wind=.10)
    # dust knocked off the lid
    def dst(t): 
        return [(x,.02,.03,1.0*(0<=t-a<.09),1.5,0) for x,a in ((.2,12.80),(.5,12.80),(.8,12.80),(.36,13.02),(.7,13.2),(.52,13.36),(.25,13.5))]
    sim('sm_dust',12.7,14.2,dst,buoy=-.35,vort=.05,diss=.992,seed=8)
    # impact puff, radial, top-down
    def pf(t):
        a=t-15.24; return [(.5+.10*np.cos(q),.5+.057*np.sin(q),.022,.55*(0<=a<.10),2.6*np.sin(q),2.6*np.cos(q)) for q in np.linspace(0,2*np.pi,14,endpoint=False)]
    sim('sm_puff',15.2,17.2,pf,buoy=0.,vort=.05,diss=.990,seed=9)
