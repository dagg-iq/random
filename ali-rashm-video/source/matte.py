import sys,cv2,numpy as np,onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.enable_cpu_mem_arena=False
S=ort.InferenceSession('mdl/rmbg.onnx',so)
for k in sys.argv[1:]:
    im=cv2.imread(f'pl/{k}.png'); h,w=im.shape[:2]
    x=(cv2.resize(im,(1024,1024))[...,::-1]/255.-.5).transpose(2,0,1)[None].astype('f4')
    m=S.run(None,{S.get_inputs()[0].name:x})[0][0,0]; m=(m-m.min())/(m.max()-m.min())
    cv2.imwrite(f'pl/{k}_m.png',cv2.resize(m*255,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,255).astype('u1')); print(k,flush=True)
