# cale le morceau du skill sur l'episode (montees et chutes sur les grands coups) -> son/morceau_cale.wav (jamais publie, le morceau ne nous appartient pas)
import numpy as np,soundfile as sf,librosa,os
D=os.path.dirname(os.path.abspath(__file__)); SR=44100; y=librosa.load(D+'/../../reel/music/aura-eyes.mp3',sr=SR,mono=False)[0]; L=121.5; O=np.zeros((2,int(L*SR)))
# (debut film, fin film, seconde du morceau, niveau dB, fondu entree, fondu sortie)
for a,b,s,db,fi,fo in((0,21.46,2.79,0,.005,.02),          # la chute du morceau tombe a 1,43 puis sur la bete a 8,55
  (31.73,35.95+3.9,0.0,0,.8,.5),                          # montee, chute sur l'os a 35,95
  (75.9,78.93,7.95,1.5,.5,.004),                          # montee, puis silence net sur la bete
  (87.38,101.4,7.22,1,.02,1.6),                           # transformation : chute a 91,5
  (111.0,121.5,29.94-6.25,1,.3,.02)):                     # il compte : chute sur le titre a 117,25
    i,n=int(a*SR),int((b-a)*SR); x=y[:,int(s*SR):int(s*SR)+n].copy(); n=x.shape[1]; e=np.ones(n); f=int(fi*SR); g=int(fo*SR); e[:f]*=np.linspace(0,1,f); e[-g:]*=np.linspace(1,0,g); O[:,i:i+n]+=x*e*10**(db/20)
sf.write(D+'/morceau_cale.wav',(O*.8).T.astype('float32'),SR,subtype='PCM_16')
