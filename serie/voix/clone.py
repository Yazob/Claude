# meme voix pour tout un personnage : chaque phrase est redite avec le timbre d'une prise de reference
import torch,soundfile as sf,time,sys
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",device_map="cpu",dtype=torch.bfloat16)
exec(open('lignes.py').read())
want=sys.argv[1].split(','); takes=[int(x) for x in sys.argv[2].split(',')]; P={}
for k in takes:
  for n,t in L:
    if not any(n.startswith(w) for w in want): continue
    r=R[n] if n in R else R[n[0]]
    if r not in P: P[r]=m.create_voice_clone_prompt(ref_audio='brut/'+r+'.wav',ref_text=REF[r])
    torch.manual_seed(k*53+11); t0=time.time(); w,sr=m.generate_voice_clone(text=t,language='French',voice_clone_prompt=P[r]); sf.write(f'clone/{n}_{k}.wav',w[0],sr); print(n,k,round(len(w[0])/sr,2),'s en',round(time.time()-t0),flush=True)
