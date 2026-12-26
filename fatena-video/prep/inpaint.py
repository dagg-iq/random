import cv2,numpy as np,sys; sys.path.insert(0,'prep'); from prep import *
s=sess('lama',2)
for i in [int(c) for c in sys.argv[1]]:
    im=rd(f'c{i}'); m=cv2.imread(f'work/m{i}.png',0); h,w=m.shape
    n,lab,st,_=cv2.connectedComponentsWithStats((m>60).astype(np.uint8)); k=1+st[1:,4].argmax()
    keep=cv2.dilate((lab==k).astype(np.uint8),np.ones((25,25))); m=m*keep; cv2.imwrite(f'work/m{i}.png',m)
    x,y,bw,bh=st[k][:4]; print(i,n,x,y,bw,bh,flush=True)
    M_=cv2.dilate((m>12).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
    x0=int(np.clip(x+bw/2-h/2,0,w-h)); c=im[:,x0:x0+h]; mc=M_[:,x0:x0+h]
    a=cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA)[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)/255
    b=(cv2.resize(mc,(512,512),interpolation=cv2.INTER_NEAREST)>0).astype(np.float32)[None,None]
    o=s.run(None,{'image':a,'mask':b})[0][0].transpose(1,2,0)[:,:,::-1]; o=o if o.max()>2 else o*255
    o=cv2.resize(o,(h,h),interpolation=cv2.INTER_CUBIC); o=o.mean(2,keepdims=True)+np.random.normal(0,4,(h,h,1))
    f=cv2.GaussianBlur(cv2.dilate(mc,np.ones((9,9))).astype(np.float32),(0,0),4)[:,:,None]
    r=im.copy(); r[:,x0:x0+h]=(c*(1-f)+o*f).clip(0,255); cv2.imwrite(f'work/b{i}.png',r)
