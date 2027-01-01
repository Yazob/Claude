import sys,glob,os,json,librosa,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
for f in sorted(glob.glob('choix3/*.wav')):
    y=librosa.load(f,sr=16000)[0]; r=librosa.feature.rms(y=y,frame_length=480,hop_length=160)[0]; on=r>max(r.max()*.035,1e-4); z=[];a=None
    for i,o in enumerate(list(on)+[False]*9):
        if o: a=i if a is None else a; last=i
        elif a is not None and i-last>7: z.append((round(a/100,2),round((last+1)/100,2))); a=None
    s,_=m.transcribe(y,language='fr',beam_size=3,word_timestamps=True); print(os.path.basename(f)[:-4],round(len(y)/16000,2),'ZONES',z); print('    ',' '.join(f"{w.word.strip()}[{w.start:.2f}-{w.end:.2f}]" for q in s for w in q.words),flush=True)
