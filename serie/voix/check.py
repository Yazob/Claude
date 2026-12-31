import sys,glob,numpy as np,soundfile as sf,librosa
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
for f in sorted(glob.glob(sys.argv[1])):
    seg,_=m.transcribe(librosa.load(f,sr=16000)[0],language='fr',beam_size=3,word_timestamps=True); W=[w for s in seg for w in s.words]; y,sr=librosa.load(f,sr=16000); f0=librosa.yin(y,fmin=50,fmax=500,sr=sr); r=librosa.feature.rms(y=y)[0]; k=min(len(f0),len(r)); g=f0[:k][r[:k]>r.max()*.15]
    print(f.split('/')[-1],round(len(y)/sr,1),'s F0',int(np.median(g)),'+-',int(np.std(g)),'|',' '.join(f"{w.word.strip()}@{w.start:.1f}" for w in W))
