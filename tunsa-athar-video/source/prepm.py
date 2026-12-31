import cv2,numpy as np
# real birds: dark specks on the sky -> matte sequence
c=cv2.VideoCapture('../v2/vid/51490_0.mp4'); B=[]
while 1:
    k,f=c.read()
    if not k: break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype('f4'); bg=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((25,25),'u1')); B.append(np.clip((bg-g)/255*4.-.25,0,1)[300:860].astype('f2'))
B=np.array(B); print(B.shape); s=B.sum((1,2)); print(s[::20].round()); np.save('pl/birds.npy',(B*255).astype('u1'))
def seq(f,o,t0,n,step,size,crop):
    c=cv2.VideoCapture(f); c.set(cv2.CAP_PROP_POS_MSEC,t0*1000); R=[]; i=0
    while len(R)<n:
        k,a=c.read()
        if not k: break
        if i%step==0: R.append(cv2.resize(a[:,crop[0]:crop[1]],size,interpolation=cv2.INTER_AREA))
        i+=1
    R=np.array(R); np.save(o,R); print(o,R.shape)
seq('../v2/vid/3025_0.mp4','pl/tr.npy',2.2,60,1,(1080,1920),(640,1248))
seq('../v2/vid/50947_0.mp4','pl/fog.npy',1,170,2,(540,304),(0,1920))
seq('../v2/vid/1967_0.mp4','pl/smk.npy',1,170,2,(540,304),(0,1920))
