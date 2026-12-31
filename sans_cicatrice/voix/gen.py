import torch,soundfile as sf,time,sys
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",device_map="cpu",dtype=torch.bfloat16)
Q=" Français natif de France, sans accent. Doublage professionnel de film d'animation, vrai jeu d'acteur, souffle et respirations naturels, débit vivant, micro proche, qualité studio."
E="Voix de garçon de 17 ans, jeune homme à la voix légèrement grave, voilée, fragile et sincère."+Q
L_="Voix de femme de 38 ans, mère, douce, chaude, un peu fatiguée."+Q
D="Voix de jeune homme de 18 ans, belle voix grave, lisse et froide, fils de riche, arrogant et cruel, toujours calme."+Q
M="Voix de jeune homme de 18 ans, puissante, rauque et moqueuse, brute épaisse."+Q
L=[
('a1',E+" Il raconte son histoire en voix intérieure : désabusé, amer, intime. Il commence posément, monte avec une pointe d'admiration sur les héros, puis retombe, blessé, presque dans un murmure.","À Valcendre, tout le monde naît avec un pouvoir. Les plus forts deviennent chasseurs. Des héros. Presque des dieux. Et les faibles ? Les faibles... on les oublie."),
('a2',E+" Voix intérieure, autodérision amère, petit rire triste sans joie, puis la gorge se serre.","Moi, c'est Elias. Et mon pouvoir à moi... il est nul. Je guéris. C'est tout. Mais la douleur... elle, je la sens en entier."),
('a3',E+" Voix intérieure, colère froide et rentrée, dents serrées, la tension monte.","Ils sont cinq. Et ils ont compris un truc. Sur moi... ça laisse pas de cicatrice. Alors ils s'arrêtent jamais."),
('a4',E+" Voix intérieure, vide, brisé, il a pleuré, chaque phrase tombe lentement, presque sans voix.","Les médecins ont dit : elle ne se réveillera peut-être jamais. La police a dit : c'était un accident."),
('a5',E+" Voix intérieure, très bas, très lent, une haine froide et calme s'installe, effrayant.","Et moi... j'ai rien dit. J'ai juste compté."),
('e1',E+" Il ment à sa mère, gêné, petit sourire forcé, voix douce et pressée de rassurer.","C'est rien, maman. Je suis tombé."),
('e2',E+" Il parle à sa mère avec tendresse, plein d'espoir, les yeux qui brillent, ému, il fait une promesse.","Un jour, je serai chasseur. Et toi... t'auras plus jamais besoin de travailler. Je te le promets."),
('e3',E+" Terrorisé. Il supplie d'abord, la voix cassée, puis il hurle de toutes ses forces, déchirant.","Non... pas elle. Pas elle ! Maman ! MAMAN !!"),
('e4',E+" Il compte dans un murmure glacial, très lent, long silence entre chaque nombre, voix grave et dangereuse, comme une condamnation.","Un... Deux... Trois... Quatre... Cinq."),
('l1',L_+" Tendre et soulagée en l'accueillant, puis elle remarque quelque chose et s'inquiète d'un coup.","Elias ? T'es rentré tard, mon cœur... Attends. C'est quoi, ce sang ?"),
('l2',L_+" Très émue, au bord des larmes, sourire dans la voix, presque un murmure plein d'amour.","Reste en vie, Elias. C'est tout ce que je te demande."),
('l3',L_+" Elle sait qu'elle va mourir mais reste calme pour protéger son fils : murmure tremblant, infiniment tendre.","Elias... Ferme les yeux, mon cœur."),
('d1',D+" Amusé, traînant, sourire cruel, il savoure.","Alors, le cafard ? On recommence ?"),
('d2',D+" Très lent, très calme, menace glaçante, il savoure chaque mot, long silence avant la fin.","Tu guéris de tout, c'est ça ? On va voir si tu guéris... de ça."),
('d3',D+" Pour la première fois de sa vie il a peur : souffle court, il bafouille, voix qui déraille, panique.","C'est... c'est quoi, ce truc ?!"),
('m1',M+" Il crie en riant, excité comme à un match, rire gras.","Vas-y, lâche-toi ! De toute façon, demain il a plus rien ! Ha ha ha !"),
]
if __name__=='__main__':
  want=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1] else None
  for k in [int(x) for x in sys.argv[2].split(',')]:
    for n,ins,t in L:
      if want and not any(n.startswith(w) for w in want): continue
      torch.manual_seed(k*101+7); t0=time.time(); w,sr=m.generate_voice_design(text=t,language="French",instruct=ins); sf.write(f"brut/{n}_{k}.wav",w[0],sr); print(n,k,round(len(w[0])/sr,2),'s en',round(time.time()-t0),flush=True)
