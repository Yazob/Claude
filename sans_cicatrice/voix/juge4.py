# mesure des prises : texte compris, ressemblance au texte, duree, hauteur, etendue
import sys,glob,os,re,difflib,librosa,numpy as np,warnings; warnings.filterwarnings('ignore')
from faster_whisper import WhisperModel
from gen4T import T
D={t[0]:t[3] for t in T}; nz=lambda s:re.sub(r'[^\wàâéèêëîïôùûç]+',' ',s.lower()).strip()
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
for f in sorted(sys.argv[1:]):
    n=os.path.basename(f)[:-4]; y=librosa.load(f,sr=16000)[0]; s,_=m.transcribe(y,language='fr',beam_size=2); s=list(s); x=' '.join(q.text.strip() for q in s); k=n.split('_')[0]
    q=librosa.yin(y,fmin=60,fmax=420,sr=16000,hop_length=256); r=librosa.feature.rms(y=y,hop_length=256)[0]; c=min(len(q),len(r)); q=q[:c][r[:c]>r.max()*.2]
    print(f"{n:8s} {len(y)/16000:5.1f}s  F0 {np.median(q):4.0f} etendue {12*np.log2(np.percentile(q,90)/np.percentile(q,10)):4.1f}  conf {np.mean([z.avg_logprob for z in s]) if s else -9:5.2f} texte {difflib.SequenceMatcher(None,nz(D[k]),nz(x)).ratio():.2f} | {x}",flush=True)
