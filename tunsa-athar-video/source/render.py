import sys,os,cv2,time
from film import Film,FPS
a,b=int(sys.argv[1]),int(sys.argv[2]); os.makedirs('fr',exist_ok=True); F=Film(); t0=time.time()
for i in range(a,b):
    o=f'fr/{i:05d}.png'
    if os.path.exists(o) and '-f' not in sys.argv: continue
    cv2.imwrite('fr/_'+o[3:],F.frame(i/FPS,i),[cv2.IMWRITE_PNG_COMPRESSION,1]); os.replace('fr/_'+o[3:],o)
print(a,b,'done',round(time.time()-t0))
