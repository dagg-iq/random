import cv2,numpy as np,onnxruntime as ort,sys
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.enable_cpu_mem_arena=False
S=ort.InferenceSession('mdl/da2b.onnx',so)
for k in ('E_bg','G_bg','K_bg','P_bg','B_bg'):
    im=cv2.imread(f'pl/{k}.png')[...,:3]; h,w=im.shape[:2]; W=518; H=int(h*518/w)//14*14
    x=((cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)[...,::-1]/255.-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4')
    d=S.run(None,{S.get_inputs()[0].name:x})[0][0]; d=(d-d.min())/(d.max()-d.min()); d=cv2.GaussianBlur(cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC),(0,0),3); cv2.imwrite(f'pl/{k}_d.png',(d.clip(0,1)*65535).astype('u2')); print(k)
a=cv2.imread('pl/poet.png',-1).astype('f4'); m=a[...,3]/255; m=cv2.GaussianBlur(cv2.erode(cv2.GaussianBlur(m,(0,0),2),np.ones((7,7))),(0,0),2.4); m=np.clip((m-.12)/.8,0,1)
inn=cv2.GaussianBlur(cv2.erode(m,np.ones((9,9))),(0,0),6)[...,None]; a[...,:3]*=(.30+.70*inn); a[...,3]=m*255; cv2.imwrite('pl/poet.png',a.clip(0,255).astype('u1'))
