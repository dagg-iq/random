import numpy as np,soundfile as sf,onnxruntime as ort,sys
exec(open('/dev/stdin').read()) if False else None
src=open('../tmp/sep.py').read(); a,b=float(sys.argv[1]),float(sys.argv[2])
src=src.replace("x,sr=sf.read('ref/r5.wav',dtype='float32'); x=x[int(188*sr):].T","x,sr=sf.read('vo44.wav',dtype='float32'); x=x[int(a*sr):int(b*sr)].T").replace("'mdl/kim2.onnx'","'../mdl/kim2.onnx'").replace("'tmp/voc.wav'","f'voc_{sys.argv[1]}.wav'").replace("'tmp/inst.wav'","f'inst_{sys.argv[1]}.wav'").replace("hop=gen//2","hop=gen//4")
exec(src)
