import scipy.io.wavfile as w,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4); x=w.read('dl/20241224_20241224_0048_0.wav')[1].astype(np.float32)/32768
for a,b in((0,21),(48,64),(107.5,118),(146,x.size/16000)):
    s,_=m.transcribe(x[int(a*16000):int(b*16000)],language='ar',beam_size=5,word_timestamps=True,condition_on_previous_text=False,initial_prompt='تُنسى كأنك لم تكن، محمود درويش')
    for y in s:
        print(f'[{a}]',' '.join(f'{z.word.strip()}({a+z.start:.2f}-{a+z.end:.2f} {z.probability:.2f})' for z in y.words),flush=True)
