# bouches.py ANCIEN_voix.json : liste des images dont une bouche visible change avec les nouvelles voix (avec 1 image de marge pour le flou de mouvement)
import json,sys,re
def mk(V):
    def m(who,t):
        for v in V:
            if v['who']==who and v['at']<=t<v['at']+v['len']:
                e=v['env']; q=(t-v['at'])*50; i=int(q); a,b=e[min(i,len(e)-1)],e[min(i+1,len(e)-1)]; return min(1,a+(b-a)*(q-i))
        return 0
    return m
def liste(old,new='../voix/voix.json',eps=.03):
    A,B=mk(json.load(open(old))),mk(json.load(open(new))); src=open('ep1.py').read(); R=set(); par={}
    for m in re.finditer(r"@shot\(([^)]*)\)\ndef (s\d+)\(.*?(?=\n@shot|\Z)",src,re.S):
        w=set(re.findall(r"mouth\('(\w)'",m.group(0)))
        if not w: continue
        g=dict(H1=8.55,H2=35.95,H3=78.95,H4=91.5,TT=117.25,FIN=121.5); a,b=[eval(x,g) for x in m.group(1).split(',')[:2]]; fa,fb=round(a*24),round(b*24)
        r=[i for i in range(fa,fb) if any(abs(A(c,(i+d)/24)-B(c,(i+d)/24))>eps for c in w for d in(-.5,-.25,0,.25,.5))]; par[m.group(2)]=(a,b,''.join(sorted(w)),len(r),fb-fa); R|=set(r)
    return sorted(R),par
if __name__=='__main__':
    R,p=liste(sys.argv[1]); print(len(R),'images'); [print(k,v) for k,v in p.items()]
