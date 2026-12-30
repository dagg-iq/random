import cv2,numpy as np
def fin(n,g,A,D,box=None):
    h=g.shape[0]; A=np.clip((A-.12)/.80,0,1); A=cv2.GaussianBlur(A,(0,0),h/1100); E=cv2.distanceTransform((A>.5).astype('u1'),2,5)/h; d=D.copy(); k=A>.6; lo,hi=np.percentile(d[k],[1,99]); d=np.clip((d-lo)/(hi-lo),0,1); core=cv2.erode((A>.9).astype('u1'),np.ones((3,3),'u1'),iterations=int(h/220)); _,lb=cv2.distanceTransformWithLabels(1-core,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(core); mp=np.zeros(lb.max()+1,'i8'); mp[lb[ys,xs]]=np.arange(len(ys)); d=d[ys,xs][mp[lb]]; d=cv2.GaussianBlur(d,(0,0),h/400); np.savez(f'g/ph{n}.npz',L=g.astype('f4'),A=A.astype('f4'),D=d.astype('f4'),E=E.astype('f4')); return (np.clip(g*A+.12*(1-A),0,1)*255).astype('u1'),(d*255).astype('u1')
r=np.random.default_rng(4)
# 2 : the young poet, a damaged old print
a=cv2.imread('ph/w2.jpg'); m=np.load('ph/m2.npz')['m'].astype('f4'); g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
bl=cv2.medianBlur(g,9).astype(int)-g; sp=((bl>26)).astype('u1'); hair=np.zeros_like(sp); hair[178:390,120:385]=1
for (x0,y0,x1,y1) in ((195,190,275,240),(318,195,372,236),(250,245,328,292),(228,296,335,340),(175,170,392,200)): hair[y0:y1,x0:x1]=0
sp=cv2.dilate(sp*hair,np.ones((3,3),'u1')); 
for (x,y,q) in ((245,280,4),(312,329,4),(191,243,4),(193,238,4)): cv2.circle(sp,(x,y),q,1,-1)
yy_,xx_=np.mgrid[0:g.shape[0],0:g.shape[1]]; m[(xx_<112)&(yy_>277)&(yy_<322)&(xx_<116-(yy_-277)*.0)]*=0; a=cv2.inpaint(a,sp,3,cv2.INPAINT_TELEA); S=4; H,W=g.shape[0]*S,g.shape[1]*S
c=cv2.cvtColor(cv2.resize(cv2.fastNlMeansDenoising(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),None,4,5,15),(W,H),interpolation=cv2.INTER_LANCZOS4),cv2.COLOR_GRAY2BGR)[...,0].astype('f4')/255; u=cv2.cvtColor(cv2.imread('ph/u2.png'),cv2.COLOR_BGR2GRAY).astype('f4')/255; big=cv2.resize(sp,(W,H))>0; u=np.where(cv2.dilate(big.astype('u1'),np.ones((15,15)))>0,c,u)
L=.72*c+.28*u; L=L+.55*(L-cv2.GaussianBlur(L,(0,0),5)); lo,hi=.13,.80; L=np.clip((L-lo)/(hi-lo),0,1); L=L+(L*L*(3-2*L)-L)*.55; gn=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),1.6)*3.2; L=np.clip(L+gn*.020*(.4+L),0,1)
A=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC); D=cv2.resize(np.load('ph/m2.npz')['d'],(W,H),interpolation=cv2.INTER_CUBIC); X=np.arange(W)/W; A=A*np.clip(X/.10,0,1)[None]**1.3; o2=fin(2,L,A,D)
# 1 : the poet reciting
a=cv2.imread('ph/w1.jpg'); m=np.load('ph/m1.npz')['m'].astype('f4'); g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); h,w=g.shape; y,x=np.mgrid[0:h,0:w]
K=8; big=cv2.resize(m,(w*K,h*K),interpolation=cv2.INTER_CUBIC)
def poly(p,v):
    z=np.zeros((h*K,w*K),'u1'); cv2.fillPoly(z,[(np.array(p,float)*K).round().astype('i4')],255); z=cv2.GaussianBlur(z,(0,0),K*.55).astype('f4')/255; return z
face=[(214,164),(217,168),(218.3,172),(217.6,180),(216.6,187),(215.6,192),(216.2,196.5),(219.5,199),(224,200.3),(229,201),(233.5,200.6),(235,203),(236.6,207.6),(239,210.6),(243.5,210.8),(245.6,213),(246,216),(248.5,219),(252,220.5),(253.8,223.5),(257,227.6),(261,229),(265,227.5),(268,229),(271.5,234),(285,215),(285,160)]
big=np.maximum(big,poly(face,1))
for p in ([(159.5,214),(157.5,226),(155.6,234),(152.5,244),(150.2,254),(150,264),(151,272),(190,272),(190,222)],[(40,254),(80,254),(90.5,271),(104,295),(117,313),(110,330),(99,354),(40,356)],[(98.5,354.5),(120,364),(140,373.5),(160,384.5),(176,392),(186,398),(170,430),(60,430)],[(0,330),(96,350),(150,390),(160,474),(0,474)]): big*=1-poly(p,0)
m=cv2.resize(big,(w,h),interpolation=cv2.INTER_AREA); MB=big
g=cv2.fastNlMeansDenoising(g,None,5,5,15); H,W=h*S,w*S; c=cv2.resize(g,(W,H),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255; L=c+.8*(c-cv2.GaussianBlur(c,(0,0),6)); L=np.clip((L-.05)/.88,0,1); gn=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),1.7)*3.4; L=np.clip(L+gn*.026*(.35+L),0,1); A=cv2.resize(MB,(W,H),interpolation=cv2.INTER_AREA); D=cv2.resize(np.load('ph/m1.npz')['d'],(W,H),interpolation=cv2.INTER_CUBIC); X=np.arange(W)/W; A=A*np.clip((1-X)/.09,0,1)[None]**1.2; o1=fin(1,L,A,D)
f=lambda z:cv2.resize(z,(int(z.shape[1]*900/z.shape[0]),900),interpolation=cv2.INTER_AREA); cv2.imwrite('st/pp.png',np.hstack([f(o2[0]),f(o2[1])[:,::1],f(o1[0]),f(o1[1])]))
