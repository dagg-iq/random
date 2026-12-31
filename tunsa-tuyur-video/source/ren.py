# four workers, each takes the next free block of frames
import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
N=1158; B=[(a,min(a+58,N)) for a in range(0,N,58)]
import multiprocessing as mp,os,time
def w(q):
    import cv2; cv2.setNumThreads(1); from film9 import Film,FPS; F=Film()
    while 1:
        i=q.get()
        if i is None: return
        o=f'fr/{i:05d}.png'
        if not os.path.exists(o): cv2.imwrite('fr/_'+o[3:],F.frame(i/FPS,i),[cv2.IMWRITE_PNG_COMPRESSION,1]); os.replace('fr/_'+o[3:],o)
if __name__=='__main__':
    os.makedirs('fr',exist_ok=True); t=time.time(); Q=[mp.Queue() for _ in range(4)]
    # interleave in chunks so slow stretches are shared
    for c,a in enumerate(range(0,N,12)):
        for i in range(a,min(a+12,N)): Q[c%4].put(i)
    P=[mp.Process(target=w,args=(q,)) for q in Q]; [q.put(None) for q in Q]; [p.start() for p in P]; [p.join() for p in P]; print('done',len([f for f in os.listdir('fr') if f[0]!='_']),round(time.time()-t))
