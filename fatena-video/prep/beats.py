"""استخراج شبكة الايقاع من work/a.wav"""
import librosa,numpy as np,json
y,sr=librosa.load('work/a.wav',sr=22050); o=librosa.onset.onset_strength(y=y,sr=sr)
_,b=librosa.beat.beat_track(onset_envelope=o,sr=sr,units='time'); json.dump(dict(beats=b.tolist()),open('work/beats.json','w'))
np.save('work/onset.npy',np.interp(np.arange(0,296,1/30),librosa.times_like(o,sr=sr),o/np.percentile(o,99)).clip(0,1.2))
