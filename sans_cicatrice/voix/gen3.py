# direction d'acteur "doublage de cinema" : voix pleine et projetee, emotions franches, aucun chuchotement
import torch,soundfile as sf,time,sys,os
from qwen_tts import Qwen3TTSModel
Q=" Français natif de France, sans accent. Acteur de doublage de cinéma, jeu intense et habité. Voix pleine et timbrée, posée dans la poitrine, bien audible, ni chuchotée ni criée. Émotion forte et sincère, intonation très expressive, débit vivant. Qualité studio."
E="Voix grave et chaude de jeune homme de 19 ans, légèrement éraillée, intense."+Q
L_="Voix grave et chaude de femme de 40 ans, mère, très expressive."+Q
D="Voix grave et puissante d'homme de 20 ans, arrogant, théâtral, cruel, il se délecte."+Q
L=[
('a1',E+" Il raconte avec passion, habité par son histoire. La voix gagne en force et en admiration en parlant des héros, puis retombe, amère et en colère contre l'injustice.","À Valcendre, tout le monde naît avec un pouvoir. Les plus forts deviennent chasseurs. Des héros... Presque des dieux ! Et les faibles ? Les faibles, on les oublie."),
('a2',E+" Il se présente avec assurance, puis s'énerve contre lui-même, frustré, il crache le mot « nul » avec dégoût. Ensuite la douleur monte, la voix se serre et tremble d'émotion.","Moi, c'est Elias. Et mon pouvoir à moi... il est nul ! Je guéris. C'est tout. Mais la douleur... elle, je la sens en entier !"),
('a3',E+" En colère, révolté, la tension monte à chaque phrase, il finit avec rage.","Ils sont cinq. Et ils ont compris un truc. Sur moi... ça laisse pas de cicatrice. Alors ils s'arrêtent jamais !"),
('a4',E+" Il pleure, la voix cassée par les sanglots, bouleversé, puis révolté et dégoûté par le mensonge.","Les médecins ont dit : elle ne se réveillera peut-être jamais. La police a dit : c'était un accident !"),
('a5',E+" Les larmes sont finies. Rage contenue, voix grave, ferme, menaçante, il appuie chaque mot.","Et moi ? J'ai rien dit. J'ai juste compté."),
('e1',E+" Il ment à sa mère, petit rire gêné, ton faussement joyeux et rassurant.","C'est rien, maman. Je suis tombé."),
('e2',E+" Plein d'espoir et de tendresse, ému, il promet avec tout son cœur.","Un jour, je serai chasseur. Et toi... t'auras plus jamais besoin de travailler. Je te le promets."),
('e4',E+" Il compte ses ennemis avec une haine qui grandit à chaque nombre, voix grave et menaçante, le dernier est craché avec rage.","Un. Deux. Trois. Quatre. Cinq !"),
('l1',L_+" Joyeuse et soulagée de le voir, puis elle voit le sang et s'affole.","Elias ? T'es rentré tard, mon cœur ! Attends... C'est quoi, ce sang ?"),
('l2',L_+" Bouleversée, elle pleure en souriant, pleine d'amour, la voix tremble.","Reste en vie, Elias. C'est tout ce que je te demande."),
('l3',L_+" Elle pleure, elle a peur mais veut rassurer son fils, voix tremblante, pleine d'amour.","Elias... Ferme les yeux, mon cœur."),
('d1',D+" Moqueur, rieur, il se régale.","Alors, le cafard ? On recommence ?"),
('d2',D+" Menaçant, il monte en puissance, et lâche la fin comme un coup.","Tu guéris de tout, c'est ça ? On va voir si tu guéris... de ça !"),
('d3',D+" Pris de panique, terrifié, il bégaie.","C'est... C'est quoi, ce truc ?!"),
]
if __name__=='__main__':   # gen3.py noms graines fils
    want,seeds,th=sys.argv[1].split(','),[int(x) for x in sys.argv[2].split(',')],int(sys.argv[3]); torch.set_num_threads(th)
    m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",device_map="cpu",dtype=torch.bfloat16)
    for k in seeds:
        for n,ins,t in L:
            if n not in want or os.path.exists(f"brut3/{n}_{k}.wav"): continue
            torch.manual_seed(k*131+3); t0=time.time(); w,sr=m.generate_voice_design(text=t,language="French",instruct=ins); sf.write(f"brut3/{n}_{k}.wav",w[0],sr); print(n,k,round(len(w[0])/sr,2),'s en',round(time.time()-t0),flush=True)
    print('FINI',flush=True)
