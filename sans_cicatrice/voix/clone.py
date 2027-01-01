# meme voix et meme energie que la prise de reference, pour d'autres repliques : clone.py ref.wav "texte ref" sortie graines noms fils
import torch,soundfile as sf,time,sys,os
from qwen_tts import Qwen3TTSModel
import gen3
ref,rt,tag,seeds,want,th=sys.argv[1],sys.argv[2],sys.argv[3],[int(x) for x in sys.argv[4].split(',')],sys.argv[5].split(','),int(sys.argv[6]); torch.set_num_threads(th)
T={n:t for n,_,t in gen3.L}; T.update(e3="Non... pas elle. Pas elle ! Maman ! MAMAN !!")
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",device_map="cpu",dtype=torch.bfloat16); p=m.create_voice_clone_prompt(ref_audio=ref,ref_text=rt)
for k in seeds:
    for n in want:
        torch.manual_seed(k*131+3); t0=time.time(); w,sr=m.generate_voice_clone(text=T[n],language="French",voice_clone_prompt=p); sf.write(f"brut3/{n}_{tag}{k}.wav",w[0],sr); print(n,tag,k,round(len(w[0])/sr,2),'s en',round(time.time()-t0),flush=True)
print('FINI',flush=True)
