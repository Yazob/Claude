# LA TREIZIEME HEURE : Elio, Iris, le garde, les ombres, le Veilleur
from rig import *
from core import _c
RED=(.50,.018,.016)
def mtx(p=(0,0,0),r=(0,0,0),s=(1,1,1)): return Matrix.LocRotScale(V(p),XYZ(*r),V(s))
def merged(L,name='mg'):
    """L = [(verts,faces tri/quad,matrix,couleur rgb,kind)]"""
    Vs=[];Ts=[];Cs=[];o=0
    for v,f,m,c in L:
        v=np.asarray(v,'f4'); M=np.array(m,'f4'); Vs.append(v@M[:3,:3].T+M[:3,3]); f=np.asarray(f); f=f if f.shape[1]==3 else np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]); 
        if np.linalg.det(M[:3,:3])<0: f=f[:,::-1]
        Ts.append(f+o); Cs.append(np.tile(np.array(c,'f4'),(len(v),1))); o+=len(v)
    C=np.concatenate(Cs); m=mesh_from(np.concatenate(Vs),np.concatenate(Ts),C,name,False); a=m.attributes.new('pbr','FLOAT_COLOR','POINT'); a.data.foreach_set('color',pbr(C).ravel()); return m
def gbox(): v=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); return v,np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
def gcyl(r0,r1,h,n=16):
    a=np.arange(n)*2*pi/n; v=np.array([[r0*sin(x),h/2,r0*cos(x)] for x in a]+[[r1*sin(x),-h/2,r1*cos(x)] for x in a]+[[0,h/2,0],[0,-h/2,0]]); T=[]
    for i in range(n): j=(i+1)%n; T+=[[i,n+i,n+j],[i,n+j,j],[2*n,i,j],[2*n+1,n+j,n+i]]
    return v,np.array(T)
def gsph(n=12,m=8):
    v=[[sin(pi*j/m)*sin(2*pi*i/n),cos(pi*j/m),sin(pi*j/m)*cos(2*pi*i/n)] for j in range(m+1) for i in range(n)]; T=[]
    for j in range(m):
        for i in range(n): k=(i+1)%n; T+=[[j*n+i,(j+1)*n+i,(j+1)*n+k],[j*n+i,(j+1)*n+k,j*n+k]]
    return np.array(v),np.array(T)
def gtube(P,r,n=8):
    P=[V(p) for p in P]; v=[];T=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=d.cross(V(.3,.2,1)).normalized(); b=d.cross(a); rr=r[i] if hasattr(r,'__len__') else r
        for k in range(n): t=2*pi*k/n; v.append(tuple(p+a*cos(t)*rr+b*sin(t)*rr))
    for i in range(len(P)-1):
        for k in range(n): l=(k+1)%n; T+=[[i*n+k,i*n+l,(i+1)*n+l],[i*n+k,(i+1)*n+l,(i+1)*n+k]]
    return np.array(v),np.array(T)
IR=(.055,.055,.065,3); GO=(.80,.48,.13,2)
class Lantern:
    """origine = anneau du haut, le corps pend vers -y"""
    def __init__(s,parent,toym,k=1,light=True,E=900):
        s.g=grp(None,parent); s.g.scale=(k,)*3; b=gbox(); L=[(*gtube([(.34*sin(a),-.30+.34*cos(a),0) for a in np.linspace(0,2*pi,15)],.055,6),mtx(),GO),(*gcyl(.10,.62,.50,6),mtx((0,-.86,0)),IR),(*gcyl(.74,.74,.14,6),mtx((0,-1.16,0)),GO),(*gcyl(.66,.80,.26,6),mtx((0,-2.86,0)),IR),(*gcyl(.84,.84,.10,6),mtx((0,-3.02,0)),GO),(*gcyl(.13,.16,.22,8),mtx((0,-2.64,0)),(.7,.62,.45,5))]
        for i in range(6): a=(i+.0)/6*2*pi; L.append((*b,mtx((sin(a)*.66,-1.98,cos(a)*.66),(0,a,0),(.10,1.62,.10)),IR))
        add(merged(L),toym,None,s.g); s.fm=glow((1,.55,.16),14,'flamme'); gm=new('verre'); e=gm.n('Emission',i_0=(1,.50,.14),i_1=.9); t=gm.n('BsdfTransparent'); fr=gm.n('LayerWeight',out=1,i_Blend=.35); sh=gm.n('MixShader',i_0=gm.addm(gm.mul(fr,.25),.10),i_1=t,i_2=e); s.gm=gm.out(sh,False); s.gm.cycles.emission_sampling='NONE'
        v,T=gsph(12,10); v=v*np.array([.26,.46,.26]); v[:,1]+=np.where(v[:,1]>0,v[:,1]**2*.8,0); s.fl=add(mesh_from(v,T,None,'fl'),s.fm,(0,-2.18,0),s.g); s.glass=add(cylm(.60,.60,1.55,12),s.gm,(0,-1.98,0),s.g); s.glass.visible_shadow=False; s.fl.visible_shadow=False
        s.E=E
        if light:
            l=bpy.data.lights.new('lan','POINT'); l.color=(1,.56,.22); l.shadow_soft_size=.45*k; s.L=bpy.data.objects.new('lan',l); bpy.context.scene.collection.objects.link(s.L); s.L.parent=s.g; s.L.location=(0,-2.0,0); s.L.rotation_mode='QUATERNION'
        else: s.L=None
        s.set(0)
    def set(s,t,k=1,cold=0):
        f=1+.10*sin(t*13)+.07*sin(t*21+1)+.05*sin(t*34+2); c=tuple(mixf(a,b,cold) for a,b in zip((1,.55,.16),(.35,.70,1))); setglow(s.fm,c,16*k*f+.02); setglow(s.gm,c,1.1*k*f); s.fl.scale=(1,(.9+.25*f)*max(.05,min(1,k)),1); s.fl.hide_render=k<.02
        if s.L: s.L.data.energy=s.E*k*f*100; s.L.data.color=tuple(mixf(a,b,cold) for a,b in zip((1,.56,.22),(.35,.66,1)))
def navy(V_,C): d=(C[:,:3].max(1)<.12)&(C[:,3]<1.5); C[d,:3]=C[d,:3]*0+np.array([.030,.046,.105]); return C
class Kit:
    """materiaux partages"""
    def __init__(k): k.toy=toy(); k.pants=plain((.055,.045,.05),.9); k.wood=plain((.30,.15,.06),.55,0,.4,1.6,.45,(5,.6,5))
class Elio(Char):
    def __init__(H,W,K):
        sk=(.60,.38,.27); H.face=Face('elio',eyes_style()); m,H.fg=skin(sk,H.face.img,True); s0=skin(sk)
        super().__init__(W,s0,part('nUpper',navy,'e'),part('nFore',navy,'e'),part('nBoot'),K.pants,2.60,1.16,1,toy=K.toy)
        add(geo('nBody'),knit((.42,.40,.37)),None,H.torso); add(part('nCoat',navy,'e'),K.toy,None,H.torso); add(geo('eScarf'),wool(RED),None,H.torso); add(geo('head'),m,None,H.head); add(geo('eHair'),hair((.66,.66,.72),.42,.42),None,H.head)
        v,T=gsph(16,12); add(mesh_from(v*np.array([1.04,.62,.75]),T),K.pants,(0,-.14,-.55),H.head)  # comble le jour entre cou et tete
        cm=toy(); H.skirt=Skirt(H,cloth_mat((.030,.046,.105),(.30,.05,.035)),ring(2.44,1.47,4.2,.76,33,-.02),9,4.5,.17); H.rib=Ribbon(H,wool_flat(RED),(.95,4.65,1.75),4.3,1.0); H.rib2=Ribbon(H,wool_flat(RED),(.55,4.75,1.62),3.1,.9)
        # baton d'allumeur : crosse + lanterne
        H.staff=grp(None,H.torso); hk=[(0,-7.4,0),(0,0,0),(0,7.2,0)]+[(0,7.2+1.55*sin(a),1.55-1.55*cos(a)) for a in np.linspace(.2,pi*1.02,12)]; L=[(*gtube(hk,[.17,.17,.155]+[.14]*10+[.11,.09],10),mtx(),(.26,.12,.045,5))]
        for y in(-7.3,6.6,-1.3,1.3): L.append((*gcyl(.23,.23,.22,12),mtx((0,y,0)),GO))
        add(merged(L),K.toy,None,H.staff); H.lan=Lantern(H.staff,K.toy,1.05,E=11); H.lan.g.location=(0,7.12,3.08); H.t=0; H.idle(0); H.expr()
    def expr(H,**o): H.face.draw(**o)
    def hold(H,p=(-3.25,2.1,2.0),d=(-.05,1,.02),sw=(0,0),**k):
        H.grip(H.staff,0,p,d,**{'P':(-1,0,-.25),'z':(.15,0,1),**k}); q=(H.torso.rotation_quaternion@H.staff.rotation_quaternion); H.lan.g.rotation_quaternion=(H.hips.rotation_quaternion@q).inverted()@XYZ(sw[0],.3,sw[1])
    def cloth(H,t,wind=(0,0),amp=1,lift=0,sway=0): H.skirt.pose(t,wind,lift,sway); w=(wind[0]*1.4,.25*math.hypot(*wind)+lift*1.6,wind[1]*1.4); H.rib.pose(t,w,amp); H.rib2.pose(t+.6,w,amp,(-.12,-1,.12))
    def idle(H,t,hx=0,hy=0,hz=0,k=1,wind=(.12,.05),**o):
        H.stand(t,k,**o); H.headPose(hx+.02*k*sin(t*1.6),hy+.03*k*nz(t*.5,2),hz+.02*k*nz(t*.4,3)); H.hold(sw=(.05*sin(t*2.1),.06*sin(t*1.7+1))); H.arm[1].ik((3.55,.42,.75),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax'); H.cloth(t,wind)
def cloth_mat(out_,in_):
    s=new('drap'); o=s.obj(); g=s.n('NewGeometry',out=6); n=s.noise(o,1.4,4); f=s.noise(o,24,2); v=s.mul(s.lin(n,.3,.7,.7,1.25),s.lin(f,.3,.7,.85,1.12)); c=s.mix(1,s.mix(g,out_,in_),s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); return s.out(s.bsdf(c,.88,0,s.bump(s.addm(f,n),.3,.08),sheen=.2))
def wool_flat(col):
    s=new('wool2'); o=s.obj(); x=s.xyz(o); a=s.ma('ABSOLUTE',s.ma('SINE',s.mul(x[0],11))); b=s.ma('ABSOLUTE',s.ma('SINE',s.mul(x[1],9))); h=s.mul(s.addm(a,b),.5); f=s.noise(o,24,2); v=s.mul(s.lin(h,0,1,.5,1.1),s.lin(f,.3,.7,.75,1.2)); c=s.mix(1,col,s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); return s.out(s.bsdf(c,.95,0,s.bump(h,.7,.14),sheen=.6,spec=.1))
def iris_col(V_,C):
    te=(C[:,1]>C[:,0]*1.8)&(C[:,2]>C[:,0]*1.5); C[te,:3]=np.array([.085,.10,.30])*(C[te,:3].max(1)/max(1e-3,C[te,:3].max()))[:,None]; o=(C[:,0]>.4)&(C[:,1]<C[:,0]*.5)&(C[:,2]<.2); C[o,:3]=(.62,.36,.07); return C
def redbow(V_,C): C[:,:3]=RED; return C
class Iris(Char):
    def __init__(H,W,K):
        sk=(.66,.42,.30); H.face=Face('iris',eyes_style(((120,190,255),(30,60,150)),(50,26,20),(120,50,20),True)); m,H.fg=skin(sk,H.face.img); s0=skin(sk); super().__init__(W,s0,part('gUpper',iris_col,'i'),part('gFore'),part('nBoot'),plain((.62,.56,.46),.9),2.22,.96,.80,toy=K.toy); H.root.scale=(.66,)*3
        add(part('gTorso',iris_col,'i'),K.toy,None,H.torso); add(part('gSkirt',iris_col,'i'),K.toy,(0,.05,0),H.torso); add(geo('head'),m,None,H.head); hm=hair((.30,.085,.025),.45,.45); add(geo('gHair'),hm,None,H.head); H.br=[]
        for s in(-1,1): g=grp((s*1.42,.74,.72),H.head); add(geo('gBraid'),hm,None,g,(s*.9,.92,.9)); add(part('gBow',redbow,'r'),K.toy,(0,-2.44,.05),g,.9); H.br.append((g,s))
        sk2=add(geo('eScarf'),wool(RED),(0,.35,.02),H.torso,(.80,.72,.84)); H.idle(0); H.expr()
    def expr(H,**o): H.face.draw(**o)
    def braid(H,t,wx=0,k=1):
        for g,s in H.br: g.rotation_quaternion=XYZ(-.22+.05*k*sin(t*2.3+s),0,s*.05+wx+.06*k*sin(t*1.9+s*2))
    def idle(H,t,hx=0,hy=0,hz=0,k=1,**o):
        H.stand(t,k,**o); H.headPose(hx+.02*k*sin(t*1.8),hy+.03*k*nz(t*.6,5),hz+.02*k*nz(t*.5,6)); H.braid(t,0,k)
        for i in(0,1): H.arm[i].ik((2.75,.45,.9),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax')
class Guard(Char):
    def __init__(H,W,K):
        sk=(.60,.36,.26); H.face=Face('guard',eyes_style(((120,90,60),(50,30,20)),ex=.22)); m,H.fg=skin(sk,H.face.img); s0=skin(sk)
        def grn(V_,C): r=(C[:,0]>C[:,1]*3)&(C[:,3]<1.5); C[r,:3]=C[r,:3][:,[2,0,1]]*np.array([1.2,.62,1.1]); return C
        super().__init__(W,s0,part('uUpper',grn,'g'),part('uFore',grn,'g'),part('boot'),K.pants,2.55,1.10,toy=K.toy); add(part('uBody',grn,'g'),K.toy,None,H.torso); add(geo('head'),m,None,H.head); hm=hair((.40,.36,.33),.6,.5); add(geo('pHair'),hm,None,H.head); add(part('uCap',grn,'g'),K.toy,None,H.head)
        mg=grp((0,-.30,0),H.head)
        for s in(-1,1): add(geo('wMust'),hm,(-.05*s,0,0),mg,(s*.98,1,.98))
        H.idle(0); H.expr()
    def expr(H,**o): H.face.draw(**o)
    def idle(H,t,hx=0,hy=0,hz=0,k=1,**o):
        H.stand(t,k,**o); H.headPose(hx,hy,hz)
        for i in(0,1): H.arm[i].ik((3.55,.42,.75),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax')
def dark_mat(rim=(.10,.28,.75),k=1.0,smoke=0,name='ombre',yf=None):
    """corps d'ombre : noir, contour lumineux froid ; yf = hauteur ou le corps s'efface en fumee"""
    s=new(name); o=s.obj(); g=s.n('NewGeometry',out=0); n=s.noise(g if smoke else o,smoke or 1.2,4,.6); lw=s.n('LayerWeight',out=1,i_Blend=.28); up=s.xyz(s.n('NewGeometry',out=1))[2]; e=s.ma('POWER',lw,1.6); e=s.mul(e,s.lin(n,.3,.7,.25,1.5)); s.k=s.n('Value',out=0); s.k.default_value=k; em=s.n('Emission',i_0=s.mix(1,(.004,.006,.016),(0,0,0),'ADD'),i_1=1); em2=s.n('Emission',i_0=rim,i_1=s.mul(e,s.k)); sh=s.n('AddShader',i_0=em,i_1=em2)
    if yf: 
        y=s.xyz(g)[2]; a=s.ss(s.addm(y,s.mul(s.addm(n,-.5),yf[2])),yf[0],yf[1]); sh=s.n('MixShader',i_0=a,i_1=s.n('BsdfTransparent'),i_2=sh)
    m=s.out(sh); m.cycles.emission_sampling='NONE'; return m,s.k
class Ombre(Char):
    def __init__(H,W,mat,eye,sc=1,girl=False):
        super().__init__(W,mat,geo('gUpper' if girl else 'nUpper'),geo('nFore' if not girl else 'gFore'),geo('boot'),mat,2.3 if girl else 2.5,1.1,toy=mat); H.root.scale=(sc,)*3; add(geo('gTorso' if girl else 'uBody'),mat,None,H.torso); add(geo('head'),mat,None,H.head)
        if girl: add(geo('gSkirt'),mat,(0,.05,0),H.torso); add(geo('gHair'),mat,None,H.head); [add(geo('gBraid'),mat,(s*1.42,.74,.72),H.head,(s*.9,.92,.9)) for s in(-1,1)]
        else: add(geo('uCap'),mat,None,H.head)
        v,T=gsph(12,8); em=mesh_from(v*np.array([.17,.24,.08]),T); H.ey=[add(em,eye,(s*.52,1.42,1.18),H.head) for s in(-1,1)]; H.idle(0)
    def idle(H,t,hx=0,hy=0,hz=0,k=1,**o):
        H.stand(t,k,**o); H.headPose(hx,hy,hz)
        for i in(0,1): H.arm[i].ik((3.2,.2,.75),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax')
def dial_img(n=1024,name='cadran',gold=True):
    """cadran en chiffres romains, avec un XIII cache en rouge entre XII et I"""
    from PIL import ImageFont
    im=Image.new('RGB',(n,n),(255,226,160)); d=ImageDraw.Draw(im); c=n/2
    for q in range(60): z=1-q/60; r=c*z; k=1-.42*z**3; d.ellipse([c-r,c-r,c+r,c+r],fill=(int(255*k),int(228*k),int(165*k*(1-.15*z))))
    ink=(48,26,14)
    for r,w in((.985,.030),(.90,.008),(.62,.008),(.585,.004)): d.ellipse([c-c*r,c-c*r,c+c*r,c+c*r],outline=ink,width=int(w*n))
    for i in range(60): a=i*pi/30; r0,r1=(.84,.89) if i%5 else (.82,.90); d.line([(c+c*r0*sin(a),c-c*r0*cos(a)),(c+c*r1*sin(a),c-c*r1*cos(a))],fill=ink,width=int(n*(.004 if i%5 else .010)))
    F=ImageFont.truetype(FONT,int(n*.085))
    def put(tx,a,col,F=F,r=.725):
        t=Image.new('RGBA',(int(n*.24),int(n*.12)),(0,0,0,0)); ImageDraw.Draw(t).text((n*.12,n*.06),tx,font=F,fill=col+(255,),anchor='mm'); t=t.rotate(-math.degrees(a),resample=Image.BICUBIC,expand=True); im.paste(t,(int(c+c*r*sin(a)-t.width/2),int(c-c*r*cos(a)-t.height/2)),t)
    for i,tx in enumerate('XII I II III IV V VI VII VIII IX X XI'.split()): put(tx,i*pi/6,ink)
    for k in range(12): a=k*pi/6; d.polygon([(c+c*.56*sin(a),c-c*.56*cos(a)),(c+c*.20*sin(a+.12),c-c*.20*cos(a+.12)),(c+c*.20*sin(a-.12),c-c*.20*cos(a-.12))],fill=(205,150,80))
    d.ellipse([c-c*.2,c-c*.2,c+c*.2,c+c*.2],fill=(190,130,64),outline=ink,width=int(.006*n)); put('XIII',pi/12,(170,10,10),ImageFont.truetype(FONT,int(n*.05)),.52)
    b=bpy.data.images.new(name,n,n); b.pixels.foreach_set((np.concatenate([np.asarray(im,'f4')/255,np.ones((n,n,1),'f4')],2)[::-1]).ravel()); b.update(); b.pack(); return b
FONT=os.path.join(HERE,'fonts/Cinzel.ttf')
def disc(n=48): v=np.array([[0,0,0]]+[[sin(a),cos(a),0] for a in np.arange(n)*2*pi/n]); return mesh_from(v,np.array([[0,(i+1)%n+1,i+1] for i in range(n)]),None,'disc',False)
def dial_mat(img,k=2.2,col=(1,.86,.62)):
    s=new('cadran'); x=s.xyz(s.obj()); uv=s.n('CombineXYZ',i_0=s.lin(x[0],-1,1),i_1=s.lin(x[1],-1,1)); t=s.n('TexImage',image=img,extension='EXTEND',i_Vector=uv); s.tint=s.n('RGB'); s.tint.default_value=(*col,1); s.k=s.n('Value',out=0); s.k.default_value=k; m=s.out(s.n('Emission',i_0=s.mix(1,t,s.tint,'MULTIPLY'),i_1=s.k)); m.cycles.emission_sampling='NONE'; return m,s
def hand_mesh(l,w): return mesh_from(np.array([[-w,-l*.18,0],[w,-l*.18,0],[w*.7,l*.62,0],[w*2.2,l*.70,0],[0,l,0],[-w*2.2,l*.70,0],[-w*.7,l*.62,0]]),np.array([[0,1,2],[0,2,6],[6,2,4],[2,3,4],[6,4,5]]),None,'aig',False)
class Dial:
    def __init__(s,parent,r,img,k=2.2,col=(1,.86,.62),ink=(.02,.012,.008)):
        s.g=grp(None,parent); s.g.scale=(r,r,r); s.m,s.s=dial_mat(img,k,col); add(disc(),s.m,None,s.g); im=glow(ink,1,'aiguille',True); s.h=add(hand_mesh(.50,.030),im,(0,0,.03),s.g); s.mn=add(hand_mesh(.80,.022),im,(0,0,.05),s.g); add(disc(20),im,(0,0,.06),s.g,.06)
    def time(s,h): 
        """heure decimale"""
        s.h.rotation_quaternion=XYZ(0,0,-h/12*2*pi); s.mn.rotation_quaternion=XYZ(0,0,-(h%1)*2*pi)
    def light(s,k,col=None):
        s.s.k.default_value=k
        if col: s.s.tint.default_value=(*col,1)
class Veilleur(Char):
    """le geant d'ombre : la silhouette d'Elio, un oeil en cadran"""
    def __init__(H,W,K,img,sc=12):
        m,H.k=dark_mat((.16,.36,.85),.9,.045,'veilleur',(18,60,60)); H.mat=m; super().__init__(W,m,geo('nUpper'),geo('nFore'),geo('nBoot'),m,2.65,1.35,toy=m); H.root.scale=(sc,)*3; H.sc=sc
        add(geo('nBody'),m,None,H.torso); add(geo('nCoat'),m,None,H.torso); add(geo('eScarf'),m,None,H.torso,(1.02,1.02,1.02)); add(geo('head'),m,None,H.head); add(geo('eHair'),m,None,H.head)
        sr,_=dark_mat((.9,.05,.04),.5,.05,'loque'); sr2=plain((.16,.012,.012),.95); H.rib=Ribbon(H,sr2,(.95,4.65,1.85),5.0,1.1); H.rib2=Ribbon(H,sr2,(.5,4.75,1.8),3.4,.9)
        H.eye=Dial(H.head,.44,img,5,(1,.80,.50)); H.eye.g.location=(-.55,1.44,1.235); H.lid=[add(disc(40),glow((.004,.006,.014),1,'paup',True),(-.55,1.44,1.27),H.head,(.50,.50,1)) for _ in(0,)]
        sm=glow((1,.72,.36),4,'cica'); H.scar=add(merged([(*gtube([(.30,1.36,1.24),(.45,1.42,1.26),(.60,1.43,1.26),(.80,1.36,1.24)],[.012,.030,.030,.012],6),mtx(),(1,1,1,1)),(*gtube([(.62,1.80,1.23),(.56,1.52,1.25),(.60,1.20,1.25),(.54,.92,1.23)],[.008,.020,.020,.008],6),mtx(),(1,1,1,1))]),sm,None,H.head); H.sm=sm
        H.mouth=add(disc(32),glow((1,.55,.2),2.0,'bouche'),(0,.52,1.225),H.head,(.5,.02,1)); H.idle(0)
    def open(H,k,m=0,g=1):
        """oeil 0-1, bouche 0-1, eclat"""
        H.eye.g.scale=(.44,.44*max(.03,k),.44); H.eye.light(5*g*(.25+.75*k)); H.lid[0].hide_render=True; H.eye.g.hide_render=False; setglow(H.sm,None,4*g*k); H.mouth.scale=(.42+.10*m,.015+.17*m,1); H.mouth.hide_render=k<.05
    def idle(H,t,hx=0,hy=0,hz=0,k=.5,**o):
        H.stand(t,k,**o); H.headPose(hx,hy,hz); H.rib.pose(t*.6,(.5,.15,.1),1); H.rib2.pose(t*.6+1,(.5,.15,.1),1)
        for i in(0,1): H.arm[i].ik((4.2,.8,1.2),pole=(1,.1,-.8),f=(-.05,-1,.2),p=(-1,0,.15),h='relax')
