import numpy as np,soundfile as sf,onnxruntime as ort
from scipy.signal import get_window
x,sr=sf.read('ref/r5.wav',dtype='float32'); x=x[int(188*sr):].T
N,H,F,T=7680,1024,3072,256
w=get_window('hann',N).astype('f')
s=ort.InferenceSession('mdl/kim2.onnx',providers=['CPUExecutionProvider']); print([(i.name,i.shape) for i in s.get_inputs()])
trim=N//2; chunk=H*(T-1); gen=chunk-2*trim
def stft(c):
    p=np.pad(c,((0,0),(trim,trim)),mode='reflect'); fr=np.stack([p[:,i*H:i*H+N] for i in range(T)],1)*w
    S=np.fft.rfft(fr,axis=-1).transpose(0,2,1)
    o=np.empty((4,F,T),'f'); o[0]=S[0].real[:F];o[1]=S[0].imag[:F];o[2]=S[1].real[:F];o[3]=S[1].imag[:F]; return o
def istft(o):
    S=np.zeros((2,N//2+1,T),complex); S[0,:F]=o[0]+1j*o[1]; S[1,:F]=o[2]+1j*o[3]
    fr=np.fft.irfft(S.transpose(0,2,1),axis=-1)*w; L=chunk+N; y=np.zeros((2,L));n=np.zeros(L)
    for i in range(T): y[:,i*H:i*H+N]+=fr[:,i]; n[i*H:i*H+N]+=w*w
    return (y/np.maximum(n,1e-8))[:,trim:trim+chunk]
L=x.shape[1]; hop=gen//2; P=np.pad(x,((0,0),(trim+hop,chunk))); out=np.zeros_like(P);W=np.zeros(P.shape[1]); ww=np.hanning(gen)+1e-4
for st in range(0,L+hop,hop):
    c=P[:,st:st+chunk]
    if c.shape[1]<chunk: break
    i=stft(c)[None]; i[:,:,:3]=0
    y=istft((s.run(None,{s.get_inputs()[0].name:i})[0]-s.run(None,{s.get_inputs()[0].name:-i})[0])[0]*.5)
    out[:,st+trim:st+trim+gen]+=y[:,trim:trim+gen]*ww; W[st+trim:st+trim+gen]+=ww
v=(out/np.maximum(W,1e-6))[:,trim+hop:trim+hop+L]
sf.write('tmp/voc.wav',v.T,sr); sf.write('tmp/inst.wav',(x-v).T,sr)
