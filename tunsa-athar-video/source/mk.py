import sys,cv2,numpy as np,onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=4
mode=sys.argv[1]; s=ort.InferenceSession('../v2/mdl/'+('biref' if mode=='m' else 'da2b')+'.onnx',so)
for n in sys.argv[2:]:
    a=cv2.imread(f'pl/{n}.png'); h,w=a.shape[:2]
    if mode=='m': W=H=1024
    else: k=700/min(h,w); W,H=[int(round(q*k/14))*14 for q in(w,h)]
    x=cv2.resize(a[...,::-1],(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); y=s.run(None,{s.get_inputs()[0].name:x})[-1].squeeze()
    if mode=='m': y=1/(1+np.exp(-y)) if y.min()<-.01 or y.max()>1.01 else y; o=f'pl/{n}_m.png'
    else: y=(y-y.min())/(y.max()-y.min()); o=f'pl/{n}_d.png'
    y=cv2.resize(y.astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1); cv2.imwrite(o,(y*65535).astype('u2')); print(o,flush=True)
