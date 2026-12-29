from lama import *
W=lambda n,a: cv2.imwrite(f'pl/{n}.png',a)
def rgba(im,a): return np.dstack([im,(a*255).clip(0,255).astype('u1')])
sm=lambda a,s: cv2.GaussianBlur(a.astype('f4'),(0,0),s)
def box(im,x0,y0,x1,y1): m=np.zeros(im.shape[:2],'f4'); m[int(y0):int(y1),int(x0):int(x1)]=1; return m
im=L('b3e0ae5b'); d=D('b3e0ae5b'); g=sm(d>.40,1.5); g[:, :int(128*4.27)]=1; g[:,int(134*4.27):int(318*4.27)]=0
b=im
for y in (0,1232): b=fill(b,g*(np.arange(1664)<900),[0,y,1300,y+1200],25); b=fill(b,g*(np.arange(1664)>900),[700,y,1664,y+1200],25)
W('G_bg',b)
k='d0aec9e5'; im=L(k); d=D(k); s=1536/326.
br=box(im,215*s,0,326*s,118*s)*sm(cv2.cvtColor(im,6)<150,1.); W('P_br',rgba(im,br)); b=fill(im,br,[980,0,1536,556],9)
po=box(im,(461-392)*s,355*s,(482-392)*s,462*s)+box(im,(620-392)*s,358*s,(642-392)*s,462*s); po=sm(po*(sm((d>.33),1)>.4),1.2); W('P_po',rgba(im,po)); b=fill(b,po,[200,1500,1300,2300],15)
fg=box(im,(558-392)*s,290*s,(577-392)*s,332*s); W('P_fig',im[int(286*s):int(336*s),int((552-392)*s):int((583-392)*s)]); W('P_bg',b)
k='cdced1ed'; im=L(k); d=D(k); s=1664/390.
ins=box(im,(1768-1568)*s,212*s,(1826-1568)*s,440*s); st=fill(im,ins,[600,850,1200,1950],3)
fp=box(im,0,0,(1640-1568)*s,2432)*sm(d>.7,2); W('K_fp',rgba(im,fp)); W('K_bg',fill(st,fp,[0,0,700,1400],21)); 
