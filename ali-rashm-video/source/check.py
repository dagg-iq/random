import cv2,numpy as np,os,sys
from multiprocessing import Pool
def f(i):
    a=cv2.imread(f'fr/{i:05d}.png'); 
    return None if a is None else (a.shape,a.mean(),cv2.resize(a,(108,192),interpolation=cv2.INTER_AREA).astype('f4'))
if __name__=='__main__':
    with Pool(4) as p: R=p.map(f,range(930))
    print('missing',[i for i,r in enumerate(R) if r is None or r[0]!=(1920,1080,3)])
    d=np.array([0]+[np.abs(R[i][2]-R[i-1][2]).mean() for i in range(1,930)]); med=np.array([np.median(d[max(0,i-6):i+7]) for i in range(930)])
    print('pops',[(i,round(float(d[i]),1)) for i in range(930) if d[i]>5 and d[i]>4*med[i]])
