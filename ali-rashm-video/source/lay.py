from lama import *
W=lambda n,a: cv2.imwrite(f'pl/{n}.png',a)
def rgba(im,a): return np.dstack([im,(a*255).clip(0,255).astype('u1')])
sm=lambda a,s: cv2.GaussianBlur(a.astype('f4'),(0,0),s)
def box(im,x0,y0,x1,y1): m=np.zeros(im.shape[:2],'f4'); m[int(y0):int(y1),int(x0):int(x1)]=1; return m
# A window
k='8716cd35'; im=L(k); d=D(k); s=1664/390.
lamp=sm(d>.42,1.2); lamp[:,:int(262*s)]=0
b=fill(im,lamp,[640,560,1664,2432],21); W('A_lamp',rgba(im,lamp))
lv=box(im,32*s,158*s,96*s,434*s)+box(im,198*s,160*s,254*s,434*s); sh=box(im,250*s,165*s,268*s,436*s)
W('A_wall',fill(b,lv+sh,[0,560,1400,2000],7))
# B man
k='a14f156e'; im=L(k); m=M(k); d=D(k); m[int(im.shape[0]*.605):]=0; W('B_man',rgba(im,m)); W('B_bg',fill(im,m,None,25))
# C door without the bar
k='f34a6a19'; im=L(k); bar=box(im,20*s,212*s,372*s,278*s); bar+=box(im,0,240*s,24*s,280*s); W('C_door',fill(im,bar,[0,700,1664,1400],3))
# E woman
k='83f9a14e'; im=L(k); m=M(k); W('E_w',rgba(im,m)); W('E_bg',fill(im,m,[0,300,1664,2432],31))
# G gate
k='b3e0ae5b'; im=L(k); d=D(k); g=sm(d>.40,1.5); g[:, :int(128*s)]=1; g[:,int(134*s):int(318*s)]=0; W('G_gate',rgba(im,g)); W('G_bg',fill(fill(im,g*(np.arange(1664)<900),[0,300,1300,2000],25),g*(np.arange(1664)>900),[700,300,1664,2000],25))
# P path
k='d0aec9e5'; im=L(k); d=D(k); 
