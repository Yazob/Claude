# controle homme / femme / age de chaque replique : a passer AVANT de montrer quoi que ce soit
import sys,os,torch,librosa,numpy as np,warnings; warnings.filterwarnings('ignore')
import torch.nn as nn
from transformers import Wav2Vec2Model,Wav2Vec2PreTrainedModel,Wav2Vec2FeatureExtractor
class H(nn.Module):
    def __init__(s,c,n): super().__init__(); s.dense=nn.Linear(c.hidden_size,c.hidden_size); s.dropout=nn.Dropout(0); s.out_proj=nn.Linear(c.hidden_size,n)
    def forward(s,x): return s.out_proj(torch.tanh(s.dense(x)))
class M(Wav2Vec2PreTrainedModel):
    _tied_weights_keys={}; all_tied_weights_keys={}
    def __init__(s,c): super().__init__(c); s.wav2vec2=Wav2Vec2Model(c); s.age=H(c,1); s.gender=H(c,3); s.init_weights()
    def forward(s,x): h=s.wav2vec2(x)[0].mean(1); return s.age(h),torch.softmax(s.gender(h),1)
n='audeering/wav2vec2-large-robust-24-ft-age-gender'; m=M.from_pretrained(n).eval(); torch.set_num_threads(2)
for f in sys.argv[1:]:
    y=librosa.load(f,sr=16000)[0]; y=(y-y.mean())/(y.std()+1e-7)
    with torch.no_grad(): a,g=m(torch.tensor(y)[None].float())
    print(f"{os.path.basename(f):16s} age {float(a[0,0])*100:3.0f}  femme {g[0,0]:.2f} homme {g[0,1]:.2f} enfant {g[0,2]:.2f}",flush=True)
