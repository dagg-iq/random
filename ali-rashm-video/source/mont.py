import cv2,sys,numpy as np,os
o,a,b,st=sys.argv[1],*map(int,sys.argv[2:5]); w=int(sys.argv[5]) if len(sys.argv)>5 else 190
R=[]
for f in range(a,b,st):
    p=f'fr/{f:05d}.png'; i=cv2.imread(p) if os.path.exists(p) else None; i=np.zeros((w*16//9,w,3),'u1') if i is None else cv2.resize(i,(w,w*16//9),interpolation=cv2.INTER_AREA); cv2.putText(i,str(f),(4,14),0,.45,(0,230,255),1); R.append(i)
n=1960//w; R+=[R[0]*0]*((-len(R))%n); cv2.imwrite(o,np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]))
