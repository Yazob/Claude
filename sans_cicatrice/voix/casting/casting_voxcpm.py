import sys,time,torch,soundfile as sf
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:(f if f is not None else (lambda g:g))
from voxcpm import VoxCPM
torch.set_num_threads(2); m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,optimize=False); sr=m.tts_model.sample_rate; k0,k1=map(int,sys.argv[1:3])
T="À Valcendre, tout le monde naît avec un pouvoir. Les plus forts deviennent chasseurs. Des héros. Presque des dieux. Et les faibles ? Les faibles... on les oublie. Moi, c'est Elias. Et mon pouvoir à moi... il est nul. Je guéris. C'est tout."
D=["Jeune homme français de 18 ans, voix naturelle et un peu grave, il raconte son histoire à un ami, ton sec, ironique et sincère, comme un narrateur de série",
"Jeune homme français de 20 ans, narrateur de série animée, voix chaude et expressive, rythme vivant, il captive son public, pauses dramatiques",
"Jeune Français, voix légèrement cassée, décontracté, humour noir, intonation très naturelle de conversation",
"Adolescent français de 17 ans, voix claire et sensible, il se confie, émotion à fleur de peau, rythme naturel",
"Young French male narrator of a viral animated story, natural conversational delivery, deadpan humor, punchy short sentences, rich intonation",
"Comédien français de doublage, jeune premier, voix posée et magnétique, jeu naturel de cinéma, émotion contenue"]
for i in range(k0,k1):
    for s in(1,2): t=time.time(); torch.manual_seed(s*17+i); w=m.generate(text=f"({D[i]}){T}",cfg_value=2.0,inference_timesteps=10); sf.write(f'cast/v{i}_{s}.wav',w,sr); print(i,s,round(len(w)/sr,1),'s en',round(time.time()-t),flush=True)
print('FINI')
