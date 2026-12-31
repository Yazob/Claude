# surveillant : python lance.py OUT n [a b]  -> n calculs en parallele, relance ceux qui s'arretent ou se figent
import subprocess,sys,time,os,glob
out,n=sys.argv[1],int(sys.argv[2]); ab=sys.argv[3:5]; os.makedirs(out,exist_ok=True); LIM=float(os.environ.get('LIM','150'))
def go(p): f=open(f'{out}/log_{p}.txt','a'); return subprocess.Popen([sys.executable,'rendu.py','video',out,str(p),str(n),*ab],stdout=f,stderr=subprocess.STDOUT)
def last(p): L=[os.path.getmtime(f) for f in glob.glob(f'{out}/*.json') if (int(os.path.basename(f)[:-5])//24)%n==p]; return max(L,default=0)
P={p:go(p) for p in range(n)}; T={p:time.time() for p in P}; fini=set(); k0=len(glob.glob(f'{out}/*.json')); t0=time.time(); m=0
while len(fini)<n:
    time.sleep(5); m+=1
    for p in P:
        if p in fini: continue
        c=P[p].poll()
        if c is not None:
            if c==0 and open(f'{out}/log_{p}.txt').read().rstrip().endswith(f'FINI {p}'): fini.add(p); continue
            print('relance (arret',c,')',p,flush=True); P[p]=go(p); T[p]=time.time()
        elif time.time()-max(T[p],last(p))>LIM: print('relance (fige)',p,flush=True); P[p].kill(); P[p].wait(); P[p]=go(p); T[p]=time.time()
    if m%12==0: k=len(glob.glob(f'{out}/*.json')); print(k,'images',round((time.time()-t0)/max(1,k-k0),2),'s/image',flush=True)
print('TOUT FINI',len(glob.glob(f'{out}/*.json')),round(time.time()-t0),'s',flush=True)
