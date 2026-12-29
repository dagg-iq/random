import sys,glob,cv2,numpy as np,onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=2
def norm(i): return ((i[...,::-1]/255.-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4')
mode=sys.argv[1]
S=ort.InferenceSession({'d':'mdl/da2b.onnx','m':'mdl/biref.onnx'}[mode],so)
for k in sys.argv[2:]:
    im=cv2.imread(glob.glob(f'img/{k}*')[0]); h,w=im.shape[:2]
    if mode=='d':
        cv2.imwrite(f'pl/{k}.png',im); s=756/w; W=756//14*14; H=int(h*s)//14*14
        d=S.run(None,{S.get_inputs()[0].name:norm(cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA))})[0][0]
        d=(d-d.min())/(d.max()-d.min()); d=cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC)
        g=cv2.cvtColor(im,6).astype('f4')/255; d=cv2.ximgproc.guidedFilter(g,d,12,1e-4) if hasattr(cv2,'ximgproc') else d
        cv2.imwrite(f'pl/{k}_d.png',np.clip(d*65535,0,65535).astype('u2'))
    else:
        m=S.run(None,{S.get_inputs()[0].name:norm(cv2.resize(im,(1024,1024)))})[0][0,0]; m=1/(1+np.exp(-m)) if m.min()<-.01 or m.max()>1.01 else m
        cv2.imwrite(f'pl/{k}_m.png',cv2.resize(m*255,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,255).astype('u1'))
    print(mode,k,im.shape,flush=True)
