# Valombre : rue enneigee, maisons, lampadaires, tour de l'horloge, lune, ciel, flocons
from cast import *
from core import _c
def fbmn(X,Z,seed=0,oct=4):
    r=np.random.RandomState(seed); out=0; a=1; f=1
    for o in range(oct):
        G=r.rand(64,64); x=(X*f)%64; z=(Z*f)%64; i=np.floor(x).astype(int); j=np.floor(z).astype(int); u=x-i; v=z-j; u=u*u*(3-2*u); v=v*v*(3-2*v); i%=64; j%=64; i1=(i+1)%64; j1=(j+1)%64
        out=out+a*((G[i,j]*(1-u)+G[i1,j]*u)*(1-v)+(G[i,j1]*(1-u)+G[i1,j1]*u)*v); a*=.5; f*=2.03
    return out/1.9
def grid(nx,nz): return np.array([[a,a+1,a+nx+1,a+nx] for j in range(nz-1) for i in range(nx-1) for a in[j*nx+i]])
NEIGE={}
def snow_mat(cob=False):
    s=new('neige'); g=s.n('NewGeometry',out=0); n=s.noise(g,.35,4); f=s.noise(g,2.6,4); sp=s.noise(g,9,1); c=s.mix(s.lin(n,.3,.7),(.62,.70,.84),(.86,.90,.97)); h=s.addm(s.mul(n,1.2),s.addm(s.mul(f,.5),s.mul(sp,.12))); r=.75
    if cob:
        x=s.xyz(g); v=s.n('TexVoronoi',out=0,i_Vector=g,i_Scale=.42,feature='DISTANCE_TO_EDGE',i_Randomness=.8); e=s.ss(v,.02,.20); vc=s.n('TexVoronoi',out=1,i_Vector=g,i_Scale=.42,i_Randomness=.8); vv=s.xyz(vc)[0]; st=s.mix(e,(.018,.022,.034),s.mix(vv,(.075,.080,.105),(.19,.18,.20)))
        m=s.ss(s.addm(s.ma('ABSOLUTE',s.addm(x[0],s.mul(s.addm(s.noise(g,.05,2),-.5),9))),s.mul(s.addm(s.noise(g,.22,5,.65),-.5),17)),4.5,8.5); m=s.ma('MAXIMUM',m,s.mul(s.ss(s.noise(g,.5,4),.50,.60),.85)); NEIGE['k']=s.n('Value',out=0); NEIGE['k'].default_value=0; m=s.ma('MAXIMUM',m,NEIGE['k']); c=s.mix(m,st,c); h=s.addm(s.mul(m,s.addm(h,1.4)),s.mul(s.ma('SUBTRACT',1,m),s.mul(e,1.3))); r=s.lin(m,0,1,.32,.78)
    return s.out(s.bsdf(c,r,0,s.bump(h,.55,.5),spec=.35))
def snow_slab(w,l,th=.9,nx=14,nz=14,seed=0,ov=.5):
    """plaque de neige arrondie, base y=0, centree"""
    u=np.linspace(-1,1,nx); v=np.linspace(-1,1,nz); U,Vv=np.meshgrid(u,v); e=1-np.maximum(abs(U),abs(Vv))**7; h=th*(.35+.65*np.clip(e,0,1)**.5)*(.65+.7*fbmn(U*2.3+seed*3.1+5,Vv*2.3+seed*1.7+5,seed%7)); jag=1+.05*np.sin(U*13+seed)*(abs(Vv)>.95); P=np.stack([U*w/2,h,Vv*l/2*jag],2).reshape(-1,3); B=P.copy(); B[:,1]=-.12; F=grid(nx,nz)[:,::-1]; n=nx*nz; E=[]
    bd=[i for i in range(nx)]+[nx*j+nx-1 for j in range(1,nz)]+[nx*(nz-1)+i for i in range(nx-2,-1,-1)]+[nx*j for j in range(nz-2,0,-1)]
    for a,b in zip(bd,bd[1:]+bd[:1]): E.append([a,b,b+n,a+n])
    return np.concatenate([P,B]),np.concatenate([F,np.array(E)])
WOOD=(.075,.040,.022,5); 
class House:
    def __init__(s,W,K,M,x,z,ry,seed,k=1):
        R=random.Random(seed); r=R.uniform; s.g=grp((x,0,z),W); s.g.rotation_quaternion=XYZ(0,ry,0); s.g.scale=(k,)*3; a,b,h1,h2,rh=r(17,22),r(16,20),r(9,11),r(9,12),r(12,17); wall=R.choice([(.40,.33,.26),(.34,.22,.17),(.30,.33,.36),(.42,.36,.24),(.36,.25,.25)])+(5,); st=(.17,.17,.20,5); L=[];S=[];G=[];b_=gbox(); f=lambda p,sz,c,rr=(0,0,0):L.append((*b_,mtx(p,rr,sz),c)); o=.9
        f((0,h1/2,0),(a,h1,b),st); f((0,h1+h2/2,0),(a+2*o,h2,b+2*o),wall); A,B=a+2*o,b+2*o; H=h1+h2
        for i in range(14): f((r(-a/2,a/2),r(1,h1-1),b/2+.05),(r(1.6,3),r(.8,1.4),.35),tuple(q*r(.7,1.3) for q in st[:3])+(5,))
        for sx in(-1,1):
            for sz in(-1,1): f((sx*A/2,h1+h2/2,sz*B/2),(1.0,h2+.4,1.0),WOOD)
        for y in(h1+.3,h1+h2*.5,H-.2):
            for sz in(-1,1): f((0,y,sz*B/2),(A,.8,.5),WOOD)
            for sx in(-1,1): f((sx*A/2,y,0),(.5,.8,B),WOOD)
        for sx in(-1,1): 
            for q in(-.18,.18): f((sx*A*.30+q*0,h1+h2*.27,B/2+.05),(.5,h2*.52,.4),WOOD,(0,0,.7*sx*(1 if q>0 else -1)))
        # toit : pignon vers la rue (face +z)
        an=math.atan2(rh,A/2); ls=math.hypot(rh,A/2)+2.2; rf=R.choice([(.12,.045,.040),(.075,.075,.10),(.10,.055,.035)])+(5,)
        for sx in(-1,1):
            c=(sx*(A/4+.35),H+rh/2-.45,0); f(c,(ls,.7,B+3.6),rf,(0,0,-sx*an)); v,t=snow_slab(ls*.985,B+4.0,1.25,16,18,seed+sx); S.append((v,t,mtx((c[0]+sx*sin(an)*.35,c[1]+cos(an)*.35,0),(0,0,-sx*an)),(1,1,1,1)))
            f((sx*(A/4+.35),H+rh/2-.6,B/2+1.75),(ls,1.1,.5),WOOD,(0,0,-sx*an))
        tri=np.array([[-A/2,H,B/2],[A/2,H,B/2],[0,H+rh,B/2],[-A/2,H,-B/2],[A/2,H,-B/2],[0,H+rh,-B/2]]); L.append((tri,np.array([[0,1,2],[3,5,4]]),mtx(),wall)); f((0,H+rh*.42,B/2+.1),(.7,rh*.84,.4),WOOD); f((0,H+rh*.34,B/2+.1),(A*.62,.7,.4),WOOD)
        cx=r(-.25,.25)*A; f((cx,H+rh*.85,-B*.15),(2.6,rh*.9,2.6),(.20,.12,.10,5)); f((cx,H+rh*1.31,-B*.15),(3.2,.6,3.2),(.14,.10,.09,5)); v,t=snow_slab(3.2,3.2,1.0,8,8,seed); S.append((v,t,mtx((cx,H+rh*1.31+.3,-B*.15)),(1,1,1,1))); s.chim=(cx,H+rh*1.31+1,-B*.15)
        def win(x,y,w=2.6,h=3.4,side=0):
            q=(lambda px,py,pz:(px,py,pz)) if not side else (lambda px,py,pz:(side*(pz-B/2+A/2),py,-side*px*1.0)); ro=(0,0,0) if not side else (0,side*pi/2,0); zf=(B/2 if y>h1 else b/2)
            G.append((*b_,mtx(q(x,y,zf+.12),ro,(w,h,.2)),(1,1,1,1)))
            for d,sz in(((0,0),(.22,h,.5)),((0,.15*h),(w,.22,.5)),((-w/2,0),(.42,h+.6,.7)),((w/2,0),(.42,h+.6,.7)),((0,h/2+.1),(w+.7,.42,.8)),((0,-h/2-.1),(w+1.1,.42,1.3))): f(q(x+d[0],y+d[1],zf+.15),sz,WOOD,ro)
            if not side:
                v,t=snow_slab(w+1.0,1.3,.55,8,5,seed+int(x*3)); S.append((v,t,mtx((x,y-h/2+.1,zf+.3)),(1,1,1,1))); sh=R.choice([(.07,.12,.16),(.16,.05,.04),(.08,.12,.07)])+(5,)
                for m in(-1,1): f((x+m*(w/2+1.0),y,zf+.22),(1.5,h+.3,.22),sh,(0,m*.25,0))
        for sx in(-1,1): win(sx*A*.27,h1+h2*.60)
        win(0,H+rh*.24-.2,2.0,2.5) if rh>13.5 else None; win(A*.24,h1*.52,2.9,3.3); dx=-A*.20
        for sd in(-1,1): win(-2 if sd>0 else 2,h1+h2*.55,2.4,3.2,sd)
        f((dx,h1*.36,b/2+.15),(4.0,h1*.72,.5),(.10,.048,.022,5)); [f((dx+m*2.15,h1*.38,b/2+.25),(.55,h1*.78,.7),WOOD) for m in(-1,1)]; f((dx,h1*.77,b/2+.25),(5.0,.6,.8),WOOD); L.append((*gsph(8,6),mtx((dx+1.3,h1*.34,b/2+.55),s=(.22,.22,.22)),GO)); f((dx,.35,b/2+1.6),(5,.7,2.6),st); v,t=snow_slab(5.6,2.6,.5,8,6,seed+3); S.append((v,t,mtx((dx,h1*.80,b/2+1.0),(.25,0,0)),(1,1,1,1))); f((dx,h1*.80-.2,b/2+1.0),(5.4,.3,2.4),WOOD,(.25,0,0))
        # glacons
        for i in range(16): u=r(-.5,.5)*(B+3); sx=R.choice((-1,1)); l=r(.7,2.3); L.append((*gcyl(.16,.015,l,5),mtx((sx*(A/2+1.55),H-1.55-l/2,u)),(.55,.68,.85,4)))
        # tas de neige au pied
        for i in range(4): v,t=snow_slab(r(5,9),r(3,5),r(1.2,2.4),10,8,seed*3+i); S.append((v,t,mtx((r(-.5,.5)*a,0,b/2+r(.6,2.2) if i<3 else 0)),(1,1,1,1))) if i!=0 or 1 else None
        add(merged(L,'mais'),M['town'],None,s.g); sm=merged(S,'nei'); sm.polygons.foreach_set('use_smooth',np.ones(len(sm.polygons),bool)); add(sm,M['snow'],None,s.g); s.wm=win_mat(); s.w=add(merged(G,'fen'),s.wm.m,None,s.g); s.lit(1)
    def lit(s,k,t=0): s.wm.k.default_value=k
def win_mat():
    s=new('fenetre'); o=s.n('NewGeometry',out=0); n=s.noise(o,.30,2); c=s.mix(s.lin(n,.35,.65),(1,.36,.075),(1,.66,.24)); s.k=s.n('Value',out=0); e=s.n('Emission',i_0=c,i_1=s.mul(s.k,s.lin(n,.3,.7,1.0,3.0))); d=s.n('BsdfGlossy',i_0=(.05,.07,.11),i_Roughness=.2); s.out(s.n('AddShader',i_0=e,i_1=d)); s.m.cycles.emission_sampling='NONE'; return s
def town_mat():
    s=new('ville'); o=s.obj(); a=s.n('Attribute',attribute_name='col'); k=s.xyz(s.n('Attribute',out=1,attribute_name='pbr')); n=s.noise(o,.35,5,.65); g=s.noise(s.scale(o,(1,.35,1)),2.6,3); v=s.mul(s.lin(n,.3,.7,.55,1.3),s.lin(g,.3,.7,.75,1.2)); c=s.mix(1,a,s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); up=s.xyz(s.n('NewGeometry',out=1))[2]; c=s.mix(s.mul(s.ss(s.addm(up,s.mul(s.addm(n,-.5),.8)),.55,.85),.9),c,(.74,.80,.92)); return s.out(s.bsdf(c,k[1],k[0],s.bump(s.addm(n,g),.4,.35),spec=.25))
class Lamp:
    """lampadaire : poteau, bras courbe, grosse lanterne"""
    def __init__(s,W,K,M,x,z,E=60):
        s.g=grp((x,0,z),W); m=-1 if x>0 else 1; L=[(*gcyl(.34,.46,17,10),mtx((0,8.5,0)),IR),(*gcyl(.8,1.0,1.4,10),mtx((0,.7,0)),IR),(*gcyl(.5,.5,.3,10),mtx((0,3,0)),GO),(*gcyl(.5,.5,.3,10),mtx((0,15.4,0)),GO),(*gsph(10,8),mtx((0,17.3,0),s=(.5,.6,.5)),GO)]; L.append((*gtube([(m*(1.9-1.9*cos(q)),15.0+2.0*sin(q),0) for q in np.linspace(0,pi*.86,14)],.15,8),mtx(),IR)); L.append((*gtube([(m*.3,13,0),(m*1.2,14.3,0),(m*1.4,15.6,0)],.09,6),mtx(),IR))
        add(merged(L),K.toy,None,s.g); v,t=snow_slab(1.2,1.2,.7,7,7,int(z)); s.lan=Lantern(s.g,K.toy,1.55,E=E); s.lan.g.location=(m*3.5,16.0,0); sm=mesh_from(v,np.asarray(t)[:,[0,1,2,3]]); add(sm,M['snow'],(0,-.50,0),s.lan.g,.9); s.m=m
    def set(s,t,k=1,cold=0): s.lan.set(t+s.g.location.z,k,cold)
class Tower:
    def __init__(s,W,K,M,img,z=190,k=1.0):
        s.g=grp((0,0,z),W); s.g.rotation_quaternion=XYZ(0,pi,0); s.g.scale=(k,)*3; b=gbox(); L=[];S=[]; f=lambda p,sz,c,r=(0,0,0):L.append((*b,mtx(p,r,sz),c)); st=(.125,.13,.165,5); sd=(.085,.09,.12,5); w=26
        def sn(p,a,c,th=1.2,r=(0,0,0),se=0): v,t=snow_slab(a,c,th,14,14,se); S.append((v,t,mtx(p,r),(1,1,1,1)))
        f((0,4,0),(w+10,8,w+10),sd); sn((0,8,0),w+10,w+10,1.6); f((0,40,0),(w,80,w),st); R=random.Random(5)
        for i in range(150):
            a=R.randrange(4); u=R.uniform(-.44,.44)*w; y=R.uniform(10,118); d=w/2+.12; p=[(u,y,d),(u,y,-d),(d,y,u),(-d,y,u)][a]; q=(R.uniform(2,4.2),R.uniform(1.2,2),.5); f(p,q if a<2 else (q[2],q[1],q[0]),tuple(c*R.uniform(.6,1.6) for c in st[:3])+(5,))
        for sx in(-1,1):
            for sz in(-1,1): f((sx*w/2,36,sz*w/2),(6,72,6),sd); f((sx*w/2,73,sz*w/2),(4.6,6,4.6),sd); sn((sx*w/2,72,sz*w/2),6.4,6.4,1.4,se=3); f((sx*w/2,96,sz*w/2),(3.6,48,3.6),sd)
        for y,e in((30,1.6),(62,2.2),(74,4),(118,5)): f((0,y,0),(w+e,1.8,w+e),sd); sn((0,y+.9,0),w+e,w+e,1.2,se=int(y))
        f((0,97,0),(w-.6,44,w-.6),st); 
        for i in range(3): f((0,18+i*16,w/2+.1),(3.4,7,.6),(.015,.018,.03,5)); f((0,22+i*16,w/2+.3),(5,.8,1),sd); sn((0,14.4+i*16,w/2+.7),5,1.8,.7)
        # beffroi ouvert
        for sx in(-1,1):
            for sz in(-1,1): f((sx*(w/2-2.4),128,sz*(w/2-2.4)),(4.4,20,4.4),st)
        for a in range(4):
            r=a*pi/2; P=[(9*cos(q),0+9*sin(q),0) for q in np.linspace(0,pi,13)]; L.append((*gtube([V(p)+V(0,129,w/2-1.6) for p in P],1.0,6),mtx(r=(0,r,0)),sd))
        f((0,140,0),(w+3,3,w+3),sd); sn((0,141.5,0),w+3,w+3,1.2); 
        ap=212; r0=w/2+1.5
        for a in range(4):
            v=np.array([[-r0,142,r0],[r0,142,r0],[0,ap,0]]); L.append((v,np.array([[0,1,2]]),mtx(r=(0,a*pi/2,0)),(.050,.055,.085,5)))
            n=26; tt=np.linspace(0,1,n); q=[]; F=[]
            for i,t_ in enumerate(tt): 
                hw=r0*(1-t_)*(.96); y=142+t_*(ap-142)
                for j in range(9): u=j/4-1; q.append([hw*u,y,r0*(1-t_)+.55*(1-abs(u)**5)*(.5+fbmn(np.array([u*2+a*3+5]),np.array([t_*9+3]),3)[0])*(1 if t_>.01 else .2)])
            F=[[i*9+j,i*9+j+1,i*9+j+10,i*9+j+9] for i in range(n-1) for j in range(8)]; S.append((np.array(q),np.array(F),mtx(r=(0,a*pi/2,0)),(1,1,1,1)))
        for sx in(-1,1):
            for sz in(-1,1): f((sx*w/2,146,sz*w/2),(3.4,12,3.4),sd); L.append((*gcyl(.05,2.6,12,4),mtx((sx*w/2,158,sz*w/2),(0,pi/4,0)),(.050,.055,.085,5)))
        L.append((*gcyl(.12,.25,16,6),mtx((0,218,0)),GO)); L.append((*gsph(),mtx((0,213,0),s=(1.2,1.2,1.2)),GO)); f((0,223,0),(6,.4,.4),GO)
        add(merged(L,'tour'),M['town'],None,s.g); sm=merged(S,'neit'); sm.polygons.foreach_set('use_smooth',np.ones(len(sm.polygons),bool)); add(sm,M['snow'],None,s.g)
        # cadran
        a=np.linspace(0,2*pi,49); rg=lambda R_,r_:gtube([(R_*sin(q),R_*cos(q),0) for q in a],r_,8); C=[(*rg(12.0,.75),mtx(),GO),(*rg(12.9,.45),mtx((0,0,-.3)),(.30,.16,.05,2)),(*gcyl(13.4,13.4,1.0,48),mtx((0,0,-.8),(pi/2,0,0)),sd)]
        for i in range(12): q=i*pi/6; C.append((*gsph(8,6),mtx((12.0*sin(q),12.0*cos(q),.7),s=(.55,.55,.55)),GO))
        s.dg=grp((0,97,w/2+.4),s.g); add(merged(C,'cad'),K.toy,None,s.dg); s.dial=Dial(s.dg,11.6,img,2.4); s.dial.g.location=(0,0,.25)
        # cloche
        pr=[(0,3.4),(1.0,3.3),(1.7,2.6),(2.0,1.0),(2.4,-1.2),(3.3,-2.6),(3.5,-3.0),(3.0,-3.0)]; n=28; v=[(r_*sin(2*pi*i/n),y,r_*cos(2*pi*i/n)) for r_,y in pr for i in range(n)]; F=[[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n] for j in range(len(pr)-1) for i in range(n)]; s.bell=grp((0,137,0),s.g); B=[(np.array(v)*1.55,np.array(F),mtx((0,-6,0)),(.72,.42,.11,2)),(*gsph(),mtx((0,-10.8,0),s=(1.1,1.3,1.1)),IR)]; bm=merged(B,'cloche'); bm.polygons.foreach_set('use_smooth',np.ones(len(bm.polygons),bool)); add(bm,K.toy,None,s.bell)
        l=bpy.data.lights.new('bef','POINT'); l.color=(1,.5,.18); l.shadow_soft_size=2; s.L=bpy.data.objects.new('bef',l); bpy.context.scene.collection.objects.link(s.L); s.L.parent=s.g; s.L.location=(0,124,0); l.energy=9e4
def moon_mat():
    s=new('lune'); o=s.obj(); x=s.xyz(o); r=s.n('VectorMath',out=1,operation='LENGTH',i_0=o); n=s.noise(o,2.2,5,.6); m=s.ss(n,.42,.62); c=s.mix(m,(1,.96,.86),(.62,.64,.72)); s.k=s.n('Value',out=0); s.k.default_value=1.5; s.tint=s.n('RGB'); s.tint.default_value=(1,.93,.80,1); s.out(s.n('Emission',i_0=s.mix(1,c,s.tint,'MULTIPLY'),i_1=s.mul(s.k,s.lin(r,.3,1,1,.72))),False); s.m.cycles.emission_sampling='NONE'; return s
def ridge(W,mat,z,h,seed,w=2600,base=-10,side=1):
    n=130; X=np.linspace(-w/2,w/2,n); H=h*(fbmn((X/w+1)*7,np.full(n,seed*1.3+2),seed,5)**2.2*2.3+.12); P=[];nz_=8
    for j in range(nz_): u=j/(nz_-1); P+= [(x,base+hh*(1-u)**1.3*(1+.16*sin(x*.05+j*1.7)),z-side*u*h*1.3+12*sin(x*.03+j)) for x,hh in zip(X,H)]
    F=grid(n,nz_); return add(mesh_from(P,F if side<0 else F[:,::-1],None,'mont',False),mat,None,W)
class Flakes:
    """points qui flottent : neige, etincelles, poussiere (positions = fonction du temps)"""
    def __init__(s,W,n,mat,seed=1,seg=1): 
        v=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],'f4'); f=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
        if seg: v,f=gsph(6,4)
        s.v=v.astype('f4'); s.n=n; k=len(v); s.F=np.concatenate([f+i*k for i in range(n)]); s.o=add(mesh_from(np.zeros((n*k,3)),s.F,None,'flo'),mat,None,W); s.r=np.random.RandomState(seed).rand(n,8).astype('f4'); s.o.visible_shadow=False; s.o.visible_diffuse=False; s.o.visible_glossy=False
    def put(s,P,S,axis=None):
        """P (n,3), S taille (n,) ou (n,3)"""
        S=np.asarray(S,'f4'); S=S[:,None] if S.ndim==1 else S; A=(P[:,None]+s.v[None]*S[:,None]).reshape(-1,3) if axis is None else (P[:,None]+s.v[None]*S[:,None,:1]+axis[:,None]*s.v[None,:,1:2]).reshape(-1,3); s.o.data.vertices.foreach_set('co',A.astype('f4').ravel()); s.o.data.update(); s.o.hide_render=False
    def snow(s,t,c,b,v=(.8,-3.6,.4),sz=.10,turb=.6,clear=None,seedoff=0):
        r=s.r; b=np.array(b,'f4'); c=np.array(c,'f4'); q=(r[:,:3]+np.array(v,'f4')*t/b*(.7+.6*r[:,3:4])+seedoff)%1; P=c+(q-.5)*b; P=P+turb*np.stack([np.sin(t*1.3+r[:,4]*40),0*r[:,0],np.cos(t*1.1+r[:,5]*40)],1); S=sz*(.45+1.1*r[:,6]**2)
        if clear is not None: d=np.linalg.norm(P-np.array(clear[0]),axis=1); S=np.where(d<clear[1],0,S)
        s.PS=(P,S); s.put(P,S); return P
    def clean(s,c,d=6):
        """pas de flocon colle a l'objectif"""
        if s.o.hide_render or not hasattr(s,'PS'): return
        P,S=s.PS; k=np.linalg.norm(P-np.array(c),axis=1)<d
        if k.any(): s.put(P,np.where(k,0,S))
    def burst(s,t,p,v,spread,g=(0,-22,0),life=1,sz=.12,drag=1.0,box=.5,streak=0):
        """gerbe unique au temps 0"""
        r=s.r; 
        if t<=0 or t>life*1.4: s.o.hide_render=True; return
        a=r[:,0]*2*pi; ct=r[:,1]*2-1; st=np.sqrt(1-ct*ct); D=np.stack([st*np.cos(a),ct,st*np.sin(a)],1)*(.25+.75*r[:,2:3]); Ve=np.array(v,'f4')+D*np.array(spread,'f4'); q=(1-np.exp(-drag*t))/drag; P=np.array(p,'f4')+(r[:,3:6]-.5)*box+Ve*q+.5*np.array(g,'f4')*t*t; L=life*(.5+.5*r[:,6]); k=np.clip(1-t/L,0,1); s.put(P,sz*(.4+r[:,7])*k**.6)
class World:
    def __init__(w,res=(720,1280),spp=16):
        w.s=s=reset(); s.render.resolution_x,s.render.resolution_y=res; s.cycles.samples=spp; w.W=W=grp(None,None,'W'); W.rotation_quaternion=Y2Z.to_quaternion(); K=w.K=Kit(); M=w.M={'snow':snow_mat(),'cob':snow_mat(True),'town':town_mat()}; w.img=dial_img()
        nx,nz=90,200; X=np.linspace(-1,1,nx); X=np.sign(X)*abs(X)**1.7*150; Z=np.linspace(-120,330,nz); GX,GZ=np.meshgrid(X,Z); H=(fbmn(GX*.09+20,GZ*.09+20,2)-.5)*1.6*np.clip((abs(GX)-5)/8,0,1)+1.0*np.clip((abs(GX)-7)/9,0,1)+np.clip((abs(GX)-60)/60,0,1)*22-.10*np.exp(-(GX/6)**2); w.H=lambda x,z:0; w.ground=add(mesh_from(np.stack([GX,H,GZ],2).reshape(-1,3),grid(nx,nz)[:,::-1],None,'sol'),M['cob'],None,W)
        w.houses=[]; sd=11; zz=-78
        for i in range(8):
            for sx in(-1,1): sd+=1; R=random.Random(sd); w.houses.append(House(W,K,M,sx*(27+R.uniform(0,3)+8*(i>6)),zz+(7 if sx>0 else 0),-sx*pi/2+R.uniform(-.08,.08),sd,R.uniform(.92,1.08)))
            zz+=29
        w.lamps=[Lamp(W,K,M,(-1)**i*13.5,-22+i*24,E=42) for i in range(8)]; w.tower=Tower(W,K,M,w.img,212); w.tower.g.scale=(1.12,)*3
        mm=plain((.20,.24,.36),.9,0,.5,.02,.5); w.mts=[ridge(W,mm,620,230,3),ridge(W,mm,430,95,5),ridge(W,mm,-520,150,8,side=-1)]
        w.moon=moon_mat(); w.mo=add(disc(64),w.moon.m,(-142,560,1000),W,84); w.mo.visible_shadow=False
        fm=glow((.80,.90,1.0),.75,'flocon'); w.fmat=fm; w.fl=Flakes(W,900,fm,1); w.fl2=Flakes(W,500,fm,2); sp=glow((1,.55,.16),14,'etinc'); w.smat=sp; w.sp=Flakes(W,260,sp,3); w.sp2=Flakes(W,260,sp,4); dm=glow((.35,.46,.70),.6,'poudre',True); w.du=Flakes(W,420,dm,5)
        # lumieres
        l=bpy.data.lights.new('lune','SUN'); l.angle=.05; w.sun=l; w.suno=bpy.data.objects.new('lune',l); s.collection.objects.link(w.suno); w.suno.parent=W; w.suno.rotation_mode='QUATERNION'; l2=bpy.data.lights.new('cle','AREA'); l2.shape='DISK'; w.key=l2; w.keyo=bpy.data.objects.new('cle',l2); s.collection.objects.link(w.keyo); w.keyo.parent=W; w.keyo.rotation_mode='QUATERNION'
        cam=w.cam=bpy.data.cameras.new('c'); w.co=bpy.data.objects.new('c',cam); s.collection.objects.link(w.co); w.co.parent=W; w.co.rotation_mode='QUATERNION'; s.camera=w.co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=5000; cam.clip_start=.3
        w.sky(); fog_group(); w.props(); w.mood('nuit')
    def props(w):
        W,K,M=w.W,w.K,w.M; b=gbox(); L=[];S=[]
        def barrel(x,z,k=1): 
            L.append((*gcyl(1.5*k,1.5*k,3.8*k,14),mtx((x,1.9*k,z)),(.17,.085,.035,5))); [L.append((*gcyl(1.58*k,1.58*k,.25*k,14),mtx((x,y*k,z)),IR)) for y in(.8,3.0)]; v,t=snow_slab(3.2*k,3.2*k,.9,9,9,int(x)); S.append((v,t,mtx((x,3.8*k,z)),(1,1,1,1)))
        def crate(x,z,k,r): L.append((*b,mtx((x,1.5*k,z),(0,r,0),(3*k,3*k,3*k)),(.20,.105,.045,5))); [L.append((*b,mtx((x,y*k,z),(0,r,0),(3.2*k,.45*k,3.2*k)),(.12,.06,.028,5))) for y in(.3,2.7)]; v,t=snow_slab(3.2*k,3.2*k,.8,9,9,int(z)); S.append((v,t,mtx((x,3*k,z),(0,r,0)),(1,1,1,1)))
        barrel(15.6,-8); barrel(17.6,-4.6,.85); crate(-16.5,14,1.1,.3); crate(-16.2,17.8,.8,.7); barrel(-15.8,40); crate(16.8,46,1.2,.2); barrel(16,66,1.1); crate(-17,78,1.2,.5)
        # bonhomme de neige (la petite blague du decor)
        x,z=12.2,29; [S.append((*gsph(18,14),mtx((x,y,z),s=(r,r*.92,r)),(1,1,1,1))) for y,r in((1.9,2.4),(5.1,1.75),(7.7,1.25))]; L.append((*gcyl(.95,1.15,1.5,14),mtx((x,9.2,z),(.05,0,-.16)),(.16,.17,.20,2))); L.append((*gcyl(.18,.01,1.3,8),mtx((x-.8,7.8,z-1.1),(-pi/2,-.6,0)),(.75,.26,.04,5))); [L.append((*gsph(8,6),mtx((x-.62+q,8.15,z-1.02+q*.25),s=(.14,.17,.14)),(.01,.01,.012,3))) for q in(-.25,.35)]; [L.append((*gsph(8,6),mtx((x-.7,y,z-1.45),s=(.17,.17,.17)),(.01,.01,.012,3))) for y in(4.6,5.4)]; [L.append((*gtube([(x+m*1.4,5.6,z),(x+m*2.8,6.6,z-.4),(x+m*3.6,7.6,z-.3)],[.12,.09,.05],5),mtx(),(.10,.055,.03,5))) for m in(-1,1)]
        add(merged(L,'props'),K.toy,None,W); m=merged(S,'propn'); m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool)); add(m,M['snow'],None,W)
    def sky(w):
        wd=bpy.data.worlds.new('w'); w.s.world=wd; wd.use_nodes=True; s=NT(wd); d=s.n('NewGeometry',out=4); d=s.scale(d,(-1,-1,-1)); z=s.xyz(d)[2]; s.top=s.n('RGB'); s.hor=s.n('RGB'); s.amb=s.n('RGB'); s.cl=s.n('RGB'); g=s.ss(z,-.02,.55); c=s.mix(g,s.hor,s.top); n=s.noise(s.scale(d,(1,1,2.6)),2.6,6,.62); n2=s.noise(s.scale(d,(1,1,2.2)),6,4,.6); cm=s.mul(s.ss(s.addm(s.mul(n,.75),s.mul(n2,.25)),.46,.66),s.ss(z,.02,.2)); c=s.mix(s.mul(cm,.8),c,s.cl)
        v=s.n('TexVoronoi',out=0,i_Vector=d,i_Scale=95); v2=s.n('TexVoronoi',out=1,i_Vector=d,i_Scale=95); st=s.mul(s.ss(v,.10,.02),s.ss(s.xyz(v2)[0],.55,1.0)); s.st=s.n('Value',out=0); s.st.default_value=2; st=s.mul(s.mul(st,s.st),s.ma('SUBTRACT',1,cm)); c=s.mix(1,c,s.n('CombineColor',i_0=st,i_1=st,i_2=st),'ADD')
        lp=s.n('LightPath',out=0); a=s.n('Background',i_0=c,i_1=1); b=s.n('Background',i_0=s.amb,i_1=1); o=s.t.nodes.new('ShaderNodeOutputWorld'); s.t.links.new(s.n('MixShader',i_0=lp,i_1=b,i_2=a),o.inputs[0]); w.sk=s; wd.cycles.sampling_method='NONE'
    MOODS=dict(
     nuit=dict(top=(.010,.014,.060),hor=(.10,.085,.20),cl=(.085,.075,.17),amb=(.040,.050,.125),st=3,sun=(.55,.66,1),se=1.0,fog=(.055,.052,.135),fd=.0032,moon=(1,.90,.72),mk=1.15),
     gel=dict(top=(.004,.018,.040),hor=(.05,.16,.22),cl=(.030,.10,.14),amb=(.030,.075,.105),st=3,sun=(.45,.85,1),se=1.5,fog=(.030,.095,.135),fd=.0036,moon=(.62,.92,1),mk=1.25),
     peur=dict(top=(.003,.006,.016),hor=(.030,.075,.12),cl=(.012,.035,.060),amb=(.018,.036,.060),st=1.2,sun=(.40,.72,1),se=1.1,fog=(.018,.050,.085),fd=.0045,moon=(.50,.80,1),mk=1.4))
    def mood(w,a,b=None,x=0):
        A=w.MOODS[a]; B=w.MOODS[b or a]; f=lambda k:tuple(mixf(p,q,x) for p,q in zip(A[k],B[k])) if hasattr(A[k],'__len__') else mixf(A[k],B[k],x); s=w.sk
        for n,k in((s.top,'top'),(s.hor,'hor'),(s.cl,'cl'),(s.amb,'amb')): (n.node if hasattr(n,'node') else n).outputs[0].default_value=(*f(k),1)
        s.st.default_value=f('st'); w.sun.color=f('sun'); w.sun.energy=f('se'); FOG['col'].default_value=(*f('fog'),1); FOG['den'].default_value=-f('fd'); FOG['h'].default_value=-.006; w.moon.tint.default_value=(*f('moon'),1); w.moon.k.default_value=f('mk'); w.sundir((-.5,1.0,1.5))
    def sundir(w,d): w.suno.rotation_quaternion=look(V(d),V(0,0,0))
    def keylight(w,p,t,e,col=(1,.8,.6),size=6): w.keyo.location=p; w.keyo.rotation_quaternion=look(V(p),V(t)); w.key.energy=e*100; w.key.color=col; w.key.size=size; w.keyo.hide_render=e<=0
    def camera(w,p,t,fov=35,roll=0,fd=None,blur=0):
        p=V(p); t=V(t); w.co.location=p; w.co.rotation_quaternion=look(p,t)@XYZ(0,0,roll); w.cam.angle_y=math.radians(fov); w.cam.dof.use_dof=blur>0
        if blur>0: w.cam.dof.focus_distance=fd or (t-p).length; f=w.cam.lens/1000; w.cam.dof.aperture_fstop=max(.0001,f/(2*blur))
    def camAt(w,an,s,dist,yaw,pitch,fov,blur=0,roll=0,fd=None):
        """place le point an sur (x,y) de l'image (0-1) ; yaw 0 = regarde +z"""
        t=math.tan(math.radians(fov)/2); f=V(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch)); r=f.cross(V(0,1,0)).normalized(); u=r.cross(f); p=V(an)-f*dist-r*((s[0]-.5)*2*t*.5625*dist)-u*((.5-s[1])*2*t*dist); w.camera(p,p+f*50,fov,roll,fd or dist,blur); return p
def look(p,t): f=(t-p).normalized(); r=f.cross(V(0,1,0)).normalized() if abs(f.y)<.999 else V(1,0,0); return basis(r,r.cross(f),-f).to_quaternion()
def show(o,v):
    for x in [o]+list(o.children_recursive): 
        if not v: x.hide_render=True
        elif not x.get('_h'): x.hide_render=False
