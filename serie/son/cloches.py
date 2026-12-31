# sons fabriques pour la serie : cloche, 13e coup, tic-tac geant, souffle du geant, pas des ombres
import numpy as np,soundfile as sf,os
from scipy.signal import fftconvolve,butter,sosfilt
S=48000; D=os.path.dirname(os.path.abspath(__file__)); R=np.random.RandomState(3)
def t(d): return np.arange(int(S*d))/S
def rev(d,dc,lp=5000,st=7):
    r=np.random.RandomState(st); n=r.randn(2,int(S*d))*np.exp(-t(d)*dc); n[:, :int(.012*S)]=0; n=sosfilt(butter(2,lp,'low',fs=S,output='sos'),n); return n/np.sqrt((n**2).sum(1,keepdims=True))
def wet(x,d=4,dc=1.6,k=.5,lp=5000): r=rev(d,dc,lp); return np.stack([np.concatenate([x,np.zeros(int(S*d)-1)])+k*fftconvolve(x,r[i]) for i in(0,1)],1)
def save(n,x,pk=.9): x=x/np.abs(x).max()*pk; e=int(.05*S); x[-e:]*=np.linspace(1,0,e)[:,None]; sf.write(f'{D}/{n}.wav',x,S); print(n,round(len(x)/S,1),'s')
def bell(f,d,sp=1,br=1):
    x=0; T=t(d)
    for r,a,dc in((.5,.55,.35),(1,.9,.55),(1.19,.75,.8),(1.5,.35,1.1),(2.0,1.0,1.0),(2.51,.38,1.9),(2.67,.32,2.1),(3.01,.42,2.4),(4.17,.30*br,3.4),(5.43,.22*br,4.8),(6.8,.15*br,6.5),(8.2,.1*br,9)):
        for det in(-.0007,.0009): x=x+a*.5*np.exp(-T*dc*sp)*np.sin(2*np.pi*f*r*(1+det)*T+R.rand()*6)
    n=sosfilt(butter(2,[700,5200],'band',fs=S,output='sos'),R.randn(len(T)))*np.exp(-T*70)*.9; th=np.sin(2*np.pi*(55*T+30*(1-np.exp(-T*20))/20))*np.exp(-T*9)*1.1; return (x+n+th)*np.minimum(1,T/.002)
if __name__=='__main__':
    save('dong',wet(bell(116,5),4,1.5,.45))
    b=bell(77,8,.55,.8)+.8*bell(58.2,8,.45,.5)+.35*bell(81.6,8,.6); b=np.tanh(b*1.1); T=t(8); sub=np.sin(2*np.pi*(34*T+26*(1-np.exp(-T*7))/7))*np.exp(-T*1.1)*1.6; save('dong13',wet(b+sub,6,.8,.8,3800),.98)
    # la 13e a l'envers : aspiration avant le coup
    r=wet(bell(116,3),2,2,.5)[::-1]; r=r[-int(1.15*S):]; r*=np.linspace(0,1,len(r))[:,None]**2.2; save('aspire',r,.8)
    # tic tac
    def tick(f): T=t(.25); return (np.sin(2*np.pi*f*T)*np.exp(-T*55)+.6*np.sin(2*np.pi*f*2.71*T)*np.exp(-T*90)+.5*R.randn(len(T))*np.exp(-T*260))
    save('tic',wet(tick(980),1.2,5,.30,7000)); save('tac',wet(tick(760),1.2,5,.30,7000)); save('tic_geant',wet(tick(190)+.8*np.pad(tick(95),(0,0)),2.5,2,.55,3000))
    # souffle grave du geant
    T=t(3.6); n=sosfilt(butter(2,[60,420],'band',fs=S,output='sos'),R.randn(len(T))); e=np.sin(np.pi*np.clip(T/3.6,0,1))**1.6; g=np.sin(2*np.pi*41*T+2*np.sin(2*np.pi*5.5*T))*.35; save('souffle',wet((n/np.abs(n).max()+g)*e,3,1.6,.6,1500),.85)
    # murmures d'ombres : bruit filtre qui ondule
    T=t(5); x=0
    for i in range(7): f=300+R.rand()*1500; b=sosfilt(butter(2,[f,f*1.25],'band',fs=S,output='sos'),R.randn(len(T))); m=np.clip(np.sin(2*np.pi*(2.5+R.rand()*3)*T+R.rand()*6)+.2*np.sin(2*np.pi*9*T+i),0,1)**1.5; x=x+b/np.abs(b).max()*m
    save('murmures',wet(x*np.sin(np.pi*T/5)**.7,3,1.6,.9,4000),.6)
    # choeur glace : nappe tenue
    T=t(7); x=0
    for f in(146.8,220,293.7,349.2,440): 
        for k in range(4): x=x+np.sin(2*np.pi*f*(1+.004*(R.rand()-.5))*T+2.2*np.sin(2*np.pi*(4.6+R.rand())*T+R.rand()*6)*.35+R.rand()*6)/(f/150)
    x*=np.minimum(1,T/1.8)*np.minimum(1,(7-T)/2.5); save('choeur',wet(x,4,1.1,.9,3500),.6)
