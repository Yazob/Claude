# musique d'ambiance composee pour l'episode 1 (do# mineur, comme le morceau) -> son/musique.flac ; les grands coups sont laisses au morceau
import numpy as np,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100; L=121.5; N=int(L*SR); rg=np.random.default_rng(4); D=os.path.dirname(os.path.abspath(__file__)); DRY=np.zeros((N,2)); WET=np.zeros((N,2))
hz=lambda m:440*2**((m-69)/12)
def put(x,at,g=1,pan=0,wet=.4):
    i=int(at*SR); x=x[:max(0,N-i)]; s=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)*g; DRY[i:i+len(x)]+=s; WET[i:i+len(x)]+=s*wet
lp=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output='sos'),x); hp=lambda x,f:sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
def piano(m,d=3.2,v=1):
    t=np.arange(int(d*SR))/SR; f=hz(m); x=0
    for k in range(1,11):
        fk=f*k*np.sqrt(1+.0004*k*k)
        if fk<9000: x=x+sum(np.sin(2*np.pi*fk*(1+q)*t+k) for q in(-.0004,.0005))*np.exp(-t*(.9+.45*k)*(f/260)**.5)/k**(2.1-.7*v)
    x=x+lp(rg.normal(size=len(t)),900)*np.exp(-t*60)*.5; return x*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.3)*v*.22
def cordes(m,d,v=1,br=1400,at=.8):
    t=np.arange(int(d*SR))/SR; x=0
    for q in(-.006,-.0025,.002,.0055): x=x+(2*((hz(m)*(1+q)*t+.0009*np.sin(2*np.pi*5.1*t+q*900)+rg.random())%1)-1)
    return lp(x,br)*np.minimum(1,t/at)*np.minimum(1,(d-t)/min(1.2,d*.4))*v*.07
def stac(m,v=1,br=2200):
    t=np.arange(int(.30*SR))/SR; x=sum(2*((hz(m)*(1+q)*t+rg.random())%1)-1 for q in(-.005,0,.005)); return lp(x,br)*np.minimum(1,t/.006)*np.exp(-t*11)*v*.16
def tambour(v=1,f=46):
    t=np.arange(int(1.1*SR))/SR; return (np.sin(2*np.pi*(f*t+3.2*(1-np.exp(-t*26))))*np.exp(-t*4.2)+lp(rg.normal(size=len(t)),420)*np.exp(-t*22)*.5)*v*.6
def charley(v=1): t=np.arange(int(.09*SR))/SR; return hp(rg.normal(size=len(t)),6500)*np.exp(-t*60)*v*.10
B=60/86
def ostinato(a,b,v0,v1,br0=900,br1=3200,notes=(49,49,56,49,57,49,56,52),drums=True):
    k=0; t=a
    while t<b-.02:
        u=(t-a)/(b-a); v=v0+(v1-v0)*u; put(stac(notes[k%8],v*(1.25 if k%4==0 else .85),br0+(br1-br0)*u),t,1,.25*(-1)**k,.3)
        if drums and k%8 in(0,3): put(tambour(v*(1 if k%8==0 else .7)),t,1,0,.25)
        if u>.3: put(charley(v*.8),t,1,-.3)
        if u>.72: put(charley(v*.6),t+B/4,1,.3)
        t+=B/2; k+=1
    put(cordes(37,b-a,1.1*v1,500,(b-a)*.6),a); put(cordes(49,b-a,.7*v1,1000,(b-a)*.8),a)
def ballade(a,acc,mel,bar,v=1):
    for i,c in enumerate(acc):
        t=a+i*bar
        for m in c: put(cordes(m,bar+1.0,.75*v,1300,1.0),t,1,.3*(-1)**m,.5)
        put(piano(c[0]-12,bar+1.5,.7*v),t,1,-.15,.45)
        for j in range(4): put(piano(c[j%3]+12*(j==3),2.6,.42*v),t+bar*(j+.5)/4.5,1,.12*(-1)**j,.5)
    for t,m,w in mel: put(piano(m,3.4,w*v),a+t*bar,1.15,.08,.55)
# 13,3-20,5 : Elias se presente : piano discret sous le morceau ; 21,5 : apres le choc, la douleur
for t,m in((21.9,61),(22.6,64),(23.3,68)): put(piano(m,3,.6),t,1,0,.6)
put(cordes(37,3.6,1.0,600,.5),21.6); put(cordes(56,3.4,.6,1200,1.2),21.8)
ostinato(24.35,35.9,.55,1.15)                                            # les cinq : tension
for t,m in((38.0,49),(38.7,56),(39.4,61),(40.1,64),(40.8,68)): put(piano(m,3.2,.6),t,1,0,.6)
C=dict(i=(49,52,56),VI=(45,49,52),III=(52,56,59),VII=(47,51,54),iv=(42,45,49),V=(44,48,51))
b=4*B  # cuisine : 42,2-62
ballade(42.2,[C[k] for k in('III','VII','i','VI','III','VII','VI')],[(0,71,.8),(.5,68,.6),(1,66,.75),(1.5,68,.6),(2,64,.8),(2.5,68,.6),(3,69,.85),(3.5,68,.6),(4,71,.9),(4.38,73,.7),(4.75,76,.9),(5,75,.95),(5.5,71,.7),(6,73,.9),(6.5,68,.7)],b,1.05)
ostinato(62.2,70.4,.35,.95,700,2400); ostinato(70.45,78.9,1.0,1.7,2200,5200,(49,50,56,50,57,50,56,52))   # parapluie, gravite
for t,m,w in((81.8,61,.55),(83.2,60,.5),(84.7,56,.5)): put(piano(m,4.2,w),t,1,0,.9)                     # le silence : trois notes
put(cordes(37,5.2,.8,420,3.5),82.2)
ostinato(87.4,91.45,.8,1.5,1600,5200,(49,50,49,52,49,50,56,57))                                         # transformation
ballade(101.3,[C[k] for k in('i','VI','iv','V')],[(0,68,.8),(.5,64,.6),(1,61,.8),(1.5,64,.6),(2,69,.85),(2.5,66,.6),(3,68,.9),(3.5,60,.7)],2.42,1.0)   # hopital
for k,t in enumerate((111.0,112.05,113.1,114.15,115.25)):                                               # il compte
    put(tambour(.9+.15*k),t,1,0,.5); put(piano(37,3,.8),t); [put(stac(m,.5+.13*k,1400+600*k),t+j*1.05/6) for j,m in enumerate((49,49,56,49,57,56))]
    put(cordes(49+(0,3,7,8,11)[k],117.1-t,.55,1000+500*k,.4),t)
t=np.arange(int(2.6*SR))/SR; ir=np.stack([lp(rg.normal(size=len(t)),5200)*np.exp(-t*2.5) for _ in'ab'],1); ir/=np.sqrt((ir**2).sum(0)); W=np.stack([fftconvolve(WET[:,c],ir[:,c])[:N] for c in(0,1)],1)
Y=DRY+W*.9
def vol(pts): return np.interp(np.arange(N)/SR,*zip(*pts))[:,None]
Y*=vol([(0,1),(35.88,1),(35.95,0),(37.6,0),(38.0,1),(78.9,1),(78.96,0),(81.2,0),(81.6,1),(91.44,1),(91.5,0),(100.9,0),(101.3,1),(117.15,1),(117.25,0),(121.5,0)])
# tension plus forte, ballades plus douces, et la musique s'efface sous chaque replique puis remonte
Y*=10**(vol([(0,0),(24.2,0),(24.4,4),(36,4),(38,0),(42,-1),(61.9,-1),(62.3,4),(78.9,2.5),(81.5,0),(87.3,0),(87.4,3),(91.5,3),(101,-1),(110.9,-1),(111.1,1),(121.5,1)])/20)
import json; d=np.zeros(int(L*100))
for v in json.load(open(D+'/../voix/voix.json')): d[int(v['at']*100)-12:int((v['at']+v['len'])*100)+12]=1
calme=np.interp(np.arange(len(d))/100,[0,41.9,42,62,62.1,101,101.1,110.9,111],[3.5,3.5,8.5,8.5,3.5,3.5,8.5,8.5,4]); d=np.convolve(d*calme,np.hanning(31)/np.hanning(31).sum(),'same'); Y*=10**(-np.interp(np.arange(N)/SR,np.arange(len(d))/100,d)/20)[:,None]
Y=np.tanh(Y*1.1); Y*=.9/abs(Y).max(); sf.write(D+'/musique.flac',Y.astype('float32'),SR,subtype='PCM_16')
for a,b_ in((21.6,24.3),(24.4,30),(30,35.9),(42.2,62),(62.2,70.4),(70.5,78.9),(81.6,87),(87.4,91.4),(101.3,111),(111,117)): print(a,b_,'niveau',round(20*np.log10(np.sqrt((Y[int(a*SR):int(b_*SR)]**2).mean())),1))
