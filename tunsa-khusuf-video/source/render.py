import sys,os,time; from film import *
k,n=int(sys.argv[1]),int(sys.argv[2]); R=[int(x) for x in sys.argv[3].split('-')] if len(sys.argv)>3 else [0,int(DUR*FPS)]; F=Film(1080,1920); os.makedirs('fr',exist_ok=True)
for i in range(R[0],R[1]):
    if i%n!=k: continue
    p=f'fr/{i:05d}.png'
    if os.path.exists(p): continue
    a=time.time(); cv2.imwrite('fr/_%d.png'%k,F.frame(i/FPS,14,i),[cv2.IMWRITE_PNG_COMPRESSION,3]); os.rename('fr/_%d.png'%k,p); print(i,round(time.time()-a,1),flush=True)
