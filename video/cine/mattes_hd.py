"""يرفع أقنعة cache/ إلى حواف لقطات up/ (مرشّح موجّه). python3 mattes_hd.py <مواد> girl young man old"""
import cv2,numpy as np,sys
S=sys.argv[1]
for n in sys.argv[2:]:
    g=np.load(f'{S}/up/f/{n}.npy',mmap_mode='r');m=np.load(f'{S}/cache/{n}_m.npy');o=np.lib.format.open_memmap(f'{S}/up/f/{n}_m.npy','w+',np.uint8,(len(m),960,1280))
    for i in range(min(len(m),len(g))):
        G=cv2.resize(g[i],(1280,960),interpolation=cv2.INTER_AREA).astype(np.float32)/255;M=cv2.resize(m[i],(1280,960),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;f=lambda x:cv2.blur(x,(17,17));a,b=f(G),f(M);A=(f(G*M)-a*b)/(f(G*G)-a*a+2e-3);r=f(A)*G+f(b-A*a);k=np.clip(cv2.GaussianBlur(M,(0,0),6),0,1);r=np.where((k>.03)&(k<.97),r,M);o[i]=(np.clip((r-.18)/.66,0,1)*255).astype(np.uint8)
    print(n)
