import glob,torch,librosa,numpy as np,collections,sys
import torchaudio
if not hasattr(torchaudio,'list_audio_backends'): torchaudio.list_audio_backends=lambda:['soundfile']
from speechbrain.inference.speaker import EncoderClassifier
m=EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb",savedir="/tmp/claude-0/s/056476967043/scratchpad/ecapa")
E={}
for f in sorted(glob.glob(sys.argv[1])):
    y=librosa.load(f,sr=16000)[0]; y,_=librosa.effects.trim(y,top_db=35); e=m.encode_batch(torch.tensor(y)[None])[0,0].numpy(); E[f.split('/')[-1][:-4]]=e/np.linalg.norm(e)
for w in 'neiv':
    K=[k for k in E if k[0]==w]; M=np.array([[E[a]@E[b] for b in K] for a in K]); L=sorted({k[:2] for k in K})
    print('==',w)
    for i,a in enumerate(K): print(a,' '.join(f"{l}:"+','.join(f"{k[3:]}={int(100*M[i,j])}" for j,k in enumerate(K) if k[:2]==l) for l in L if l!=a[:2]))
