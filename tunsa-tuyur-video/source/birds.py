"""A flock of a few thousand birds, each with its own wings, that comes out of a palm, writes, turns, writes again and leaves."""
import numpy as np,cv2,math
from sf import txt,W,H
def sst(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
IN=np.float32([(.17,.03),(.25,.45),(-.05,.47),(-.15,.03)]); OUT=np.float32([(.25,.45),(.17,.74),(-.16,1.16),(-.12,.80),(-.05,.47)]); BODY=np.float32([(.46,0),(.34,.060),(.05,.082),(-.25,.040),(-.52,.085),(-.52,-.085),(-.25,-.040),(.05,-.082),(.34,-.060)])
def draw(m,x,y,sz,psi,fl,fl2,dep,tow,val=255):
    """birds as solid bodies in space, seen from the ground"""
    n=len(x); cp,sp=np.cos(psi),np.sin(psi); cd=np.sqrt(1-dep**2); F=np.stack([cp*cd,sp*cd,dep],1); U=np.stack([0*x,-np.ones(n),tow],1); U=U-(U*F).sum(1,keepdims=True)*F; U/=np.linalg.norm(U,axis=1,keepdims=True)+1e-6; R=np.cross(F,U)
    pr=lambda f,r,u:np.stack([x[:,None]+sz[:,None]*(f*F[:,:1]+r*R[:,:1]+u*U[:,:1]),y[:,None]+sz[:,None]*(f*F[:,1:2]+r*R[:,1:2]+u*U[:,1:2])],2)
    P=[pr(BODY[None,:,0],BODY[None,:,1],0*BODY[None,:,0])]; c1,s1=np.cos(fl)[:,None],np.sin(fl)[:,None]; c2,s2=np.cos(fl2)[:,None],np.sin(fl2)[:,None]
    for g in (1,-1):
        r=IN[None,:,1]; P.append(pr(IN[None,:,0]*np.ones((n,1)),g*r*c1,r*s1)); r=OUT[None,:,1]; q=np.maximum(r-.43,0); b=np.minimum(r,.43); P.append(pr(OUT[None,:,0]*np.ones((n,1)),g*(b*c1+q*c2),b*s1+q*s2))
    ok=(x>-60)&(x<W+60)&(y>-60)&(y<H+60)&(sz>.6); ix=np.nonzero(ok)[0]; Q=[(p*16).round().astype('i4') for p in P]
    for i in ix:
        for q in Q: cv2.fillConvexPoly(m,q[i],val,cv2.LINE_AA,4)
    return m
def spots(m,d,rng,inset):
    """places inside the letters: a row along the edge so the shape stays sharp, then an even filling"""
    b=(m>.5).astype('u1'); dt=cv2.distanceTransform(b,cv2.DIST_L2,5); out=[]
    X,Y=np.meshgrid(np.arange(0,W,d),np.arange(0,H,d*.87)); X=X+(np.arange(X.shape[0])%2)[:,None]*d/2; g=np.stack([X.ravel(),Y.ravel()],1)+rng.normal(0,d*.42,(X.size,2)); gi=np.clip(g.astype(int),0,[W-1,H-1]); out.append(g[dt[gi[:,1],gi[:,0]]>inset]); return np.concatenate(out)
class Flock:
    def __init__(s,hand,first=(('حُرٌّ',300,760,400),('وحيٌّ',300,375,400))):
        r=np.random.default_rng(5); s.hand=hand; s.w1=[txt(q,'mirza',k,x=x,y=y) for q,k,x,y in first]; s.w2=[txt(q,'mirza',k,x=x,y=y) for q,k,x,y in (('حين',330,540,520),('أُنسى',400,540,890))]
        A=[spots(m,5.6,r,1.4) for m in s.w1]; B=[spots(m,5.6,r,1.4) for m in s.w2]; print('birds',[len(a) for a in A],[len(b) for b in B]); n1=sum(map(len,A)); n2=sum(map(len,B)); s.N=N=int(max(n1,n2)*1.0)+950
        def ta(A,t0s,n):                                                  # target, hour of arrival, right to left as it is said
            P=np.concatenate(A); T=np.concatenate([t0+(a[:,0].max()-a[:,0])/np.ptp(a[:,0])*.26+r.uniform(0,.12,len(a)) for a,t0 in zip(A,t0s)]); o=np.argsort(T); return P[o],T[o]
        p1,t1=ta(A,(31.76,32.34),n1); p2,t2=ta(B,(33.64,34.10),n2)
        def pad(p,t,c,R,tm):                                              # the ones with no place in the word turn round it
            k=N-len(p); p=p+np.where(r.random((len(p),1))<.05,r.normal(0,12,p.shape),0); st=np.r_[np.zeros(len(p),bool),np.ones(k,bool)]; th=r.uniform(0,2*np.pi,k); rad=r.uniform(.75,1.25,k); return np.concatenate([p,np.tile(c,(k,1))]),np.r_[t,r.uniform(*tm,k)],st,np.r_[np.zeros(len(p)),th],np.r_[np.zeros(len(p)),rad],np.float32(R)
        s.q1=pad(p1,t1,(170,760),(330,170),(31.8,32.9)); s.q2=pad(p2,t2,(500,1250),(560,170),(33.7,34.5)); perm=np.argsort(np.argsort(np.r_[np.arange(len(p2)),r.uniform(0,len(p2),N-len(p2))]+r.normal(0,260,N))); 
        s.q2=tuple(v[np.argsort(perm)] if isinstance(v,np.ndarray) and len(v)==N else v for v in s.q2)
        u=lambda a,b:r.uniform(a,b,N); s.a1=s.q1[1]-u(.40,.62); s.b1=s.q1[1]; s.a2=np.maximum(s.q2[1]-u(.52,.80),s.b1+.25); s.a2=np.maximum(s.a2,32.98); s.b2=np.maximum(s.q2[1],s.a2+.45)
        P2=s.q2[0]; s.a3=35.15+.55*np.clip((P2[:,0]-150)/800,0,1)[::1]+u(0,.45); s.b3=s.a3+u(1.5,2.1)
        s.sw=r.normal(0,1,(N,4)); s.z=np.minimum(np.exp(r.normal(-.5,.75,N)),3.2); s.ph=u(0,6.28); s.fq=u(4.2,6.6); s.dep=u(-.45,.25); s.tow=u(.25,.8); s.s0=6.1*np.exp(r.normal(0,.20,N)); s.hd=r.normal(0,.45,N); s.jp=u(0,6.28)
    def home(s,q,t,cx=0,cy=0):
        P,_,st,th,rad,R=q; w=th*.42+.62*t; th2=(rad-1)*4; th3=np.sin(7*th+3*rad); wd=.35+.65*np.sin(w*1.5+1)**2; X=P[:,0]+st*(R[0]*1.05*np.sin(w)+wd*95*(th2+.6*th3)+s.sw[:,0]*44)+1.6*np.sin(5.1*t+s.jp)+5*math.sin(t*.9+1)+cx; Y=P[:,1]+st*(R[1]*(.95+.18*np.sin(1.7*w+.8*t))*np.cos(w*.93+.5)*.95+95*np.sin(1.9*w+.4)+(.4+wd)*85*(th3-.5*th2)+s.sw[:,1]*36)+1.6*np.cos(4.3*t+s.jp*1.7)+2.2*np.sin(P[:,0]/90+2.4*t)+cy; return X,Y
    def pos(s,t,dy=0.):
        hx,hy=s.hand(t); x1,y1=s.home(s.q1,t,0,dy*.30); x2,y2=s.home(s.q2,t); w=s.sw; X=hx+w[:,0]*20; Y=hy-26+w[:,1]*12; z=np.zeros(s.N)+.55
        u=np.clip((t-s.a1)/(s.b1-s.a1),0,1); e=1-(1-u)**2.3; b=np.sin(np.pi*np.clip(e,0,1)); X=X*(1-e)+x1*e-(150+70*w[:,2])*b*(1-.4*(x1<560)); Y=Y*(1-e)+y1*e+(36*w[:,3]-40)*b; k=.5+.5*np.clip(e*1.6,0,1)+1.0*s.z*b
        u=np.clip((t-s.a2)/(s.b2-s.a2),0,1); e=u*u*u*(u*(6*u-15)+10); b=np.sin(np.pi*e); dx,dy_=x2-x1,y2-y1; X=X*(1-e)+x2*e+b*(210+90*w[:,2]-.32*dy_); Y=Y*(1-e)+y2*e+b*(70*w[:,3]-150+.30*dx); k=k+(1.5*s.z)*b
        u=np.clip((t-s.a3)/(s.b3-s.a3),0,1); e=u*u*(3-2*u); e=e**1.15; b=np.sin(np.pi*e)*(1-.35*e); sx,sy=590+48*w[:,0],1290+26*w[:,1]+22*np.sin(5*t+w[:,0]*2); an=2.2*b; X0,Y0=X,Y; o=np.where(s.q1[2],np.clip((t-s.a1)/.9,0,1)*(1-np.clip((t-s.a2)/.3,0,1)),0)+np.where(s.q2[2],np.clip((t-s.b2)/.5+.5,0,1),0); k=k*(1-.12*np.clip(o,0,1)); X=X*(1-e)+sx*e+b*(-330+60*w[:,2]+.20*(Y0-740)); Y=Y*(1-e)+sy*e+b*(-250+70*w[:,3]+.35*(X0-540)); k=k*(1-e)+.2*e+.9*s.z*b*(1-e); al=np.clip((1-u)*7,0,1); return X,Y,k*s.s0,al
    def mask(s,t,dy=0.,n=10,sh=.55):
        """cover of the flock, moving during the shutter; the nearest ones are out of focus"""
        A=np.zeros((H,W),'f4'); B=np.zeros((H//2,W//2),'f4')
        for j in range(n):
            q=t+((j+.5)/n-.5)*sh/30; X,Y,S,al=s.pos(q,dy); X2,Y2,_,_=s.pos(q+.02,dy); vx,vy=(X2-X)/.02,(Y2-Y)/.02; sp=np.hypot(vx,vy); g=np.clip(sp/420,0,1); hx,hy=np.cos(math.pi+.30+s.hd+.25*np.sin(1.3*q+s.jp)),np.sin(math.pi+.30+s.hd); psi=np.arctan2(g*vy/(sp+1)+(1-g)*hy,g*vx/(sp+1)+(1-g)*hx); f=2*np.pi*s.fq*q+s.ph; fl=.12+.72*np.sin(f); fl2=fl*.9+.45*np.sin(f-1.1)-.10; live=(q>s.a1)&(al>.02); near=S>26
            m=np.zeros((H,W),'u1'); i=live&~near; draw(m,X[i],Y[i],S[i]*al[i]**.5,psi[i],fl[i],fl2[i],s.dep[i],s.tow[i]); A+=m.astype('f4')/255/n; i=live&near
            if i.any(): m=np.zeros((H//2,W//2),'u1'); draw(m,X[i]/2,Y[i]/2,S[i]/2,psi[i],fl[i],fl2[i],s.dep[i],s.tow[i]); B+=m.astype('f4')/255/n
        if B.max()>0: B=cv2.resize(cv2.GaussianBlur(B,(0,0),1.8),(W,H),interpolation=1); A=1-(1-A)*(1-B*.92)
        return A
    def body(s,t,dy=0.):
        """how much of each word is there: a soft shade under the birds that keeps it readable"""
        f1=lambda i,t0:float(sst(t,t0+.12,t0+.42)*(1-sst(t,33.0,33.4))); f2=lambda t0:float(sst(t,t0+.10,t0+.40)*(1-sst(t,35.2,35.8))); return [(s.w1[0],f1(0,31.76),dy*.30),(s.w1[1],f1(1,32.34),dy*.30),(s.w2[0],f2(33.64),0),(s.w2[1],f2(34.10),0)]
if __name__=='__main__':
    import time
    F=Flock(lambda t:(330,1010)); L=[]
    for t in (31.5,31.7,31.9,32.1,32.6,32.95,33.3,33.6,33.8,34.1,34.4,35.0,35.5,35.9,36.4,37.0):
        a=time.time(); m=F.mask(t); b=time.time()-a; im=(255*(1-m*.94)).astype('u1'); cv2.imwrite(f'st/bd_{t}.png',im); im=cv2.resize(im,(270,480),interpolation=3); cv2.putText(im,f'{t} {b:.1f}s',(4,14),0,.45,0,1); L.append(im)
    cv2.imwrite('st/bd.png',np.vstack([np.hstack(L[:8]),np.hstack(L[8:])]))
