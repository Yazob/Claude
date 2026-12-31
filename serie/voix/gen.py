import torch,soundfile as sf,time,sys,json,random,numpy as np
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",device_map="cpu",dtype=torch.bfloat16)
N="Voix de femme très âgée, environ 75 ans, française native sans accent, grave, légèrement éraillée et chaude. Conteuse de légendes au coin du feu : intonation très expressive, mystérieuse, lente, avec de vrais silences, chaque mot pesé, tension qui monte. Qualité studio, micro proche."
E="Voix d'adolescent français de 15 ans, claire et un peu voilée, native de Paris, naturelle et cinématographique, jeu d'acteur de film d'animation. "
I="Voix de petite fille française de 8 ans, aiguë, vive et adorable, jeu d'actrice de film d'animation. "
V="Voix de géant ancien, homme à la voix extrêmement grave et profonde, caverneuse, très lente, souffle rauque, triste et menaçante à la fois, comme si la montagne parlait. Français natif."
L=[("n1",N,"Dans mon village, il y a une règle. Si l'horloge sonne treize fois... ne regarde jamais ton ombre."),
("n2",N,"Élio allumait les lanternes. Chaque soir. Et lui... il n'avait peur de rien."),
("n3",N+" Presque un murmure, comme un décompte.","Dix... Onze... Douze."),
("n4",N+" Murmure effrayé.","Et leurs ombres... se sont levées."),
("n5",N+" Très bas, bouleversée.","Il a baissé les yeux. Et il n'y avait... rien."),
("i1",I+"Elle appelle son grand frère depuis la porte, inquiète et pressée.","Élio ! Rentre ! Il est presque minuit !"),
("e1",E+"Très calme, nonchalant, petit sourire en coin.","Encore une."),
("e2",E+"Détendu, moqueur et tendre.","Douze. Tu vois ? Il se passe rien."),
("e3",E+"D'abord hésitant et inquiet, puis il crie, paniqué.","Iris ? ... Iris !"),
("e4",E+"Courageux mais la voix tremble.","T'es qui, toi ?"),
("e5",E+"Terrifié, dans un souffle, presque un murmure.","Où est... mon ombre ?"),
("v1",V,"Élio..."),("v2",V,"Tu es en retard."),("v3",V,"Regarde... à tes pieds.")]
want=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1] else None; takes=[int(x) for x in (sys.argv[2].split(',') if len(sys.argv)>2 else '1,2'.split(','))]
for k in takes:
  for n,ins,t in L:
    if want and not any(n.startswith(w) for w in want): continue
    torch.manual_seed(k*101+7); t0=time.time()
    w,sr=m.generate_voice_design(text=t,language="French",instruct=ins)
    sf.write(f"brut/{n}_{k}.wav",w[0],sr); print(n,k,round(len(w[0])/sr,2),'s en',round(time.time()-t0),flush=True)
