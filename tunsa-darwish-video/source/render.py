from film4 import *; import sys,os,time
i,n=int(sys.argv[1]),int(sys.argv[2]); F=Film()
for f in range(i,1155,n):
    p=f'fr/{f:04d}.png'
    if os.path.exists(p): continue
    t=f/30; N=14 if t<6.4 else 12 if 19.7<t<31.9 else 20
    cv2.imwrite(p[:-4]+f'_{i}.tmp.png',F.frame(t,N,f),[16,1]); os.replace(p[:-4]+f'_{i}.tmp.png',p)
