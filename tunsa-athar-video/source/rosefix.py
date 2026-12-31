exec(open('fl.py').read().split('import sys')[0])
a=I('rose'); m0=cv2.imread('pl/rose_m.png',-1)/65535.; print(m0.shape,m0.mean()); m=dl((m0>.08).astype('u1'),35); ys,xs=np.where(m); print(xs.min(),xs.max(),ys.min(),ys.max())
o=a.copy()
for k in range(3):
    mm=m if k==0 else cv2.erode(m,np.ones((25,25),'u1')); o=np.clip(lama(o,mm,(0,max(ys.min()-200,0),1664,min(ys.max()+200,2432))),0,255).astype('u1')
s=cv2.GaussianBlur(m.astype('f4'),(0,0),8)[...,None]; b=cv2.GaussianBlur(o.astype('f4'),(0,0),9); o=o*(1-s)+b*s; sv('rose',tex(o,m,(1100,300,300,300),4))
cv2.imwrite('st/z.png',np.hstack([cv2.resize(x,(700,1023)) for x in (a,cv2.cvtColor((m0*255).astype('u1'),8),cv2.imread('pl/rose_b.png'))]))
