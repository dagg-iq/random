"""أقنعة الأشخاص: MATERIAL=<مواد> python3 mattes.py girl|young|man|old  (النماذج في <مواد>/seg)"""
import cv2,numpy as np,onnxruntime as ort,sys,os
S=os.environ.get('MATERIAL','.');os.makedirs(S+'/cache',exist_ok=True)
SH={'girl':('life',263.96,1.35),'young':('heart',24.0,3.45),'man':('clock',431.62,1.05),'old':('heart',43.9,3.1),'night':('life',246.6,4.0)}
def frames(f,t,d):
    v=cv2.VideoCapture(f'{S}/film/{f}.mp4');r=v.get(5);v.set(1,round(t*r));o=[]
    for _ in range(int(d*r)): o.append(v.read()[1])
    return o
o=ort.SessionOptions();o.intra_op_num_threads=2
def run(n,model,step=1):
    s=ort.InferenceSession(f'{S}/seg/{model}.onnx',o);sz=s.get_inputs()[0].shape[2];sz=sz if isinstance(sz,int) else 320;m=[]
    F=frames(*SH[n])[::step]
    for im in F:
        x=cv2.resize(im[...,::-1],(sz,sz),interpolation=cv2.INTER_AREA).astype(np.float32);x/=x.max()
        x=(x-(.5 if model=='isnet' else np.array([.485,.456,.406])))/(1 if model=='isnet' else np.array([.229,.224,.225]))
        y=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0];y=(y-y.min())/(y.max()-y.min()+1e-6);m.append(cv2.resize(y,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1))
    return F,m
if __name__=='__main__':
    if sys.argv[1]=='test':
        R=[]
        for n in SH:
            r=[]
            for mo in('human','isnet'):
                F,m=run(n,mo,24)
                for k in(0,len(F)-1): r.append(cv2.resize((F[k]*(m[k][...,None]*.85+.15)).astype(np.uint8),(400,300)))
            R.append(np.hstack(r))
        cv2.imwrite(S+'/mt.jpg',np.vstack(R))
    else:
        n=sys.argv[1];F,m=run(n,'isnet' if n=='man' else 'human')
        if n=='man':
            _,h=run(n,'human');y=np.linspace(0,1,m[0].shape[0])[:,None];m=[np.maximum(np.clip(a*1.5-.15,0,1),b*np.clip((y-.68)/.1,0,1)) for a,b in zip(m,h)]
        m=np.stack(m);k=np.array([.25,.5,.25]);p=np.pad(m,((1,1),(0,0),(0,0)),'edge');m=p[:-2]*.25+p[1:-1]*.5+p[2:]*.25
        out=[]
        for im,a in zip(F,m):
            g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;a=np.clip((a.astype(np.float32)-.3)/.45,0,1)
            f=lambda x:cv2.blur(x,(9,9));mi,mp=f(g),f(a);A=(f(g*a)-mi*mp)/(f(g*g)-mi*mi+4e-3);a=np.clip((f(A)*g+f(mp-A*mi)-.12)/.76,0,1);out.append((a*255).astype(np.uint8))
        np.save(f'{S}/cache/{n}_g.npy',np.stack([cv2.cvtColor(i,cv2.COLOR_BGR2GRAY) for i in F]));np.save(f'{S}/cache/{n}_m.npy',np.stack(out));print(n,len(out))
