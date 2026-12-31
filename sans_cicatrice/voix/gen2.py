import gen,torch,soundfile as sf,time
E=gen.E; A=" Voix intérieure. Articulation très nette, chaque mot bien détaché."
for n,ins,t in(('b4',E+A+" Triste, vidé, voix basse et lente, retenue.","Les médecins ont dit : « Elle ne se réveillera peut-être jamais. » La police a dit : « C'était un accident. »"),('b1',E+A+" Il raconte son histoire, posé, un peu amer.","À Valcendre, tout le monde naît avec un pouvoir. Les plus forts deviennent chasseurs.")):
    for k in(5,6): torch.manual_seed(k*101+7); t0=time.time(); w,sr=gen.m.generate_voice_design(text=t,language="French",instruct=ins); sf.write(f"brut/{n}_{k}.wav",w[0],sr); print(n,k,round(len(w[0])/sr,2),'s en',round(time.time()-t0),flush=True)
