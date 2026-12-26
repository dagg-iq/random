"""توقيت كل حرف من صوت المغني: يعزل الصوت (Kim_Vocal_2) ثم يطابق الكلمات معه (MMS forced aligner).
python prep/align_vocal.py work/slow.wav src/lyrics.txt START END   (سطر لكل جملة، والملف خارج git لان الكلمات محمية)
النماذج: models/kim2.onnx (seanghay/uvr_models) و models/mms/{model.onnx,vocab.json} (onnx-community/mms-300m-1130-forced-aligner-ONNX)"""
import onnxruntime as ort,numpy as np,librosa,soundfile as sf,sys,json
y,sr=librosa.load(sys.argv[1],sr=44100,mono=False); N=7680;hop=1024;F=3072;T=256
s=ort.InferenceSession('models/kim2.onnx',providers=['CPUExecutionProvider']); inp=s.get_inputs()[0]
trim=N//2; chunk=hop*(T-1); gen=chunk-2*trim; n=y.shape[1]; pad=gen+trim-(n%gen); m=np.concatenate([np.zeros((2,trim)),y,np.zeros((2,pad))],1).astype(np.float32); out=[]
w=np.hanning(N+1)[:-1].astype(np.float32)
i=0
while i<n+pad-trim*0 and i+chunk<=m.shape[1]:
    X=np.stack([librosa.stft(c,n_fft=N,hop_length=hop,window=w,center=True,pad_mode='reflect') for c in m[:,i:i+chunk]]); Z=np.stack([X[0].real,X[0].imag,X[1].real,X[1].imag])[None,:,:F].astype(np.float32); Z[:,:,:3]=0
    P=s.run(None,{inp.name:Z})[0][0]; Q=np.zeros((2,N//2+1,T),np.complex64); Q[0,:F]=P[0]+1j*P[1]; Q[1,:F]=P[2]+1j*P[3]
    out.append(np.stack([librosa.istft(q,hop_length=hop,n_fft=N,window=w,center=True,length=chunk) for q in Q])[:,trim:-trim]); i+=gen
v=np.concatenate(out,1)[:,:n]*1.009; sf.write('work/voc.wav',v.T,sr)
V=json.load(open('models/mms/vocab.json')); y,_=librosa.load('work/voc.wav',sr=16000); s=ort.InferenceSession('models/mms/model.onnx'); inp=[i.name for i in s.get_inputs()]
W=16000; win=20*W; ctx=2*W; L=[]
for a in range(0,len(y),win):
    x0=max(0,a-ctx); x=y[x0:min(len(y),a+win+ctx)]; z=(x-x.mean())/np.sqrt(x.var()+1e-7); f={'input_values':z[None].astype(np.float32)}
    if 'attention_mask' in inp: f['attention_mask']=np.ones((1,len(z)),np.int64)
    o=s.run(None,f)[0][0]; k0=(a-x0)//320; L.append(o[k0:k0+min(win,len(y)-a)//320])
E=np.concatenate(L); E=E-np.log(np.exp(E-E.max(1,keepdims=True)).sum(1,keepdims=True))-E.max(1,keepdims=True)

R=dict(zip("ابتثجحخدذرزسشصضطظعغفقكلمنهويةىأإآئؤ",["a","b","t","t","j","h","k","d","t","r","z","s","s","s","d","t","z","'","g","f","q","k","l","m","n","h","w","y","h","a","a","a","a","y","w"]))
ALT={'q':'qgjk','j':'jgy','y':'yie','w':'wuo','a':'ae','h':'h','k':'kh','t':'td','z':'zdt','g':'gk',"'":"'a",'s':'sh'}
lines=[l.strip() for l in open(sys.argv[2],encoding='utf8') if l.strip()]
tok=[];meta=[]
for li,l in enumerate(lines):
    for wi,w in enumerate(l.split()):
        for ci,c in enumerate(w):
            r=R.get(c)
            if r is None: continue
            tok.append([V[x] for x in ALT.get(r,r)]); meta.append((li,wi,ci,c,w))
def run(t0,t1,L0,L1):
    idx=[i for i,m in enumerate(meta) if L0<=m[0]<L1]; em=E[int(t0*50):int(t1*50)]; n=len(idx); T=len(em)
    P=np.stack([em[:,tok[i]].max(1) for i in idx],1); B=em[:,0]; S=2*n+1; D=np.full((T,S),-1e9); bk=np.zeros((T,S),int); D[0,0]=B[0]; D[0,1]=P[0,0]
    for t in range(1,T):
        for s in range(S):
            c=[(D[t-1,s],s)]
            if s: c.append((D[t-1,s-1],s-1))
            if s%2 and s>1: c.append((D[t-1,s-2]-(0 if tok[idx[s//2]]!=tok[idx[s//2-1]] else 5),s-2))
            v,k=max(c); D[t,s]=v+(P[t,s//2] if s%2 else B[t]); bk[t,s]=k
    s=S-1 if D[-1,S-1]>D[-1,S-2] else S-2; path=[0]*T
    for t in range(T-1,-1,-1): path[t]=s; s=bk[t,s]
    out={}
    for t,s in enumerate(path):
        if s%2: out.setdefault(idx[s//2],[t0+t/50,0,[]]); o=out[idx[s//2]]; o[1]=t0+(t+1)/50; o[2].append(P[t,s//2])
    return out
out=run(float(sys.argv[3]),float(sys.argv[4]),0,len(lines))
for li,l in enumerate(lines): print(' || '.join(w+' '+' '.join(f'{meta[i][3]}{out[i][0]:.2f}' for i in out if meta[i][:2]==(li,wi)) for wi,w in enumerate(l.split())))
