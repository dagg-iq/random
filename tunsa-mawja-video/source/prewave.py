# the wave: footage turned upright, plus where the water already is on every frame
import cv2,numpy as np
c=cv2.VideoCapture('../v2/vid/44507_0.mp4'); F=[]
while 1:
    ok,a=c.read()
    if not ok: break
    F.append(cv2.rotate(a,cv2.ROTATE_90_COUNTERCLOCKWISE))
F=F[:150]; g0=cv2.cvtColor(F[0],6)[1500:1900,560:1060].astype('f4'); D=[]
for i in range(0,150,15):
    g=cv2.cvtColor(F[i],6)[1500:1900,560:1060].astype('f4'); (dx,dy),r=cv2.phaseCorrelate(g0-cv2.GaussianBlur(g0,(0,0),8),g-cv2.GaussianBlur(g,(0,0),8)); D.append((i,round(dx,2),round(dy,2),round(r,2)))
print('drift',D); W=[]
for a in F:
    L=cv2.GaussianBlur(cv2.resize(cv2.cvtColor(a,6),(270,480),interpolation=3).astype('f4')/255,(0,0),1.5); s=(L<.50).astype('u1'); s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((7,7),'u1')); n,l=cv2.connectedComponents(s); k=l[470,262]; W.append(np.where((l==k)&(k>0),0,255).astype('u1'))
np.save('pl/wave.npy',np.array(F)); np.save('pl/wavem.npy',np.array(W)); print([round(float(w.mean()/255),2) for w in W[::15]])
cv2.imwrite('st/wm.png',np.hstack([np.dstack([w]*3) for w in W[::15]]))
