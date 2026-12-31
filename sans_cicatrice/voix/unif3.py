import torch,soundfile as sf,sys
from chatterbox.vc import ChatterboxVC
m=ChatterboxVC.from_pretrained('cpu')
for f,w,s in(('b4_5','E',3),('b4_6','E',3),('b1_5','E',3),('b1_6','E',3)): torch.manual_seed(s); y=m.generate(f'brut/{f}.wav',target_voice_path=f'vc/ref_{w}.wav'); sf.write(f'vc/{f}.wav',y[0].numpy(),m.sr); print(f,flush=True)
