# SANS CICATRICE : Elias (humain et monstre), Elena, Dorian, Marcus, Silas, Noah, Victor
from outils import *
RED=(.50,.018,.016)
def rcol(rules):
    """recolore : [(couleur d'origine, nouvelle couleur)] au plus proche"""
    A=np.array([a[:3] for a,_ in rules],'f4'); B=np.array([b[:3] for _,b in rules],'f4'); KB=[b[3] if len(b)>3 else None for _,b in rules]
    def f(V_,C):
        d=((C[:,None,:3]-A[None])**2).sum(2); i=d.argmin(1); ok=d.min(1)<.02; C[ok,:3]=B[i[ok]]
        for k,q in enumerate(KB):
            if q is not None: C[ok&(i==k),3]=q
        return C
    return f
HC=(.050,.055,.075); HD2=(.030,.032,.045); RD=(.55,.03,.03); BL=(.050,.052,.085); BD=(.026,.026,.045); GO_=(.86,.55,.12); TI=(.50,.03,.04); WH=(.72,.70,.66); PA=(.20,.10,.075)
def visage(iris=((255,190,70),(150,70,10)),brow=(30,26,34),girl=False,cerne=0,cy=.565,ex=.235,fin=1,cil=(38,24,26),pans=False):
    base=eyes_style(iris,cil,brow,girl,cy,ex)
    def f(im,p,n):
        d=ImageDraw.Draw(im,'RGBA'); X=.5*n; Y=lambda y:n*(1-y); cri=p.get('cri',0); dents=p.get('dents',0); rict=p.get('rictus',0); m0=p['mouth']
        if cerne:
            for m in(-1,1): cx=X+m*ex*n; [d.arc([cx-.105*n,Y(cy)-.02*n+q,cx+.105*n,Y(cy)+.175*n+q],35,145,fill=(120,60,70,int(60*cerne)),width=int(.012*n)) for q in(0,6,12)]
        if cri>.05 or dents>.05 or rict>.05: p=dict(p,mouth=0,smile=0)
        if p.get('fente',0)>.02: p=dict(p,iris=((255,70,50),(150,0,10)),pupil=.01)
        base(im,p,n); d=ImageDraw.Draw(im,'RGBA')
        if cri>.05 or dents>.05 or rict>.05:   # on efface le trait de bouche puis on dessine la bonne bouche
            a=np.asarray(im).copy(); y0,y1=int(Y(.265)-.03*n),int(Y(.265)+.03*n); a[y0:y1,int(X-.12*n):int(X+.12*n)]=0; im.paste(Image.fromarray(a)); d=ImageDraw.Draw(im,'RGBA')
        if cri>.05:
            w=(.075+.07*cri)*n; h=(.05+.15*cri)*n; my=Y(.285); d.rounded_rectangle([X-w,my-h*.42,X+w,my+h*.75],radius=min(w,h*.55),fill=(62,12,20,255),outline=cil+(255,),width=int(.011*n)); d.rounded_rectangle([X-w*.78,my-h*.42+.010*n,X+w*.78,my-h*.42+.040*n],radius=8,fill=(246,240,232,255)); d.pieslice([X-w*.62,my+h*.12,X+w*.62,my+h*1.1],180,360,fill=(205,80,84,255))
        if dents>.05:
            w=.105*n; h=.036*n*dents+.010*n; my=Y(.262); d.rounded_rectangle([X-w,my-h,X+w,my+h],radius=h*.8,fill=(244,238,228,255),outline=cil+(255,),width=int(.011*n)); d.line([(X-w,my),(X+w,my)],fill=cil+(255,),width=int(.007*n)); [d.line([(X+w*q,my-h),(X+w*q,my+h)],fill=cil+(255,),width=int(.005*n)) for q in(-.6,-.3,0,.3,.6)]
        if rict>.05:
            my=Y(.265); pts=[(X+(q/12*2-1)*.105*n,my+.012*n-rict*.055*n*max(0,q/12-.35)**1.6*2.2) for q in range(13)]; d.line(pts,fill=cil+(255,),width=int(.015*n),joint='curve'); 
            if m0>.12: h=.05*n*m0; d.polygon(pts+[(x,y+h*(1-abs(i/12*2-1)**2)) for i,(x,y) in reversed(list(enumerate(pts)))],fill=(70,16,24,255)); d.line(pts,fill=(246,240,232,255),width=int(.016*n)); d.line([(x,y-.010*n) for x,y in pts],fill=cil+(255,),width=int(.010*n))
        if p.get('fente',0)>.02:
            for m in(-1,1): cx=X+m*ex*n+p['look'][0]*.05*n; cy_=Y(cy)-p['look'][1]*.05*n; h=.085*n*min(1,p['eye']*1.2); d.ellipse([cx-.012*n,cy_-h,cx+.012*n,cy_+h],fill=(20,0,4,255))
        if pans: # pansement sur la joue
            q=Image.new('RGBA',(int(.17*n),int(.075*n)),(0,0,0,0)); e=ImageDraw.Draw(q); e.rounded_rectangle([0,0,q.width-1,q.height-1],radius=int(.030*n),fill=(228,178,132,255)); e.rectangle([q.width*.33,3,q.width*.67,q.height-4],fill=(238,200,160,255)); [e.ellipse([q.width*x-3,q.height*y-3,q.width*x+3,q.height*y+3],fill=(180,120,86,255)) for x in(.12,.22,.78,.88) for y in(.3,.7)]; q=q.rotate(-22,expand=True,resample=Image.BICUBIC); im.alpha_composite(q,(int(X+.20*n),int(Y(.395))))
        s=p.get('sang',0)
        if s>.02:  # griffure sur la pommette gauche de l'image + salissures
            for i in range(3): x=X-(.36-.05*i)*n; y=Y(.44)+.02*n*i; d.line([(x,y),(x+.10*n,y+.055*n)],fill=(150,14,18,int(235*s)),width=int((.013-.002*i)*n)); 
            d.line([(X-.05*n,Y(.235)),(X-.062*n,Y(.18))],fill=(150,14,18,int(230*s)),width=int(.016*n)); g=Image.new('RGBA',im.size,(0,0,0,0)); e=ImageDraw.Draw(g); e.ellipse([X+.12*n,Y(.36),X+.34*n,Y(.24)],fill=(50,36,40,int(70*s))); e.ellipse([X-.40*n,Y(.76),X-.18*n,Y(.66)],fill=(50,36,40,int(60*s))); from PIL import ImageFilter; im.alpha_composite(g.filter(ImageFilter.GaussianBlur(16))); d=ImageDraw.Draw(im,'RGBA')
        t=p['tear']
        if t>.02:
            for m,o in((-1,0),(1,.25)):
                l=max(0,min(1,t*1.25-o)); cx=X+m*(ex+.03)*n; y0=Y(cy)+.13*n; y1=y0+l*.27*n; d.line([(cx,y0),(cx+m*.008*n,y1)],fill=(190,225,255,150),width=int(.022*n)); d.ellipse([cx-.017*n+m*.008*n,y1-.02*n,cx+.017*n+m*.008*n,y1+.022*n],fill=(225,242,255,235)); d.ellipse([cx-.07*n,Y(cy)+.085*n,cx+.07*n,Y(cy)+.135*n],fill=(205,232,255,150))
    return f
def peau_veines(col):
    """peau avec veines de lumiere (valeur k) : la regeneration"""
    s=new('peauv'); o=s.obj(); n=s.noise(o,1.2,3); c=s.mix(s.lin(n,.3,.7),tuple(x*.93 for x in col),tuple(min(1,x*1.06) for x in col)); d=s.scale(o,(1.5,.62,1.5)); q=s.n('VectorMath',operation='ADD',i_0=d,i_1=s.n('CombineXYZ',i_0=s.mul(n,.9),i_1=s.mul(n,.5))); v=s.n('TexVoronoi',out=0,i_Vector=q,i_Scale=1.0,feature='DISTANCE_TO_EDGE'); s.k=s.n('Value',out=0); s.k.default_value=0; s.t0=s.n('Value',out=0); s.t0.default_value=0
    w=s.ma('SUBTRACT',1,s.ss(v,.0,s.addm(.035,s.mul(s.k,.05)))); fl=s.lin(s.ma('SINE',s.addm(s.mul(s.xyz(o)[1],2.6),s.t0)),-1,1,.35,1.3); em=s.mul(s.mul(w,s.k),s.mul(fl,9)); s.ec=s.n('RGB'); s.ec.default_value=(1,.18,.06,1)
    m=s.out(s.bsdf(c,.5,0,s.bump(s.noise(o,40,2),.06,.03),s.ec,em,spec=.35)); m.cycles.emission_sampling='NONE'; return m,s
def os_mat(name='os',col=(.70,.64,.54),edge=(1,.16,.05)):
    """os : apparait en brulant (k 0->1), bord de braise"""
    s=new(name); o=s.obj(); n=s.noise(o,1.1,4,.6); f=s.noise(o,6,3); s.k=s.n('Value',out=0); s.k.default_value=0; a=s.ma('SUBTRACT',s.mul(s.k,1.5),s.addm(s.mul(n,.95),s.mul(s.ma('ABSOLUTE',s.xyz(o)[1]),.05))); vis=s.ma('GREATER_THAN',a,0); ed=s.mul(s.ma('SUBTRACT',1,s.ss(a,.0,.20)),s.ma('LESS_THAN',s.k,.999)); v=s.lin(n,.3,.7,.55,1.2); g=s.n('NewGeometry',out=7); pt=s.ss(g,.44,.54); c=s.mix(1,s.mix(pt,(.10,.045,.04),col),s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); s.lu=s.n('Value',out=0); s.lu.default_value=0; em=s.addm(s.mul(ed,5.5),s.mul(s.lu,s.mul(s.ma('SUBTRACT',1,pt),1.2)))
    sh=s.n('MixShader',i_0=vis,i_1=s.n('BsdfTransparent'),i_2=s.bsdf(c,.42,0,s.bump(s.addm(n,s.mul(f,.4)),.5,.12),edge,em,spec=.5)); m=s.out(sh); m.cycles.emission_sampling='NONE'; return m,s
def cheveux_feu(col,rough,dark,edge=(1,.2,.06),inv=False,lueur=0):
    """cheveux qui brulent d'une couleur a l'autre : k = quantite visible"""
    s=new('cheveuxf'); o=s.obj(); n=s.noise(s.scale(o,(6,.9,6)),1.6,4,.6); n2=s.noise(s.scale(o,(17,1.6,17)),1.4,2); v=s.mul(s.lin(n,.3,.7,dark,1.2),s.lin(n2,.3,.7,.75,1.15)); c=s.mix(1,col,s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); s.k=s.n('Value',out=0); s.k.default_value=1; q=s.noise(o,.9,3); a=s.ma('SUBTRACT',s.mul(s.k,1.75),s.addm(s.mul(q,.6),s.mul(s.lin(s.xyz(o)[1],-1,5.8),.75))); ed=s.mul(s.ma('SUBTRACT',1,s.ss(a,0,.16)),s.ma('LESS_THAN',s.k,.999)); s.lu=s.n('Value',out=0); s.lu.default_value=lueur; tip=s.ss(s.ma('SUBTRACT',2.3,s.xyz(o)[1]),0,2.6)
    em=s.addm(s.mul(ed,5),s.mul(s.lu,s.mul(tip,.8))); sh=s.n('MixShader',i_0=s.ma('GREATER_THAN',a,0),i_1=s.n('BsdfTransparent'),i_2=s.bsdf(c,rough,0,s.bump(s.addm(n,s.mul(n2,.6)),.55,.12),edge,em,spec=.45)); m=s.out(sh); m.cycles.emission_sampling='NONE'; return m,s
def drap(out_,in_): 
    s=new('drap'); o=s.obj(); g=s.n('NewGeometry',out=6); n=s.noise(o,1.4,4); f=s.noise(o,24,2); v=s.mul(s.lin(n,.3,.7,.7,1.25),s.lin(f,.3,.7,.85,1.12)); c=s.mix(1,s.mix(g,out_,in_),s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); return s.out(s.bsdf(c,.88,0,s.bump(s.addm(f,n),.3,.08),sheen=.2))
class Kit:
    def __init__(k): k.toy=toy(); k.pants=plain((.035,.036,.050),.9); k.blanc=plain((.62,.60,.57),.7); k.noir=plain((.020,.020,.024),.35,0,.1,2,.2)
def basket(c,sem=(.62,.60,.56)):
    def f(V_,C): C[:,:3]=c; C[:,3]=1; b=V_[:,1]<-.98; C[b,:3]=sem; C[b,3]=4; h=(V_[:,1]>.95); C[h,:3]=np.array(c)*.6; l=(abs(V_[:,0])<.34)&(V_[:,2]>.55)&(V_[:,1]>-.75)&(np.sin(V_[:,1]*16)>.1); C[l,:3]=sem; return C
    return part('boot',f,'b%s'%(c,))
def avant_bras(): return smooth(mesh_from(*revol([(.0,.35),(.62,.2),(.66,-.4),(.60,-.95),(.52,-1.5),(.50,-1.95),(.0,-2.05)],18)))
BAS=[(3.55,.42,.75),(1,.1,-.8),(-.05,-1,.2),(-1,0,.15)]
class Perso(Char):
    SC=1
    def fini(H): H.objs=[o for o in H.root.children_recursive if o.type in('MESH','LIGHT')]; H.root.scale=(H.SC,)*3
    def expr(H,**o): H.face.draw(**o)
    def bras(H,i,T=None,pole=None,f=None,p=None,h='relax'): b=BAS; H.arm[i].ik(T or b[0],pole=pole or b[1],f=f or b[2],p=p or b[3],h=h)
    def idle(H,t,hx=0,hy=0,hz=0,k=1,**o):
        H.stand(t,k,**o); H.headPose(hx+.02*k*sin(t*1.6),hy+.03*k*nz(t*.5,2),hz+.02*k*nz(t*.4,3)); H.bras(0); H.bras(1)
class Elias(Perso):
    def __init__(H,W,K):
        sk=(.60,.38,.27); H.K=K; H.face=Face('elias',visage(((120,200,255),(20,60,130)),(26,22,30),cerne=1.3,pans=True)); m,H.fg=skin(sk,H.face.img); H.vm,H.v=peau_veines(sk); super().__init__(W,H.vm,part('sUpper'),part('sManche'),basket((.035,.035,.045)),K.pants,2.50,1.12,1,toy=K.toy)
        for a in H.arm: a.nu=add(avant_bras(),H.vm,None,a.el)
        H.dos=add(part('sHoodie'),K.toy,None,H.torso); add(geo('head'),m,None,H.head); H.hm,H.hk=cheveux_feu((.020,.020,.028),.38,.4); H.hair=add(geo('hElias'),H.hm,None,H.head)
        # version monstre
        H.mm,H.mk=cheveux_feu((.72,.70,.72),.40,.45,lueur=1); H.hairM=add(geo('hMonstre'),H.mm,None,H.head); H.os={}; a=H.arm[0]
        def piece(n,sh,par,s=1,loc=None): mt,q=os_mat('os_'+n); H.os[n]=(add(geo(sh),mt,loc,par,s),q)
        piece('bras','bBras',a.el,1.18); piece('main','bMain',a.wr,1.30); piece('epaule','bEpaule',a.sh,1.12); piece('cotes','bCotes',H.torso); piece('masque','bMasque',H.head); piece('bras2','bBras',H.arm[1].el,.92); H.os['main'][0].rotation_quaternion=a.qh
        H.om=glow((1,.10,.04),22,'oeilrouge'); v,T=gsph(14,10); H.oeil=add(mesh_from(v*np.array([.17,.15,.10]),T),H.om,(-.60,1.45,1.25),H.head); l=bpy.data.lights.new('mon','POINT'); l.color=(1,.12,.04); l.shadow_soft_size=.6; H.L=bpy.data.objects.new('mon',l); bpy.context.scene.collection.objects.link(H.L); H.L.parent=H.head; H.L.location=(-.7,1.5,2.3); H.L.rotation_mode='QUATERNION'
        H.idle(0); H.expr(); H.fini(); H.monstre(0)
    def monstre(H,k,lu=0,parts=None):
        """0 = humain, 1 = transforme ; chaque piece brule a son tour"""
        D=dict(main=(.0,.30),bras=(.08,.42),epaule=(.24,.60),cotes=(.38,.78),bras2=(.45,.80),masque=(.60,.95)); 
        for n,(o,q) in H.os.items(): a,b=D[n]; x=cl((k-a)/(b-a)); x=parts.get(n,x) if parts else x; q.k.default_value=x if x<1 else 1.2; q.lu.default_value=lu; o['off']=x<=.001; o.hide_render=o['off'] or H.hid
        h=cl((k-.45)/.5); H.hk.k.default_value=1.2 if h<=0 else 1-h; H.hair['off']=h>=1; H.mk.k.default_value=h if h<1 else 1.2; H.hairM['off']=h<=0; H.mk.lu.default_value=.5+lu; H.oeil['off']=k<.86; H.L['off']=k<.86; H.L.data.energy=70*lu if k>=.86 else 0
        for o in(H.hair,H.hairM,H.oeil,H.L): o.hide_render=o['off'] or H.hid
        H.gm=k>.15
        for o in H.arm[0].hs.values(): o['off']=k>.3
    hid=False; gm=False
    def veines(H,k,t=0,c=(1,.18,.06)): H.v.k.default_value=k; H.v.t0.default_value=-t*9; H.v.ec.default_value=(*c,1)
class Elena(Perso):
    SC=.90
    def __init__(H,W,K):
        sk=(.66,.43,.31); H.face=Face('elena',visage(((150,205,235),(40,80,130)),(70,40,24),girl=True,cerne=1.0,cil=(48,28,22))); m,H.fg=skin(sk,H.face.img); s0=skin(sk); rc=rcol([(HC,(.52,.26,.17)),(HD2,(.40,.19,.12)),(PA,(.52,.26,.17))]); super().__init__(W,s0,part('sUpper',rc,'l'),part('sManche',rc,'l'),basket((.16,.07,.04),(.10,.05,.03)),plain((.10,.085,.09),.9),2.24,.98,.88,toy=K.toy)
        for a in H.arm: a.nu=add(avant_bras(),s0,None,a.el,(.88,1,.88))
        # l'indice : un bandage au meme bras que la blessure d'Elias
        bd=[]; 
        for i in range(6): y=-.62-.21*i; r=.60-.022*i; bd.append((*gtube([(r*sin(a),y+.07*sin(a+i),r*cos(a)) for a in np.linspace(0,2*pi,21)],[.13]*21,7),mtx(),(.80,.77,.70,1)))
        H.band=add(smooth(merged(bd,'bandage')),K.toy,None,H.arm[0].el)
        add(part('lBody'),K.toy,None,H.torso); sk2=rcol([((.0,.0,.0),(.17,.21,.30))]); 
        def jupe(V_,C): C[:,:3]=np.array([.20,.26,.36])*(.6+.8*(C[:,:3].max(1)/max(1e-3,C[:,:3].max())))[:,None]; C[:,3]=1; return C
        add(part('gSkirt',jupe,'l'),K.toy,(0,.05,0),H.torso,(1.02,1,1.02)); add(geo('head'),m,None,H.head); add(geo('hElena'),hair((.15,.060,.026),.40,.45),None,H.head); H.idle(0); H.expr(); H.fini()
class Harceleur(Perso):
    def __init__(H,W,K,nom,sk,iris,brow,hsh,hcol,sx=2.52,hs=1.12,SC=1,tie=(.42,.02,.03),vest=(.040,.042,.075),manteau=False,**vk):
        H.SC=SC; H.nom=nom; H.face=Face(nom,visage(iris,brow,**vk)); m,H.fg=skin(sk,H.face.img); s0=skin(sk); d=tuple(x*.55 for x in vest); rc=rcol([(BL,vest),(BD,d),(TI,tie),(HC,vest),(HD2,d),(PA,vest)]); super().__init__(W,s0,part('sUpper',rc,nom),part('sFore',rc,nom),basket(dict(dorian=(.02,.02,.025),marcus=(.45,.05,.03),silas=(.03,.025,.04),noah=(.50,.48,.44),victor=(.03,.03,.03))[nom],dict(dorian=(.40,.24,.06)).get(nom,(.62,.60,.56))),K.pants,sx,hs,1,toy=K.toy); add(part('sBlazer',rc,nom),K.toy,None,H.torso); add(geo('head'),m,None,H.head); H.hh=add(geo(hsh),hair(hcol,.36,.42),None,H.head)
        H.man=None
        if manteau: H.man=Skirt(H,drap((.022,.022,.034),(.42,.25,.06)),ring(2.52,1.52,4.2,.95,33,-.02),9,4.8,.20); add(part('sCol'),K.toy,None,H.torso)
        H.idle(0); H.expr(); H.fini()
    def cape(H,t,wind=(0,0),lift=0,sway=0):
        if H.man: H.man.pose(t,wind,lift,sway)
def telephone(par):
    b=gbox(); g=grp(None,par); add(merged([(*b,mtx((0,0,0),s=(.92,1.75,.14)),(.03,.03,.04,4))]),plain((.02,.02,.03),.2),None,g); add(mesh_from(np.array([[-.42,-.82,.08],[.42,-.82,.08],[.42,.82,.08],[-.42,.82,.08]]),np.array([[0,1,2,3]])),glow((.45,.70,1),3.5,'ecran'),None,g); add(merged([(*gsph(10,6),mtx((-.28,.64,-.09),s=(.09,.09,.05)),(1,1,1,1))]),glow((1,.1,.05),12,'rec'),None,g); return g
def lunettes(H):
    L=[]
    for m in(-1,1): L.append((*gtube([(m*.60+.40*cos(a),1.46+.40*sin(a),1.30) for a in np.linspace(0,2*pi,25)],.050,7),mtx(),(.02,.02,.025,4))); L.append((*gtube([(m*1.0,1.52,1.28),(m*1.30,1.55,.95),(m*1.36,1.5,.0)],.045,6),mtx(),(.02,.02,.025,4)))
    L.append((*gtube([(-.2,1.5,1.32),(0,1.56,1.35),(.2,1.5,1.32)],.045,6),mtx(),(.02,.02,.025,4))); H.objs.append(add(smooth(merged(L,'lun')),toy(),None,H.head))
def casque(H,K):
    L=[(*gtube([(1.75*cos(a),5.05+.10*sin(a*2),.25-1.55*sin(a)) for a in np.linspace(-.15,pi+.15,19)],.14,8),mtx(),(.06,.06,.07,4))]
    for m in(-1,1): L.append((*gcyl(.52,.52,.42,18),mtx((m*1.42,4.95,1.05),(pi/2-.35,0,0)),(.75,.24,.03,4))); L.append((*gcyl(.36,.36,.46,18),mtx((m*1.42,4.95,1.05),(pi/2-.35,0,0)),(.03,.03,.035,3)))
    H.objs.append(add(merged(L,'casq'),K.toy,None,H.torso))
def bande(W,K):
    """les cinq"""
    D=Harceleur(W,K,'dorian',(.66,.45,.34),((200,150,255),(70,20,130)),(120,84,40),'hDorian',(.50,.30,.10),tie=(.16,.03,.26),vest=(.045,.045,.065),manteau=True,ex=.225)
    M=Harceleur(W,K,'marcus',(.62,.37,.25),((120,200,110),(30,80,30)),(120,34,12),'hMarcus',(.42,.060,.018),2.72,1.24,1.06,ex=.225)
    S=Harceleur(W,K,'silas',(.66,.50,.44),((160,170,190),(50,55,80)),(28,20,36),'hSilas',(.028,.018,.045),2.38,1.04,1.03,cerne=1.5)
    N=Harceleur(W,K,'noah',(.62,.40,.28),((190,130,70),(80,40,16)),(60,34,18),'hNoah',(.13,.060,.026),2.40,1.04,.96); lunettes(N); casque(N,K); N.tel=telephone(N.arm[1].wr); N.tel.location=(0,-1.15,.55)
    V_=Harceleur(W,K,'victor',(.30,.165,.105),((255,170,60),(130,50,0)),(16,10,10),'hVictor',(.018,.014,.016),2.95,1.42,1.24,ex=.215)
    for o in N.tel.children: N.objs.append(o)
    return D,M,S,N,V_
def toile(nq=9,nr=16):
    "toile de parapluie : 8 pans tendus entre les baleines, bord en festons"
    n=8*nq; V=[(0,.03,0)]; T=[]
    for j in range(1,nr+1):
        for i in range(n):
            u=(i%nq)/nq; a=(i/nq+.5)*pi/4; f=sin(pi*u); e=j/nr; r=e*(5.85-.50*f*e**4); V.append((sin(a)*r,-r*r*.062+.03+.20*f*e*(1-.35*e),cos(a)*r))
    for i in range(n): T.append((0,1+i,1+(i+1)%n))
    for j in range(nr-1):
        for i in range(n): p=1+j*n+i; q=1+j*n+(i+1)%n; T+=[(p,p+n,q+n),(p,q+n,q)]
    return mesh_from(np.array(V,'f4'),np.array(T,'i4'),None,'toile')
class Parapluie:
    def __init__(s,par,K,col=(.62,.015,.02),neuf=False):
        s.g=grp(None,par); m=new('toile'); o=m.obj(); a=m.ma('ARCTAN2',m.xyz(o)[0],m.xyz(o)[2]); n=m.noise(o,1.0,3); v=m.lin(n,.3,.7,.8,1.15); c=m.mix(1,col,m.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); d=m.n('BsdfTranslucent',i_0=c); mt=m.out(m.n('MixShader',i_0=.35,i_1=m.bsdf(c,.35,0,spec=.4),i_2=d)); add(toile() if neuf else geo('pToile'),mt,None,s.g); L=[(*gtube([(0,1.1,0),(0,-7.6,0)]+[(0,-7.6-.7*sin(q),.7-.7*cos(q)) for q in np.linspace(.2,pi,8)],[.09]*2+[.13]*8,8),mtx(),(.12,.05,.025,5))]
        for i in range(8): q=(i+.5)*pi/4; L.append((*gtube([(sin(q)*r,-r*r*.062-.09,cos(q)*r) for r in np.linspace(0,5.5,8)],.035,5),mtx(),(.5,.5,.52,2)))
        add(merged(L,'baleines'),K.toy,None,s.g); s.objs=[o for o in s.g.children_recursive if o.type=='MESH']
