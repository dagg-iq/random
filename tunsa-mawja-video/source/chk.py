import cv2,numpy as np
from multiprocessing import Pool
def f(i):
    a=cv2.imread(f'fr/{i:05d}.png')
    return None if a is None else (a.shape,cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA).astype('f4'))
if __name__=='__main__':
    with Pool(4) as p: r=p.map(f,range(1158),chunksize=20)
    print('missing',[i for i,x in enumerate(r) if x is None],set(x[0] for x in r if x))
    m=np.array([x[1].mean() for x in r]); d=np.array([0]+[np.abs(r[i][1]-r[i-1][1]).mean() for i in range(1,1158)])
    print('dup',[i for i in range(1,1158) if d[i]<.02])
    for i in range(2,1156):
        md=np.median(d[max(1,i-4):i+5])
        if d[i]>2.2*md+.4: print('spike',i,round(i/30,2),d[i].round(2),md.round(2),m[i].round(1))
