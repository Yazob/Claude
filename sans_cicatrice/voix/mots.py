# mots et instants de chaque prise + hauteur/energie
from faster_whisper import WhisperModel
import sys,glob,librosa,numpy as np,json,os
m=WhisperModel(sys.argv[2] if len(sys.argv)>2 else 'small',device='cpu',compute_type='int8',cpu_threads=4); O='mots.json'; R=json.load(open(O)) if os.path.exists(O) else {}
for f in sorted(glob.glob(sys.argv[1])):
    n=os.path.basename(f)[:-4]
    if n in R and R[n]['m']==os.path.getmtime(f): continue
    sg,_=m.transcribe(librosa.load(f,sr=16000)[0],language='fr',word_timestamps=True,condition_on_previous_text=False,beam_size=3); w=[(x.word.strip(),round(float(x.start),2),round(float(x.end),2)) for s in sg for x in s.words]; y,sr=librosa.load(f,sr=16000); f0=librosa.yin(y,fmin=70,fmax=500,sr=sr,hop_length=320); e=librosa.feature.rms(y=y,hop_length=320)[0]; k=min(len(f0),len(e)); v=e[:k]>e.max()*.12; q=12*np.log2(f0[:k][v]/np.median(f0[:k][v])); db=20*np.log10(e[:k][v]+1e-5); R[n]=dict(m=os.path.getmtime(f),w=w,L=round(len(y)/sr,2),f0=round(float(np.median(f0[:k][v]))),vf=round(float(np.percentile(q,90)-np.percentile(q,10)),1),ve=round(float(db.std()),1)); json.dump(R,open(O,'w'),ensure_ascii=False); print(n,R[n]['L'],R[n]['f0'],'Hz var',R[n]['vf'],R[n]['ve'],' '.join(f'{a}[{b}-{c}]' for a,b,c in w),flush=True)
