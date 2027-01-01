# voix v3 (VoxCPM2, gratuit) : Elias = timbre de la voix 2 du casting ; la mere et les mechants : 3 timbres crees puis gardes
# gen4.py graine1,graine2 noms|tout   (1 seul a la fois : 8 Go de memoire)
import sys,time,os,torch,soundfile as sf
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:(f if f is not None else (lambda g:g))
from voxcpm import VoxCPM
REF=dict(E='casting/voix_2.wav')
# timbre : premiere replique creee par description, puis clonee
T=[
('a2b','E','sincère, la voix se serre un peu, il appuie les derniers mots',"Mais la douleur... elle, je la sens en entier."),
('a3','E','ton sec et amer, colère contenue qui monte, naturel',"Ils sont cinq. Et ils ont compris un truc. Sur moi... ça laisse pas de cicatrice. Alors ils s'arrêtent jamais."),
('e1','E','petit rire gêné, ton léger et rassurant, il ment à sa mère',"C'est rien, maman. Je suis tombé."),
('e2','E','plein d\'espoir et de tendresse, sourire dans la voix, ému',"Un jour, je serai chasseur. Et toi... t'auras plus jamais besoin de travailler. Je te le promets."),
('e3','E','panique, désespoir, il supplie puis il hurle',"Non... pas elle. Pas elle ! Maman ! MAMAN !"),
('a4','E','au bord des larmes, la gorge serrée, puis dégoûté par le mensonge',"Les médecins ont dit : elle ne se réveillera peut-être jamais. La police a dit : c'était un accident."),
('a5','E','froid, déterminé, menaçant, voix grave et posée',"Et moi ? J'ai rien dit. J'ai juste compté."),
('e4','E','froid et menaçant, la haine monte à chaque nombre, longues pauses',"Un. Deux. Trois. Quatre. Cinq."),
('l1','L','Femme française de 40 ans, mère, voix douce et chaude, jeu de cinéma naturel, contente puis soudain inquiète',"Elias ? T'es rentré tard, mon cœur. Attends... c'est quoi, ce sang ?"),
('l2','L','émue aux larmes, pleine d\'amour',"Reste en vie, Elias. C'est tout ce que je te demande."),
('l3','L','elle a peur, voix tremblante, elle rassure son fils avec amour',"Elias... Ferme les yeux, mon cœur."),
('d1','D','arrogant et moqueur, sourire en coin, il prend son temps, méchant de film',"Alors, le cafard ? On recommence ?"),
('d2','D','calme et cruel, il savoure, puis lâche la fin comme un coup',"Tu guéris de tout, c'est ça ? On va voir si tu guéris... de ça !"),
('d3','D','terrifié, la voix qui tremble, souffle court',"C'est... c'est quoi, ce truc ?!"),
('m1','M','Jeune homme français de 21 ans, colosse, voix très grave et rauque, brute qui rigole, jeu de cinéma naturel',"Vas-y, lâche-toi ! De toute façon, demain il a plus rien ! Ha ha ha !"),
]
if __name__=='__main__':
    seeds=[int(x) for x in sys.argv[1].split(',')]; want=sys.argv[2].split(','); torch.set_num_threads(4)
    m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,optimize=False); sr=m.tts_model.sample_rate
    for s in seeds:
        for n,w,d,t in T:
            if (want!=['tout'] and n not in want) or os.path.exists(f'brut4/{n}_{s}.wav'): continue
            ref=REF.get(w) or (f'brut4/ref_{w}.wav' if os.path.exists(f'brut4/ref_{w}.wav') else None)
            torch.manual_seed(s*97+5); t0=time.time(); x=m.generate(text=f"({d}){t}",reference_wav_path=ref,cfg_value=2.0,inference_timesteps=10); sf.write(f'brut4/{n}_{s}.wav',x,sr); print(n,s,round(len(x)/sr,2),'s en',round(time.time()-t0),'ref' if ref else 'creation',flush=True)
    print('FINI',flush=True)
