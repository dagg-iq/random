import cv2,numpy as np
F4=np.float32
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def gf(I,p,r,e):
    b=lambda a: cv2.boxFilter(a,-1,(2*r+1,)*2); mi,mp=b(I),b(p); a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e); c=mp-a*mi; return b(a)*I+b(c)
def L(a): return a[...,0]*.12+a[...,1]*.6+a[...,2]*.28
# ---- man: real matte pulled from the backlight itself
im=cv2.imread('pl/a14f156e.png')[...,:3].astype(F4)/255; bg=cv2.imread('pl/B_bg.png')[...,:3].astype(F4)/255; m0=cv2.imread('pl/a14f156e_m.png',0).astype(F4)/255; ref=cv2.imread('pl/B_man.png',-1)[...,3].astype(F4)/255
H,W=im.shape[:2]; Y,X=np.mgrid[0:H,0:W].astype(F4); print(m0.shape)
li=L(im); ls=cv2.bilateralFilter(li,9,.08,3); lb=cv2.GaussianBlur(L(bg),(0,0),14)
key=np.clip((lb*.90-ls)/(lb*.90-.075),0,1); key=ss(.12,.80,key)
hard=(ref>.5).astype('u1'); el=lambda n:cv2.getStructuringElement(2,(2*n+1,)*2)
core=cv2.GaussianBlur(cv2.erode(hard,el(7)).astype(F4),(0,0),2); zone=cv2.GaussianBlur(cv2.dilate(hard,el(20)).astype(F4),(0,0),4)
up=np.maximum(core,key*zone); lo=np.clip(gf(ls,ref,6,2e-4),0,1); lo=ss(.15,.85,lo)
k=ss(1195,1165,Y) if False else 1-ss(1150,1185,Y); a=up*k+lo*(1-k); a[1570:]*=0
# colour: clean the sensor noise but keep folds
f=cv2.fastNlMeansDenoisingColored((np.clip(im*2.2,0,1)*255).astype('u1'),None,7,7,5,15).astype(F4)/255/2.2
cv2.imwrite('pl/B2_man.png',np.dstack([(f*255*1.0).clip(0,255).astype('u1'),(a*255).astype('u1')]))
np.save('pl/B2_f.npy',(L(f)*2.2).astype(F4)[800:1640,520:1020])
# background: only what is hidden by him is painted; every real pixel stays
M=cv2.GaussianBlur(cv2.dilate((a>.06).astype('u1'),el(9)).astype(F4),(0,0),3); feet=ss(1455,1500,Y)*(1-ss(1640,1700,Y)) ; M=M*(1-feet)
B=im*(1-M[...,None])+bg*M[...,None]; cv2.imwrite('pl/B2_bg.png',(B*255).astype('u1'))
d=cv2.imread('pl/B_bg_d.png',-1).astype(F4)/65535; print('depth at feet',d[1520:1570:10,680:830:30].round(3))
z=lambda q:np.clip(q[850:1620,480:1060]*2.2,0,1)*255
g=np.full_like(im,.55); g[...,2]=.2; t=im*a[...,None]*2.2+g*(1-a[...,None])
cv2.imwrite('w4.png',np.hstack([z(t/2.2),z(B),z(np.dstack([a]*3)/2.2)]))
# ---- stone depth: push the step outside the stone
d=cv2.imread('pl/K_bg_d.png',-1).astype(F4)/65535; st=np.zeros(d.shape,'u1'); print('stone d',d[700:1800:200,560:1090:130].round(3))
