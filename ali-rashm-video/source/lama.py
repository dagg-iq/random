import cv2,numpy as np,onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.enable_cpu_mem_arena=False
S=ort.InferenceSession('mdl/lama.onnx',so); N=[i.name for i in S.get_inputs()]
def L(k): return cv2.imread(f'pl/{k}.png')
def D(k): return cv2.imread(f'pl/{k}_d.png',-1)/65535.
def M(k): return cv2.imread(f'pl/{k}_m.png',0)/255.
def fill(im,mask,box=None,dil=9,it=1):
    h,w=im.shape[:2]; m=cv2.dilate((mask>.05).astype('u1'),np.ones((dil,dil),'u1'))
    if box is None:
        y,x=np.where(m); p=int(.35*max(np.ptp(y),np.ptp(x))); box=[max(0,x.min()-p),max(0,y.min()-p),min(w,x.max()+p),min(h,y.max()+p)]
    x0,y0,x1,y1=map(int,box); c=im[y0:y1,x0:x1]; mm=m[y0:y1,x0:x1]
    a=cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA); b=(cv2.resize(mm*255,(512,512))>20).astype('f4')
    r=S.run(None,{N[0]:(a[...,::-1]/255.).transpose(2,0,1)[None].astype('f4'),N[1]:b[None,None]})[0][0].transpose(1,2,0)
    r=r*(255 if r.max()<=2 else 1); r=cv2.resize(r[...,::-1].astype('f4'),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC)
    # regrain lost texture
    g=np.random.default_rng(1).normal(0,2.2,r.shape[:2])[...,None]; r=r+g
    s=cv2.GaussianBlur(mm.astype('f4'),(0,0),2.)[...,None]; s=np.maximum(s,mm[...,None]); o=im.copy().astype('f4'); o[y0:y1,x0:x1]=c*(1-s)+r*s
    return o.clip(0,255).astype('u1')
