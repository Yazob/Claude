# LA TREIZIEME HEURE, episode 1 : LE TREIZIEME COUP. pose(t) place tout pour la seconde t ; aucun hasard entre les images
from monde import *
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
def shot(a,b,**o):
    def d(f): S.append(dict(a=a,b=b,f=f,**o)); return f
    return d
H1=31.40; H2=55.05
class Film:
    def __init__(F,res=(540,960),spp=8):
        w=F.w=World(res,spp); w.res=res; W,K=w.W,w.K; F.E=Elio(W,K); F.I=Iris(W,K); F.G=Guard(W,K); ey=glow((.85,.95,1),7,'yeux'); F.om,F.omk=dark_mat((.16,.40,.95),.8,0,'ombre'); F.O=[Ombre(W,F.om,ey,[1,.95,1.06,.9,1.02,.97][i]) for i in range(6)]; F.og=Ombre(W,F.om,ey,.66,True); F.V=Veilleur(W,K,w.img,26); F.ey=ey
        # yeux au sol (l'ombre du garde)
        v,T=gsph(12,6); m=mesh_from(v*np.array([.42,.03,.62]),T); F.eg=[add(m,ey,None,W) for _ in(0,1)]
        # onde
        a=np.linspace(0,2*pi,97); v=np.array([[sin(q),y,cos(q)] for y in(0,1) for q in a]); wm=new('onde'); o=wm.obj(); y=wm.xyz(o)[1]; n=wm.noise(wm.scale(o,(6,.5,6)),2.0,3); al=wm.mul(wm.ma('POWER',wm.ma('SUBTRACT',1,y),2.2),wm.lin(n,.35,.65,.25,1.3)); wm.k=wm.n('Value',out=0); em=wm.n('Emission',i_0=(.45,.86,1),i_1=wm.mul(wm.k,3.2)); wm.out(wm.n('MixShader',i_0=wm.ma('MINIMUM',wm.mul(al,wm.k),1),i_1=wm.n('BsdfTransparent'),i_2=em),False); wm.m.cycles.emission_sampling='NONE'; F.wm=wm; F.wave=add(mesh_from(v,[[i,i+1,i+98,i+97] for i in range(96)]),wm.m,None,W); F.wave.visible_shadow=False
        F.rm=[glow((.6,.9,1),6,f'anneau{i}') for i in range(3)]; v,T=gtube([(sin(q),cos(q),0) for q in np.linspace(0,2*pi,97)],.012,6); F.rg=[add(mesh_from(v,T),F.rm[i],None,w.tower.dg) for i in range(3)]
        # main geante
        hm,F.hk=dark_mat((.16,.36,.85),1.5,.045,'main'); F.hand=grp(None,W); add(geo('hand_open'),hm,None,F.hand,34); F.hf=add(geo('nFore'),hm,(0,55,0),F.hand,30)
        for c in(F.E,F.I,F.G,F.og,F.V,*F.O): c.objs=[o for o in c.root.children_recursive if o.type in('MESH','LIGHT')]
        # les pans d'ombre ne projettent rien
        for c in(F.og,F.V,*F.O):
            for o in c.objs: o.visible_shadow=False
        for o in F.hand.children: o.visible_shadow=False
        w.s.cycles.max_bounces=2; w.s.cycles.diffuse_bounces=1; w.s.cycles.glossy_bounces=1; w.s.cycles.use_adaptive_sampling=False; w.s.cycles.use_fast_gi=True; w.s.cycles.fast_gi_method='REPLACE'; w.s.cycles.ao_bounces_render=1
        w.s.world.light_settings.distance=30; w.s.world.light_settings.ao_factor=1.0
        w.s.view_settings.view_transform='Raw'; w.s.render.image_settings.file_format='OPEN_EXR'; w.s.render.image_settings.color_depth='16'; w.s.render.image_settings.exr_codec='ZIP'
        w.s.render.fps=24; w.s.render.motion_blur_shutter=.5
    def V_m(F): return F.V.mat
    def solmat(F,on):
        """vraie ombre au sol : assombrit les paves au lieu de les cacher"""
        if on==getattr(F,'_sol',False): return
        F._sol=on
        if not hasattr(F,'sm'): s=new('ombre_sol'); g=s.n('NewGeometry',out=0); n=s.noise(g,.9,3); s.out(s.n('BsdfTransparent',i_0=s.mix(s.lin(n,.3,.7),(.20,.23,.40),(.34,.38,.58))),False); F.sm=s.m
        for o in F.O[0].objs:
            if o.type=='MESH' and o not in F.O[0].ey: o.data=o.data if o.data.users==1 else o.data.copy(); o.data.materials[0]=F.sm if on else F.om
    def ray(F,P,k,z=0):
        """rayons de lumiere depuis le point P du monde, force k"""
        c=F.w.co; q=V(P)-V(c.location); q.rotate(c.rotation_quaternion.inverted()); h=math.tan(F.w.cam.angle_y/2)
        if q.z<-.1: F.g.setdefault('ray',[]).append([.5+q.x/(-q.z)/(2*h*.5625),.5-q.y/(-q.z)/(2*h),k,F.w.res[0]])
    def eyeP(F): bpy.context.view_layer.update(); return (Y2Z.inverted()@F.V.eye.g.matrix_world)@V(0,0,0)
    def vis(F,c,v=True,sh=True):
        for o in c.objs:
            o.hide_render=not v
            if v and c in(F.E,F.I,F.G): o.visible_shadow=sh and o.name[:4] not in('verr','fl')
        if v:
            for a in c.arm: a.set(a.cur)
    def base(F,mood='nuit',b=None,x=0,elio=0,iris=0,guard=0,lamps=1,cold=0,win=1,t=0,h=11.9,dk=1.9,dcol=(1,.86,.62)):
        w=F.w; w.mood(mood,b,x); [F.vis(c,v,sh) for c,v,sh in((F.E,elio,elio==2),(F.I,iris,iris!=2),(F.G,guard,guard!=2),(F.og,0,0),(F.V,0,0))]; [F.vis(o,0) for o in F.O]
        NEIGE['k'].default_value=0; w.sun.angle=.05; F.solmat(False); F.omk.default_value=.8; F.wave.hide_render=True; [setattr(o,'hide_render',True) for o in F.rg+F.eg+list(F.hand.children)+[w.fl.o,w.fl2.o,w.sp.o,w.sp2.o,w.du.o]]; w.keylight((0,0,0),(0,0,1),0)
        for i,l in enumerate(w.lamps): l.set(t,lamps(i) if callable(lamps) else lamps,cold)
        for i,ho in enumerate(w.houses): ho.lit(win(i) if callable(win) else win)
        w.tower.dial.time(h); w.tower.dial.light(dk,dcol); w.tower.L.data.energy=9e4*(1-.8*cold); w.tower.L.data.color=tuple(mixf(a,c,cold) for a,c in zip((1,.5,.18),(.3,.7,1))); w.tower.bell.rotation_quaternion=XYZ(0,0,0)
        for c in(F.E,F.I,F.G): c.root.location=(0,0,0); c.root.rotation_quaternion=XYZ(0,0,0); c.fg.default_value=.12
        F.E.lan.set(t)
        if not elio: F.vis(F.E,0)
    def kick(F,t,a,f=14):
        """secousse de camera"""
        c=F.w.co; c.location=V(c.location)+V(a*(sin(t*f*1.7)+.6*sin(t*f*2.9+1)),a*(sin(t*f*2.1+2)+.6*sin(t*f*3.3)),a*.4*sin(t*f*1.3)); c.rotation_quaternion=c.rotation_quaternion@XYZ(.004*a*sin(t*f*2.3),.004*a*sin(t*f*1.9),.012*a*sin(t*f*1.5+1))
    def pose(F,t):
        s=next((s for s in S if s['a']<=t<s['b']),S[-1]); F.g={'exp':1,'flash':0,'bloom':1}; r=s['f'](F,F.w,t,t-s['a'],(t-s['a'])/(s['b']-s['a'])); [f.clean(V(F.w.co.location)) for f in(F.w.fl,F.w.fl2)]; return s
# 1 ---- accroche : le petit allumeur face a la tour
@shot(0,3.45)
def s1(F,w,t,s,q):
    F.base(elio=1,t=t,h=11.93,lamps=lambda i:0 if i in(1,2) else 1); E=F.E; ph=1.2+t*3.3; E.walk(ph,.8,t); z=-16+E.walkZ(ph)*.9-E.walkZ(1.2)*.9; E.root.location=(0,0,z); E.hold(p=(-3.3,2.1,1.9),d=(-.05,1,.10),sw=(.16*sin(ph*2),.10*sin(ph))); E.arm[1].ik((3.4,.6,.6-1.3*sin(ph)),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15)); E.cloth(t,(.18,-.10+.05*sin(ph*2)))
    w.fl.snow(t,(0,20,20),(60,46,90)); w.fl2.snow(t,(0,10,-20),(18,18,20),sz=.055); w.camAt((0,12,z),(mixf(.44,.48,q),mixf(.80,.735,eo(q))),mixf(46,33,eo(q*.9)),0,mixf(.30,.255,q),46,.12,fd=mixf(46,33,eo(q*.9))); w.keylight((-16,24,z-14),(0,10,z),26,(.55,.66,1),9); F.ray((0,108.6,197),.55)
# 2 ---- le cadran, le XIII cache
@shot(3.45,6.45)
def s2(F,w,t,s,q):
    k=ss(.95,1.05,s)-.25*pulse(s,1.05,.07); k2=ss(2.0,2.1,s)-.25*pulse(s,2.1,.07); F.base(t=t,h=11+(57+k+k2)/60,dk=1.7); w.fl.snow(t,(0,104,150),(70,60,60),sz=.13); w.fl2.snow(t,(0,104,120),(16,20,20),sz=.05); w.camAt((1.6,112,197),(.5,mixf(.52,.47,q)),mixf(74,39,q**1.15),mixf(-.34,-.12,q),mixf(.30,.12,q),37,.10,roll=mixf(-.05,.02,q))
# 3 ---- l'ombre du garde ouvre les yeux
@shot(6.45,9.1)
def s3(F,w,t,s,q):
    F.base(guard=1,t=t,lamps=lambda i:1); w.sundir((-.05,.62,1.2)); w.sun.energy=2.2; G=F.G; ph=.4+s*2.5; G.walk(ph,1,t); z=26-G.walkZ(ph)*.8; G.root.location=(2.5,0,z); G.root.rotation_quaternion=XYZ(0,pi,0)
    for i in(0,1): G.arm[i].ik((3.4,.6,.6+(1.5 if i else -1.5)*sin(ph)),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax')
    G.expr(eye=.5,look=(.2,0)); k=ss(1.25,1.38,s)*bl(s,1.95); O=F.O[0]; F.vis(O); O.walk(ph,1,t); O.root.scale=(1.0,1.75,.012); O.root.location=(2.5,.62,z-1.2); O.root.rotation_quaternion=XYZ(-pi/2,0,0)@XYZ(0,0,0)
    for i in(0,1): O.arm[i].ik((3.4,.3,.6),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax')
    F.solmat(True)
    for m in O.ey: m.hide_render=k<.05; m.scale=(1.35,1.0*max(.05,k),1)
    w.fl.snow(t,(0,14,10),(50,30,60),sz=.08); w.camAt((2.5,0,z-13),(.50,mixf(.56,.60,q)),mixf(50,40,q),mixf(.10,-.06,q),-.62,44,.10,fd=mixf(46,36,q)); F.kick(t,.12*exp(-(s-1.25)*6) if s>1.25 else 0)
# 4 ---- il allume une lanterne
IG=11.55
@shot(9.1,12.45)
def s4(F,w,t,s,q):
    u=t-IG; F.base(elio=1,t=t,lamps=lambda i:(1-.0 if i not in(1,3,5) else 0) if i!=1 else (eo(u/.12)*(1+.6*exp(-max(0,u)*5)) if u>0 else 0)); E=F.E; r=io((s-.7)/1.35)
    E.root.location=(-5.0,0,-1.2); E.root.rotation_quaternion=XYZ(0,-pi/2+.55,0); E.stand(t,.6,lean=-.10*r,tw=.12*r,y=.10*r); E.headPose(mixf(.02,-.30,r),.1-.1*r,.04); E.hold(p=(-2.6,mixf(2.1,3.55,r),mixf(2.2,2.85,r)),d=(mixf(-.05,.26,r),1,mixf(.02,.10,r)),sw=(.10*sin(t*3),.08*sin(t*2.4))); E.arm[1].ik((3.5,.5,.8),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax'); E.cloth(t,(.12+.5*exp(-max(0,u)*3)*(u>0),.05)); E.expr(eye=.80*bl(s,.6),smile=.4+.6*ss(.1,.4,u),look=(-.35,.45*r),brow=.2*r)
    P=(-10.0,12.7,2.0); w.sp.burst(u,P,(2,5,0),(13,12,13),(0,-16,0),.8,.055,1.6,.4); w.fl.snow(t,(-4,14,10),(44,30,50),sz=.07); w.keylight((-13,15,14) if u>0 else (8,20,16),(-5,11,0),22+14*(u>0)*exp(-max(0,u)*4),(1,.66,.36) if u>0 else (.55,.66,1),7)
    w.camAt((-6.3,12.6,0),(mixf(.50,.50,q),mixf(.47,.46,q)),mixf(24.5,20,q),mixf(-2.98,-2.86,q),mixf(-.06,-.02,q),38,.11,fd=mixf(24,19.5,q)); F.g['flash']=.07*pulse(t,IG,.05); F.g['zoom']=.05*exp(-u*9)*(u>0); F.ray((-10,12.7,2),.5*(u>0)*(.5+.5*exp(-max(0,u)*2))); F.kick(t,.10*exp(-u*6) if u>0 else 0)
# 5 ---- toutes les lanternes s'allument en suivant le rythme
@shot(12.45,16.0)
def s5(F,w,t,s,q):
    T=[.05+.36*k for k in range(8)]; g=lambda i:(lambda u:eo(u/.12)*(1+1.8*exp(-u*4)) if u>0 else 0)(s-T[i]); F.base(elio=1,t=t,lamps=g,win=lambda i:1+.9*exp(-max(0,s-T[min(7,i//2)])*2.5)*(s>T[min(7,i//2)])); E=F.E; E.root.location=(-1.5,0,-14); E.idle(t,hx=-.06,wind=(.2,.06)); 
    y=mixf(8.5,30,io(q*1.05)); w.camAt((0,6+y*.55,8),(.5,mixf(.62,.70,q)),mixf(48,64,q),mixf(.05,-.03,q),mixf(.02,-.10,q),50,.06,fd=70); w.fl.snow(t,(0,22,20),(70,50,100)); k=max(range(8),key=lambda i:T[i] if T[i]<=s else -1); l=w.lamps[k]; w.sp.burst(s-T[k],(l.g.location.x*.74,12.7,l.g.location.z),(0,5,0),(13,12,13),(0,-16,0),.7,.09,1.6,.4)
# 6 ---- Iris l'appelle
@shot(16.0,19.55)
def s6(F,w,t,s,q):
    F.base(iris=1,t=t,h=11.985); I=F.I; I.root.location=(-15.5,0,12); I.root.rotation_quaternion=XYZ(0,2.35,0); m=mouth('i',t); c=ss(.05,.35,s); I.stand(t,1,y=.12*abs(sin(t*6))*m,lean=.06+.08*m); I.headPose(-.12-.10*m,.05*sin(t*2.2),.05*sin(t*1.7)); I.braid(t*1.6,.03*sin(t*5)*m)
    wv=.55*sin(t*9)*(s<2.0); I.arm[0].ik((3.1+wv,5.6+.3*m,1.4),pole=(1,-.5,-.4),f=(.25*wv,1,.05),p=(0,0,1),h='open'); I.arm[1].ik((1.55,3.9,2.55),pole=(1,-.6,-.2),f=(-.45,.85,.05),p=(-.7,0,-.35),h='open'); I.expr(eye=1*bl(s,.12,1.55,2.9),mouth=m,brow=.75,slant=-.35,look=(-.1,.1))
    w.fl.snow(t,(-10,8,6),(36,22,30),sz=.055); w.keylight((-2,11,-3),(-15,7,12),44,(1,.66,.36),6); w.camAt((-15.2,7.7,12),(mixf(.52,.50,q),mixf(.43,.415,q)),mixf(17.5,14.6,q),pi+2.35-.18+.16*q,.02,32,.16) if s<2.02 else w.camAt((-15.3,8.3,12),(mixf(.50,.51,q),mixf(.47,.45,q)),mixf(12.2,8.6,q),pi+2.35+.30-.12*q,-.05,32,.13)
# 7 ---- « Encore une. »
@shot(19.55,21.75)
def s7(F,w,t,s,q):
    F.base(elio=2,t=t,h=11.99); E=F.E; r=io((s-.05)/.5); E.root.location=(3,0,20); E.root.rotation_quaternion=XYZ(0,-.6,0); E.idle(t,hx=.02,hy=mixf(.75,.10,r),hz=.07*r,wind=(.2,.05)); m=mouth('e',t); E.expr(eye=.56*bl(s,.18),mouth=m*.8,smile=1.1,look=(mixf(.6,-.12,r),0),brow=.15+.25*pulse(s,.7,.2),slant=.05); w.fl.snow(t,(0,13,26),(40,26,40),sz=.06); w.keylight((-12,17,36),(3,12,20),34,(1,.70,.42),6)
    w.camAt((3,12.15,20),(mixf(.53,.51,q),mixf(.455,.44,q)),mixf(19.5,16.6,q),pi-.42,.03,31,.22)
# 8 ---- les douze coups
D10,D11,D12=22.05,23.85,25.65
def bell(t,*T): return sum(.34*exp(-(t-x)*.55)*sin((t-x)*5.2) for x in T if t>=x)
@shot(21.75,23.55)
def s8(F,w,t,s,q):
    F.base(t=t,h=12,dk=1.15+.8*pulse(t,D10,.25)); w.fl.snow(t,(0,104,150),(70,60,60),sz=.13); w.camAt((0,108.6,197),(.5,.50),mixf(47,42,eo(q)),mixf(.10,.03,q),.02,38,.08); F.kick(t,.35*exp(-(t-D10)*5) if t>D10 else 0); F.g['zoom']=.05*exp(-(t-D10)*7)*(t>D10); F.g['flash']=.10*pulse(t,D10,.05)
@shot(23.55,25.35)
def s8b(F,w,t,s,q):
    u=t-D11; off=lambda i:1-ss(.02+.16*(i//2),.10+.16*(i//2),u) if u>0 else 1; F.base(t=t,h=12,win=off); w.fl.snow(t,(10,22,10),(60,40,60),sz=.09); w.camAt((18,17,18),(mixf(.60,.52,q),.52),mixf(52,48,q),.52,.10,46,.05); F.kick(t,.30*exp(-u*5) if u>0 else 0)
@shot(25.35,27.0)
def s8c(F,w,t,s,q):
    F.base(t=t,h=12,win=0); b=bell(t,D10,D11,D12); w.tower.bell.rotation_quaternion=XYZ(b*1.5,0,b*.3); w.fl.snow(t,(0,150,180),(50,40,50),sz=.14); w.camAt((0,146,212),(.5,mixf(.52,.50,q)),mixf(47,41,q),.42-.2*q,.30,44,.10); F.kick(t,.45*exp(-(t-D12)*5) if t>D12 else 0); F.g['zoom']=.06*exp(-(t-D12)*7)*(t>D12); F.ray((0,137,212),.5); F.g['flash']=.12*pulse(t,D12,.05)
# 9 ---- « Douze. Tu vois ? »
IP=(-6.0,0,13.5); IY=.80
def iris_wave(I,t,k=1):
    I.stand(t,k,lean=.10,tz=.05); I.headPose(-.22+.02*k*sin(t*2),.30,.08); I.braid(t,.02,k); I.arm[0].ik((3.0,4.3,2.6),pole=(1,-.6,-.3),f=(.1,.75,.65),p=(.1,-.3,1),h='open'); I.arm[1].ik((2.75,.45,.9),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax')
@shot(27.0,30.2)
def s9(F,w,t,s,q):
    F.base(elio=1,iris=1,t=t,h=12,win=0); E,I=F.E,F.I; I.root.location=IP; I.root.rotation_quaternion=XYZ(0,IY,0); iris_wave(I,t); I.expr(eye=1*bl(s,1.2),mouth=.05,smile=.1,brow=.5,slant=-.25,look=(.1,.35)); m=mouth('e',t); E.root.location=(2.4,0,9.5); E.root.rotation_quaternion=XYZ(0,-1.05,0); E.idle(t,hx=.16+.03*m,hy=-.12,hz=.06+.04*sin(t*2)*m,lean=.05); E.arm[1].ik(tuple(mixf(a,b,io((s-.9)/.5)) for a,b in zip((3.55,.42,.75),(3.6,2.2,2.2))),pole=(1,-.2,-.6),f=(.45,.10,1),p=(-.2,1,.1),h='open'); E.expr(eye=.8*bl(s,.35,2.4),mouth=m,smile=.8,brow=.3*m,look=(-.3,-.3)); E.cloth(t,(.12,.04))
    w.fl.snow(t,(-2,10,14),(40,26,36),sz=.065); w.keylight((-13,15,28),(-1,9,11),30,(1,.70,.42),7); w.camAt((-2.1,9.7,11.5),(.5,mixf(.50,.49,q)),mixf(35,31.5,q),pi+.10-.14*q,.03,36,.10) if s<1.78 else w.camAt((2.0,12.1,9.7),(mixf(.55,.53,q),mixf(.455,.44,q)),mixf(20,15.5,q),pi-.62+.10*q,-.02,31,.18)
# 10 ---- silence, l'aiguille tremble
@shot(30.2,31.36)
def s10(F,w,t,s,q):
    tr=.0016*sin(t*95)*ss(.35,1.0,s); F.base(t=t,h=12+.0002+tr,win=0,dk=.95); 
    w.fl.snow(30.2+s*.22,(0,116,185),(30,30,30),sz=.06); w.camAt((-.5,115.6,197),(.5,.50),mixf(31,19,q**1.4),0,.0,34,.04); F.g['exp']=mixf(1,.72,q)
# 11 ---- LE TREIZIEME COUP
@shot(31.36,34.5)
def s11(F,w,t,s,q):
    u=t-H1; x=ss(.10,.75,u); F.base('nuit','gel',x,elio=1,iris=1,t=t,h=13 if u>.02 else 12,win=0,lamps=lambda i:1+2.5*pulse(u,.95-.12*i,.12),cold=ss(.35,.9,u),dk=mixf(2.4,3.0,x)+9*exp(-max(0,u)*3.2),dcol=tuple(mixf(a,b,x) for a,b in zip((1,.86,.62),(.30,.66,1.5)))); E,I=F.E,F.I
    E.root.location=(2.4,0,9.5); hit=ss(.95,1.05,u)*exp(-max(0,u-1.0)*1.7); E.root.rotation_quaternion=XYZ(0,mixf(-1.05,.0,io((u-.05)/.45)),0); E.stand(t,1,lean=-.05+.30*hit,y=-.5*hit); E.headPose(-.25+.35*hit,0,0); E.hold(p=(-3.2,2.1,2.0),sw=(.7*hit*sin(u*9),.5*hit*sin(u*7))); E.arm[1].ik(tuple(mixf(a,b,ss(.8,1.0,u)*(1-ss(1.9,2.6,u))) for a,b in zip((3.55,.42,.75),(1.8,5.6,3.2))),pole=(1,-.3,-.2),f=(-.6,.7,.1),p=(.1,-.2,1),h='open'); E.cloth(t*(1+hit),(.15,-.95*hit),1+2*hit,.5*hit)
    I.root.location=IP; I.root.rotation_quaternion=XYZ(0,IY,0); iris_wave(I,30.2+.3*cl(u)); I.expr(eye=1,brow=.5,slant=-.25,look=(.1,.35))
    R=6+430*max(0,u)**1.25*.62; F.wave.hide_render=u<=.02 or R>560; F.wave.location=(0,-1,212); F.wave.scale=(R,30*exp(-u*.6)+4,R); F.wm.k.default_value=1.25*exp(-u*.7)
    for i in range(3):
        r=(u-.10*i)/1.1
        if 0<r<1: F.rg[i].hide_render=False; k=12+110*eo(r); F.rg[i].scale=(k,k,k*.7); F.rg[i].location=(0,0,2+3*i); setglow(F.rm[i],None,11*(1-r)**2)
    fz=lambda u:min(u,.95)+(.25*(1-exp(-max(0,u-.95)*4))); w.fl.snow(t0f(t),(0,22,20),(70,50,100),turb=.6); w.du.burst(u-.98,(0,2,2),(0,5,-22),(34,12,20),(0,-9,0),1.6,.22,1.2,26); w.fl2.snow(t0f(t),(0,12,-4),(24,20,20),sz=.055)
    w.camAt((0,12,9),(.47,mixf(.80,.77,q)),mixf(38,46,eo(u/1.2)),-.02,mixf(.245,.27,q),50,.05,fd=60); a=1.3*exp(-u*3.2)+(1.1*exp(-(u-1.0)*4) if u>1 else 0); F.kick(t,a if u>0 else 0); F.g['flash']=.95*exp(-max(0,u)*9)*(u>0)+.35*pulse(u,1.0,.035); F.g['bloom']=1+1.2*exp(-max(0,u)*2); F.g['zoom']=(.22*exp(-u*5.5)+(.12*exp(-(u-1.0)*7) if u>1 else 0))*(u>0); F.ray((0,108.6,197),.5+1.6*exp(-max(0,u)*1.6)*(u>0))
def t0f(t):
    """temps de la neige : elle ralentit puis s'arrete pour toujours"""
    u=t-(H1+.55); return t if u<0 else H1+.55+.22*(1-exp(-u/.22))
FZ=t0f(99)
def gel(F,t,**k): F.base('gel',t=t,h=13,win=0,cold=1,lamps=.75,dk=2.6,dcol=(.30,.66,1.5),**k)
def guard_frozen(G,p=(9.5,0,-9),ry=pi-.5):
    G.root.location=p; ph=1.15; G.walk(ph,1,3); G.root.rotation_quaternion=XYZ(0,ry,0); G.headPose(-.10,.35,.05); G.expr(eye=.35,look=(.3,.2),mouth=.3); G.arm[0].ik((2.9,4.6,2.2),pole=(1,-.6,-.2),f=(-.4,.8,.2),p=(-.2,-.2,-1),h='open'); G.arm[1].ik((3.4,.6,-1.0),pole=(1,.1,-.8),f=(-.05,-1,-.2),p=(-1,0,.15),h='relax')
# 12 ---- le monde arrete : la camera glisse entre les flocons
@shot(34.5,39.6)
def s12(F,w,t,s,q):
    gel(F,t,elio=1,guard=1); E=F.E; guard_frozen(F.G); r=io((s-2.3)/1.0); E.root.location=(1.0,0,6); E.root.rotation_quaternion=XYZ(0,pi+.25,0); E.stand(t,1); E.headPose(mixf(-.10,.02,r),mixf(.35,-.25,r)*1.0+.25*sin(s*1.1)*(1-r),.04); E.hold(sw=(.05*sin(t*2.1),.05*sin(t*1.7))); p=(mixf(3.5,2.0,r),mixf(.6,4.35,r),mixf(.8,4.1,r)); E.arm[1].ik(p,pole=(1,-.5,-.3),f=(-.15,mixf(-1,.75,r),mixf(.2,.65,r)),p=(-1,mixf(0,.2,r),mixf(.15,-.2,r)),h='point' if s>2.6 else 'relax'); E.cloth(t,(.02,.0),.35); E.expr(eye=1*bl(s,1.0,2.2,4.3),wide=1.08,look=(mixf(-.3,.35,r),.1),brow=.55,mouth=.12)
    P=w.fl.snow(FZ,(0,14,-6),(46,32,56),sz=.12); w.fl2.snow(FZ,(2,11,-6),(20,16,26),sz=.085); w.keylight((-10,20,-16),(1,10,4),16,(.55,.85,1),8)
    e=io(q); w.camAt((mixf(6.5,1.2,e),mixf(12.5,12.0,e),mixf(-8,4,e)),(mixf(.60,.50,e),mixf(.40,.45,e)),mixf(20,17,e),mixf(-.10,.30,e),mixf(-.02,.02,e),40,.16,fd=mixf(20,16.6,e))
    if s>2.35:
        a=(s-2.35)/2.75; bpy.context.view_layer.update(); h=(Y2Z.inverted()@E.arm[1].wr.matrix_world)@V(0,-2.35,.25); hit=s-3.45; v=1 if hit<0 else 0; w.fl2.put(np.array([[h.x,h.y+.28,h.z]],'f4').repeat(w.fl2.n,0),np.where(np.arange(w.fl2.n)==0,.10*v,0)); w.du.burst(hit,(h.x,h.y+.35,h.z),(0,.4,0),(3.2,3.2,3.2),(0,-.35,0),2.2,.045,3.2,.1); w.camAt((mixf(h.x,1.0,.45),mixf(h.y,12,.5),4),(.5,mixf(.52,.50,a)),mixf(15.5,11.5,eo(a)),mixf(.42,.20,a),.02,38,.11,fd=mixf(14.5,10.5,eo(a)))
# 13 ---- « Iris ? »
@shot(39.6,42.7)
def s13(F,w,t,s,q):
    gel(F,t,elio=1,iris=1); E,I=F.E,F.I; I.root.location=IP; I.root.rotation_quaternion=XYZ(0,IY,0); iris_wave(I,30.5,0); I.expr(eye=1,brow=.5,slant=-.25,look=(-.1,.35),pupil=.8); m=mouth('e',t); r=io((s-.1)/.8); E.root.location=(mixf(3.2,-.4,r),0,mixf(8,9.6,r)); E.root.rotation_quaternion=XYZ(0,-.95,0); E.stand(t,1,lean=.10+.22*r,y=-.7*r,feet=((-1.1,1.22,.9*r),(1.1,1.22,-1.0*r))); E.headPose(.12+.05*m,-.15,.05*sin(t*7)*m); E.hold(p=(-3.4,2.3,1.6)); E.arm[1].ik((2.9,2.9+.12*sin(t*13)*m,3.7),pole=(1,-.4,-.4),f=(-.2,.2,1),p=(-.9,-.1,0),h='open'); E.expr(eye=1,wide=1.1,mouth=max(m,.1),brow=.85,slant=-.5,look=(-.25,-.25)); E.cloth(t,(.03,-.1*(1-r)),.6)
    w.fl.snow(FZ,(-2,10,12),(34,24,34),sz=.09,clear=((-3,9,11),4.2)); w.keylight((-11,16,27),(-3,8,11),22,(.60,.86,1),7); w.camAt((-2.9,9.2,11.6),(.5,mixf(.49,.47,q)),mixf(33,25,q),pi+mixf(.16,-.02,q),.02,35,.11); F.kick(t,.05*m)
# 14 ---- l'ombre d'Iris se leve
@shot(42.7,46.6)
def s14(F,w,t,s,q):
    r=io((s-1.15)/1.9); gel(F,t,iris=2); w.sundir((-.35,.8,1.25)); I=F.I; I.root.location=IP; I.root.rotation_quaternion=XYZ(0,2.0,0); iris_wave(I,30.5,0); I.expr(eye=1,brow=.5,slant=-.25,look=(.1,.35),pupil=.8); O=F.og; F.vis(O); o=O; o.stand(t,.6*r); o.headPose(-.15*(1-r)+.12*r,0,.22*sin(t*1.6)*r)
    for i in(0,1): o.arm[i].ik((mixf(2.4,3.3,r),.3,.6),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='open')
    a=mixf(-pi/2+.02,0,r); o.root.location=(IP[0]+1.0+2.0*r,.25,IP[2]-1.0-2.2*r); o.root.rotation_quaternion=XYZ(0,2.80,0)@XYZ(-a if 0 else a*-1*-1,0,0); o.root.scale=(.66,.66,mixf(.05,.66,ss(0,.6,r))); k=ss(2.5,2.75,s)*bl(s,3.2); [setattr(e,'scale',(1,max(.03,k),1)) for e in o.ey]; [setattr(e,'hide_render',k<.05) for e in o.ey]
    w.fl.snow(FZ,(-4,9,8),(34,24,34),sz=.085,clear=((-5,7,11),4)); w.du.burst(s-1.2,(IP[0]+1,.6,IP[2]-4),(0,5,0),(5,5,5),(0,-3,0),2.2,.07,1.5,4); w.camAt((IP[0]+1.3,mixf(4.6,6.4,r),IP[2]-1.5),(.5,mixf(.52,.50,r)),mixf(24,20,q),mixf(-.30,-.12,q),mixf(-.34,-.05,r),38,.10)
# 15 ---- les ombres marchent vers la tour
@shot(46.6,49.6)
def s15(F,w,t,s,q):
    gel(F,t,elio=1); E=F.E; E.root.location=(0,0,2); E.idle(t,hx=-.06,hy=.5*sin(s*1.9),wind=(.04,.02)); XX=[(-7,-9),(7.5,-4),(-9.5,8),(9,16),(-6.5,24),(6,34)]
    for i,o in enumerate(F.O): F.vis(o); o.root.scale=([1,.95,1.06,.9,1.02,.97][i],)*3; ph=i*1.3+s*3.0; o.walk(ph,1,t); o.root.location=(XX[i][0],0,XX[i][1]+(o.walkZ(ph)-o.walkZ(i*1.3))*1.0); o.root.rotation_quaternion=XYZ(0,0,0); [o.arm[j].ik((3.2,.3,.6+(1.2 if j else -1.2)*sin(ph)),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax') for j in(0,1)]; [setattr(e,'hide_render',False) or setattr(e,'scale',(1,1,1)) for e in o.ey]
    w.fl.snow(FZ,(0,20,20),(64,44,90),sz=.11); w.fl2.snow(FZ,(0,12,-12),(20,16,16),sz=.06); w.keylight((12,22,-14),(0,9,3),14,(.55,.85,1),8); w.camAt((0,11,2),(.5,mixf(.66,.70,q)),mixf(31,36,q),mixf(-.09,.05,q),mixf(.14,.20,q),48,.07); F.kick(t,.16*ss(1.6,3,s),9); F.ray((0,108.6,197),.5)
# 16 ---- le Veilleur se leve derriere la tour
VP=(34,0,345)
@shot(49.6,54.55)
def s16(F,w,t,s,q):
    F.base('gel','peur',ss(0,2.5,s),elio=1,t=t,h=13,win=0,cold=1,lamps=lambda i:.75*(1-ss(.3+.22*(7-i),.5+.22*(7-i),s)),dk=2.6*(1-.7*ss(1,3,s)),dcol=(.30,.66,1.5)); G=F.V; F.vis(G); r=io((s-.2)/3.3); G.root.location=(VP[0],mixf(-330,-34,r),VP[2]); G.root.rotation_quaternion=XYZ(0,pi+.06,0); G.idle(t*.6,hx=mixf(.0,.34,ss(2.4,4.4,s)),hz=-.10*ss(2.6,4,s),lean=.12*r); m=mouth('v',t); k=ss(2.55,3.15,s)*(1-.9*pulse(s,3.55,.09)); G.open(k,m,1+1.5*exp(-max(0,s-3.1)*3)*(s>3.1)); G.eye.time(13)
    E=F.E; E.root.location=(0,0,2); E.stand(t,1,lean=-.06*r); E.headPose(-.22*r,0,0); E.hold(sw=(.10*sin(t*4),.08*sin(t*3.1))); E.arm[1].ik((3.6,1.0,.3),pole=(1,.1,-.8),f=(.1,-1,.1),p=(-1,0,.15),h='open'); E.cloth(t*1.3,(.1,-.35*r),1.2)
    w.fl.snow(FZ+.10*sin(t*30)*.02,(0,20,20),(64,44,90),sz=.11); w.keylight((12,22,-14),(0,9,3),12,(.5,.8,1),8); w.camAt((0,11,2),(mixf(.47,.44,q),mixf(.80,.84,ss(0,.7,q))),mixf(36,31,q),mixf(.03,.05,q),mixf(.30,.40,ss(0,.7,q)),54,.03,fd=80)
    P=F.eyeP()
    if s>2.42: a=(s-2.42)/2.53; w.camAt((P.x-10,P.y-8,P.z),(.5,mixf(.42,.40,a)),mixf(255,190,eo(a)),mixf(.10,-.02,a),mixf(.42,.36,a),40,.0)
    F.kick(t,.28*ss(0,.6,s)*(1-ss(3,3.8,s)),10); F.g['flash']=.12*pulse(s,2.8,.05); F.g['zoom']=.08*exp(-(s-2.85)*5)*(s>2.85); F.ray(P,1.3*k)
# 17 ---- la main s'abat sur les toits
@shot(54.55,57.15)
def s17(F,w,t,s,q):
    u=t-H2; F.base('peur',elio=1,t=t,h=13,win=0,cold=1,lamps=0,dk=.8,dcol=(.30,.66,1.5)); [setattr(o,'hide_render',False) for o in F.hand.children]; y=key(u,[(-.5,190),(-.14,170,'i'),(0,84,'i'),(.10,80),(2.2,78)]); f=V(-.45,-.18,-1); F.hand.location=(24,y,104); F.hand.rotation_quaternion=handQ(V(-.22,-1,-.42 if u>0 else -.15),V(.25,-.35,-1)); 
    E=F.E; hit=exp(-max(0,u-.05)*1.6)*(u>.05); E.root.location=(-3,0,-6); E.root.rotation_quaternion=XYZ(0,.25,0); E.stand(t,1,lean=.25*hit,y=-.9*hit); E.headPose(-.15+.2*hit,-.15,0); E.hold(sw=(.8*hit*sin(u*10),.5*hit*sin(u*8))); E.arm[1].ik(tuple(mixf(a,b,ss(0,.12,u)*(1-ss(1.3,2,u))) for a,b in zip((3.55,.42,.75),(1.9,5.6,3.1))),pole=(1,-.3,-.2),f=(-.6,.7,.1),p=(.1,-.2,1),h='open'); E.cloth(t*1.5,(-.35*hit,-.9*hit),1+2*hit,.45*hit)
    w.du.burst(u,(22,34,52),(-4,18,-30),(64,46,50),(0,-26,0),2.4,.62,.9,36); w.sp.o.hide_render=True; w.fl.snow(FZ+3*(1-exp(-max(0,u)*1.2)),(0,20,20),(64,44,90),v=(-9,2,-14),sz=.13); w.fl2.snow(FZ+2*(1-exp(-max(0,u)*1.5)),(-2,12,-16),(20,16,16),v=(-6,2,-14),sz=.07)
    w.keylight((-20,20,-24),(-3,9,-4),16,(.5,.8,1),8); w.camAt((-3,11,-6),(mixf(.32,.30,q),mixf(.76,.79,q)),mixf(33,42,eo(max(0,u)/.7)),.10,.22,58,.03,fd=60); F.kick(t,1.9*exp(-u*3.6) if u>0 else .06); F.g['flash']=.9*exp(-max(0,u)*16)*(u>=0); F.g['zoom']=.26*exp(-u*5)*(u>=0)
# 18 ---- « Tu es en retard. »
def giant_face(F,t,at,yaw,m,k=1,hx=.1,hz=0,g=1):
    G=F.V; F.vis(G); G.root.location=(0,0,0); G.root.rotation_quaternion=XYZ(0,yaw,0); G.idle(t*.5,hx=hx,hz=hz,lean=.35); G.open(k,m,g); G.eye.time(13+.0*t); bpy.context.view_layer.update(); c=(Y2Z.inverted()@G.head.matrix_world)@V(0,1.3,0); G.root.location=V(at)-c
@shot(57.15,60.45)
def s18(F,w,t,s,q):
    F.base('peur',elio=1,t=t,h=13,win=0,cold=1,lamps=0,dk=.6,dcol=(.30,.66,1.5)); show_tower(F,False); m=mouth('v',t); giant_face(F,t,(6,mixf(98,78,eo(q)),mixf(150,118,eo(q))),pi+.10,m,bl(s,.35),.30,-.12+.03*sin(t)); E=F.E; E.root.location=(-2.5,0,-4); E.idle(t,hx=-.35,wind=(-.1,-.35)); 
    w.fl.snow(t*.4,(0,30,40),(70,60,80),v=(-4,1,-9),sz=.12); w.keylight((-18,20,-20),(-2,9,-3),13,(.5,.8,1),8); w.camAt((-2.5,11.5,-4),(mixf(.40,.42,q),mixf(.90,.92,q)),mixf(29,26,q),mixf(.06,.10,q),mixf(.40,.36,q),56,.02,fd=100); F.kick(t,.10*m+.04,12); F.ray(F.eyeP(),1.0)
# 19 ---- « T'es qui, toi ? »
@shot(60.45,62.75)
def s19(F,w,t,s,q):
    F.base('peur',elio=2,t=t,h=13,win=0,cold=1,lamps=0,dk=.8,dcol=(.30,.66,1.5)); E=F.E; r=io(s/.45); m=mouth('e',t); E.root.location=(0,0,0); E.root.rotation_quaternion=XYZ(0,.12,0); E.stand(t,1,lean=.05); E.headPose(-.20-.05*m,-.05,.02*sin(t*17)); E.hold(p=(-2.9,mixf(2.1,4.3,r),mixf(2.0,3.0,r)),d=(.22*r,1,.12*r),sw=(.12*sin(t*5),.12*sin(t*4))); E.arm[1].ik((3.5,1.0,.4),pole=(1,.1,-.8),f=(.1,-1,.1),p=(-1,0,.15),h='fist'); E.cloth(t*1.7,(.25,-.75),1.6,.15); E.expr(eye=.92,wide=1.02,mouth=m,brow=-.05,slant=.55,look=(0,.45),pupil=.8)
    w.fl.snow(t*.5,(0,13,4),(30,24,34),v=(-5,1,-12),sz=.07); w.keylight((-9,22,14),(0,12,1),32,(1,.72,.40),7); w.camAt((-.2,12.2,1),(mixf(.51,.50,q),mixf(.46,.445,q)),mixf(19.5,16.0,q),pi+.20-.10*q,.12,33,.20); F.kick(t,.04,13)
# 20 ---- « Regarde... a tes pieds. »
@shot(62.75,66.4)
def s20(F,w,t,s,q):
    F.base('peur',t=t,h=13,win=0,cold=1,lamps=0,dk=.6,dcol=(.30,.66,1.5)); show_tower(F,False); m=mouth('v',t); r=ss(1.2,2.6,s); giant_face(F,t,(0,110,150),pi-.16,m,bl(s,1.0),.02+.16*r,.05+.05*sin(t*.8),1.1); w.fl.snow(t*.35,(0,100,60),(60,60,60),v=(-3,1,-6),sz=.16); w.camAt((mixf(2,9,q),109,150),(.50,mixf(.47,.45,q)),mixf(178,128,q),.10-.12*q,.05,42,.05)
    if s>1.92: a=(s-1.92)/1.73; j=io((s-2.0)/.75); F.V.eye.time(13+5.5*j-.045*pulse(s,2.78,.08)); P=F.eyeP(); w.camAt((P.x,P.y,P.z),(.5,mixf(.40,.43,a)),mixf(78,60,eo(a)),.0,.03,38,.0,roll=mixf(.06,0,a)); F.g['exp']=.8
    F.kick(t,.10*m,11); F.ray(F.eyeP(),.8)
# 21 ---- rien a ses pieds
@shot(66.4,71.4)
def s21(F,w,t,s,q):
    F.base('gel','peur',.9,elio=1,guard=1,t=t,h=13,win=0,cold=1,lamps=lambda i:.35,dk=1.5,dcol=(.30,.66,1.5)); NEIGE['k'].default_value=.93; w.sundir((.42,.86,1.1)); w.sun.energy=6.5; w.sun.angle=.012; E=F.E; r=io((s-.45)/.75); E.root.location=(0,0,0); E.root.rotation_quaternion=XYZ(0,.10,0); E.stand(t,.6,lean=.12*r); E.headPose(mixf(-.15,.55,r),.0,.05*r); E.hold(p=(-3.3,2.1,1.9),sw=(.05*sin(t*2),.05*sin(t*1.7))); E.arm[1].ik((3.7,.9+.2*r,1.0),pole=(1,.1,-.8),f=(.25,-1,.25),p=(-1,0,.15),h='open'); E.cloth(t,(.05,-.06),.6); E.expr(eye=.7,brow=.6,slant=-.4,look=(0,mixf(.2,-1,io((s-.35)/.35))))
    guard_frozen(F.G,(8.2,0,1.5),pi+.4); w.fl.snow(FZ,(0,14,-4),(40,30,40),sz=.10,clear=((0,8,-3),5)); e=io((s-1.3)/3.0); w.keylight((-6,26,-10),(0,2,-4),3,(.6,.85,1),8)
    p=V(mixf(-4,-2,e),mixf(15,31,e),mixf(-26,-24,e)); tg=V(mixf(0,2.6,e),mixf(10.5,1.0,e),mixf(0,-4.4,e)); w.camera(p,tg,mixf(38,50,e),mixf(0,.05,e),None,.05)
    if s<1.55: a=s/1.55; NEIGE['k'].default_value=0; F.vis(F.E,True,False); w.keylight((-8,14,14),(0,12,1),20,(.70,.86,1),6); w.camAt((0,12.0,1),(.5,mixf(.45,.47,a)),mixf(18.5,15,a),pi+.22-.12*a,-.05,32,.16)
# 22 ---- « Ou est... mon ombre ? »
@shot(71.4,75.0)
def s22(F,w,t,s,q):
    F.base('peur',elio=2,t=t,h=13,win=0,cold=1,lamps=0,dk=.8,dcol=(.30,.66,1.5)); E=F.E; r=io((s-1.0)/.9); m=mouth('e',t); E.root.location=(0,0,0); E.stand(t,.8); E.headPose(mixf(.42,-.04,r),0,.012*sin(t*23)); E.hold(p=(-3.3,2.1,1.9)); E.cloth(t,(.06,-.05),.8); E.arm[1].ik((3.55,.42,.75),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax'); E.expr(eye=1*bl(s,.55),wide=1+.14*r,mouth=max(.10*r,m*.8),brow=.9,slant=-.55,look=(.04*sin(t*19),mixf(-.7,0,r)),pupil=mixf(1,.55,r)); E.fg.default_value=.12+.25*r
    w.fl.snow(FZ,(0,12,8),(26,20,24),sz=.06,clear=((0,12,3),3.4)); w.keylight((-8,14,14),(0,12,1),20,(.70,.86,1),6); w.camAt((0,12.05,1),(.5,mixf(.45,.425,q)),mixf(17,8.6,q**1.2),pi+mixf(.10,0,q),0,30,.16); F.g['exp']=1-.25*ss(.8,1,q)
# 23 ---- carton : l'oeil du Veilleur, le titre
@shot(75.0,79.6)
def s23(F,w,t,s,q):
    F.base('peur',t=t,h=13,win=0,lamps=0,dk=0); show_tower(F,False); [show(h.g,False) for h in w.houses]; F.dark=True; giant_face(F,t,(0,110,150),pi,0,ss(.25,.6,s)*(1-ss(4.05,4.35,s)),0,0,.55); F.V.eye.time(13+ .012*s); w.fl.snow(t*.3,(0,110,110),(40,60,50),v=(-2,1,-4),sz=.12); w.camAt((14.0,105.5,150),(.5,.275),mixf(124,110,q),0,0,40,.0); F.ray(F.eyeP(),.7); F.g['zoom']=.10*exp(-s*5)
def show_tower(F,v):
    for o in F.w.tower.g.children_recursive:
        if o.type in('MESH','LIGHT'): o.hide_render=not v
