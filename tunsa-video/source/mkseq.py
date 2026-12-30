import json,sys,cv2; from man import *; from sil import *; import win as Wn
from scipy.interpolate import PchipInterpolator as Pc
TL=json.load(open('tl.json')); E=TL['ev']; FPS=30; lo=E['love']; bd=E['bird']; T1=E['person']+2.4; N=int(T1*FPS)+1
A=(.135,-.66,.775); SP=(-.215,-.685,1.150); G=dict(
 gx=[(0,-.19),(.30,SP[0]),(1.25,SP[0]),(2.75,A[0]),(3.15,A[0]),(4.1,-.02),(lo+.35,-.02),(lo+1.35,.13),(lo+1.9,.13),(lo+3.6,-.03),(T1,-.03)],
 gy=[(0,-.685),(1.25,-.685),(2.75,-.66),(3.15,-.66),(4.1,-.70),(T1,-.70)],
 gz=[(0,1.11),(.30,SP[2]),(1.25,SP[2]),(2.0,.95),(2.75,A[2]),(3.15,A[2]+.004),(3.5,.80),(4.1,.745),(lo+.35,.745),(lo+1.35,.845),(lo+1.9,.835),(lo+3.6,.742),(T1,.740)],
 hx=[(0,.62),(.3,.55),(1.25,.55),(2.75,1.),(T1,1.)],hz=[(0,.72),(.30,.80),(1.25,.80),(2.75,-.30),(3.2,-.25),(4.1,-.12),(lo+.35,-.12),(lo+1.4,.05),(lo+3.6,-.14),(T1,-.16)],
 lean=[(0,6),(.8,5),(1.25,6),(2.75,21),(3.15,21),(4.4,10),(lo-.1,9),(lo+1.4,17),(lo+1.9,17),(lo+3.8,11),(T1,15)],
 neck=[(0,1),(.8,-1),(1.3,1),(2.75,6),(3.2,6),(4.4,5),(lo-.3,6),(lo+.9,-1),(lo+2.0,-1),(lo+4.6,11),(T1,13)],
 head=[(0,-5),(.8,-10),(1.3,-6),(2.75,2),(bd-.6,0),(bd-.05,-5),(bd+.28,-4),(bd+.95,10),(bd+2.4,7),(lo-.3,3),(lo+.8,-6),(lo+2.0,-5),(lo+4.6,11),(T1,14)],
 tilt=[(0,24),(.30,34),(.85,52),(1.2,40),(1.8,10),(2.4,0),(T1,0)],
 curl=[(0,38),(2.75,34),(3.15,24),(4.1,16),(lo+.35,16),(lo+1.3,6),(lo+1.9,8),(lo+3.6,16),(T1,18)],
 roll=[(0,0),(2.75,0),(3.2,-15),(4.1,-75),(lo+.35,-75),(lo+1.35,-45),(lo+1.9,-50),(lo+3.6,-75),(T1,-75)])
I={k:Pc([a for a,_ in v],[b for _,b in v]) for k,v in G.items()}
BOX=(X0:=Wn.X0,Wn.X0+Wn.CW/Wn.PPM,Wn.Z1-Wn.CH_/Wn.PPM,Wn.Z1)
def P(t):
    f=lambda k:float(I[k](t)); br=1.1*math.sin(2*math.pi*t/3.9); 
    return dict(lean=f('lean'),breath=br,neck=f('neck')+.4*br,head=f('head')+.5*math.sin(t*.9),turn=0,grip=(f('gx'),f('gy'),f('gz')+.0012*math.sin(t*5.1)),hdir=(f('hx'),.25,f('hz')),curl=f('curl'),roll=f('roll')),f('tilt')
HX0,HZ0=.782,.955
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); m=Man(); ONLY=[int(x) for x in sys.argv[3:]]; C=[];Gs=[]
    x0,x1=int((-.52-Wn.X0)*Wn.PPM),int((.98-Wn.X0)*Wn.PPM); y0=int((Wn.Z1-1.42)*Wn.PPM)
    for k in range(N):
        if (k%b!=a) if not ONLY else (k not in ONLY): continue
        t=k/FPS; p,ti=P(t); m.solve(p,2); vv,tt=m.verts(); c=raster(proj(vv),tt,Wn.PPM,box=BOX); C.append((c[y0:,x0:x1]*255).astype(np.uint8)); held=1-s if (s:=min(1,max(0,(t-2.72)/.28)))<1 else 0
        q=proj(np.array(m.gripc())); zs,xs=(m.lips() if ONLY else (0,0)); ONLY and print('GRIP',k,q,'lip3d',[(round(float(z),3),round(float(x),3)) for z,x in zip(zs[::6],xs[::6])]); rest=(A[0]+.52*.66,.70-.21*.66+.013); Gs.append(((q[0]+.018)*held+rest[0]*(1-held),(q[1]-.066)*held+rest[1]*(1-held),ti))
    if a==0:   # the other person: only a forearm and a glass, just inside the edge of the light
        p,_=P(4.0); p.update(hdir=(.75,.30,.62),grip=(.06,-.68,1.02),curl=38,roll=0); m.solve(p,3); vv,tt=m.verts(); el=np.array(m.h('RightForeArm')); ha=np.array(m.h('RightHand')); d=(ha-el); L=np.linalg.norm(d); d/=L; c=vv[tt].mean(1)-el; al=c@d; r=np.linalg.norm(c-al[:,None]*d,axis=1); ok=(al>L*.12)&(r<.15)
        g=proj(np.array(m.gripc())); w=(proj(vv)-g)*[-.84,.84]+[HX0,HZ0]; h=raster(w,tt[ok],Wn.PPM,box=BOX); e2=(proj(el)-g)*[-.84,.84]+[HX0,HZ0]; wr=(proj(ha)-g)*[-.84,.84]+[HX0,HZ0]
        u=(e2-wr)/np.hypot(*(e2-wr)); n=np.array([-u[1],u[0]]); S=[(wr+u*.12,.030),(wr+u*.20,.040),(e2+u*.05,.052),(e2+u*.45,.06)]; pol=np.array([q_+n*w_ for q_,w_ in S]+[q_-n*w_ for q_,w_ in S[::-1]]); im=np.zeros((Wn.CH_*2,Wn.CW*2),np.float32); Wn.poly(im,pol,1.,2); h=np.maximum(h,cv2.resize(im,(Wn.CW,Wn.CH_),interpolation=cv2.INTER_AREA)); print('HAND',e2,wr); np.savez('hand2.npz',h=(h*255).astype(np.uint8))
    np.savez('mstest.npz' if ONLY else f'ms{a}.npz',c=np.array(C),g=np.array(Gs),o=(x0,y0))
