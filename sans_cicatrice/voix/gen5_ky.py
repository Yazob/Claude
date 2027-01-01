# ky_gen.py fils sortie cfg temp graine voix1,voix2 "texte" ["texte2" ...]  (toutes les combinaisons en un seul lot)
import torch,time,sys,soundfile as sf,numpy as np
from moshi.models.loaders import CheckpointInfo
from moshi.models.tts import DEFAULT_DSM_TTS_REPO,TTSModel
th,out,cfg,temp,seed,vs=int(sys.argv[1]),sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),sys.argv[6].split(','); TX=sys.argv[7:]
torch.set_num_threads(th); m=TTSModel.from_checkpoint_info(CheckpointInfo.from_hf_repo(DEFAULT_DSM_TTS_REPO),n_q=32,temp=temp,device='cpu',dtype=torch.bfloat16)
J=[(v,i,t) for v in vs for i,t in enumerate(TX)]; torch.manual_seed(seed); t0=time.time()
r=m.generate([m.prepare_script([t],padding_between=1) for _,_,t in J],[m.make_condition_attributes([m.get_voice_path(v)],cfg_coef=cfg) for v,_,_ in J])
w=[]
with m.mimi.streaming(len(J)),torch.no_grad():
    for f in r.frames[m.delay_steps:]: w.append(m.mimi.decode(f[:,1:,:]).float().cpu().numpy()[:,0])
w=np.clip(np.concatenate(w,-1),-1,1); sr=m.mimi.sample_rate
for k,(v,i,_) in enumerate(J):
    e=r.end_steps[k]; y=w[k][:int((e+6)*sr/m.mimi.frame_rate)] if e else w[k]; n=f"{out}_{v.split('/')[-1][:9]}_{i}_{seed}.wav"; sf.write(n,y,sr); print(n,round(len(y)/sr,1),'s',flush=True)
print('FINI en',round(time.time()-t0),flush=True)
