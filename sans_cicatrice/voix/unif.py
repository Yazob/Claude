# une seule voix par personnage : on garde le jeu (rythme, intonation) et on remplace le timbre
import soundfile as sf,librosa,numpy as np,time,sys,torch
from chatterbox.vc import ChatterboxVC
R=dict(E=['a3_2','a5_3'],D=['d1_1','d2_1'],L=['l1_1','l2_1'])
C=dict(E='a1_4 a1_1 a2_1 a2_2 a3_1 a3_3 a4_1 a4_3 a5_3 a5_2 e1_2 e1_1 e2_2 e2_1 e3_2 e3_1 e3_3 e4_2 e4_1'.split(),D='d1_1 d2_1 d2_2 d3_1 d3_2'.split(),L='l1_1 l1_3 l2_1 l2_2 l3_1 l3_2'.split())
torch.set_num_threads(4); m=ChatterboxVC.from_pretrained('cpu'); print('modele',flush=True)
for w in(sys.argv[1] if len(sys.argv)>1 else 'EDL'):
    r=[librosa.effects.trim(librosa.load(f'brut/{f}.wav',sr=24000)[0],top_db=35)[0] for f in R[w]]; sf.write(f'vc/ref_{w}.wav',np.concatenate(r)[:24000*10],24000)
    for f in C[w]: t=time.time(); torch.manual_seed(3); y=m.generate(f'brut/{f}.wav',target_voice_path=f'vc/ref_{w}.wav'); sf.write(f'vc/{f}.wav',y[0].numpy(),m.sr); print(f,round(y.shape[1]/m.sr,2),round(time.time()-t,1),'s',flush=True)
