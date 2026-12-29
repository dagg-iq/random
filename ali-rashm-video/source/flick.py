# per-frame mean luma + inter-frame change; flags pops that are not cuts
import cv2,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor as P
O,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def g(f):
    i=cv2.imread(f'{O}/{f:04d}.png',cv2.IMREAD_REDUCED_COLOR_4)
    return None if i is None else cv2.GaussianBlur(i,(0,0),2).astype('f')
F=list(P(4).map(g,range(a,b))); m=[-1 if x is None else x.mean() for x in F]; print('missing',[a+i for i,x in enumerate(F) if x is None])
d=np.array([0]+[np.abs(F[i]-F[i-1]).mean() if F[i] is not None and F[i-1] is not None else 0 for i in range(1,len(F))])
for i in range(2,len(d)-2):
    n=np.median(np.r_[d[i-2:i],d[i+1:i+3]])
    if d[i]>3*n+1.0: print('pop',a+i,round(float(d[i]),2),'vs',round(float(n),2),'luma',round(float(m[i-1]),1),'->',round(float(m[i]),1))
