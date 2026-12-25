import sys,glob,cv2,numpy as np
d,o,c=sys.argv[1],sys.argv[2],int(sys.argv[3]);R=[]
for f in sorted(glob.glob(d+'/p_*.jpg')):
    im=cv2.resize(cv2.imread(f),(1920//c,1080//c),interpolation=cv2.INTER_AREA);cv2.putText(im,f[-10:-4],(6,1080//c-8),0,.5,(0,255,0),1);R.append(im)
while len(R)%c:R.append(R[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]))
