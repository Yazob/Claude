# sons fabriques pour « Sans cicatrice » : pluie, ville, gravite, os, transformation, rugissement, moniteur, sirenes, nappes tendres
import numpy as np,soundfile as sf,os,sys
from scipy.signal import fftconvolve,butter,sosfilt
S=48000; D=os.path.dirname(os.path.abspath(__file__)); R=np.random.RandomState(11); pi=np.pi; sin=np.sin; exp=np.exp
def t(d): return np.arange(int(S*d))/S
def fl(x,a,b=None,k='band',o=2): return sosfilt(butter(o,[a,b] if k=='band' else a,k,fs=S,output='sos'),x)
def no(d): return R.randn(int(S*d))
def rev(d,dc,lp=5000,st=7): r=np.random.RandomState(st); n=r.randn(2,int(S*d))*exp(-t(d)*dc); n[:, :int(.012*S)]=0; n=fl(n,lp,k='low'); return n/np.sqrt((n**2).sum(1,keepdims=True))
def wet(x,d=3,dc=1.8,k=.4,lp=5000):
    if x.ndim==1: x=np.stack([x,x],1)
    r=rev(d,dc,lp); return np.stack([np.concatenate([x[:,i],np.zeros(int(S*d)-1)])+k*fftconvolve(x[:,i],r[i]) for i in(0,1)],1)
def save(n,x,pk=.9): x=np.stack([x,x],1) if x.ndim==1 else x; x=x/np.abs(x).max()*pk; e=int(.04*S); x=x.copy(); x[-e:]*=np.linspace(1,0,e)[:,None]; sf.write(f'{D}/{n}.wav',x.astype('f4'),S); print(n,round(len(x)/S,1),'s')
def nz(x): return x/np.abs(x).max()
def add(y,x,at,g=1): i=int(at*S); k=min(len(x),len(y)-i); y[i:i+k]+=x[:k]*g
def clac(f=900,dc=60,sub=1): T=t(.45); return nz(fl(R.randn(len(T)),f*.6,f*2.6)*exp(-T*dc)+.5*fl(R.randn(len(T)),3000,9000)*exp(-T*170))+sub*.5*sin(2*pi*(70*T+60*(1-exp(-T*40))/40))*exp(-T*16)
def os_(n=5,d=.5):   # craquement d'os : rafale irreguliere + torsion
    y=np.zeros(int(S*(d+.5))); q=0
    for i in range(n): add(y,clac(500+R.rand()*1500,45+R.rand()*70,.8*(i==n-1)),q,.4+.6*R.rand() if i<n-1 else 1.2); q+=d/n*(.4+1.1*R.rand())
    T=t(d+.5); tw=fl(R.randn(len(T)),180,700)*np.clip(sin(2*pi*38*T*(1+.6*T)),0,1)**4*exp(-((T-d*.5)/(d*.4))**2); return np.tanh(1.4*(y+.9*nz(tw)*.6))
def pad(fs,d,a=1.2,b=2,vib=.3,br=1):
    T=t(d); y=np.zeros((len(T),2))
    for f in fs:
        for k in range(6):
            p=R.rand(); w=2*pi*f*(1+.0045*(R.rand()-.5))*T+vib*sin(2*pi*(4.2+R.rand())*T+R.rand()*6); v=sum(sin(h*w+R.rand()*6)/h**(1.7/br) for h in(1,2,3,4)); y[:,0]+=v*(1-p)/(f/200)**.4; y[:,1]+=v*p/(f/200)**.4
    return y*(np.minimum(1,T/a)*np.minimum(1,(d-T)/b))[:,None]
def piano(f,d=3.5,v=1):
    T=t(d); y=0
    for h,a in((1,1),(2,.42),(3,.20),(4,.12),(5,.06),(6,.04)): y=y+a*sin(2*pi*f*h*(1+.00035*h*h)*T)*exp(-T*(1.0+.55*h)*(f/330)**.5)
    return (y+.12*fl(R.randn(len(T)),300,1600)*exp(-T*60))*np.minimum(1,T/.004)*v
hz=lambda m:440*2**((m-69)/12)
def melodie(L,d,bpm=66):   # (temps, note midi, force)
    y=np.zeros(int(S*d)); b=60/bpm
    for a,m,v in L: add(y,piano(hz(m),4,v),a*b)
    return fl(y,3600,k='low')
def main(w):
    if 'pluie' in w:
        d=24; y=np.stack([fl(no(d),900,9000)*.5+fl(no(d),200,900)*.25 for _ in(0,1)],1)/3
        for i in range(2200): f=1200+R.rand()**2*5200; T=t(.03); k=sin(2*pi*f*T)*exp(-T*(180+R.rand()*300))*R.rand()**2*.55; p=R.rand(); at=int(R.rand()*(d-.1)*S); y[at:at+len(k),0]+=k*(1-p); y[at:at+len(k),1]+=k*p
        save('pluie',y,.7)
        d=14; y=np.stack([fl(no(d),120,1200)*.7+fl(no(d),1200,2600)*.08 for _ in(0,1)],1); save('pluie_vitre',y,.6)
    if 'ville' in w:
        d=22; T=t(d); y=np.stack([fl(no(d),50,320)*(.7+.3*sin(.7*T+q))+.10*fl(no(d),400,1500) for q in(0,2)],1)
        for k in range(5): f=310+60*R.rand(); at=2+k*4+R.rand(); q=t(.7); add(y[:,k%2],(sin(2*pi*f*q)+.7*sin(2*pi*f*1.26*q))*np.minimum(1,q/.03)*np.minimum(1,(.7-q)/.1)*.05,at)
        save('ville',wet(y,2,2,.5,2500),.6); d=9; T=t(d); f=620+260*sin(2*pi*.42*T-1.2); y=nz(sin(2*pi*np.cumsum(f)/S))*.6+.3*sin(4*pi*np.cumsum(f)/S); save('sirene',wet(fl(y,1500,k='low')*np.minimum(1,T/2)*np.minimum(1,(d-T)/3),4,1.1,1.3,1800),.5)
    if 'gravite' in w:   # pouvoir de Dorian : grave qui respire + verre qui chante, a l'envers
        d=7.5; T=t(d); a=np.minimum(1,T/.5)*np.minimum(1,(d-T)/.6); y=.9*sin(2*pi*43*T+2.5*sin(2*pi*3.1*T))+.55*sin(2*pi*64.5*T+1.5*sin(2*pi*2.3*T))+.35*fl(no(d),90,260)
        g=sum(sin(2*pi*f*T+1.2*sin(2*pi*(5+i)*T))*(.5+.5*sin(2*pi*(.5+.23*i)*T+i))**2 for i,f in enumerate((587,739.99,880,1174.7,1479.98,2217)))*.10; e=fl(no(d),2500,7000)*np.clip(sin(2*pi*31*T),0,1)**8*(R.rand(len(T))>.2)*.12; save('gravite',wet((np.tanh(1.5*y)*.8+g+e)*a,3,1.6,.7),.85)
        d=1.6; T=t(d); u=T/d; save('gravite_prise',wet(np.tanh(2*sin(2*pi*(40*T+150*(1-u)**2*T*.4)))*np.minimum(1,T/.02)*exp(-T*1.6)+.5*fl(no(d),500,4000)*exp(-T*7)+.25*sum(sin(2*pi*f*T) for f in(587,880,1174))*exp(-T*2.5),3,1.6,.7),.95)
        d=1.5; T=t(d); u=T/d; x=fl(no(d),200,6000)*u**3+.8*sin(2*pi*(60+500*u*u)*T)*u**2.5; save('aspire',wet(x,.5,6,.2),.85)
    if 'os' in w:
        for i in range(5): save(f'os{i}',wet(os_(3+i,.22+.13*i),1.6,3.2,.35,4500),.95)
        save('os_casse',wet(np.concatenate([1.4*clac(700,38,1.6),np.zeros(S//3)])+np.concatenate([np.zeros(int(.045*S)),clac(1500,60,0),np.zeros(S//3-int(.045*S))])*.8,2.2,2.2,.5,5000),1)
    if 'guerison' in w:   # la chair se recoud : fils tires + grains chauds
        d=2.6; T=t(d); y=.35*fl(no(d),2200,7500)*np.clip(sin(2*pi*(9+7*T)*T),0,1)**3+.25*sum(sin(2*pi*f*(1+.02*T)*T)*(.5+.5*sin(2*pi*(3+i)*T))**3 for i,f in enumerate((440,554,659,880,1318)))*.5+.35*fl(no(d),90,300); save('guerison',wet(y*np.minimum(1,T/.3)*np.minimum(1,(d-T)/.8),2.5,2,.7),.7)
    if 'transfo' in w:   # 4,1 s de montee : coeur, choeur qui se tord, grondement, os de plus en plus vite ; le coup est a 4.10
        d=4.1; T=t(d); u=T/d; y=np.zeros((len(T),2)); g=np.tanh(3*(sin(2*pi*(36+30*u)*T+3*u*sin(2*pi*(11+9*u)*T))+.6*fl(no(d),60,240)))*(.25+.75*u); y+=g[:,None]*.55
        c=pad([110,130.81,164.81,207.65],d,.8,.05,.5,1.4); sh=np.interp(np.cumsum(1+.5*u**3)/S,T,np.arange(len(T)),right=len(T)-1).astype(int); y+=nz(c[sh])*(.18+.6*u**2)[:,None]; y+=(nz(fl(no(d),600,8000)*u**4)*.6)[:,None]
        q=.35
        while q<3.95: k=os_(3+int(3*R.rand()),.12+.1*R.rand()); p=R.rand()*.6+.2; add(y[:,0],k,q,.55*(1-p)+.2); add(y[:,1],k,q,.55*p+.2); q+=.46*(1-.72*q/4.1)
        save('transfo',y,.95)
    if 'rugit' in w:   # cri de bete : gorge (scie saturee) a travers des formants qui bougent + une voix d'enfant dedans
        for nme,d,f0 in(('rugit',2.6,96),('bete',3.0,58)):
            T=t(d); u=T/d; f=f0*(1+.55*sin(pi*np.clip(u*1.15,0,1))**.7-.3*u)*(1+.03*fl(no(d),30,k='low')*8); ph=2*pi*np.cumsum(f)/S; s=((ph/(2*pi))%1*2-1)+.8*((ph*.503/(2*pi))%1*2-1)+.7*no(d)*(.4+.6*np.clip(sin(ph*.5),0,1)); y=0
            for a,b,g in((420,900,1),(1000,1700,.8),(2300,3400,.45),(70,240,.9)): y=y+g*nz(fl(s,a,b))
            y=np.tanh(3.2*y*np.minimum(1,T/.09)*np.clip((1-u)/.35,0,1)**.8)
            if nme=='rugit': y=y+.35*nz(fl(sin(ph*4+1.5*sin(2*pi*7*T))+.5*sin(ph*8),500,4000))*np.minimum(1,T/.09)*np.clip((1-u)/.5,0,1)
            save(nme,wet(y,3.5,1.3,.8,4200),.95)
    if 'choc' in w:   # onde de choc geante
        d=5; T=t(d); y=1.3*np.tanh(2.2*sin(2*pi*(26*T+95*(1-exp(-T*9))/9))*exp(-T*.95))+np.tanh(4*fl(no(d),40,900)*exp(-T*1.9))*.7+fl(no(d),1500,9000)*exp(-T*7)*.8+.5*fl(no(d),200,2500)*exp(-((T-.55)/.35)**2); save('choc',wet(y,5,.8,.7,4000),1)
    if 'moniteur' in w:
        T=t(.16); save('bip',wet(sin(2*pi*988*T)*np.minimum(1,T/.004)*np.minimum(1,(.16-T)/.02),1.2,4,.25,6000),.6); d=9; T=t(d); y=sum(sin(2*pi*f*T)*a for f,a in((50,.6),(100,.8),(200,.25),(400,.06)))+.5*fl(no(d),100,500); save('neon',np.stack([y,y],1)*np.minimum(1,np.minimum(T,d-T))[:,None],.4)
    if 'sifflet' in w: d=7; T=t(d); save('acouphene',(sin(2*pi*5200*T)*.5+sin(2*pi*5211*T)*.4+.15*sin(2*pi*7830*T))*np.minimum(1,T/.05)*exp(-T*.55),.30); d=.5; T=t(d); save('parapluie',wet(fl(no(d),300,3500)*np.minimum(1,T/.05)*exp(-T*13)+1.2*clac(400,30,.6)[:0].sum()+np.pad(clac(350,40,.5),(int(.05*S),0))[:len(T)],.8,5,.3),.8); T=t(.3); save('orange',wet(sin(2*pi*(95*T+70*(1-exp(-T*30))/30))*exp(-T*22)+.25*fl(no(.3),300,1200)*exp(-T*50),.8,5,.25),.8)
    if 'tendre' in w:   # cuisine : piano doux + nappe (la mineur -> fa -> do -> sol), 19 s
        b=[(0,45,.5),(0,69,.8),(1,72,.6),(2,76,.75),(3,74,.5),(4,41,.5),(4,72,.75),(5,69,.55),(6,77,.7),(7,76,.5),(8,48,.5),(8,76,.8),(9,79,.6),(10,84,.75),(11,83,.5),(12,43,.5),(12,79,.8),(13,74,.55),(14,83,.6),(15,79,.5),(16,41,.55),(16,81,.8),(17,77,.6),(18,84,.8),(19,81,.6),(20,45,.5),(20,76,.8),(20.5,72,.5),(21,69,.6)]; d=24; y=wet(melodie(b,d),3,1.5,.55,3800)[:int(d*S)]; P=np.zeros_like(y); q=4*60/66
        for i,c in enumerate(([57,60,64],[53,57,60],[55,60,64],[55,59,62],[53,57,60],[57,60,64])): k=pad([hz(m) for m in c],q+1.6,1.3,1.5,.25); a=int(i*q*S); k=k[:max(0,len(P)-a)]; P[a:a+len(k)]+=nz(k)
        save('tendre',nz(y)+.26*fl(P.T,1800,k='low').T,.8)
    if 'deuil' in w:   # silence puis hopital : nappe seule, tres basse, une note de piano
        d=16; y=nz(pad([hz(m) for m in(45,52,57,60)],d,3,5,.3))*.45; m=np.zeros(len(y)); [add(m,piano(hz(n),4,v),a) for a,n,v in((1,69,.6),(3.4,68,.5),(5.8,64,.6),(8.4,60,.5),(11,57,.6))]; save('deuil',wet(y+.7*fl(m,2500,k='low')[:,None],4,1,.7,3200),.7)
        d=8; save('fracture',wet(nz(pad([hz(m) for m in(38,45,50,53,57,62)],d,1.5,3,.4,1.2)),5,.8,1,4200),.7)
    if 'compte' in w: d=2.2; T=t(d); y=sum(a*sin(2*pi*f*T+i)*exp(-T*k) for i,(f,a,k) in enumerate(((61,1.3,1.6),(122,.6,2),(311,.35,3),(507,.3,3.5),(893,.22,5),(1377,.15,7),(2210,.1,9))))+.8*clac(500,30,1)[:1].sum()+np.pad(clac(600,35,1.2),(0,len(T)-int(.45*S))); save('compte',wet(np.tanh(1.5*y),4,1.1,.8,3600),.98)
if __name__=='__main__': main(sys.argv[1].split(','))
