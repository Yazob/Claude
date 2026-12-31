# SANS CICATRICE, episode 1 : L'ENFANT FAIBLE. pose(t) place tout pour la seconde t ; aucun hasard entre les images
from acteurs import *
import json
exp=math.exp
def pulse(s,t,d=.09): x=(s-t)/d; return 0 if x<0 else x*exp(1-x)
def bl(s,*L): return 1-max([exp(-((s-t)/.055)**2) for t in L]+[0])
VX=json.load(open(os.path.join(HERE,'../voix/voix.json'))) if os.path.exists(os.path.join(HERE,'../voix/voix.json')) else []
def mouth(who,t):
    for v in VX:
        if v['who']==who and v['at']<=t<v['at']+v['len']:
            e=v['env']; q=(t-v['at'])*50; i=int(q); return min(1,mixf(e[min(i,len(e)-1)],e[min(i+1,len(e)-1)],q-i))
    return 0
S=[]
def shot(a,b,*cuts):
    def d(f): S.append(dict(a=a,b=b,f=f,c=sorted([a,b]+[a+x for x in cuts]))); return f
    return d
def ralenti(s,a,b,c,v0=1.25,v1=.16):
    """rush, float, snap : temps du monde pour s (lent entre a et b, retour a la vitesse 1 en c)"""
    n=max(1,int(abs(s)*240)); u=(np.arange(n)+.5)*s/n; x=np.clip((u-a+.10)/.20,0,1); y=np.clip((u-b)/(c-b),0,1); x=x*x*(3-2*x); y=y*y*(3-2*y); v=(v0*(1-x)+v1*x)*(1-y)+1*y; return float(v.sum()*s/n)
v3=lambda a,b,k:tuple(mixf(p,q,k) for p,q in zip(a,b))
def bez(P,t):
    P=[V(p) for p in P]
    while len(P)>1: P=[a.lerp(b,t) for a,b in zip(P,P[1:])]
    return P[0]
H1=8.55; H2=35.95; H3=78.95; H4=91.5
class Film:
    def __init__(F,res=(576,1024),spp=7):
        w=F.w=Monde(res,spp); W,K=w.W,w.K; F.E=Elias(W,K); F.L=Elena(W,K); F.D,F.M,F.S,F.N,F.V=bande(W,K); F.C=Chasseur(W,K); F.B=Bete(W); F.P=[passant(W,K,i,i in(0,3,5,6)) for i in range(8)]
        F.pp=Parapluie(W,K,neuf=True); F.om=toy(); om=orange_mesh(); s=new('orange'); n=s.noise(s.obj(),14,2); F.orm=s.out(s.bsdf(s.mix(s.lin(n,.3,.7),(.80,.24,.015),(.95,.36,.03)),.38,0,s.bump(n,.25,.03),spec=.5)); F.O=[add(om,F.orm,None,W,.62) for _ in range(12)]
        F.sac=grp(None,W); add(smooth(mesh_from(*revol([(0,-1.6),(1.05,-1.6),(1.15,-1.5),(1.28,1.0),(1.36,1.25),(1.2,1.2),(1.1,.6),(0,.5)],14))),plain((.34,.20,.09),.9,0,.6,1.4,.4),None,F.sac); [add(om,F.orm,(.55*sin(i*2.1),1.05+.18*(i%2),.55*cos(i*2.1)),F.sac,.60) for i in range(4)]
        F.flam=glow((1,.42,.10),16,'flamme'); v,T=gsph(12,9); F.fl=[add(smooth(mesh_from(v*np.array([.7,1.15,.7]),T)),F.flam,None,W) for _ in(0,)]; F.goute=[add(smooth(mesh_from(v,T)),glow((.25,.6,1),5,'eau'),None,W,.22) for _ in range(7)]
        # radiographie : os lumineux de l'avant-bras qui se brise
        xm=glow((.55,.85,1),5,'radio'); F.xr=grp(None,W); L=[]
        def os_(x,y0,y1,r): L.append((*gtube([(x+.05*sin(y*2),y,0) for y in np.linspace(y0,y1,9)],[r*1.9,r*1.4,r,r*.9,r*.9,r*.9,r,r*1.5,r*1.9],10),mtx(),(1,1,1,1)))
        F.xa=grp(None,F.xr); F.xb=grp(None,F.xr); os_(-.42,.15,3.2,.24); os_(.42,.15,3.2,.20); add(smooth(merged(L)),xm,None,F.xa); L=[]; os_(-.42,-3.2,-.05,.22); os_(.42,-3.2,-.05,.24); [L.append((*gtube([(-.75+.37*i,-3.6,0),(-.95+.48*i,-4.7,0),(-1.05+.54*i,-5.5-.3*(i in(1,2,3)),0)],[.17,.12,.13],8),mtx(),(1,1,1,1))) for i in range(5)]; add(smooth(merged(L)),xm,None,F.xb); F.xm=xm; hm,F.xs=halo(F.xr,(.10,.35,.9),.5,9); hm.location=(0,-.6,-2)
        F.gl,F.gls=halo(W,(1,.3,.12),1,1)   # halo libre
        F.cast=dict(E=F.E,L=F.L,D=F.D,M=F.M,S=F.S,N=F.N,V=F.V,C=F.C,B=F.B); F.pp.g.name='pp'
        c=w.s.cycles; c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=1; c.transparent_max_bounces=10; c.use_adaptive_sampling=False; c.use_fast_gi=True; c.fast_gi_method='REPLACE'; c.ao_bounces_render=1; c.use_light_tree=False
        for m in bpy.data.materials: m.cycles.emission_sampling='NONE'
        w.s.world.light_settings.distance=30; w.s.world.light_settings.ao_factor=1.0; w.s.view_settings.view_transform='Raw'; r=w.s.render; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='ZIP'; r.fps=24; r.motion_blur_shutter=.5; F.last=None; F.sub=False
        fd=Face.draw
        def draw(f,**o): 
            if not F.sub: fd(f,**o)
        Face.draw=draw
        def h(sc,*a): F.pose((sc.frame_current+sc.frame_subframe)/24,sc.frame_current/24)
        bpy.app.handlers.frame_change_pre.append(h)
    def show(F,o,v=True): o.hide_render=not v
    def vis(F,c,v=True,sh=True):
        c.hid=not v
        for o in c.objs:
            o.hide_render=not v or bool(o.get('off'))
            if v and c is not F.B: o.visible_shadow=sh
        if v:
            for a in c.arm: a.set(a.cur)
            if c is F.E: F.E.hid=False
    def base(F,decor,mood,b=None,x=0,who='',t=0):
        w=F.w; w.decor(*decor.split()); w.mood(mood,b,x); w.lumieres()
        for k,c in F.cast.items(): F.vis(c,k in who); c.root.location=(0,0,0); c.root.rotation_quaternion=XYZ(0,0,0)
        for p in F.P: F.vis(p,False)
        for o in w.parti+F.O+F.fl+F.goute+list(F.sac.children)+F.pp.objs+list(F.xr.children_recursive)+[F.gl]: o.hide_render=True
        for g,p,ry in w.cars: g.location=p; g.rotation_quaternion=XYZ(0,ry,0)
        F.C.ep.t.hide_render=True; w.frac.hide_render=w.frac.hide_render; w.sus.rotation_quaternion=XYZ(.02*sin(t*1.1),0,.025*sin(t*.9)); setglow(w.pm,None,.55); setglow(w.gmat,None,1); F.sac.parent=w.W; F.pp.g.parent=w.W; F.pp.g.scale=(1,1,1); F.E.monstre(0); F.E.veines(0); setglow(w.viol,None,11); setglow(w.braise,(1,.22,.06),12)
        for c in F.cast.values():
            if hasattr(c,'fg'): c.fg.default_value=.12
    def pluie(F,t,c,b=(50,44,60),k=1,near=True,tt=None,**o):
        """pluie large + pluie proche + gerbes au sol"""
        tt=t if tt is None else tt; w=F.w; setglow(w.pm,None,.36*k); w.pl.tombe(tt,c,b,clear=(tuple(w.co.location),10),**o)
        if near: w.pl2.tombe(tt*1.0+3,c,(b[0]*.4,b[1]*.6,b[2]*.4),L=1.2,w=.011,clear=(tuple(w.co.location),9),**o)
    def ray(F,P,k):
        c=F.w.co; q=V(P)-V(c.location); q.rotate(c.rotation_quaternion.inverted()); h=math.tan(F.w.cam.angle_y/2)
        if q.z<-.1: F.g.setdefault('ray',[]).append([.5+q.x/(-q.z)/(2*h*.5625),.5-q.y/(-q.z)/(2*h),k,F.w.res[0]])
    def pt(F,o,p=(0,0,0)): bpy.context.view_layer.update(); return (Y2Z.inverted()@o.matrix_world)@V(p)
    def halo_(F,p,r,k,col=(1,.3,.12)):
        if k>.01: g=F.gl; g.hide_render=False; g.location=p; g.scale=(r,)*3; g.rotation_quaternion=F.w.co.rotation_quaternion.copy(); F.gls.k.default_value=k; [setattr(n.inputs[0],'default_value',(*col,1)) for n in F.gls.t.nodes if n.type=='EMISSION']
    def kick(F,t,a,f=14):
        c=F.w.co; c.location=V(c.location)+V(a*(sin(t*f*1.7)+.6*sin(t*f*2.9+1)),a*(sin(t*f*2.1+2)+.6*sin(t*f*3.3)),a*.4*sin(t*f*1.3)); c.rotation_quaternion=c.rotation_quaternion@XYZ(.004*a*sin(t*f*2.3),.004*a*sin(t*f*1.9),.012*a*sin(t*f*1.5+1))
    def pose(F,t,tc=None):
        """t = instant, tc = centre de l'image : le flou de mouvement ne traverse jamais une coupe"""
        tc=t if tc is None else tc; k=(round(t,5),round(tc,5))
        if k==F.last: return
        F.last=k; s=next((s for s in S if s['a']-1e-6<=tc<s['b']-1e-6),S[-1]); c=s['c']; i=max([j for j in range(len(c)-1) if c[j]<=tc+1e-6] or [0]); F.sub=abs(t-tc)>1e-5; t=min(max(t,c[i]+1e-5),c[i+1]-1e-4); g=F.g if F.sub else None; F.g={'exp':1,'flash':0,'bloom':1}; s['f'](F,F.w,t,t-s['a'],(t-s['a'])/(s['b']-s['a']))
        if F.sub: F.g=g
def tourne(H,x,y,z,yaw=0,p=0,r=0): H.root.location=(x,y,z); H.root.rotation_quaternion=XYZ(0,yaw,0)@XYZ(p,0,r)
def genoux(H,t,k=1,lean=.15,hd=.35,**o):
    """a genoux"""
    H.stand(t,k*.6,y=-2.75,lean=lean,feet=((-1.15,.75,-2.35),(1.15,.75,-2.35)),ft=(1.35,1.35),**o); H.headPose(hd,0,0)
def assis(H,t,lean=-.25,hd=.1,k=.6):
    """jete au sol, dos au grillage, jambes devant"""
    H.stand(t,k,y=-4.15,z=0,lean=lean,feet=((-1.5,1.0,3.9),(1.25,1.15,3.3)),ft=(-.35,-.25)); H.headPose(hd,0,0)
def pas(H,ph,k=1,t=0,z0=0,amp=None):
    H.walk(ph,k,t)
    for i in(0,1): H.bras(i,(3.45,.6,.6+(1.3 if i else -1.3)*sin(ph)*k),(1,.1,-.8))
def epee_trace(F,f,s,d=.11):
    """ruban de lumiere derriere la lame : f(s) -> (garde, pointe)"""
    e=F.C.ep; n=e.n; P=[]
    for i in range(n): a,b=f(s-d*i/(n-1)); a,b=V(a),V(b); k=1-i/(n-1); P+=[tuple(b.lerp(a,(1-k)*.75)),tuple(b)]
    e.t.data.vertices.foreach_set('co',np.array(P,'f4').ravel()); e.t.data.update(); e.t.hide_render=False
FX=(-70,430,1090)
# 1 ---- plongee : la Fracture, la ville, la rue
@shot(0,4.15)
def s1(F,w,t,s,q):
    F.base('rue loin','nuit',t=t); e=q; k=e*e*(3-2*e)*.72+.28*e; p=bez([(-60,470,-330),(-38,300,-170),(34,120,-150),(5,8,-118),(1.5,6.6,-34)],k); g=bez([(-60,420,900),(-40,240,700),(0,70,260),(0,16,60),(0,17,40)],k); w.camera(p,g,mixf(50,56,k),.34*sin(pi*k)**2*(1 if k<.9 else 1)*.9)
    # trainees des chasseurs dans le ciel
    n,m=w.fb.n,w.fb.m; r=w.fb.r; u=(r[:,:1]+t*(.20+.12*r[:,1:2]))%1.2-np.linspace(0,.10,m)[None]; a=(r[:,2:3]-.5)*2.2; P=np.stack([-420+840*u*np.cos(a*.3)+60*np.sin(u*7+a*5),190+130*r[:,3:4]+90*np.sin(u*3+a*9),330+260*r[:,4:5]+0*u],2); setglow(w.blanc,(.45,.80,1),9); w.fb.put(P,np.linspace(1.5,.1,m)[None]*np.ones((n,1)))
    if s>1.7:
        XX=[(-17,30),(16,26),(-15.5,52),(18,58),(20,8),(-20,2),(-16,-14),(15.5,-6)]
        for i,p_ in enumerate(F.P): F.vis(p_); ph=i*1.7+s*3.4; d=1 if i%2 else -1; pas(p_,ph,1,t); tourne(p_,XX[i][0],.45+(4.5+.6*sin(t*2) if i==4 else 0),XX[i][1]-d*p_.walkZ(ph)*.8+d*3,pi if d>0 else 0); (p_.bras(1,(2.5,3.2,1.6),(1,-.5,-.4),(-.3,.4,1),(-1,0,0),'fist') if p_.pp else None)
        a=F.P[7]; a.bras(0,(2.4,4.6,2.6),(1,-.5,-.4),(-.2,.6,1),(0,1,0),'cup'); h=F.pt(a.arm[0].wr,(0,-1.9,.9)); F.fl[0].hide_render=False; F.fl[0].location=h; z=1.1+.2*sin(t*17); F.fl[0].scale=(z*.8,z,z*.8)
        h=F.pt(F.P[6].head,(0,4.4,0)); [(setattr(o,'hide_render',False),setattr(o,'location',(h.x+2.6*sin(t*3+i*.9),h.y+.5*sin(t*4+i*2),h.z+2.6*cos(t*3+i*.9)))) for i,o in enumerate(F.goute)]
    if k>.55: w.ec.sol(t,(0,0,20),(40,0,60))
    F.pluie(t,(p.x*.3,p.y,p.z+36),(80,60,110),.8,False); F.ray((-60,380,1090),.75*(1-k))
# 2 ---- la bete sort de la Fracture, le chasseur s'elance
@shot(4.15,9.55)
def s2(F,w,t,s,q):
    hit=H1-4.15; tt=ralenti(s,2.05,hit-.30,hit-.04,1.2,.13); th=ralenti(hit,2.05,hit-.30,hit-.04,1.2,.13); u=s-hit; F.base('rue loin','nuit',t=t,who='C'+('B' if u<.10 else '')); B,C=F.B,F.C
    r=eo((s+.6)/2.2); bz=238; B.root.location=(-4+3*sin(tt*.8),mixf(-170,-38,r),bz); B.root.scale=(11,)*3; B.root.rotation_quaternion=XYZ(0,pi+.10*sin(tt),0); B.C.stand(tt,1,lean=.30+.10*sin(tt*1.6)); B.C.headPose(.12+.14*sin(tt*1.9),.12*sin(tt*1.3),.10*sin(tt)); k=ss(1.2,2.6,s); B.q.lu.default_value=.30; setglow(B.ey,None,9)
    B.arm[0].ik((6.6,1.0+4.6*k,2.6),pole=(1,.2,-.6),f=(-.2,.4*k-.5,1),p=(-1,-.4,0),h='open'); B.arm[1].ik((6.4,.6,3.2),pole=(1,.2,-.6),f=(-.1,-.6,1),p=(-1,-.4,0),h='open')
    # chasseur : marche, flexion, saut immense, coupe
    J=1.75; jt=ralenti(J,2.05,hit-.30,hit-.04,1.2,.13); j=(tt-jt)/(th-jt); C.man.H=C
    if j<0:
        ph=.4+s*3.6; b=ss(1.32,1.62,s); pas(C,ph,1-b,t); z=-22+C.walkZ(min(ph,.4+1.5*3.6))*.9; tourne(C,0,0,z)
        if b>0: C.stand(t,1,y=-1.5*b,lean=.45*b,feet=((-1.3,1.22,1.1*b),(1.3,1.22,-1.3*b)))
        a=.5*b; C.grip(C.ep.g,1,(2.9,1.0-.6*b,.6-1.2*b),(.25,-.35,-1)); C.bras(0,(3.3,1.0,1.2),(1,.1,-.8)); C.man.pose(t,(.1,-.35-.4*b),.05); F._z=z; w.camAt((0,9.2,z+3),(mixf(.55,.50,s/J),.60),mixf(19,24,s/J),mixf(.30,.06,s/J),mixf(-.02,.20,ss(0,1.6,s)),46,.03,fd=22)
    else:
        a=cl(j); P0=V(0,0,-10.5); P1=V(-1.5,104,bz-36); p=P0.lerp(P1,a); p.y=P0.y+(P1.y-P0.y)*(1-(1-a)**1.7); fall=max(0,u); p=p+V(0,-10*fall,10*fall); C.stand(tt,.3,lean=mixf(.1,-.30,ss(.2,.7,a))+.7*ss(.90,1.0,a),feet=((-1.2,2.6,-.4),(1.2,3.6,1.1)),ft=(.6,.4)); sw=ss(.86,1.0,a); tourne(C,p.x,p.y,p.z,.10,-.10)
        C.headPose(-.25+.4*sw,0,0); g0,d0=(1.3,5.6,-.2),(.25,.75,-.75); g1,d1=(-1.2,.4,3.2),(-.75,-.75,.75); C.grip(C.ep.g,1,v3(g0,g1,sw),v3(d0,d1,sw)); C.bras(0,v3((3.4,3.4,1.0),(3.6,1.4,-1.4),sw),(1,-.2,-.6),(.2,.2,1),(-1,0,0),'open'); C.man.pose(tt*1.6,(.15*sin(tt*5),-.9),.35)
        z=ss(0,.12,a); w.camAt((p.x*.5,p.y*mixf(1,.93,z)+6+4*z,p.z),(mixf(.50,.42,a),mixf(.60,.62,a)),mixf(24,27+7*a,z),mixf(.06,-.30+.42*s*.2,z),mixf(.20,.10,z),mixf(46,54,z),.0,roll=-.16*z*sin(pi*cl(a)))
        if u>-.06:
            f=lambda x:(lambda c:(V(p.x+1.5-14*c,p.y+10-12*c,p.z+3+3*sin(pi*c)),V(p.x+7-34*c,p.y+19-34*c,p.z+8+14*sin(pi*c))))(cl((x-hit+.09)/.13)); epee_trace(F,f,s,.13)
    q0=V(C.root.location); w.lum(0,tuple(q0+V(-9,15,-9)),tuple(q0+V(0,10,0)),30,(.60,.75,1),6); w.lum(1,tuple(q0+V(11,12,8)),tuple(q0+V(0,10,0)),44,(1,.20,.25),7)
    if u>0:  # l'entaille de lumiere puis l'explosion
        A=V(46,176,bz-18); Z=V(-58,34,bz-18); k=eo(u/.07); n,m=w.fb.n,w.fb.m; pp=np.linspace(0,1,m)[None,:,None]; o=(w.fb.r[:,None,:3]-.5)*np.array([5,5,2]); L_=np.array(A)*(1-pp*k)+np.array(Z)*pp*k; setglow(w.blanc,(.7,.92,1),26*exp(-u*2.5)); w.fb.put(L_+o*(.3+3*u),(np.sin(pi*pp[...,0])*2.6*exp(-u*4)+.05)*np.ones((n,1)))
        setglow(w.braise,(1,.10,.05),7); w.et.burst(u,(-4,98,bz-10),(0,14,-24),(120,130,70),(0,-46,0),1.5,1.15,1.2,60); w.et2.burst(u,(-4,98,bz-10),(0,20,-60),(70,80,60),(0,-40,0),1.4,.55,.9,40); w.onde(u,(-4,98,bz-10),(1,.25,.2),95,12,1.0,1.4); F.halo_((-4,98,bz-26),150*(.5+u),.5*exp(-u*5),(1,.30,.35)); F.g['flash']=.95*exp(-u*13); F.g['zoom']=.24*exp(-u*5); F.g['bloom']=1+.5*exp(-u*4); F.ray((-4,98,bz-10),1.5*exp(-u*2)); F.kick(t,2.2*exp(-u*3.6)); F.ray
    c=V(w.co.location); F.pluie(t,(c.x,c.y,c.z+30),(70,50,80),.8,False,tt=4.15+tt); F.ray((-60,330,1090),.35)
# 3 ---- l'ecran geant, la foule, et lui au milieu
@shot(9.55,13.35)
def s3(F,w,t,s,q):
    F.base('rue loin','nuit',t=t,who='E'); XX=[(-9.5,30),(-4.8,37),(9.6,33),(4.6,38),(-14,38),(14.5,40),(-.5,45),(10,46)]
    for i,p in enumerate(F.P): F.vis(p); p.stand(t+i,1,tw=.08*sin(t*.9+i)); p.headPose(-.22+.04*sin(t+i),.5*(i%3==0)*ss(.5,2,s)*0+.12*sin(t*.7+i*2),0); p.bras(0); (p.bras(1,(2.5,3.2,1.6),(1,-.5,-.4),(-.3,.4,1),(-1,0,0),'fist') if p.pp else p.bras(1)); tourne(p,XX[i][0],0,XX[i][1],.35-.05*XX[i][0]*.5)
    E=F.E; tourne(E,.6,0,26,.12); hd=ss(1.9,2.9,s); E.idle(t,hx=mixf(-.28,.34,hd),hz=.05*hd,lean=.12*hd); 
    k=io(s/1.75); e=ss(1.4,3.8,s); c=bez([(8,38,66),(3,22,20),(1.6,13.4,mixf(-1,5,e))],k); g=bez([(19.5,43,118),(12,30,80),(mixf(3,1,e),mixf(15,12.0,e),40)],k); w.camera(c,g,mixf(44,40,k),mixf(.10,0,k),mixf(56,mixf(27,21,e),k),.07*k); F.w.ec.sol(t,(0,0,30),(34,0,40)); F.pluie(t,(1,16,26),(44,40,46)); w.lum(0,(-9,17,16),(0,10,26),16,(.55,.70,1),6); w.lum(1,(16,20,46),(0,11,26),30,(1,.25,.40),7); F.g['flash']=.35*exp(-s*9); F.g['zoom']=.10*exp(-s*6)
# 4 ---- « Moi, c'est Elias. »
@shot(13.35,17.7)
def s4(F,w,t,s,q):
    F.base('rue loin','nuit',t=t,who='E'); E=F.E; tourne(E,0,0,20,pi); r=ss(2.3,3.2,s); E.idle(t,hx=mixf(.05,.30,r),hy=mixf(.22,-.08,ss(.1,1.0,s)),hz=.06*r,lean=.06); E.expr(eye=mixf(.78,.55,r)*bl(s,.55,2.2,3.7),look=(mixf(.3,0,ss(.2,.8,s)),mixf(0,-.9,r)),brow=.25+.25*r,slant=-.30-.2*r,smile=-.35+.5*pulse(s,2.7,.35)); 
    w.lum(0,(-9,17,8),(0,12,20),24,(1,.80,.66),5); w.lum(1,(10,15,29),(0,12,20),40,(1,.22,.45),6); w.camAt((0,12.35,20),(mixf(.53,.50,q),mixf(.455,.44,q)),mixf(18.5,12.4,io(q)),.16-.26*q,.03,32,.20); F.pluie(t,(0,13,24),(34,30,34),1.0,False); w.gouttes.o.hide_render=True
# 5 ---- la main se recoud
@shot(17.7,20.45)
def s5(F,w,t,s,q):
    F.base('rue loin','nuit',t=t,who='E'); E=F.E; tourne(E,0,0,20,pi); E.stand(t,.6,lean=.10); E.headPose(.45,.10,.05); E.expr(eye=.5,look=(-.2,-1),brow=.4,slant=-.4); E.bras(1); E.bras(0,(1.15,4.0+.06*sin(t*2),4.1),(1,-.7,-.2),(-.25,1,.12),(-.10,.1,1),'open'); k=ss(.25,.9,s); z=ss(1.55,2.75,s); E.veines(1.2*k+2.2*z,t,(1,.30,.10)); h=F.pt(E.arm[0].wr,(0,-.9,.3)); el=F.pt(E.arm[0].el,(0,-1.0,.3))
    n,m=w.fr2.n,w.fr2.m; r=w.fr2.r; u=((r[:,:1]+t*(.55+.4*r[:,1:2]))%1.2)-np.linspace(0,.26,m)[None]; a=r[:,2:3]*6.28+u*7; A=np.array(el)[None,None]; B_=np.array(h)[None,None]; ax=(B_-A)/np.linalg.norm(B_-A); e1=np.cross(ax,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); rad=(.72+.35*r[:,3:4])*(1.25-.4*u); P=A+(B_-A)*(u[...,None]*1.5-.25)+e1*(np.sin(a)*rad)[...,None]+e2*(np.cos(a)*rad)[...,None]; setglow(w.braise,(1,.32,.10),16+20*z); w.fr2.put(P,.032*k*np.sin(pi*np.clip(u,0,1))**.6)
    w.et.snow(t*1.0,(h.x,h.y+1,h.z),(5,8,5),v=(.2,3.4,0),sz=.024*k,turb=.4); w.lum(0,(-8,16,8),(0,12,20),16,(.45,.72,1),5); w.lum(1,(10,15,29),(0,12,20),30,(1,.22,.45),6); w.lum(2,(h.x*1.0,h.y+.5,h.z-3.4),(0,12,20),(2.5+6*z)*k,(1,.38,.14),1.4); p=v3((h.x,h.y+.2,h.z),(h.x,h.y,h.z),z); w.camAt(p,(mixf(.52,.5,q),mixf(.50,.48,q)),mixf(13.5,2.9,z**1.6),mixf(-.12,.20,q),mixf(.10,-.04,q),36,.13); F.halo_(tuple(h+V(0,0,-1.0)),mixf(3,7,z),(.22+.25*z)*k,(1,.36,.14)); F.pluie(t,(0,13,20),(30,30,30),.9,False); F.g['flash']=1.0*ss(.90,1,z)**2; F.g['bloom']=1+.3*z; F.g['zoom']=.12*z**3
# 6 ---- le toit : projete contre le grillage
@shot(20.45,24.35)
def s6(F,w,t,s,q):
    hit=1.05; F.base('toit loin','soir',t=t,who='EDMSNV'); E=F.E; u=s-hit
    for H,x,z,d in((F.D,0,17,0),(F.M,7.5,20,.2),(F.S,-7.0,19,-.15),(F.N,-12.6,15,-.2),(F.V,13.8,16,.3)): ph=d*4+s*2.6; k=ss(0,.3,s); pas(H,ph,.9,t); tourne(H,x*.95,0,z+H.walkZ(ph)*.75-7,0); H.cape(t,(.35,-.15),.04)
    F.N.bras(1,(1.9,3.9,2.6),(1,-.6,-.4),(-.3,.8,.4),(-.3,0,1),'fist')
    if u<0: a=ss(0,1,s/hit); p=V(mixf(-2,0,a),mixf(3.5,2.2,a)+2.6*sin(pi*a),mixf(16,45.6,s/hit)); E.stand(s*3,.4,lean=-.5,feet=((-1.3,2.0,2.4),(1.3,2.9,1.6)),ft=(-.5,-.3)); E.headPose(.35,0,0); [E.bras(i,(3.4,4.2,3.4),(1,-.2,-.4),(.2,.6,1),(-1,0,0),'open') for i in(0,1)]; tourne(E,p.x,p.y,p.z,pi,-.35)
    else: b=exp(-u*7)*cos(u*24); d=ss(.10,.55,u); assis(E,t,lean=mixf(-.1,-.22,d),hd=mixf(-.35,.50,d)); [E.bras(i,v3((4.6,3.4,-.6),(2.9,-.2,1.6),d),(1,-.2,-.5),(.3,-.5,.6),(-1,0,0),'relax') for i in(0,1)]; tourne(E,0,mixf(2.4,0,d*d),46.4-.5*b,pi,-.10*(1-d))
    E.expr(eye=.12 if u>0 else .9,brow=.2,slant=-.7,dents=1 if u>0 else 0,cri=.8 if u<0 else 0,sang=.7 if u>0 else .3); w.pou.burst(u,(0,7,47.5),(0,3,-7),(16,14,10),(0,-9,0),1.2,.085,2.0,5); setglow(w.braise,(1,.45,.15),9); w.et.burst(u,(0,8,48),(0,4,-8),(20,16,12),(0,-22,0),.9,.05,1.4,3)
    if s<2.35: c=bez([(-9,5.5,13),(-13,5,24),(-10.5,5.2,31)],s/2.35); g=v3((-2,8,22),(-.3,5.6,46),io(s/1.0)); w.camera(c,g,52,mixf(-.12,.05,s/2.35),None,0)
    else: a=(s-2.35)/1.55; w.camAt((0,5.4,44.6),(mixf(.22,.26,a),mixf(.74,.72,a)),mixf(19,22,a),pi+.16-.12*a,mixf(.12,.06,a),46,.03,fd=30)
    if s>=2.35: w.lum(0,(-6,16,52),(0,8,20),70,(1,.50,.22),10)
    else: q0=V(E.root.location); w.lum(0,(q0.x-10,14,q0.z-14),tuple(q0+V(0,7,0)),46,(1,.66,.42),7); w.lum(1,(q0.x+12,10,q0.z-6),tuple(q0+V(0,7,0)),18,(.55,.40,1),6)
    w.et2.snow(t,(0,10,30),(46,22,44),v=(1.2,.5,-.6),sz=.045); F.kick(t,.9*exp(-u*5) if u>0 else 0); F.g['flash']=.9*exp(-s*7)+.30*exp(-max(0,u)*14)*(u>0); F.g['zoom']=.10*exp(-s*8)+.14*exp(-max(0,u)*7)*(u>0); F.ray((160,110,300),.5)
def pile(F,t,E=True,dz=0):
    """Elias au pied du grillage, les autres devant lui"""
    assis(F.E,t,lean=-.16,hd=.35); [F.E.bras(i,(2.9,-.2,1.6),(1,-.2,-.5),(.3,-.5,.6),(-1,0,0)) for i in(0,1)]; tourne(F.E,0,0,46.4,pi)
# 7 ---- « Alors, le cafard ? On recommence ? »
@shot(24.35,28.0)
def s7(F,w,t,s,q):
    F.base('toit loin','soir',t=t,who='EDMSNV'); pile(F,t); D=F.D; m=mouth('d',t)
    for H,x,z,f in((F.M,6.6,27.6,-.1),(F.S,-6.4,28,.15),(F.N,-12,24.5,.3),(F.V,12.6,25,-.25)): H.idle(t+x,hx=.12,hy=.08*sin(t+x)); tourne(H,x,0,z,f)
    F.M.expr(rictus=1,eye=.8,slant=.4,look=(-.2,-.5)); F.S.expr(rictus=.7,eye=.55,slant=.2,look=(.2,-.4)); F.V.expr(eye=.6,slant=.4,look=(-.3,-.5)); F.N.expr(eye=.6,look=(.9,-.2),brow=.4,slant=-.3); F.N.bras(1,(1.9,3.9,2.6),(1,-.6,-.4),(-.3,.8,.4),(-.3,0,1),'fist'); F.M.bras(0,(1.0,2.2,2.6),(1,-.2,-.6),(-1,.2,.1),(0,-.2,-1),'fist'); F.M.bras(1,(1.0,2.6,2.8),(1,-.2,-.6),(-1,0,.2),(0,-.2,-1),'relax')
    r=ss(1.9,2.6,s); D.idle(t,hx=.20+.05*m,hy=.10*sin(t*1.5),hz=mixf(.02,.20,r),lean=mixf(.05,.18,r)); D.bras(0,(2.6,1.0,.4),(1,.2,-.9),(-.4,-.8,.4),(-1,0,-.2)); D.bras(1,v3((2.6,1.0,.4),(2.2,3.6+.25*m,3.2),r),(1,-.4,-.4),(-.1,.2,1),(-.1,1,0),'open' if r>.3 else 'relax'); D.expr(eye=.62*bl(s,.5,1.75),look=(0,-.55),slant=.42,brow=.1+.5*r,rictus=1,mouth=m); tourne(D,0,0,30,0); D.cape(t,(.35,-.15),.05)
    w.lum(0,(-8,15,45),(0,10,28),60 if s<1.55 else 36,(1,.52,.24),8); w.lum(1,(10,17,14),(0,11,30),50 if s<1.55 else 30,(.55,.25,1),6)
    if s<1.55: a=s/1.55; w.camAt((0,9.6,30),(.50,mixf(.50,.48,a)),mixf(16.5,14,eo(a)),pi-.50+.16*a,.26,50,.03)
    else: a=(s-1.55)/2.1; w.camAt((0,12.5,30.3),(mixf(.47,.5,a),mixf(.45,.44,a)),mixf(15,11.6,a),pi+.22-.10*a,.10,32,.19)
    w.et2.snow(t,(0,10,32),(40,22,34),v=(1.2,.5,.6),sz=.045)
S[-1]['c']=[24.35,25.9,28.0]
# 8 ---- Marcus, et Noah qui filme sans regarder
@shot(28.0,32.7)
def s8(F,w,t,s,q):
    F.base('toit loin','soir',t=t,who='MNV'); M,N=F.M,F.N; m=mouth('m',t); la=ss(3.1,3.3,s)
    M.stand(t,1,lean=.16+.10*m-.30*la,y=.10*abs(sin(t*11))*la); M.headPose(.16-.40*la+.05*m,.10*sin(t*3),.10*sin(t*4)); M.bras(0,(mixf(1.0,3.2,la),2.4,2.6-la),(1,-.2,-.6),(-1,.2,.1),(0,-.2,-1),'fist'); M.bras(1,v3((2.0,4.4+.5*m,3.0),(1.3,1.2,1.9),la),(1,-.4,-.4),(-.5,.6,.8) if la<.5 else (-1,-.2,.2),(-.7,.1,.4),'point' if la<.5 else 'open'); M.expr(cri=max(.15,m)*1.0,eye=mixf(.9,.25,la)*bl(s,1.4),slant=.7*(1-la),brow=.5*la,look=(0,-.3)); tourne(M,0,0,30,-.05)
    N.idle(t,hx=.10,hy=mixf(.05,.60,ss(3.0,3.8,s)),lean=.04); N.bras(1,(1.7,4.3+.05*sin(t*8),2.7),(1,-.6,-.4),(-.2,1,.1),(-.1,0,1),'fist'); N.bras(0); N.tel.rotation_quaternion=XYZ(0,pi,0); N.expr(eye=.75*bl(s,3.2,4.2),look=(mixf(-.2,.9,ss(3.0,3.7,s)),-.3),brow=.7,slant=-.55,smile=-.8); tourne(N,-6.8,0,24,.05); F.V.idle(t,hx=.1); F.V.expr(eye=.6,slant=.4); tourne(F.V,9.5,0,22,-.2)
    w.lum(0,(-8,15,45),(0,10,28),40,(1,.52,.24),8); w.lum(1,(10,17,14),(0,11,30),36,(1,.25,.15),6); z=io((s-2.9)/.9); w.camAt(v3((0,12.9,30.3),(-6.6,11.6,24.6),z),(mixf(.56,.50,z),mixf(.45,.46,z)),mixf(mixf(15.5,13.5,s/3),mixf(15.5,13.5,cl((s-3)/1.7)),z),pi+mixf(-.16,.10,z),.05,33,.18); w.et2.snow(t,(0,10,32),(40,22,34),v=(1.2,.5,.6),sz=.045)
# 9 ---- la gravite violette, l'os qui craque
@shot(32.7,37.0)
def s9(F,w,t,s,q):
    hit=H2-32.7; u=s-hit; XR=.62; k=ss(.25,.9,s)*(1 if u<0 else exp(-u*2)); tt=ralenti(s,.9,hit-.25,hit-.02,1.2,.22); F.base('toit loin','soir',t=t,who='EDMSNV'); D,E=F.D,F.E; tourne(D,-3.2,0,31,.10); r=ss(.1,.6,s); sl=ss(hit-.12,hit,s); D.stand(t,1,lean=.06+.10*sl); D.headPose(.02-.12*k,.08,.12); D.bras(1,v3((2.6,1.0,.4),v3((1.6,5.4,3.4),(1.6,1.4,3.8),sl),r),(1,-.4,-.4),(-.1,mixf(.9,-.5,sl),.8),(0,-.2,1) if sl<.5 else (0,-1,.2),'open' if sl<.5 else 'fist'); D.bras(0,(2.6,1.0,.4),(1,.2,-.9),(-.4,-.8,.4),(-1,0,-.2)); D.expr(eye=.8,slant=.5,rictus=1,look=(.1,.3*k)); D.cape(t,(.2,-.2),.45*k)
    for H,x,z,f in((F.M,-10.5,25.5,.25),(F.S,-17.5,30,.45),(F.N,-21,24,.5),(F.V,-15.5,21,.35)): H.idle(t+x,hx=-.05); tourne(H,x,0,z,f)
    F.N.bras(1,(1.9,3.9,2.6),(1,-.6,-.4),(-.3,.8,.4),(-.3,0,1),'fist')
    up=io((s-.35)/1.5); y=11*up; c=V(1.2,y,44)
    if u<0: E.stand(tt*1.5,.8,lean=-.35,feet=((-1.3,2.3,.9),(1.4,1.7,-.4)),ft=(.6,.7)); E.headPose(-.35+.1*sin(tt*2),.1,.1); E.bras(0,(4.3,2.6,.3),(1,-.1,-.6),(.6,-.4,.5),(-1,0,0),'open'); E.bras(1,(4.2,1.8,-.4),(1,-.1,-.6),(.6,-.6,.3),(-1,0,0),'open'); tourne(E,c.x,mixf(c.y,0,ss(hit-.12,hit,s)**2),c.z,pi+.5*sin(tt*.8),.2*sin(tt)); E.expr(eye=.85,wide=1.05,brow=.5,slant=-.6,dents=.8,sang=.7)
    else: E.stand(t,.2,y=-4.0,lean=1.0,feet=((-1.6,.9,-3.2),(1.6,.9,-2.6)),ft=(1.3,1.3)); E.headPose(-.2,.5,.2); E.bras(0,(3.4,3.3,3.2),(1,.6,-.2),(.4,1,.4),(-.2,-1,0),'open'); E.bras(1,(3.3,3.2,2.9),(1,.6,-.2),(.4,1,.4),(-.2,-1,0),'relax'); tourne(E,1.2,0,44,pi-.4); E.expr(eye=0,slant=-.7,cri=1,sang=1)
    if u<0: w.bulle(c+V(0,8,0),8.6,1.1*k); g=np.array(c)+np.array([0,8,0]); h=F.pt(D.arm[1].wr,(0,-1.2,0)); w.fv.eclair(s,[tuple(h)]*w.fv.n,g+(w.fv.r[:,:3]-.5)*np.array([11,13,8]),.9,.085*k,3); 
    w.cailloux(tt,(0,0,38),(34,0,20),9*up if u<0 else 9*max(0,1-u*4)**.5,.30); w.onde(u,(1.2,.2,44),(.55,.2,1),30,3,.9,1.3); w.fissures((1.2,.05,44),30*eo(u/.12),1.3*exp(-max(0,u)*1.3)*(u>0),(.55,.18,1),.9); w.pou.burst(u,(1.2,1,43),(0,5,0),(24,16,18),(0,-14,0),1.6,.26,2.0,7); setglow(w.viol,(.55,.16,1),11)
    w.lum(0,(-9,15,49),(-2,10,31),40,(1,.52,.24),8); w.lum(1,(8,12,38),(-3,10,31),36*k,(.55,.18,1),5); w.lum(2,(-4,6,34),(1,9,44),50*k,(.55,.18,1),5)
    a=s/hit; w.camAt((-1,mixf(7.5,10.5,ss(0,.8,a)),38),(.5,mixf(.56,.54,a)),mixf(34,36,a),mixf(-1.36,-1.02,io(cl(a))),mixf(.10,.20,ss(0,1,a)),48,.02) if u<0 else w.camAt((.9,3.6,43),(.5,.54),mixf(15,18.5,eo(u)),-.75-.10*u,-.24,44,.04)
    if 0.04<u<XR: # radiographie
        a=(u-.04)/(XR-.04); F.base('','vide',t=t); [setattr(o,'hide_render',False) for o in F.xr.children_recursive]; F.xr.location=(0,300,0); br=ss(.10,.24,a)+.10*sin(a*40)*exp(-a*6); F.xb.rotation_quaternion=XYZ(0,0,.62*br); F.xb.location=(.55*br,-.15*br,0); F.xa.rotation_quaternion=XYZ(0,0,-.14*br); setglow(F.xm,None,4+22*exp(-abs(a-.20)*16)); F.xs.k.default_value=.40+1.6*exp(-abs(a-.20)*14); setglow(w.braise,(.6,.88,1),14); w.et.burst((a-.17)*.6,(.1,300,0),(0,0,3),(9,9,7),(0,-3,0),.6,.07,2.5,.6); w.camAt((.1,299.4,0),(.5,.47),mixf(17,13.6,a),.18-.2*a,.03,40,.0,roll=.10-.14*a); F.kick(t,.35*exp(-abs(a-.2)*8)); F.g['zoom']=.08*exp(-abs(a-.2)*10)
    else: F.kick(t,(.8*exp(-(u-XR)*5) if u>=XR else 0) if u>0 else .10*k)
    F.g['flash']=.9*exp(-max(0,u)*22)*(u>=0)+.35*exp(-max(0,u-XR)*12)*(u>XR); F.g['zoom']=max(F.g.get('zoom',0),.18*exp(-max(0,u-XR)*7)*(u>XR)); w.et2.snow(tt,(0,10,36),(46,24,34),v=(.8,1.6*k,.3),sz=.05) if not .04<u<XR else None
S[-1]['c']=[32.7,H2+.04,H2+.62,37.0]
# 10 ---- pas de cicatrice : le bras se recoud, la camera tourne, la nuit tombe
@shot(37.0,41.45)
def s10(F,w,t,s,q):
    n=ss(1.9,4.2,s); F.base('toit loin','soir','nuit',n,t=t,who='E'+('DMSNV' if s>1.75 else '')); E=F.E; genoux(E,t,1,lean=.42,hd=.30); tourne(E,1.2,0,44,pi-.4); k=ss(.1,.5,s)*(1-ss(1.6,2.6,s)); E.bras(1,(1.0,1.6,2.7),(1,-.2,-.7),(-1,-.2,.2),(0,-.2,-1),'open'); E.bras(0,v3((2.0,1.3,3.1),(1.5,2.2,3.4),ss(.4,1.4,s)),(1,-.3,-.5),(-.2,-.1,1),(-.2,1,0),'relax' if s<.6 else 'open'); E.veines(1.5*k,t,(1,.30,.10)); E.expr(eye=.45*bl(s,.9),look=(-.2,-.9),brow=.5,slant=-.6,dents=.8*(1-ss(.8,1.5,s)),smile=-.7,sang=1-ss(1.2,2.4,s)*.95,tear=ss(1.8,3,s)*.0)
    h=F.pt(E.arm[0].wr,(0,-.4,.2)); el=F.pt(E.arm[0].el); m=w.fr2.m; r=w.fr2.r; u=((r[:,:1]+t*(.6+.4*r[:,1:2]))%1.2)-np.linspace(0,.26,m)[None]; a=r[:,2:3]*6.28+u*7; A=np.array(el)[None,None]; B_=np.array(h)[None,None]; ax=(B_-A)/np.linalg.norm(B_-A); e1=np.cross(ax,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); rad=.85+.45*r[:,3:4]; setglow(w.braise,(1,.32,.10),16); P=A+(B_-A)*(u[...,None]*1.7-.3)+e1*(np.sin(a)*rad)[...,None]+e2*(np.cos(a)*rad)[...,None]; (w.fr2.put(P,.040*k*np.sin(pi*np.clip(u,0,1))**.6) if k>.02 else None)
    if k>.02: w.et.snow(t,(h.x,h.y+1.5,h.z),(6,9,6),v=(.2,3.6,0),sz=.026*k,turb=.4); w.lum(2,(h.x-1.5,h.y+2.5,h.z-3),tuple(h),3.5*k,(1,.38,.14),1.4)
    if s>1.75:
        for H,x,z,d in((F.D,-1,30,0),(F.M,7.5,27,1),(F.S,-7.0,28,2),(F.N,-13,31,3),(F.V,13.8,26,4)): ph=d+s*2.5; pas(H,ph,.9,t); tourne(H,x*.95,0,z-H.walkZ(ph)*.9+4,pi); H.cape(t,(.35,-.15),.04)
        N=F.N; hs=ss(2.2,2.9,s)*(1-ss(3.7,4.3,s)); N.stand(t,1); N.headPose(.1,2.2*hs*.55,0); N.bras(0); N.bras(1); tourne(N,-10.5,0,33,pi-1.1*hs); N.expr(eye=.8,brow=.8,slant=-.6,smile=-.8,look=(.5,-.3))
    w.lum(0,(-10,15,46),(1,6,44),mixf(36,8,n),v3((1,.52,.24),(.45,.6,1),n),8); w.lum(1,(12,14,50),(1,7,44),mixf(30,30,n),v3((1,.35,.2),(1,.12,.25),n),7)
    if s<1.75: a=s/1.75; w.camAt((h.x-.4,mixf(h.y+.8,h.y+2.4,a),h.z+.6),(.5,mixf(.56,.54,a)),mixf(12.5,14.5,a),-.85+.45*a,-.06,36,.10)
    else: a=(s-1.75)/2.7; e=io(a); w.camAt((1.2,mixf(6.2,7,e),43.5),(mixf(.50,.42,e),mixf(.56,.72,e)),mixf(15,34,e),mixf(-.75,-1.48,e),mixf(-.02,-.24,e),44,.05*(1-e))
    if n>.3: F.pluie(t,(1,16,40),(44,40,44),n)
    F.g['flash']=.12*exp(-s*8)
S[-1]['c']=[37.0,38.75,41.45]
# ---- la cuisine
def fenetre(F,t): F.pluie(t,(1,14,44),(50,40,40),1.0,False); F.w.vap[0].hide_render=F.w.vap[1].hide_render=False; [setattr(o,'scale',(1+.12*sin(t*1.7+i),1+.10*sin(t*2.3+i*2),1)) for i,o in enumerate(F.w.vap)]; [setattr(o,'rotation_quaternion',XYZ(0,t*.5+i,0)) for i,o in enumerate(F.w.vap)]
def deux(F,t,ex=5.0,ez=12.0,lx=-.6,lz=12.2,ey=-.9,ly=.9): tourne(F.E,ex,0,ez,pi+.0-ey*-1 if 0 else pi+ey*-.0-.0); 
# 11 ---- on traverse la vitre
@shot(41.45,44.35)
def s11(F,w,t,s,q):
    F.base('cuisine loin','maison',t=t,who='EL'); F.g['exp']=.80; L,E=F.L,F.E; k=io(s/2.2); tourne(L,-1.2,0,10.4,mixf(.55,1.25,ss(1.0,1.8,s))); L.idle(t,hx=mixf(.22,.04,ss(.7,1.2,s)),hy=mixf(-.1,.35,ss(.8,1.4,s))); m=mouth('l',t); L.bras(0,(1.2,2.6,2.6),(1,-.2,-.6),(-.5,.2,1),(-.3,1,0)); L.bras(1,(1.5,2.4+.2*sin(t*5)*(s<1),2.6),(1,-.2,-.6),(-.3,-.4,1),(-1,0,0),'fist'); L.expr(eye=.95*bl(s,.9,2.2),smile=1.0,mouth=m*.9,brow=.4,slant=-.2,look=(-.3,.1)); ph=1.0+s*2.2; pas(E,ph,.6*(1-ss(1.6,2.3,s)),t); tourne(E,mixf(-9,-4.6,eo(s/2.4)),0,mixf(-13,-5.0,eo(s/2.4)),.45); E.headPose(.28,.1,0); E.expr(eye=.6*bl(s,1.6),look=(-.3,-.7),brow=.4,slant=-.4,sang=.6)
    w.lum(0,(-10,18,-10),(0,9,10),34,(1,.72,.45),9); w.lum(1,(2,14,30),(0,10,12),12,(.45,.6,1),8); w.lum(2,(6.5,16,18.5),(-1,11,10),9,(1,.72,.5),3); fenetre(F,t); c=bez([(-9,26,86),(6,16,52),(3.0,12.8,25),(5.0,12.5,17.4)],k); g=bez([(2,12,20),(2,12,10),(1.0,11.4,4),(-5.6,10.8,.2)],k); w.camera(c,g,mixf(40,46,k),mixf(.10,0,k),mixf(66,14,k),.03+.05*k); F.pluie(t,(c.x,16,max(34,c.z-12)),(40,36,26),1.0,False,push=None); F.ray((1.5,15,2.5),.07)
# 12 ---- « Attends. C'est quoi, ce sang ? »
@shot(44.35,50.75,3.3)
def s12(F,w,t,s,q):
    F.base('cuisine loin','maison',t=t,who='EL'); F.g['exp']=.80; L,E=F.L,F.E; a=ss(1.2,2.0,s); tourne(L,-.3,0,12.6,pi-.55+.15*a-.35); m=mouth('l',t); me=mouth('e',t); L.stand(t,1,lean=.05+.10*a); L.headPose(.06+.04*m,-.10-.20*a+.05*sin(t*2)*m,.12*a); L.bras(1); wp=ss(2.6,3.2,s)*(1-ss(5.0,5.5,s)); L.bras(0,v3((3.0,.8,1.2),(3.3,4.9+.12*sin(t*6)*(s>3.3),4.5),wp),(1,-.4,-.3),(.35,.75,.75),(-.6,-.1,.8) if 0 else (.6,-.2,.6),'open' if wp>.3 else 'relax'); L.expr(eye=mixf(.9,1.0,a)*bl(s,.5,2.5,4.4),wide=1+.08*a,smile=.9-1.6*a,mouth=m*.9,brow=.3+.5*a,slant=-.3-.4*a,look=(-.45,.05))
    tourne(E,5.1,0,12.0,pi+.55+.2); r=ss(4.0,4.4,s); E.stand(t,1,lean=.04); E.headPose(.12,mixf(-.10,.42,r)*-1,.06*r); E.bras(0); E.bras(1); E.expr(eye=.72*bl(s,3.5,5.0,5.2),look=(mixf(.35,-.5,r),mixf(.2,-.5,r)),mouth=me,smile=.5*r,brow=.35,slant=-.4,sang=.75*(1-.9*ss(4.4,5.2,s)))
    w.lum(0,(-9,17,-4),(1,10,12),10,(1,.70,.42),7); w.lum(1,(3,16,24),(2,11,12),14,(.40,.6,1),8); fenetre(F,t)
    if s<3.3: a=s/3.3; w.camAt((-.1,11.3,12.4),(mixf(.44,.47,a),mixf(.455,.44,a)),mixf(16,12.6,a),-.30+.16*a+0,.03,33,.17)
    else: a=(s-3.3)/3.1; w.camAt((4.9,12.0,12.0),(mixf(.55,.52,a),mixf(.46,.45,a)),mixf(15,12.4,a),.34-.14*a,.03,33,.17)
# 13 ---- la promesse
@shot(50.75,57.35,2.55,4.35)
def s13(F,w,t,s,q):
    F.base('cuisine loin','maison',t=t,who='EL'); F.g['exp']=.80; L,E=F.L,F.E; me=mouth('e',t); tourne(E,4.6,0,12.4,pi+.75); r=ss(.1,.7,s); E.stand(t,1,lean=-.03,y=.03*sin(t*3)*me); E.headPose(-.06,-.10+.05*sin(t*1.8),.03); f=ss(4.4,5.2,s); E.bras(1); E.bras(0,v3((2.9,1.0,1.4),(1.0,3.0+.2*me,3.4),ss(.4,1.0,s)),(1,-.2,-.6),(-.6,.5,.6),(-.4,-.2,-1),'fist'); E.expr(eye=.92*bl(s,.3,2.6,4.6),smile=.9,mouth=me,brow=.35,slant=.10,look=(.35,.15)); tourne(L,-.8,0,12.8,pi-.85); L.idle(t,hx=.03,hz=.08); L.expr(eye=.85*bl(s,1.0,3.4,5.0),smile=1.1,brow=.7,slant=-.55,look=(-.4,.25),tear=0)
    w.lum(0,(-7,17,-4),(1,10,12),10.5,(1,.70,.42),7); w.lum(1,(3,16,24),(2,11,12),16,(.40,.6,1),8); fenetre(F,t)
    if s<2.55: a=s/2.55; w.camAt((4.5,12.15,12.2),(mixf(.50,.51,a),mixf(.45,.44,a)),mixf(14.5,11.8,a),.55-.12*a,-.04,32,.18)
    elif s<4.35: a=(s-2.55)/1.8; w.camAt((15.2,14.0,13.7),(mixf(.44,.52,a),mixf(.41,.385,a)),mixf(8.9,7.3,a),mixf(-.12,.14,a),.03,34,.10); w.lum(0,(8,18,2),(15,14,13.7),9,(1,.75,.5),5)
    else: a=(s-4.35)/2.25; w.camAt((1.9,11.2,12.6),(.5,mixf(.52,.50,a)),mixf(24,20.5,a),mixf(.10,-.06,a),mixf(.03,.0,a),38,.09,fd=mixf(24,20.5,a))
# 14 ---- « Reste en vie, Elias. »
@shot(57.35,62.15)
def s14(F,w,t,s,q):
    F.base('cuisine loin','maison',t=t,who='EL'); F.g['exp']=.80; L,E=F.L,F.E; m=mouth('l',t); r=ss(0,.9,s); tourne(E,mixf(4.0,2.7,r),0,13.2,pi+1.25); E.stand(t,.6,lean=.14*r); E.headPose(.30*r,-.05,.22*r); [E.bras(i,v3((3.2,.9,1.2),(1.9,2.4,3.2),ss(1.4,2.4,s)),(1,-.1,-.5),(-.8,.2,.6),(-.5,0,-1)) for i in(0,1)]; E.expr(eye=0 if s>1.3 else .5,smile=.3,brow=.5,slant=-.5,mouth=0); tourne(L,mixf(-.6,.5,r),0,mixf(12.2,11.1,r),pi-1.10); L.stand(t,.6,lean=.12*r); L.headPose(.16*r+.03*m,.05,-.22*r); L.bras(0,v3((3.2,1,1.2),(2.2,5.6,3.7),r),(1,-.3,-.2),(-.5,.5,.7),(-.4,-.3,-1),'open'); L.bras(1,v3((3.2,1,1.2),(1.5,3.0,3.8),r),(1,-.2,-.4),(-.9,.1,.5),(-.2,0,-1),'open'); L.expr(eye=mixf(.8,.42,ss(1,2,s))*bl(s,.6,3.1),mouth=m*.9,smile=.6,brow=.7,slant=-.6,look=(-.2,-.3),tear=ss(2.4,4.0,s)*.7)
    w.lum(0,(-7,17,-4),(1,10,12),14,(1,.68,.40),7); w.lum(1,(3,16,24),(2,11,12),18,(.40,.6,1),8); fenetre(F,t); e=io((s-3.45)/1.4)
    if s<3.45: a=s/3.45; w.camAt((.7,11.3,11.2),(mixf(.60,.56,a),mixf(.48,.47,a)),mixf(16.5,12.8,a),mixf(-.55,-.80,a),.0,36,.12)
    else: c=bez([(3.6,12.6,17.8),(2.2,12.6,24),(1,17,46),(-2,30,74)],e); w.camera(c,v3((1.7,11.0,12.4),(1.8,10,14),e),mixf(44,40,e),0,None,.02); F.pluie(t,(c.x,18,40),(40,40,32),1.0,False)
S[-1]['c']=[57.35,60.8,62.15]
# ---- la rue, la nuit
CZ=20
def marche(F,t,s,k=1,z=CZ,v=2.6,dx=0):
    """Elias et Elena sous le parapluie rouge, vers la camera"""
    E,L=F.E,F.L; ph=.6+s*v; pas(E,ph,.8*k,t); pas(L,ph*1.0+.35,.8*k,t); zz=z-E.walkZ(ph)*.8; tourne(E,2.9+dx,0,zz,pi); tourne(L,-2.0+dx,0,zz+.3,pi); E.headPose(.02,-.28,.04); L.headPose(.03,.30,-.04)
    for i in(0,1): E.bras(i,(1.05,2.2,3.3),(1,-.1,-.6),(-.9,.1,.6),(-.3,0,-1),'relax')
    F.sac.parent=E.torso; F.sac.location=(0,2.5,3.35); F.sac.rotation_quaternion=XYZ(.1,0,0); [setattr(o,'hide_render',False) for o in F.sac.children]
    L.bras(1); L.bras(0,(2.45,1.1,.7+.35*sin(t*4.2)),(1,-.1,-.6),(-.12,-1,.25),(-.6,0,-1),'relax'); L.grip(F.pp.g,1,(1.9,5.0,2.5),(.02,1,.02)); F.pp.g.parent=L.torso; F.pp.g.location=(1.7,13.0,2.4); F.pp.g.rotation_quaternion=XYZ(.02*sin(t*2),.3,-.05); [setattr(o,'hide_render',False) for o in F.pp.objs]; return zz
# 15 ---- le parapluie rouge
@shot(62.15,66.0,2.35)
def s15(F,w,t,s,q):
    F.base('rue loin','nuit','attaque',ss(1.2,3.4,s),t=t,who='EL'+('D' if s>2.35 else '')); zz=marche(F,t,s,dx=-8.8 if s>2.35 else 0); F.E.expr(eye=.8*bl(s,1.1),smile=1.0,look=(.5,.1),brow=.3); F.L.expr(eye=.85*bl(s,.7,2.0),smile=1.1,look=(-.5,.1),brow=.4); w.ec.sol(t,(0,0,16),(36,0,40)); w.lum(0,(-9,15,4),(0,10,18),16,(1,.60,.42),6); w.lum(1,(9,17,34),(0,11,18),30,(1,.15,.28),7)
    if s<2.35: a=s/2.35; e=io(a); w.camAt((.4,mixf(15,11.2,e),zz),(.5,mixf(.50,.50,e)),mixf(30,24,e),mixf(-.5,.06,e),mixf(-1.15,.02,e),42,.05)
    else: a=(s-2.35)/1.5; D=F.D; tourne(D,-2.6,0,-4,0); D.idle(t,hx=-.02,hz=.05); D.cape(t,(.2,.1),.05); w.camAt((-2.6,11.5,-4),(mixf(-.05,.0,a),mixf(.60,.58,a)),mixf(18,20.5,a),mixf(.02,-.03,a),.03,40,.07,fd=mixf(38,36,a)); F.g['exp']=mixf(1,.9,a)
    F.pluie(t,(0,16,16),(44,40,50))
# 16 ---- « On va voir si tu gueris... de ca. »
@shot(66.0,70.45,2.05)
def s16(F,w,t,s,q):
    F.base('rue loin','attaque',t=t,who='D'); D=F.D; m=mouth('d',t); tourne(D,0,0,0,0); r=ss(2.3,3.2,s); D.stand(t,1,lean=.05+.05*r); D.headPose(.05+.05*m-.10*r,.06*sin(t*1.3),mixf(.06,-.14,r)); D.bras(0,(2.6,1.0,.4),(1,.2,-.9),(-.4,-.8,.4),(-1,0,-.2)); D.bras(1,v3((2.6,1.0,.4),(2.0,4.9,3.5),r),(1,-.5,-.3),(-.2,1,.3),(0,-.2,1),'open' if r>.3 else 'relax'); D.expr(eye=mixf(.55,.85,r)*bl(s,.7,1.9),slant=.5,rictus=1,mouth=m,look=(0,-.05),brow=.3*r); D.cape(t,(.15,-.1),.35*r)
    w.lum(0,(9,16,10),(0,11,0),24,(.50,.62,1),6); w.lum(1,(-9,15,-9),(0,11,0),46,(1,.10,.25),6); ft=ralenti(s,2.6,9,10,1,.10)
    if r>.05: h=F.pt(D.arm[1].wr,(0,-1.6,.9)); setglow(w.viol,None,12); w.fv.eclair(s,[tuple(h)]*w.fv.n,np.array(h)+(w.fv.r[:,:3]-.5)*3.4*r,.32,.022*r,5); w.bulle(tuple(h),1.25*r,1.0*r); w.lum(2,(h.x+1,h.y+1.6,h.z+1.6),(0,12,0),7*r,(.55,.18,1),1.5); F.halo_(tuple(h+V(0,0,-.6)),4*r,.18*r,(.50,.14,1))
    if s<2.05: a=s/2.05; w.camAt((0,12.4,.2),(mixf(.53,.50,a),mixf(.46,.445,a)),mixf(15.5,12.0,a),pi+.20-.16*a,.06,32,.18)
    else: a=(s-2.05)/2.4; w.camAt((-.5,11.4,.8),(mixf(.48,.5,a),mixf(.50,.49,a)),mixf(18,14.2,a),pi-.34+.24*a,.10,38,.08)
    F.pluie(t,(0,14,6),(36,34,36),1.1,tt=66+ft)
# 17 ---- plus rien ne pese : tout s'envole
@shot(70.45,75.55,2.35)
def s17(F,w,t,s,q):
    F.base('rue loin','attaque',t=t,who='EL'); E,L=F.E,F.L; me=mouth('e',t); g=io((s-.15)/2.6); fl=lambda i,h:h*io((s-.10-.05*i)/3.2); z0=CZ-9
    [setattr(c[0],'location',tuple(c[1]+V(0,(5+3*i)*io((s-.3*i)/3.4),0))) for i,c in enumerate(w.cars)]; [setattr(c[0],'rotation_quaternion',XYZ(.10*g*sin(s+i),c[2]+.12*g*s*.3,.22*g*(-1)**i)) for i,c in enumerate(w.cars)]
    ly=6.5*io((s-.3)/3.2); L.stand(t*.8,1,lean=-.10,feet=((-1.0,1.5,-.5*g),(1.1,1.22+.9*g,.3*g)),ft=(.5*g,.3*g)); L.headPose(-.05,.25,.05); L.bras(0,v3((3.2,1,1.2),(4.2,3.2+.3*sin(t*2),1.4),g),(1,-.1,-.5),(.6,.1,.8),(-.4,-1,0),'open'); L.bras(1,v3((2,3,2.4),(4.0,3.8,.6),g),(1,-.1,-.5),(.6,.4,.6),(-.4,-1,0),'open'); tourne(L,-3.2,ly,z0+3,pi-.35+.12*sin(s),-.12*g,.10*g); L.expr(eye=1,wide=1.12,mouth=.35,brow=.9,slant=-.7,look=(-.5,-.4))
    P=F.pp.g; P.parent=w.W; P.location=(-8.2-1.2*g,9.5+9*g,z0+8.5); P.rotation_quaternion=XYZ(.35*g,.5*s,.5*g); [setattr(o,'hide_render',False) for o in F.pp.objs]
    for i,o in enumerate(F.O): r=np.random.RandomState(i+40).rand(4); o.hide_render=False; h=(2.5+11*r[1])*io((s-.10*r[3])/3.0); o.location=(-5+12*r[0],.6+h,z0-5.5+11*r[2]); o.rotation_quaternion=XYZ(s*(r[1]-.5)*2,s*r[0],0)
    ru=max(0,s-.5); tourne(E,mixf(4.4,2.2,ss(.4,4.6,s)),.15*g*sin(t*4)+.5*g,z0+mixf(1.5,2.5,ss(.4,4.6,s)),pi+1.15); E.walk(1+ru*3.0*(1-.5*g),.9,t); E.headPose(-.22-.10*me,.05,.05*sin(t*13)*me); E.bras(1,(2.3,5.0+.2*me,4.0),(1,-.3,-.3),(-.1,.5,1),(-.4,-.8,.2),'open'); E.bras(0,(2.4,4.0,3.9),(1,-.2,-.4),(-.1,.3,1),(-.4,-.8,.2),'open'); E.expr(eye=1,wide=1.10,cri=max(me,.12),brow=.9,slant=-.75,look=(.15,.5),sang=0)
    tt=ralenti(s,.05,99,100,.3,.05); w.gouttes.snow(70.45+.35*s,(0,10,z0-2),(34,26,36),v=(.1,2.6*g,.05),sz=.055,turb=.25); setglow(w.gmat,(.45,.50,1),.8); w.cailloux(s,(0,0,z0),(24,0,22),7*g,.26); setglow(w.viol,None,10); w.bulle((-3.2,ly+7.5,z0+3),8.4,.9*g)
    w.fv.eclair(s,np.array([-3.2,ly+7,z0+3])+(w.fv.r[:,:3]-.5)*np.array([9,13,8]),np.array([-3.2,ly+7,z0+3])+(w.fv.r[:,3:6]-.5)*np.array([15,17,12]),.6,.05*g,9); w.lum(0,(-4,3,z0-6),(-2,12,z0+2),40*g,(.50,.16,1),6); w.lum(1,(10,16,z0+13),(0,10,z0+2),34,(1,.12,.25),7); w.lum(2,(2,14,z0-14),(1,10,z0+2),12,(.6,.65,1),6)
    if s<2.35: a=s/2.35; w.camAt((-.4,mixf(8.5,11.5,a),z0+1.5),(.5,mixf(.58,.56,a)),mixf(28,33,io(a)),mixf(.26,-.08,a),mixf(.02,.16,a),48,.03)
    else: a=(s-2.35)/2.75; w.camAt((2.4,12.7,z0+2.2),(mixf(.60,.55,a),mixf(.47,.455,a)),mixf(17,12.2,a),mixf(.62,.40,a),.06,34,.14); F.kick(t,.07*me)
    F.g['zoom']=.10*exp(-s*7)
# 18 ---- « Ferme les yeux, mon coeur. »
@shot(75.55,78.83)
def s18(F,w,t,s,q):
    F.base('rue loin','attaque',t=t,who='L'); L=F.L; m=mouth('l',t); z0=CZ-9; tourne(L,-3.2,6.5+.25*sin(s),z0+3,pi-.35); L.stand(t*.6,.7); L.headPose(.14,.10*sin(s*.9),.10); L.bras(0,(2.7,4.2,3.7),(1,-.3,-.3),(-.1,.2,1),(-.3,-.9,.3),'open'); L.bras(1,(3.8,1.6,.6),(1,-.1,-.5),(.5,-.5,.6),(-.4,-1,0),'open'); L.expr(eye=.78*bl(s,.95,2.55),mouth=m*.85,smile=1.05,brow=.75,slant=-.62,look=(-.2,-.45),tear=ss(.6,2.6,s))
    w.gouttes.snow(75.5+.10*s,(-3,18,z0),(18,16,18),v=(.1,1.6,.05),sz=.045,turb=.12,clear=((-3.2,18.5,z0-.5),3.2)); setglow(w.gmat,(.50,.50,1),1.0); [setattr(o,'hide_render',False) or setattr(o,'location',(p[0],p[1]+.15*sin(s+i),p[2]+z0)) or setattr(o,'rotation_quaternion',XYZ(s*.4,i,s*.3)) for i,(o,p) in enumerate(zip(F.O,((-6.6,20.6,1),(.4,16.2,.5),(-7.4,15.6,4),(1.4,21.0,5))))]
    w.lum(0,(-8,24,z0-9),(-3.2,18,z0+3),20,(1,.72,.52),6); w.lum(1,(4,14,z0-2),(-3.2,18,z0+3),14,(.50,.18,1),5); w.lum(2,(3,24,z0+12),(-3.2,18,z0+3),40,(1,.15,.30),6); w.camAt((-3.2,17.6,z0+2.6),(mixf(.51,.5,q),mixf(.46,.445,q)),mixf(14.5,9.6,q),.10-.14*q,.06,31,.19); F.g['exp']=1-.35*ss(.9,1,q)
# 19 ---- le poids du ciel
@shot(78.83,81.0)
def s19(F,w,t,s,q):
    u=t-H3; F.base('rue loin','attaque',t=t,who='E'); E=F.E; z0=CZ-9; P=V(-1,0,z0+16); hit=exp(-max(0,u)*1.3); E.stand(t,.5,lean=.35*ss(0,.2,u),y=-1.6*ss(.05,.35,u),feet=((-1.3,1.22,1.4),(1.4,1.22,-1.4))); E.headPose(-.1,0,0); [E.bras(i,v3((2.4,4.6,3.9),(3.6,3.4,2.4),ss(0,.2,u)),(1,-.3,-.3),(.1,.5,1),(-.4,-.8,.2),'open') for i in(0,1)]; tourne(E,1.6,0,z0-6+1.4*eo(u/.7)*-1,-.12)
    [setattr(c[0],'location',tuple(c[1]+V(0,(5+3*i)*max(0,1-(u/(.10+.05*i))**2) if u>0 else 5+3*i,0))) for i,c in enumerate(w.cars)]
    k=1 if u<0 else exp(-u*2.4); w.pilier(P,mixf(2,7.5,eo((u+.1)/.14))*(1+.3*max(0,u)),260,(2.6*k if u>-.08 else 0),(.45,.12,1)); w.fissures((P.x,.05,P.z),60*eo(u/.25),1.6*exp(-max(0,u)*.9)*(u>0),(.60,.22,1),2.2); w.onde(u,(P.x,.2,P.z),(.60,.30,1),62,8,1.3,1.5); w.onde_.hide_render=u<=0; w.pou.burst(u,(P.x,2,P.z),(0,16,-14),(60,40,50),(0,-24,0),2.4,.75,1.0,22); setglow(w.braise,(.70,.40,1),12); w.et.burst(u,(P.x,3,P.z),(0,20,-16),(50,46,50),(0,-34,0),1.8,.12,.9,10); w.cailloux(s,(P.x,0,P.z),(40,0,30),7*max(0,1-u*3)+13*max(0,sin(pi*min(1,max(0,u)/1.5)))*(u>0),.5)
    for i,o in enumerate(F.O): r=np.random.RandomState(i+40).rand(4); o.hide_render=False; h=(2.5+9*r[1])*max(0,1-max(0,u)*(3+3*r[3]))**.6; o.location=(-6+14*r[0],.6+h,z0-3+12*r[2]-6*(1-exp(-max(0,u)*1.5)))
    w.gouttes.snow(75.6,(0,10,z0+4),(34,26,36),v=(0,2,0),sz=.09,turb=.1) if u<0 else F.pluie(t,(0,16,16),(50,44,50),1.1,tt=t+.6*max(0,u)**.5,push=((P.x,8,P.z),20*eo(u/.3)*exp(-u)))
    w.lum(0,(P.x,14,P.z-8),(1.6,9,z0-6),70*k,(.55,.20,1),6); w.camAt((1.6,9.5,z0-6),(.62,mixf(.66,.70,q)),mixf(17,24,eo(max(0,u)/.8)),-.10,.10,54,.02); F.kick(t,2.3*exp(-u*2.8) if u>0 else .1); F.g['flash']=1.1*exp(-max(0,u)*8)*(u>=0); F.g['zoom']=.28*exp(-u*4.5)*(u>=0); F.g['bloom']=1+1.3*k; F.ray((P.x,10,P.z),1.6*k); F.g['exp']=mixf(1,.7,ss(.9,2,u))
# 20 ---- silence : le parapluie retombe, une orange roule
@shot(81.0,85.1)
def s20(F,w,t,s,q):
    F.base('rue loin','attaque',t=t,who='E'); E=F.E; z0=CZ-9; tourne(E,1.6,0,z0-3,-.05); genoux(E,t,.8,lean=.30+.12*ss(1,3,s),hd=.45+.15*ss(1.5,3,s)); [E.bras(i,(2.7,.3,1.7),(1,-.1,-.6),(-.1,-1,.3),(-.4,0,-1)) for i in(0,1)]; d=eo(s/2.6); P=F.pp.g; P.parent=w.W; P.location=(-1.6+1.6*sin(s*2.2)*(1-d),mixf(15,4.3,d),z0+8.5); P.rotation_quaternion=XYZ(mixf(.2,-1.25,d),.4+.3*sin(s*2)*(1-d),mixf(.5*sin(s*2.4),.35,d)); [setattr(o,'hide_render',False) for o in F.pp.objs]
    for i,o in enumerate(F.O): r=np.random.RandomState(i+40).rand(4); o.hide_render=False; roll=eo(s/3.0)*(2+3*r[3]); o.location=(-6.5+14*r[0],.60,z0-1+11*r[2]-(roll if i<8 else 0)); o.rotation_quaternion=XYZ(-roll/.6,0,0)
    o=F.O[0]; k=eo(s/3.4); o.location=(mixf(-3.6,-.9,k),.6,mixf(z0+7,z0-5.4,k)); o.rotation_quaternion=XYZ(-12.4*k/.6,0,0); w.fissures((-1,.05,z0+13),60,.10*exp(-s*.6),(.50,.18,1),2.2); w.ec.sol(t,(0,0,12),(36,0,40)); w.lum(0,(-9,18,4),(1,6,z0),10,(.42,.60,1),7); w.lum(1,(9,16,z0+18),(1,8,z0),22,(1,.12,.22),7); e=io(q); w.camAt((mixf(-.2,.6,e),mixf(5.5,4.6,e),z0+1),(.5,mixf(.56,.58,e)),mixf(33,21,e),mixf(.62,.34,e),mixf(-.26,-.10,e),42,.05,fd=mixf(33,20,e)); F.pluie(t,(0,15,10),(40,36,40),1.05)
# 21 ---- l'oeil
@shot(85.1,87.4)
def s21(F,w,t,s,q):
    k=ss(.7,2.2,s); F.base('rue loin','attaque','rage',k,t=t,who='E'); E=F.E; tourne(E,0,0,8,pi); genoux(E,t,.8,lean=.30,hd=mixf(.42,.12,ss(.6,1.4,s))); [E.bras(i,(2.7,.3,1.7),(1,-.1,-.6),(-.1,-1,.3),(-.4,0,-1),'fist') for i in(0,1)]; E.veines(1.0*k,t,(1,.10,.03)); E.expr(eye=mixf(.45,.95,ss(.6,1.0,s))*bl(s,.55),look=(0,mixf(-.8,.05,ss(.6,1.0,s))),brow=mixf(.6,-.2,k),slant=mixf(-.6,.8,k),fente=1 if s>1.15 else 0,dents=k,tear=1,sang=.8); setglow(w.braise,(1,.22,.06),12); w.et.snow(t,(0,9,8),(12,14,12),v=(.2,4+4*k,0),sz=.045*k,turb=.5)
    w.lum(0,(-7,14,-3),(0,9,8),mixf(16,8,k),(.42,.60,1),5); w.lum(1,(8,10,14),(0,9,8),30,(1,.10,.12),6); w.lum(2,(0,3,2.5),(0,9,8),6*k,(1,.13,.04),4); h=F.pt(E.head,(-.45*k,1.42,1.2)); w.camAt(tuple(h),(.5,mixf(.45,.46,q)),mixf(13,3.6,q**1.5),.06-.1*q,.04,30,.16); F.pluie(t,(0,12,8),(30,30,30),1,False); F.kick(t,.05*k); F.g['flash']=.20*pulse(s,1.15,.06)+.9*ss(2.1,2.3,s)**2; F.ray(tuple(h),.8*k)
# 22 ---- LA TRANSFORMATION
@shot(87.4,95.05)
def s22(F,w,t,s,q):
    hit=H4-87.4; u=s-hit; tt=ralenti(s,2.6,hit-.35,hit-.03,1.1,.24); F.base('rue loin','rage',t=t,who='E'); E=F.E; tourne(E,0,0,8,pi); up=io((s-1.0)/2.9); fl=2.6*up*(1-ss(hit-.12,hit,s)); k=key(s,[(0,.0),(.35,.12),(1.6,.40,'l'),(2.8,.62),(3.8,.90),(hit,1.0)]); 
    if u<0:
        c=ss(.2,1.0,s)*(1-ss(3.2,4.0,s)); y=mixf(-2.75,-.4,up); E.stand(tt*1.5,1,y=y,lean=mixf(.40,-.38,ss(1.4,3.4,s))+.05*sin(s*21)*c,feet=(v3((-1.15,.75,-2.35),(-1.5,1.4,-.7),up),v3((1.15,.75,-2.35),(1.4,1.9,.3),up)),ft=(mixf(1.35,.7,up),mixf(1.35,.5,up))); E.headPose(mixf(.45,-.65,ss(1.4,3.2,s)),.10*sin(s*17)*c,.06*sin(s*13)*c); a=ss(1.2,3.2,s); [E.bras(i,v3((1.5,2.2,2.8),(4.5,2.2+.4*sin(tt*2+i),.2),a),(1,-.1,-.6),v3((-.8,.5,.6),(.7,-.5,.4),a),(-.6,0,-1),'fist' if s<1.4 else 'open') for i in(0,1)]
    else:
        l=eo(u/.25); E.stand(t,1.2,y=-1.35,lean=.38+.05*sin(t*3),feet=((-2.0,1.22,1.3),(1.9,1.22,-1.5))); E.headPose(-.22+.03*sin(t*4),.10*sin(t*1.7),.12); E.bras(0,(4.2,.2,2.4+.1*sin(t*3)),(1,.1,-.7),(.3,-.7,.8),(-1,0,.2),'open'); E.bras(1,(4.0,.6,1.0),(1,.1,-.7),(.4,-.8,.4),(-1,0,.2),'open')
    E.root.location=(0,fl,8); E.monstre(k,lu=.35+.45*ss(3,hit,s)+.8*exp(-max(0,u)*2)*(u>0)); E.veines(mixf(.50,.25,ss(3.2,hit,s)),t,(1,.10,.03)); E.expr(eye=.95,look=(0,.0),slant=.9,brow=-.3,fente=1,cri=(.9 if .9<s<3.6 else 0),dents=1,sang=.8)
    C_=(0,0,8); w1=ss(.3,1.6,s)*(1 if u<0 else exp(-u*3)); F.g['exp']=.82; setglow(w.braise,(1,.075,.018),5.5); w.fr.spirale(tt*1.4,C_,9.5,5.0,30,3,w1,.048,1.5); w.et.snow(tt*1.3,(0,13,8),(24,28,24),v=(.4,9,0),sz=.05*w1,turb=.9) if u<0 else w.et.burst(u,(0,8,8),(0,10,0),(56,44,56),(0,-20,0),2.6,.16,1.1,4); w.et2.burst(u,(0,3,8),(0,14,0),(70,26,70),(0,-26,0),1.8,.10,1.0,3)
    R=key(s,[(0,2),(1.5,14),(hit,24)])+(40*eo(u/.4) if u>0 else 0); w.fissures((0,.05,8),R,(.10+.16*w1 if u<0 else .16+.9*exp(-u*2.2)),(1,.08,.02),1.0+.6*(u>0)*eo(u/.2)); pk=(.05+.10*ss(1.2,hit-.4,s))*(1+.25*sin(s*31)) if u<0 else .9*exp(-u*2.6); w.pilier((0,0,17),mixf(5,7,ss(1,hit,s)) if u<0 else 8+16*eo(u/.5),260,pk,(1,.05,.02)); w.onde(u,(0,.3,8),(1,.12,.04),58,6,1.4,.7); w.cailloux(tt,C_,(26,0,24),9*ss(.4,3.2,s) if u<0 else 15*max(0,sin(pi*min(1,.3+u*.6))),.42); w.pou.burst(u,(0,1,8),(0,6,0),(60,16,60),(0,-10,0),2.4,.42,1.3,6)
    if .3<s<hit: h=np.array([0,fl+9,8]); w.fr2.eclair(s,h+(w.fr2.r[:,:3]-.5)*np.array([5,9,4]),np.stack([np.sin(w.fr2.r[:,3]*6.28)*15,0*w.fr2.r[:,0]+.1,8+np.cos(w.fr2.r[:,3]*6.28)*15],1),1.1,.045*w1,11)
    # camera : gros plans qui tournent, puis tour complet au ralenti, puis recul
    if s<1.15: a=s/1.15; h=F.pt(E.arm[0].el,(0,-1.0,0)); w.camAt(tuple(h),(.52,.52),mixf(12,15,a),mixf(.25,-.25,a),.0,38,.05)
    elif s<2.35: a=(s-1.15)/1.2; w.camAt((0,fl+9.6,8),(mixf(.44,.52,a),mixf(.46,.48,a)),mixf(12.5,17,a),mixf(-.55,.05,a),-.02,38,.06)
    else: a=(s-2.35)/(hit-2.35); b=max(0,u); th=-.3+5.6*io(min(1,a)*.93+.035)+.10*b; w.camAt((0,mixf(fl+8.2,8.2,ss(0,.2,u)),8),(.5,mixf(.52,mixf(.60,.64,ss(0,3,b)),ss(0,.4,u))),mixf(mixf(27,30,cl(a)),mixf(22,28,b/3.5),eo(u/.5) if u>0 else 0),mixf(th,.0,0) if u<0 else -.3+5.6*io(.965)+.10*b,mixf(.10,.05,cl(a)),50,.02)
    dv=V(0,0,-1); dv.rotate(w.co.rotation_quaternion); dv.y=0; dv.normalize(); w.pil.location=V(0,0,8)+dv*(11 if u<0 else 15)
    F.pluie(t,(0,16,8),(50,44,50),1.0,False,tt=87.4+tt,push=((0,8,8),(13*ss(.6,2,s) if u<0 else 13+26*eo(u/.4)*exp(-u*.8)))); f=tuple(V(0,fl+5,8)); w.lum(0,(-9,15,-4),f,20,(.45,.55,1),6); w.lum(1,(9,13,18),f,46,(1,.08,.05),7); w.lum(2,(0,1.0,1),(0,9,8),(5+4*w1) if u<0 else 7,(1,.13,.04),5)
    F.kick(t,(.06+.22*ss(1,hit,s)) if u<0 else 2.4*exp(-u*2.6)+.05); F.g['flash']=.9*exp(-s*9)+(.40*ss(-.2,0,u)**2 if u<0 else 1.15*exp(-u*13)); F.g['zoom']=.12*exp(-s*8)+(.30*exp(-u*4.5) if u>0 else 0)+(.10*exp(-abs(s-1.15)*14)+.10*exp(-abs(s-2.35)*14)); F.g['bloom']=.85+(.8*exp(-u*2) if u>0 else 0); F.ray((0,fl+9,8),.12*w1+(.5*exp(-u*2.6) if u>0 else 0))
S[-1]['c']=[87.4,88.55,89.75,95.05]
# 23 ---- Dorian a peur
@shot(95.05,97.55)
def s23(F,w,t,s,q):
    F.base('rue loin','rage',t=t,who='D'); D=F.D; m=mouth('d',t); r=ss(.1,1.2,s); ph=2+s*2.2; D.walk(-ph,.5,t); D.torso.rotation_quaternion=XYZ(-.22,0,.03); D.headPose(-.05,.03*sin(t*23),.02*sin(t*31)); tourne(D,0,0,-16-2.5*r,0); [D.bras(i,(2.4,4.0+.1*sin(t*21+i),3.4),(1,-.3,-.3),(.1,.9,.6),(-.1,-.3,1),'open') for i in(0,1)]; D.expr(eye=1,wide=1.22,cri=max(m,.12),brow=.9,slant=-.85,look=(.05*sin(t*17),.15),dents=0); D.cape(t,(.1,-.5),.25); setglow(w.braise,(1,.22,.06),12); w.et.snow(t,(0,11,-10),(26,22,26),v=(.3,2.5,-6),sz=.06); w.lum(0,(-3,7,-2),(0,11,-17),26*(1+.15*sin(t*27)),(1,.16,.05),5); w.lum(1,(9,17,-26),(0,11,-17),26,(.45,.5,1),6); z=-16-2.5*r; w.camAt((0,12.3,z),(mixf(.52,.5,q),mixf(.46,.45,q)),mixf(17,11.0,q),pi-.16+.2*q,.02,33,.16); F.pluie(t,(0,14,-10),(34,32,34),1.0); F.kick(t,.10)
# 24 ---- il bondit... et les os tombent en poussiere
@shot(97.55,101.25)
def s24(F,w,t,s,q):
    st=1.02; u=s-st; F.base('rue loin','rage','attaque',ss(1.3,3.2,s),t=t,who='E'); E=F.E; a=cl(s/st); x=a**1.7; z=mixf(26,-5.2,x); f=ss(.7,2.0,u); 
    if u<0: ph=s*9; E.AMP=.95; E.walk(ph,1,t); E.torso.rotation_quaternion=XYZ(.75,-.25*sin(ph),0); E.headPose(-.62,0,.08); E.hips.location=(0,E.hips.location.y-.6,0); tourne(E,0,.8*abs(sin(ph)),z,pi); E.AMP=.56; g=ss(.6,1,a); E.bras(0,v3((3.8,1.4,2+1.5*sin(ph)),(1.7,3.4,4.6),g),(1,-.1,-.5),v3((.2,-.5,1),(-.1,.3,1),g),(-.6,-.8,.1),'open'); E.bras(1,(3.8,1.2,1-2*sin(ph)),(1,.1,-.7),(.2,-.6,.6),(-1,0,0),'open'); k=1
    else:
        k=1-ss(.45,1.9,u); y=-3.4*f*0; r=ss(.9,1.8,u); E.stand(t,1,lean=mixf(.62,.30,r),y=mixf(-1.2,-2.75,r),feet=(v3((-1.5,1.22,1.6),(-1.15,.75,-2.35),r),v3((1.5,1.22,-1.8),(1.15,.75,-2.35),r)),ft=(1.35*r,1.35*r)); E.headPose(mixf(-.55,.35,r),.06*sin(t*20)*(1-r),.05); E.bras(0,v3((1.7,3.4+.08*sin(t*33),4.6),(2.5,.4,2.2),ss(.6,1.5,u)),(1,-.1,-.5),v3((-.1,.3,1),(-.1,-1,.4),r),(-.6,-.8,.1),'open'); E.bras(1,(3.0,.6,1.6),(1,.1,-.7),(.2,-.8,.4),(-1,0,0),'open'); tourne(E,0,0,z,pi)
    E.monstre(k,lu=.7*k); E.veines(.5*k,t,(1,.10,.03)); E.expr(eye=mixf(.95,.35,f),look=(0,mixf(0,-.6,f)),slant=mixf(.9,-.6,f),brow=mixf(-.3,.6,f),fente=1 if u<.9 else 0,cri=.9 if u<.2 else 0,dents=1-f,tear=f,sang=.8); setglow(w.braise,(1,.22,.06),12); h=F.pt(E.torso,(0,3,1)); w.et.snow(t*1.0,(h.x,h.y+2,h.z),(12,16,12),v=(.6,3.0,1.5),sz=.075*(ss(.35,.9,u)*(1-ss(2.0,2.7,u)) if u>0 else .6),turb=1.0); w.pou.snow(t,(h.x,h.y+1,h.z+1),(12,14,12),v=(.8,1.6,1.2),sz=.14*ss(.4,.9,u)*(1-ss(2.1,2.7,u)),turb=1.2) if u>.3 else None
    sr=ss(1.3,2.2,u); rb=.5+.5*sin(t*9); w.lum(0,(-7,14,-14),(0,9,z),14,(.45,.55,1),5); w.lum(1,(14,12,z+10),(0,9,z),mixf(30,46*rb,sr),(1,.10,.10),6); w.lum(2,(-14,12,z+8),(0,9,z),46*(1-rb)*sr,(.12,.30,1),6); c=V(0,mixf(8.5,9.6,x),-17.5); w.camera(c+V(0,0,-2.5*eo(max(0,u)/2.5)),(0,mixf(9.5,mixf(9.4,7.2,f),x),z),mixf(52,44,ss(0,2,max(0,u))),.06*sin(t*6)*(1-x),max(6,z+17.5-4*(u<.6)),.05); F.pluie(t,(0,14,0),(36,32,40),1.0); F.kick(t,.35*x if u<0 else .5*exp(-u*6)); F.g['zoom']=.05+.12*x if u<0 else .20*exp(-u*8); F.g['flash']=.25*exp(-max(0,u)*12)*(u>0); F.g['exp']=1-.9*ss(3.3,3.7,s)
# 25 ---- l'hopital
def alitee(F,t):
    L=F.L; L.stand(t,.0); L.headPose(0,0,0); L.bras(0,(3.0,1.2,1.8),(1,0,-.6),(-.2,-1,.2),(-.3,0,-1)); L.bras(1,(3.0,1.2,1.8),(1,0,-.6),(-.2,-1,.2),(-.3,0,-1)); L.root.location=(7.4,6.35+.06*sin(t*1.3),9); L.root.rotation_quaternion=basis(V(0,0,-1),V(-1,0,0),V(0,1,0)).to_quaternion(); L.expr(eye=0,smile=.1,brow=.5,slant=-.2)
@shot(101.25,107.25,2.75)
def s25(F,w,t,s,q):
    F.base('hopital loin','hopital',t=t,who='EL'); w.trace_ecg(t) if not F.sub else None; alitee(F,t); E=F.E; tourne(E,1.5,0,-1.2,0); E.stand(t,.5,y=-1.95,lean=.32,feet=((-1.3,1.22,2.3),(1.3,1.22,2.1))); E.headPose(.35,0,.03*sin(t*.7)); [E.bras(i,(1.3,.6,2.6),(1,-.1,-.6),(-.7,-.4,.8),(-.3,0,-1)) for i in(0,1)]; w.lum(0,(-9,13.5,6),(-2,8,9),5*(1+.5*pulse(t%1.6,.45,.10)),(.30,1,.65),3); w.lum(1,(2,19,24),(2,7,8),26,(.40,.62,1),8); w.lum(2,(12,18,-6),(2,7,6),7,(.55,.75,1),8); F.pluie(t,(0,14,44),(50,40,40),.8,False)
    if s<2.75: a=io(s/2.5); w.camera(bez([(-10.8,12.2,-1.5),(-9,15,1),(-1,18,3),(3.4,16.4,8.2)],a),v3((-11.4,12.4,12),(-3.3,7.2,8.9),io(cl(a*1.3))),mixf(38,40,a),.10*a,mixf(13.6,11.6,a),.05); F.ray((-4,9,9),0)
    else: a=(s-2.75)/3.25; w.lum(2,(-3,15,17),(1,8,2),15,(.45,.70,1),7); w.camera(v3((-2.6,11.0,16.6),(-3.6,12.4,18.8),eo(a)),v3((-.6,7.7,3),(-.9,7.5,3),a),mixf(48,52,a),0,mixf(15,19,eo(a)),.05)
    F.g['exp']=ss(0,.4,s)
# 26 ---- « J'ai juste compte. »
@shot(107.25,111.0)
def s26(F,w,t,s,q):
    k=ss(1.8,3.7,s); F.base('hopital loin','hopital','vide',k*.8,t=t,who='E'); E=F.E; tourne(E,1.5,0,-1.2,pi*0+.0); E.stand(t,.5,y=-1.95,lean=.22,feet=((-1.3,1.22,2.3),(1.3,1.22,2.1))); r=ss(1.9,2.6,s); E.headPose(mixf(.34,.10,r),0,0); [E.bras(i,(1.3,.6,2.6),(1,-.1,-.6),(-.7,-.4,.8),(-.3,0,-1)) for i in(0,1)]; E.expr(eye=mixf(.40,.72,r)*bl(s,.9,1.9),look=(0,mixf(-.8,.0,r)),brow=mixf(.5,0,r),slant=mixf(-.5,.35,r),smile=-.6,tear=1-r); w.lum(0,(-7,11,6),(1.5,9,-1),9*(1-.4*k),(.35,.95,.70),4); w.lum(1,(9,13,-9),(1.5,9,-1),24,(.40,.60,1) if k<.5 else (.7,.25,.3),5); w.lum(2,(6,6,6),(1.5,9,-1),14*k,(1,.10,.05),4); w.camAt((1.5,10.2,-.6),(mixf(.54,.50,q),mixf(.455,.445,q)),mixf(15.5,9.6,q),pi+.28-.26*q,.02,32,.17)
# 27 ---- Un... deux... trois... quatre... cinq.
CP=[111.0,112.05,113.1,114.15,115.25,116.55]
@shot(111.0,117.25)
def s27(F,w,t,s,q):
    i=max([j for j in range(6) if CP[j]<=t+1e-4]); u=t-CP[i]; H=[F.N,F.M,F.S,F.V,F.D,F.E][i]; F.base('','vide',t=t,who='NMSVDE'[i]); y=[11.4,12.7,12.2,14.6,12.4,12.35][i]; tourne(H,0,0,0,pi); H.idle(t+i,hx=.10,hz=[.12,-.08,.14,0,-.06,0][i])
    if i<5:
        [F.N,F.M,F.S,F.V,F.D][i].expr(**[dict(eye=.7,look=(.8,-.5),brow=.8,slant=-.6,smile=-.8),dict(eye=.8,slant=.6,dents=1),dict(eye=.5,slant=.25,rictus=1),dict(eye=.55,slant=.5,smile=-.6),dict(eye=.62,slant=.45,rictus=1)][i]); H.cape(t,(.2,-.2),.1) if i==4 else None; sg=(-1)**i; w.lum(0,(8*sg,y+4,-5),(0,y,0),22+30*exp(-u*7),(1,.13,.06),4); w.lum(1,(-9*sg,y+2,6),(0,y,0),34,(1,.06,.04),5); w.camAt((0,y,0),(.5+.02*sg*(1-u),.455),mixf(14.5,12.6,u)*(1.18 if i==3 else 1),sg*(.30-.22*u),.02,32,.10); F.g['flash']=.30*exp(-u*14); F.g['zoom']=.14*exp(-u*9)
    else:
        E=H; k=ss(.12,.24,u); E.headPose(.05,0,0); E.monstre(0); E.expr(eye=.95*k,slant=.7,brow=-.2,fente=1,smile=-.5); w.lum(0,(-7,16,-7),(0,12,0),5,(1,.2,.12),4); w.lum(1,(8,14,6),(0,12,0),30,(1,.06,.04),5); w.camAt((-.72,12.45,-.6),(.5,.46),mixf(7.2,5.2,cl(u/.7)),.03,.02,30,.12); F.g['flash']=.35*pulse(u,.16,.05); h=(-.72,12.4,-1.6); F.ray((.72,12.4,-1.4),.8*k); F.ray((-.72,12.4,-1.4),.8*k)
    setglow(w.braise,(1,.18,.05),10); w.et.snow(t,(0,y,-1),(14,16,14),v=(.3,2.2,0),sz=.045)
S[-1]['c']=CP+[117.25]
# 28 ---- le titre : une cicatrice de lumiere, puis la Fracture (boucle)
TT=117.25; FIN=121.5
@shot(TT,FIN)
def s28(F,w,t,s,q):
    k=ss(2.9,4.2,s); F.base('loin','vide','nuit',k,t=t); w.frm.k.default_value=mixf(.9*ss(0,.25,s),1,k); w.has.k.default_value=mixf(.10,.55,k); setglow(w.braise,(1,.20,.06),10); p=V(-60,470,-330); d=V(0,-50,1230); e=io((s-2.4)/1.8); c=v3((-70,460,380),(-60,470,-330),e); w.camera(c,v3((-70,455,1100),(-60,420,900),e),mixf(44,50,e),mixf(-.42,0,e)); w.et2.snow(t,(c[0],c[1],c[2]+40),(50,70,50),v=(.5,3,-2),sz=.13); F.g['flash']=.9*exp(-s*9); F.g['zoom']=.20*exp(-s*5); F.ray((-70,440,1090),.8)
    if k>.5: F.pluie(t,(c[0]*.3,c[1],c[2]+36),(80,60,110),.8*k,False)
