import cv2,numpy as np,onnxruntime as ort,sys,time
so=ort.SessionOptions(); so.log_severity_level=3
M=np.float32([.485,.456,.406]);D=np.float32([.229,.224,.225])
def sess(n,t): so.intra_op_num_threads=t; return ort.InferenceSession(f'models/{n}.onnx',so,providers=['CPUExecutionProvider'])
def rd(n): return cv2.imread(f'work/{n}.png')
def run(s,x): return s.run(None,{s.get_inputs()[0].name:x})[-1].squeeze().astype(np.float32)
def matte(ids):
    s=sess('birefnet_lite',2)
    for i in ids:
        im=rd(f'c{i}')[:,:,::-1]; x=((cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)/255.-M)/D).astype(np.float32).transpose(2,0,1)[None]
        o=run(s,x)
        if o.min()<-.01 or o.max()>1.01: o=1/(1+np.exp(-o))
        cv2.imwrite(f'work/m{i}.png',(cv2.resize(o,im.shape[1::-1],interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8))
def depth(pre,ids,th=1):
    s=sess('depth',th)
    for i in ids:
        im=rd(f'{pre}{i}')[:,:,::-1]; x=((cv2.resize(im,(952,518),interpolation=cv2.INTER_AREA)/255.-M)/D).astype(np.float32).transpose(2,0,1)[None]
        o=run(s,x); np.save(f'work/d_{pre}{i}.npy',o)
def color(pre,ids,th=1):
    s=sess('ddcolor32',th)
    for i in ids:
        im=rd(f'{pre}{i}'); L=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); g=cv2.resize(L,(512,512),interpolation=cv2.INTER_AREA).astype(np.float32)/255
        ab=run(s,np.repeat(g[None],3,0)[None]).transpose(1,2,0); np.save(f'work/ab_{pre}{i}.npy',ab)
if __name__=='__main__':
    t=time.time(); f=sys.argv[1]; ids=[int(c) for c in sys.argv[-1]]
    if f=='matte': matte(ids)
    elif f=='depth': depth('c',ids)
    elif f=='color': color('c',ids)
    print(sys.argv[1:],time.time()-t)
