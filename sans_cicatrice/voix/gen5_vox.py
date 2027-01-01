import sys,time,os,torch,soundfile as sf
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:(f if f is not None else (lambda g:g))
from voxcpm import VoxCPM
torch.set_num_threads(4); m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,optimize=False); sr=m.tts_model.sample_rate
R=dict(f='fabieng-enhanced-v2',j='7142_2432_000124-0003',t='2223_1745_000009-0002',p='4937_3731_000004-0001',a='3267_1902_000075-0001',c='10177_10625_000134-0003')
E=dict(e1=('sourire gêné, ton léger, il rassure sa mère',"C'est rien, maman. Je suis tombé."),e2=('plein d\'espoir, tendre, ému',"Un jour, je serai chasseur. Et toi... t'auras plus jamais besoin de travailler. Je te le promets."),a0=('il raconte son histoire à un ami, vivant, sincère, ironique',"À Valcendre, tout le monde naît avec un pouvoir. Les plus forts deviennent chasseurs. Des héros. Presque des dieux. Et les faibles ? On les oublie."))
DD=dict(d1=('arrogant et moqueur, sourire en coin',"Alors, le cafard ? On recommence ?"),d2=('calme et cruel, il savoure',"Tu guéris de tout, c'est ça ? On va voir si tu guéris... de ça !"))
L=dict(l1=('contente de le voir, puis inquiète',"Elias ? T'es rentré tard, mon cœur. Attends... c'est quoi, ce sang ?"),l3=('elle rassure son fils avec amour, voix claire',"Elias... Ferme les yeux, mon cœur."))
for s in(1,2):
  for w,rs,T in(('E','fj',E),('D','tp',DD),('L','ac',L)):
    for r in rs:
      for k,(d,t) in T.items():
        o=f'v6/{w}{r}_{k}_{s}.wav'
        if os.path.exists(o) or os.path.exists(f'v5/vL_{r}_{k}_{s}.wav'): continue
        torch.manual_seed(s*31+1); t0=time.time(); x=m.generate(text=f"({d}){t}",reference_wav_path=f'vr/{R[r]}.wav',cfg_value=2.0,inference_timesteps=10); sf.write(o,x,sr); print(o,round(len(x)/sr,1),'en',round(time.time()-t0),flush=True)
print('TOUTFINI')
