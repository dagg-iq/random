# the sky that opens: an upright cut of the clouds with the sun coming through
import cv2,numpy as np
c=cv2.VideoCapture('../v2/vid/2066_0.mp4'); F=[]
while 1:
    ok,a=c.read()
    if not ok: break
    F.append(a[:,900:1540].copy())
F=np.array(F); print(F.shape,F[::40].mean((1,2,3))); np.save('pl/sky.npy',F)
