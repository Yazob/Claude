# le chasseur, la bete de la Fracture, les passants, les oranges
from monde import *
def dark_mat(rim=(.10,.28,.75),k=1.0,smoke=0,name='ombre',yf=None):
    """corps d'ombre : noir, contour lumineux froid ; yf = hauteur ou le corps s'efface en fumee"""
    s=new(name); o=s.obj(); g=s.n('NewGeometry',out=0); n=s.noise(g if smoke else o,smoke or 1.2,4,.6); lw=s.n('LayerWeight',out=1,i_Blend=.28); up=s.xyz(s.n('NewGeometry',out=1))[2]; e=s.ma('POWER',lw,1.6); e=s.mul(e,s.lin(n,.3,.7,.25,1.5)); s.k=s.n('Value',out=0); s.k.default_value=k; em=s.n('Emission',i_0=s.mix(1,(.004,.006,.016),(0,0,0),'ADD'),i_1=1); em2=s.n('Emission',i_0=rim,i_1=s.mul(e,s.k)); sh=s.n('AddShader',i_0=em,i_1=em2)
    if yf: 
        y=s.xyz(g)[2]; a=s.ss(s.addm(y,s.mul(s.addm(n,-.5),yf[2])),yf[0],yf[1]); sh=s.n('MixShader',i_0=a,i_1=s.n('BsdfTransparent'),i_2=sh)
    m=s.out(sh); m.cycles.emission_sampling='NONE'; return m,s.k
class Epee:
    def __init__(s,par,W):
        s.g=grp(None,par); s.m=glow((.35,.75,1),14,'lame'); c=glow((1,1,1),20,'coeur'); v=np.array([[-.42,0,0],[0,0,.10],[.42,0,0],[0,0,-.10],[-.36,6.6,0],[0,6.6,.08],[.36,6.6,0],[0,6.6,-.08],[0,8.8,0]]); F=[[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[4,5,8],[5,6,8],[6,7,8],[7,4,8]]; o=add(mesh_from(v,F,None,'lame',False),s.m,None,s.g); L=[(*gcyl(.16,.16,2.0,10),mtx((0,-1.0,0)),(.05,.05,.06,3)),(*gbox(),mtx((0,.0,0),s=(1.9,.34,.40)),GO),(*gsph(10,8),mtx((0,-2.1,0),s=(.26,.26,.26)),GO)]; add(merged(L,'garde'),toy(),None,s.g)
        n=22; s.n=n; s.tr=glow((.30,.70,1),7,'trainee'); s.t=add(mesh_from(np.zeros((n*2,3)),[[2*i,2*i+1,2*i+3,2*i+2] for i in range(n-1)],None,'tr',False),s.tr,None,W); s.t.visible_shadow=False
class Chasseur(Perso):
    """le heros des affiches : manteau blanc, epaulieres d'or, lame de lumiere"""
    def __init__(H,W,K):
        sk=(.62,.40,.29); w=(.60,.60,.64); d=(.16,.18,.24); rc=rcol([(BL,w),(BD,d),(TI,(.55,.33,.06)),(HC,w),(HD2,d),(PA,w)]); H.face=Face('chasseur',visage(((255,210,110),(190,110,20)),(150,140,130))); m,H.fg=skin(sk,H.face.img); s0=skin(sk); super().__init__(W,s0,part('sUpper',rc,'ch'),part('sFore',rc,'ch'),basket((.55,.55,.58),(.45,.28,.06)),plain((.14,.15,.19),.7),2.62,1.12,1,toy=K.toy); add(part('sBlazer',rc,'ch'),K.toy,None,H.torso); add(geo('head'),m,None,H.head); add(geo('hSilas'),hair((.70,.66,.58),.36,.5),None,H.head)
        gold=rcol([((.0,.0,.0),GO)]); 
        def go(V_,C): C[:]=GO; return C
        for a in H.arm: add(part('kPaul',go,'ch'),K.toy,None,a.sh,.95)
        H.man=Skirt(H,drap((.62,.62,.66),(.06,.10,.30)),ring(2.55,1.55,4.4,.95,33,-.02),10,5.6,.24); H.ep=Epee(H.torso,W); H.idle(0); H.expr(); H.fini(); H.objs+=[H.ep.t]
class Bete:
    """creature sortie de la Fracture : meme os que le futur monstre d'Elias"""
    def __init__(B,W):
        B.m,B.k=dark_mat((1,.07,.05),1.6,.05,'bete'); B.os,q=os_mat('osb',(.42,.36,.32)); q.k.default_value=1.2; q.lu.default_value=2.4; B.q=q; C=B.C=Char(W,B.m,geo('oUpper'),geo('oFore'),geo('boot'),B.m,3.9,2.0,1.35,toy=B.m)
        for a in C.arm: a.u0=V(.1,-3.3,0); a.v0=V(0,-3.6,0); a.el.location=a.u0; a.wr.location=a.v0; add(geo('bBras'),B.os,(0,-.4,0),a.el,(1.9,1.7,1.9)); add(geo('bEpaule'),B.os,(0,.2,0),a.sh,1.9)
        add(geo('oTorso'),B.m,None,C.torso); add(geo('bCotes'),B.os,(0,.2,.7),C.torso,(1.55,1.15,1.5)); C.head.scale=(1.55,)*3; add(geo('head'),B.m,None,C.head); add(geo('bMasque'),B.os,(0,0,.05),C.head,1.02); L=[]
        for m in(-1,1): L.append((*gtube([(m*.8,2.3,.2),(m*1.9,3.0,.1),(m*2.7,4.2,.3),(m*2.5,5.6,.9),(m*1.7,6.6,1.5)],[.46,.42,.32,.20,.03],9),mtx(),(1,1,1,1))); L.append((*gtube([(m*1.1,1.6,0),(m*2.2,1.7,-.3),(m*3.0,2.3,-.2)],[.34,.24,.03],8),mtx(),(1,1,1,1)))
        add(smooth(merged(L,'cornes')),B.os,None,C.head); v,T=gsph(14,10); B.ey=glow((1,.12,.05),30,'oeilb'); [add(mesh_from(v*np.array([.20,.13,.12]),T),B.ey,(s*.58,1.45,1.24),C.head) for s in(-1,1)]; B.root=C.root; B.objs=[o for o in B.root.children_recursive if o.type=='MESH']; B.arm=C.arm
        for o in B.objs: o.visible_shadow=False
ROB=[(.36,.05,.06),(.05,.12,.25),(.30,.24,.18),(.07,.20,.14),(.22,.10,.26),(.42,.30,.08),(.10,.11,.13),(.45,.42,.38)]
def passant(W,K,i,par=True):
    """un habitant vu de dos : corps fige, un seul objet"""
    R=random.Random(i*7+1); c=ROB[i%8]; d=tuple(x*.55 for x in c); rc=rcol([(BL,c),(BD,d),(TI,d),(HC,c),(HD2,d),(PA,c),((.0,.0,.0),c)]); sk=R.choice([(.62,.40,.29),(.34,.19,.12),(.66,.46,.36)]); s0=skin(sk); P=Perso(W,s0,part('sUpper',rc,'p%d'%i),part('sFore',rc,'p%d'%i),basket((.06,.05,.05)),K.pants,2.45,1.06,1,toy=K.toy); add(part(['sBlazer','sHoodie'][i%2],rc,'p%d'%i),K.toy,None,P.torso); add(geo('head'),s0,None,P.head); h=['hNoah','hElena','hMarcus','hDorian','hSilas','hElena','hVictor','hNoah'][i%8]; add(geo(h),hair(R.choice([(.05,.03,.02),(.18,.08,.03),(.40,.26,.10),(.02,.02,.025)]),.4,.45),None,P.head); P.idle(i*1.3); P.SC=R.uniform(.88,1.08); P.pp=None
    if par: P.bras(1,(2.5,3.2,1.6),(1,-.5,-.4),(-.3,.4,1),(-1,0,0),'fist'); P.pp=Parapluie(P.torso,K,[(.05,.07,.12),(.10,.02,.03),(.03,.09,.09),(.20,.16,.05)][i%4]); P.pp.g.location=(1.9,9.6,1.6); P.pp.g.rotation_quaternion=XYZ(.06,i,.05)
    P.fini(); return P
def orange_mesh(): v,T=gsph(20,14); return smooth(mesh_from(v*np.array([1,.94,1]),T,None,'orange'))
