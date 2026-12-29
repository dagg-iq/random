# arrival-time map of a frozen handprint: skin contact pads first, then ice dendrites crawl outward
import numpy as np,heapq
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as G,distance_transform_edt as E
from numba import njit
W,H=1200,1400; rng=np.random.default_rng(7)
def cap(d,a,b,ra,rb,n=40):
    for i in range(n+1):
        t=i/n; x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t; r=ra+(rb-ra)*t; r*=1+.05*np.sin(t*np.pi); d.ellipse([x-r,y-r,x+r,y+r],fill=255)
im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
def finger(base,ang,L,r):
    a=np.radians(ang); u=np.array([np.sin(a),-np.cos(a)]); p=np.array(base,float); s=[.36,.29,.26]; 
    for k,q in enumerate(s):
        l=L*q; g=r*.30; rr=r*(1-.07*k); st=p+u*(g+rr*.55); en=p+u*(l-g*.2-rr*.35); cap(d,st,en,rr*.98,rr*(.90 if k<2 else .84)); p=p+u*(l+r*.22)
finger((420,640),-13,372,50); finger((530,598),-3.5,425,53); finger((640,608),5,398,51); finger((742,668),17,310,43)
# thumb (left side -> right hand seen palm-down)
a=np.radians(-52); u=np.array([np.sin(a),-np.cos(a)]); p=np.array([352,930.]); cap(d,p+u*40,p+u*115,60,55); cap(d,p+u*190,p+u*265,54,46)
# palm pads
for (x,y,rx,ry,an) in [(425,725,74,62,-10),(533,698,70,60,0),(640,708,68,60,8),(738,765,58,62,20),(722,900,82,150,6),(690,1040,86,70,0),(425,950,112,165,24),(505,1075,95,62,10)]:
    t=Image.new('L',(W,H),0); ImageDraw.Draw(t).ellipse([x-rx,y-ry,x+rx,y+ry],fill=255); t=t.rotate(-an,center=(x,y)); im.paste(255,(0,0),t)
s=np.asarray(im,float)/255; s=G(s,11); pad=s>.52
# creases
yy,xx=np.mgrid[0:H,0:W].astype(float)
def crease(f,w): return np.exp(-(f/w)**2)
life=np.hypot((xx-395)/1.0,(yy-985)/1.25)-185; heart=yy-(812+.00055*(xx-640)**2*1.2-.10*(xx-600)); headl=yy-(880+.22*(xx-480)-.0002*(xx-480)**2)
cr=np.maximum.reduce([crease(life,6)*(xx>380)*(yy>770),crease(heart,5)*(xx>480)*(xx<800),crease(headl,5)*(xx>430)*(xx<740)])
# papillary ridges
n1=G(rng.standard_normal((H,W)),60); n1/=n1.std(); n2=G(rng.standard_normal((H,W)),25); n2/=n2.std()
ph=np.hypot(xx-600+n1*30,(yy-1500)*.8+n1*50)/1.25+n2*1.6; rid=.5+.5*np.sin(ph)
pat=G(rng.standard_normal((H,W)),18); pat/=pat.std(); fine=G(rng.standard_normal((H,W)),1.6); fine/=fine.std()
dens=np.clip(s*1.5-.55,0,1)*(1-.85*cr)*(.62+.38*rid)*np.clip(.86+.18*pat+.12*fine,0,1.1)
# dendritic front by dijkstra through a rough cost field
@njit(cache=True)
def march(cost,src):
    H,W=cost.shape; D=np.full((H,W),1e9); h=[(0.,0,0)]; h.pop()
    for y in range(H):
        for x in range(W):
            if src[y,x]: D[y,x]=0.; heapq.heappush(h,(0.,y,x))
    while h:
        d,y,x=heapq.heappop(h)
        if d>D[y,x]: continue
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                if dy==0 and dx==0: continue
                a=y+dy;b=x+dx
                if 0<=a<H and 0<=b<W:
                    n=d+cost[a,b]*(1.41421 if dy and dx else 1.)
                    if n<D[a,b]: D[a,b]=n; heapq.heappush(h,(n,a,b))
    return D
c=G(rng.standard_normal((H,W)),1.1); c/=c.std(); c2=G(rng.standard_normal((H,W)),(9,3)); c2/=c2.std()
D=march(np.exp(1.55*c+.5*c2),pad); Dn=D/np.percentile(D[(E(~pad)>60)&(E(~pad)<70)],50)
# crystalline veins = where many geodesics share a path -> local laplacian of D
v=np.clip(G(D,2.2)-D,0,None); v/=np.percentile(v[~pad],97); v=np.clip(v,0,1)**.8
arr=np.where(pad,.02+.16*np.clip(.5-.25*pat,0,1),.2+Dn*.62)
arr=np.clip(arr,0,1); fall=np.clip(1-E(~pad)/170,0,1)
out=np.where(pad,dens,(.10+.75*v)*fall**1.2); out=np.maximum(out,G(np.where(pad,dens,0),5)*.5)
Image.fromarray((arr*65535).astype('u2')).save('../tex/hand_arr.png'); Image.fromarray((np.clip(out,0,1)*65535).astype('u2')).save('../tex/hand_den.png')
q=np.clip((.95-arr)/.06,0,1)*out; Image.fromarray((q*255).astype('u1')).resize((600,700)).save('../r/hand.png')
