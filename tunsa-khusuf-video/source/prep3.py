import cv2,numpy as np
r=np.random.default_rng(4); a=cv2.imread('ph/w3.jpg'); Z=np.load('ph/m3.npz'); oy,ox=130,200; m=Z['m'][oy:oy+670,ox:ox+660].astype('f4'); d=Z['d'][oy:oy+670,ox:ox+660]
import os
S=4; H,W=a.shape[0]*S,a.shape[1]*S; g=cv2.cvtColor(cv2.fastNlMeansDenoisingColored(a,None,4,6,5,15),cv2.COLOR_BGR2LAB); c=cv2.resize(cv2.cvtColor(cv2.fastNlMeansDenoisingColored(a,None,4,6,5,15),cv2.COLOR_BGR2GRAY),(W,H),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255
u=cv2.cvtColor(cv2.imread('ph/u3.png'),cv2.COLOR_BGR2GRAY).astype('f4')/255 if os.path.exists('ph/u3.png') else c
L=.35*c+.65*u; L=L+.5*(L-cv2.GaussianBlur(L,(0,0),6))+.35*(L-cv2.GaussianBlur(L,(0,0),40)); 
# flash light flattens him: open the mid tones, keep the shirt from burning
L=np.clip((L-.03)/.70,0,1); L=np.clip(L,0,1)**.80; L=L+(L*L*(3-2*L)-L)*.5
A=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC); D=cv2.resize(d,(W,H),interpolation=cv2.INTER_CUBIC)
Y,X=np.mgrid[0:H,0:W]; yn=Y/H; xn=X/W; 
A=np.clip((A-.30)/.62,0,1)
wl=cv2.resize(cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),(0,0),1.0),(W,H),interpolation=cv2.INTER_CUBIC).astype('f4')/255; bgw=(A<.02); wall=cv2.GaussianBlur(np.where(bgw,wl,0),(0,0),60)/(cv2.GaussianBlur(bgw.astype('f4'),(0,0),60)+1e-4); u8=.6*u+.4*c; hr=np.clip((wall-.045-u8)/(wall*.42),0,1); near=np.clip(1-cv2.distanceTransform((A>.5).astype('u1'),2,5)/105,0,1); zone=np.maximum(np.clip((.21-yn)/.03,0,1),np.clip((.315-yn)/.02,0,1)*np.clip((xn-.715)/.03,0,1)); A=np.where(near>0,A*(1-zone)+np.minimum(np.maximum(A,(near>.2)*A),hr)*zone,A)
A=cv2.GaussianBlur(A,(0,0),2.2)
# the coat: below the open shirt everything is dark cloth (his cuff, hand and the jug are left in the dark)
k=np.clip((yn-(.655+.025*np.clip((xn-.60)/.06,0,1)))/.045,0,1); k=k*k*(3-2*k); L=L*(1-k)+k*.035
E=cv2.distanceTransform((A>.5).astype('u1'),2,5)/H; q=A>.6; core=(E>.006); lo,hi=np.percentile(d[(m>.6)&(np.mgrid[0:670,0:660][0]<470)],[1,99]); D=np.clip((D-lo)/(hi-lo),0,.62); 
_,lb=cv2.distanceTransformWithLabels((~core).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(core); mp=np.zeros(lb.max()+1,'i8'); mp[lb[ys,xs]]=np.arange(len(ys)); D=D[ys,xs][mp[lb]]; D=cv2.GaussianBlur(D,(0,0),H/300)
# rounder head: depth nets flatten; add the volume of the silhouette
vol=np.sqrt(np.clip(cv2.GaussianBlur(np.minimum(E,.12),(0,0),H/120)/.12,0,1)); D=np.clip(.62*D+.38*vol,0,1)
gn=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),1.5)*3.2; L=np.clip(L+gn*.014*(.4+L),0,1); z=lambda t:t.astype('f4'); np.savez('g/ph3.npz',L=z(L),A=z(A),D=z(D),E=z(E)); o=np.hstack([L*A+.15*(1-A),D]); cv2.imwrite('st/p3.png',cv2.resize((np.clip(o,0,1)*255).astype('u1'),None,fx=.36,fy=.36,interpolation=3)); print(L.shape)
