# VALCENDRE : la ville sous la pluie, la Fracture dans le ciel, le toit de l'ecole, la cuisine, l'hopital, et les effets de magie
from cast import *
from PIL import ImageFont,ImageFilter
exp_=math.exp
def fbmn(X,Z,seed=0,oct=4):
    r=np.random.RandomState(seed); out=0; a=1; f=1
    for o in range(oct):
        G=r.rand(64,64); x=(X*f)%64; z=(Z*f)%64; i=np.floor(x).astype(int); j=np.floor(z).astype(int); u=x-i; v=z-j; u=u*u*(3-2*u); v=v*v*(3-2*v); i%=64; j%=64; i1=(i+1)%64; j1=(j+1)%64
        out=out+a*((G[i,j]*(1-u)+G[i1,j]*u)*(1-v)+(G[i,j1]*(1-u)+G[i1,j1]*u)*v); a*=.5; f*=2.03
    return out/1.9
def grid(nx,nz): return np.array([[a,a+1,a+nx+1,a+nx] for j in range(nz-1) for i in range(nx-1) for a in[j*nx+i]])
def moon_mat():
    s=new('lune'); o=s.obj(); x=s.xyz(o); r=s.n('VectorMath',out=1,operation='LENGTH',i_0=o); n=s.noise(o,2.2,5,.6); m=s.ss(n,.42,.62); c=s.mix(m,(1,.96,.86),(.62,.64,.72)); s.k=s.n('Value',out=0); s.k.default_value=1.5; s.tint=s.n('RGB'); s.tint.default_value=(1,.93,.80,1); s.out(s.n('Emission',i_0=s.mix(1,c,s.tint,'MULTIPLY'),i_1=s.mul(s.k,s.lin(r,.3,1,1,.72))),False); s.m.cycles.emission_sampling='NONE'; return s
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
def look(p,t): f=(t-p).normalized(); r=f.cross(V(0,1,0)).normalized() if abs(f.y)<.999 else V(1,0,0); return basis(r,r.cross(f),-f).to_quaternion()
def rnd(n,k,seed): return np.random.RandomState(seed).rand(n,k).astype('f4')
class Pluie(Flakes):
    """pluie en traits ; tt = temps propre de la pluie (peut ralentir, s'arreter, remonter)"""
    def tombe(s,tt,c,b,v=(-3,-62,2),L=1.6,w=.017,clear=None,push=None):
        r=s.r; b=np.array(b,'f4'); c=np.array(c,'f4'); V_=np.array(v,'f4'); q=(r[:,:3]+V_*tt/b*(.8+.4*r[:,3:4]))%1; P=c+(q-.5)*b; ax=np.tile(V_/np.linalg.norm(V_)*L,(s.n,1))*(.6+.8*r[:,4:5]); S=w*(.6+.9*r[:,5])
        if push is not None: # (centre, rayon) : la pluie est repoussee
            C,R=push; d=P-np.array(C,'f4'); d[:,1]*=.35; l=np.linalg.norm(d,axis=1)+1e-4; k=np.clip(R/l,0,None); m=l<R; P[m]=P[m]+(d/l[:,None]*(R-l)[:,None])[m]
        if clear is not None: S=np.where(np.linalg.norm(P-np.array(clear[0]),axis=1)<clear[1],0,S)
        s.PS=None; s.put(P,np.stack([S,S],1),ax); s.P=P; return P
    def clean(s,*a): pass
class Eclabous(Flakes):
    """petites gerbes quand la pluie touche le sol"""
    def sol(s,t,c,b,y=.06,sz=.10,per=.45,h=.9):
        r=s.r; ph=t/per+r[:,0]; k=np.floor(ph); u=ph-k; x=(r[:,1]+k*.618)%1; z=(r[:,2]+k*.755)%1; a=r[:,3]*2*pi; P=np.stack([c[0]+(x-.5)*b[0]+np.sin(a)*u*.7,y+h*4*u*(1-u)*(.4+.6*r[:,4]),c[2]+(z-.5)*b[2]+np.cos(a)*u*.7],1); s.PS=None; s.put(P,sz*(1-u)*(.5+r[:,5])); return P
    def clean(s,*a): pass
class Fils:
    """filaments de lumiere : n fils de m points"""
    def __init__(s,W,n,m,mat,k=5):
        s.n,s.m,s.k=n,m,k; F=[]
        for a in range(n):
            for i in range(m-1):
                for j in range(k): o=a*m*k; l=(j+1)%k; F.append([o+i*k+j,o+i*k+l,o+(i+1)*k+l,o+(i+1)*k+j])
        s.o=add(mesh_from(np.zeros((n*m*k,3)),F,None,'fils'),mat,None,W); s.o.visible_shadow=False; s.r=rnd(n,8,n+m)
    def put(s,P,R):
        """P (n,m,3), R (n,m)"""
        d=np.gradient(P,axis=1); d/=np.linalg.norm(d,axis=2,keepdims=True)+1e-6; a=np.cross(d,np.array([.31,.17,.93])); a/=np.linalg.norm(a,axis=2,keepdims=True)+1e-6; b=np.cross(d,a); th=np.arange(s.k)*2*pi/s.k; A=P[:,:,None]+(a[:,:,None]*np.cos(th)[None,None,:,None]+b[:,:,None]*np.sin(th)[None,None,:,None])*R[:,:,None,None]; s.o.data.vertices.foreach_set('co',A.astype('f4').ravel()); s.o.data.update(); s.o.hide_render=False
    def eclair(s,t,A,B,amp=1,r=.06,seed=0):
        """eclairs de A vers B (listes de n points), changent toutes les 2 images"""
        q=int(t*12+1e-3); R=np.random.RandomState(q*7+seed); u=np.linspace(0,1,s.m)[None,:,None]; A=np.asarray(A,'f4').reshape(-1,1,3); B=np.asarray(B,'f4').reshape(-1,1,3); N=R.randn(s.n,s.m,3); N=N+np.repeat(R.randn(s.n,s.m//3+1,3),3,1)[:,:s.m]*1.4; P=A*(1-u)+B*u+N*amp*np.sin(pi*u)**.6*.5; s.put(P,r*(.3+.9*(1-u[...,0]))*(R.rand(s.n,1)>.25))
    def spirale(s,t,C,R0,R1,H,sp=3,k=1,r=.08,tr=1.4,y0=0):
        """fils qui montent en spirale autour de C"""
        q=s.r; ph=(q[:,:1]+t*sp*.22*(.7+.6*q[:,1:2]))%1.35; u=ph-np.linspace(0,.30*tr,s.m)[None]; v=np.clip(u,0,1); a=q[:,2:3]*2*pi+v*(5+3*q[:,3:4])+t*1.2; Rr=mixf(R0,R1,v)*(.75+.5*q[:,4:5]); P=np.stack([C[0]+np.sin(a)*Rr,C[1]+y0+v*H,C[2]+np.cos(a)*Rr],2); w=np.sin(pi*np.clip(u,0,1))**.7*np.linspace(1,0,s.m)[None]**.7; w=w*(np.arange(s.n)%5<3)[:,None]; s.put(P,r*k*w)
def add_mat(col,k=1,name='add'):
    """lumiere additive avec valeur k"""
    s=new(name); return s
def halo(W,col,k,r):
    s=new('halo'); d=s.n('VectorMath',out=1,operation='LENGTH',i_0=s.obj()); a=s.ma('POWER',s.ss(d,1,0),2.2); s.k=s.n('Value',out=0); s.k.default_value=k; e=s.n('Emission',i_0=col,i_1=s.mul(a,s.k)); m=s.out(s.n('AddShader',i_0=s.n('BsdfTransparent'),i_1=e),False); m.cycles.emission_sampling='NONE'; o=add(disc_(48),m,None,W,r); o.visible_shadow=False; o.visible_diffuse=False; return o,s
def disc_(n=48): v=np.array([[0,0,0]]+[[sin(a),cos(a),0] for a in np.arange(n)*2*pi/n]); return mesh_from(v,np.array([[0,(i+1)%n+1,i+1] for i in range(n)]),None,'disc',False)
B_='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; B_=B_ if os.path.exists(B_) else '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
def img_np(name,im):
    a=np.asarray(im.convert('RGBA'),'f4')/255; b=bpy.data.images.new(name,im.width,im.height,alpha=True); b.pixels.foreach_set(a[::-1].ravel()); b.update(); b.pack(); return b
def enseigne(tx,col,vert=False,bg=(8,8,12)):
    F=ImageFont.truetype(B_,150)
    if vert: w,h=210,40+165*len(tx); im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); pts=[((w/2,100+165*i),c) for i,c in enumerate(tx)]
    else: l=int(F.getlength(tx)); w,h=l+110,230; im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); pts=[((w/2,h/2),tx)]
    for p,c in pts: d.text(p,c,font=F,fill=col,anchor='mm',stroke_width=5)
    d.rounded_rectangle([12,12,w-12,h-12],22,outline=col,width=7); g=im.filter(ImageFilter.GaussianBlur(16)); d2=ImageDraw.Draw(im)
    for p,c in pts: d2.text(p,c,font=F,fill=tuple(int(140+.46*q) for q in col),anchor='mm')
    a=np.asarray(im,'f4')+np.asarray(g,'f4')*.9; return Image.fromarray(np.clip(a,0,255).astype('u1')),w/h
def affiche():
    """ecran geant : le heros du moment"""
    n=(620,900); im=Image.new('RGB',n,(20,4,10)); d=ImageDraw.Draw(im)
    for i in range(60): a=i/60*2*pi; d.polygon([(310,400),(310+1200*cos(a),400+1200*sin(a)),(310+1200*cos(a+.05),400+1200*sin(a+.05))],fill=(150,16,26) if i%2 else (90,8,20))
    d.polygon([(130,900),(170,560),(250,500),(370,500),(450,560),(490,900)],fill=(10,6,14)); d.rounded_rectangle([225,290,395,500],40,fill=(10,6,14)); d.polygon([(205,330),(190,230),(250,270),(270,190),(320,260),(370,180),(380,265),(440,225),(415,340)],fill=(10,6,14)); d.polygon([(470,900),(540,300),(560,300),(500,900)],fill=(250,220,190)); [d.ellipse([x-13,385,x+13,400],fill=(255,240,200)) for x in(275,345)]
    F=lambda s:ImageFont.truetype(B_,s); d.text((310,90),'RANG S',font=F(128),fill=(255,235,200),anchor='mm',stroke_width=3); d.rectangle([0,770,620,900],fill=(230,190,120)); d.text((310,812),'NOS HÉROS',font=F(68),fill=(30,8,12),anchor='mm'); d.text((310,868),'VEILLENT SUR VALCENDRE',font=F(34),fill=(30,8,12),anchor='mm'); return im
def dessin():
    """le dessin d'enfant sur le frigo"""
    im=Image.new('RGB',(420,320),(244,238,222)); d=ImageDraw.Draw(im)
    def bon(x,y,k,c,h): d.ellipse([x-26*k,y-26*k,x+26*k,y+26*k],outline=(40,40,60),width=5); d.line([(x,y+26*k),(x,y+90*k)],fill=c,width=int(16*k)); [d.line([(x,y+90*k),(x+m*22*k,y+140*k)],fill=(40,40,60),width=6) for m in(-1,1)]; d.line([(x-40*k,y+60*k),(x+40*k,y+48*k)],fill=(40,40,60),width=6); [d.ellipse([x+m*9*k-3,y-6,x+m*9*k+3,y],fill=(30,30,40)) for m in(-1,1)]; d.arc([x-12*k,y-6*k,x+12*k,y+14*k],20,160,fill=(200,40,40),width=4); [d.line([(x-20*k+q*8*k,y-24*k),(x-24*k+q*9*k,y-44*k)],fill=h,width=6) for q in range(6)]
    bon(150,140,.95,(200,40,40),(30,30,40)); bon(270,120,1.15,(90,130,200),(130,70,30)); d.line([(186,185),(226,180)],fill=(40,40,60),width=6); d.polygon([(95,70),(108,100),(80,100)],fill=(250,200,60)); d.ellipse([330,20,390,80],fill=(250,200,60)); d.text((210,296),'MOI ET MAMAN',font=ImageFont.truetype(B_,34),fill=(200,40,60),anchor='mm'); return im
def ecran_mat(img,k=2,name='ecr'):
    """image lumineuse collee sur un plan x,y de -1 a 1"""
    s=new(name); x=s.xyz(s.obj()); uv=s.n('CombineXYZ',i_0=s.lin(x[0],-1,1),i_1=s.lin(x[1],-1,1)); t=s.n('TexImage',image=img,extension='EXTEND',i_Vector=uv); s.k=s.n('Value',out=0); s.k.default_value=k; s.tx=t.node; m=s.out(s.n('Emission',i_0=t,i_1=s.k)); m.cycles.emission_sampling='NONE'; return m,s
def papier_mat(img):
    s=new('papier'); x=s.xyz(s.obj()); uv=s.n('CombineXYZ',i_0=s.lin(x[0],-1,1),i_1=s.lin(x[1],-1,1)); t=s.n('TexImage',image=img,extension='EXTEND',i_Vector=uv); return s.out(s.bsdf(t,.8))
def quad(): return mesh_from(np.array([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]]),np.array([[0,1,2,3]]),None,'q',False)
def facade(cx=3.4,cy=4.4,lit=.42,k=1.0,name='facade'):
    """murs avec fenetres, coordonnees du monde (la face choisit x ou z)"""
    s=new(name); g=s.n('NewGeometry',out=0); nn=s.xyz(s.n('NewGeometry',out=1)); p=s.xyz(g); sx=s.ma('GREATER_THAN',s.ma('ABSOLUTE',nn[0]),.5); u=s.addm(s.mul(sx,p[1]),s.mul(s.ma('SUBTRACT',1,sx),p[0])); v=p[2]   # repere blender : z = hauteur
    a=s.n('Attribute',attribute_name='col'); at=s.n('Attribute',out=1,attribute_name='pbr'); U_=s.ma('DIVIDE',u,cx); V_=s.ma('DIVIDE',v,cy); fu=s.ma('FRACT',U_); fv=s.ma('FRACT',V_); cell=s.n('CombineXYZ',i_0=s.ma('FLOOR',U_),i_1=s.ma('FLOOR',V_),i_2=s.mul(sx,7)); w=s.n('TexWhiteNoise',out=None,i_Vector=cell); r=w.outputs[0]; r2=s.xyz(w.outputs[1])
    box_=lambda f,l,h:s.mul(s.ma('GREATER_THAN',f,l),s.ma('LESS_THAN',f,h)); win=s.mul(box_(fu,.16,.84),box_(fv,.22,.80)); cr=s.ma('LESS_THAN',s.ma('ABSOLUTE',s.addm(fu,-.5)),.02); win=s.mul(win,s.ma('SUBTRACT',1,cr)); up=s.ma('LESS_THAN',s.ma('ABSOLUTE',nn[2]),.5); win=s.mul(win,up); on=s.ma('LESS_THAN',r,lit); s.lum=s.n('Value',out=0); s.lum.default_value=k
    c=s.mix(s.ss(r2[1],.45,.6),(1,.55,.20),(.45,.72,1)); c=s.mix(s.ma('GREATER_THAN',r2[2],.88),c,(1,.22,.55)); e=s.mul(s.mul(win,on),s.mul(s.lum,s.mul(s.lin(fv,.2,.8,.6,1.3),s.lin(r2[0],0,1,.35,1.7)))); n=s.noise(g,.12,4); q=s.lin(n,.3,.7,.65,1.25); wall=s.mix(1,a,s.n('CombineColor',i_0=q,i_1=q,i_2=q),'MULTIPLY'); col=s.mix(win,wall,(.010,.014,.022)); m=s.out(s.bsdf(col,s.lin(win,0,1,.72,.12),0,None,c,e,spec=.45)); m.cycles.emission_sampling='NONE'; return m,s
def bitume():
    s=new('bitume'); g=s.n('NewGeometry',out=0); n=s.noise(g,.055,4,.6); f=s.noise(g,2.8,4); fl=s.ss(s.addm(n,s.mul(f,.08)),.47,.58); c=s.mix(fl,s.mix(s.lin(f,.3,.7),(.016,.017,.022),(.045,.046,.056)),(.006,.007,.010)); s.w=s.n('Value',out=0); s.w.default_value=1; r=s.lin(s.mul(fl,s.w),0,1,.34,.035); return s.out(s.bsdf(c,r,0,s.bump(s.mul(f,s.ma('SUBTRACT',1,fl)),.35,.12),spec=.6)),s
def beton(col=(.20,.20,.22),mou=1):
    s=new('beton'); g=s.n('NewGeometry',out=0); n=s.noise(g,.09,5,.6); f=s.noise(g,1.9,4); fl=s.mul(s.ss(n,.52,.60),mou); v=s.lin(f,.3,.7,.7,1.2); c=s.mix(1,s.mix(fl,col,tuple(x*.25 for x in col)),s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); return s.out(s.bsdf(c,s.lin(fl,0,1,.75,.06),0,s.bump(s.mul(f,s.ma('SUBTRACT',1,fl)),.4,.15),spec=.5))
class Monde:
    def __init__(w,res=(576,1024),spp=8):
        w.s=s=reset(); w.res=res; s.render.resolution_x,s.render.resolution_y=res; s.cycles.samples=spp; w.W=W=grp(None,None,'W'); W.rotation_quaternion=Y2Z.to_quaternion(); w.K=Kit(); w.sets={}; fog_group(); w.G={k:grp(None,W,k) for k in('rue','loin','toit','cuisine','hopital')}
        w.sky(); w.loin(); w.rue(); w.toit(); w.cuisine(); w.hopital()
        l=bpy.data.lights.new('soleil','SUN'); l.angle=.05; w.sun=l; w.suno=bpy.data.objects.new('soleil',l); s.collection.objects.link(w.suno); w.suno.parent=W; w.suno.rotation_mode='QUATERNION'; w.keys=[]
        for n in('cle','contre','appoint'): l2=bpy.data.lights.new(n,'AREA'); l2.shape='DISK'; o=bpy.data.objects.new(n,l2); s.collection.objects.link(o); o.parent=W; o.rotation_mode='QUATERNION'; w.keys.append((o,l2))
        cam=w.cam=bpy.data.cameras.new('c'); w.co=bpy.data.objects.new('c',cam); s.collection.objects.link(w.co); w.co.parent=W; w.co.rotation_mode='QUATERNION'; s.camera=w.co; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_end=6000; cam.clip_start=.3
        w.fx()
    # --- ciel, fracture, horizon
    def sky(w):
        wd=bpy.data.worlds.new('w'); w.s.world=wd; wd.use_nodes=True; s=NT(wd); d=s.scale(s.n('NewGeometry',out=4),(-1,-1,-1)); z=s.xyz(d)[2]; s.top=s.n('RGB'); s.hor=s.n('RGB'); s.amb=s.n('RGB'); s.cl=s.n('RGB'); s.fr=s.n('RGB'); c=s.mix(s.ss(z,-.02,.55),s.hor,s.top); n=s.noise(s.scale(d,(1,1,2.4)),2.2,6,.62); n2=s.noise(s.scale(d,(1,1,2.2)),6,4,.6); cm=s.mul(s.ss(s.addm(s.mul(n,.72),s.mul(n2,.28)),.42,.66),s.ss(z,.0,.15)); c=s.mix(s.mul(cm,.9),c,s.cl)
        pr=s.n('VectorMath',out=1,operation='DISTANCE',i_0=s.scale(d,(1,1,.45)),i_1=(-.05,-.95,.16)); gl=s.ma('POWER',s.ss(pr,.62,.0),2.0); c=s.mix(1,c,s.mix(1,s.fr,s.n('CombineColor',i_0=(q:=s.mul(gl,s.lin(cm,0,1,.55,1.5))),i_1=q,i_2=q),'MULTIPLY'),'ADD')
        lp=s.n('LightPath',out=0); o=s.t.nodes.new('ShaderNodeOutputWorld'); s.t.links.new(s.n('MixShader',i_0=lp,i_1=s.n('Background',i_0=s.amb,i_1=1),i_2=s.n('Background',i_0=c,i_1=1)),o.inputs[0]); w.sk=s; wd.cycles.sampling_method='NONE'
    def loin(w):
        G=w.G['loin']; R=random.Random(4); r=R.uniform; b=gbox(); L=[]
        def tour(x,z,sx,sz,h):
            c=R.choice([(.020,.022,.034),(.030,.026,.036),(.018,.024,.030)])+(5,); L.append((*b,mtx((x,h/2-40,z),s=(sx,h+80,sz)),c))
            if h>130: L.append((*b,mtx((x,h+h*.09,z),s=(sx*.6,h*.18,sz*.6)),c)); L.append((*gcyl(.3,.9,h*.22,5),mtx((x,h*1.18+h*.11,z)),(.02,.02,.03,5)))
        for i in range(150): 
            z=r(330,900); x=r(-1,1)*(60+z*.55); q=1-min(1,abs(x)/420)*.55; tour(x,z,r(22,46),r(22,46),r(50,150)*(1.25 if z<600 else 1.7)*q) if abs(x+30)>38 else None
        for i in range(60): z=r(-700,-260); x=r(-1,1)*400; tour(x,z,r(24,46),r(24,46),r(50,200))
        for sx in(-1,1):
            for i in range(26): tour(sx*r(120,420),r(-240,330),r(24,44),r(24,44),r(40,150))
        fm,w.fl_=facade(5.2,6.2,.34,1.5,'facade2'); w.sky_o=add(merged(L,'loin'),fm,None,G)
        # quartier general des chasseurs
        L=[(*b,mtx((96,150,520),s=(46,300,46)),(.03,.03,.045,5)),(*b,mtx((96,320,520),s=(30,60,30)),(.03,.03,.045,5)),(*gcyl(1,9,120,8),mtx((96,410,520)),(.05,.05,.07,5))]; add(merged(L,'qg'),fm,None,G); lm=glow((1,.12,.10),5,'qgl'); L=[(*b,mtx((96+m*23.4,150,496.5),s=(1.2,300,1.2)),(1,1,1,1)) for m in(-1,1)]+[(*gtube([(96+16*sin(a),250+16*cos(a),496) for a in np.linspace(0,2*pi,7)],1.3,5),mtx(),(1,1,1,1)),(*gtube([(96,266,496),(96,234,496)],1.3,5),mtx(),(1,1,1,1))]; add(merged(L,'qgl'),lm,None,G)
        # la Fracture : une dechirure verticale dans le ciel
        rs=np.random.RandomState(12); n=46; y=np.linspace(-700,1020,n); cx=-70+np.cumsum(rs.randn(n)*13)*.8+40*np.sin(y*.006); wd=(8+46*np.sin(pi*np.clip((y+120)/1200,0,1))**1.5)*(.55+.8*rs.rand(n)); v=[];F=[];C=[]
        def ruban(cx,y,wd,z):
            o=len(v); m=len(y)
            for a,q,h in zip(cx,y,wd):
                for u in(-1,-.45,0,.45,1): v.append((a+u*h,q+(rs.rand()-.5)*6*abs(u),z)); C.append((1-abs(u),)*3+(1,))
            F.extend([[o+i*5+j,o+i*5+j+1,o+(i+1)*5+j+1,o+(i+1)*5+j] for i in range(m-1) for j in range(4)])
        ruban(cx,y,wd,1100)
        for i in range(16):
            k=rs.randint(6,n-6); sg=rs.choice([-1,1]); m=9; l=rs.uniform(60,230); u=np.linspace(0,1,m); ruban(cx[k]+sg*u*l+np.cumsum(rs.randn(m))*6*u,y[k]+rs.uniform(-.5,1.1)*l*u+np.cumsum(rs.randn(m))*7*u,(1-u)*rs.uniform(5,14)+.3,1098)
        s=new('fracture'); a=s.n('Attribute',attribute_name='col'); q=s.xyz(a)[0]; g=s.n('NewGeometry',out=0); nz_=s.noise(g,.012,4); s.k=s.n('Value',out=0); s.k.default_value=1; c=s.mix(s.ss(q,.0,.55),(1,.015,.05),(1,.10,.22)); c=s.mix(s.ss(s.addm(q,s.mul(s.addm(nz_,-.5),1.2)),.55,1.0),c,(1,.72,.72)); w.frm=s; m=s.out(s.n('Emission',i_0=c,i_1=s.mul(s.k,s.lin(q,0,1,1.3,4.6))),False); m.cycles.emission_sampling='NONE'; w.frac=add(mesh_from(v,F,C,'fracture',False),m,None,G); w.frac.visible_shadow=False
        w.ha,w.has=halo(G,(1,.05,.10),.55,560); w.ha.location=(-70,430,1104); L=[]
        for i in range(46): k=rs.randint(4,n-3); sg=rs.choice([-1,1]); s_=rs.uniform(3,17)*(1 if rs.rand()>.2 else 1.8); vv,_,T=raw('rock%d'%(i%4)); L.append((vv,T,mtx((cx[k]+sg*(wd[k]+rs.uniform(8,110)),y[k]+rs.uniform(-20,20),1060+rs.uniform(-60,10)),tuple(rs.rand(3)*6),(s_,s_*rs.uniform(.6,1.4),s_)),(.030,.018,.026,5)))
        w.deb=add(merged(L,'debris'),w.K.toy,None,G)
    def panneau(w,G,img,k,p,ry,hx,hy,rx=0):
        m,s=ecran_mat(img,k); o=add(quad(),m,p,G,(hx,hy,1)); o.rotation_quaternion=XYZ(0,ry,0)@XYZ(rx,0,0); o['k']=k; w.neons.append((o,s,k)); return o
    def rue(w):
        G=w.G['rue']; K=w.K; b=gbox(); w.neons=[]; bm,w.bit=bitume(); add(mesh_from(np.array([[-260,0,-260],[260,0,-260],[260,0,420],[-260,0,420]]),np.array([[0,3,2,1]]),None,'sol',False),bm,None,G); tr=beton((.16,.16,.18)); L=[]
        for sx in(-1,1): L.append((*b,mtx((sx*21,.22,80),s=(18,.55,680)),(1,1,1,1))); L.append((*b,mtx((sx*12.2,.28,80),s=(.7,.60,680)),(1,1,1,1)))
        add(merged(L,'trot'),tr,None,G); L=[]
        for i in range(24): L.append((*b,mtx((0,.012,-120+i*18),s=(.55,.02,8)),(.55,.54,.50,1)))
        for i in range(8): L.append((*b,mtx((-9.2+i*2.6,.014,34),s=(1.4,.02,9)),(.60,.59,.56,1)))
        add(merged(L,'marques'),plain((.42,.42,.40),.5,0,.1,1.2,.5),None,G)
        fm,w.fa=facade(3.6,4.6,.40,1.25); R=random.Random(9); r=R.uniform; L=[]; D=[]; VT=[]
        SG=[('CAFÉ',(255,70,120),0),('NOUILLES',(255,140,40),0),('24H/24',(60,200,255),0),('PHARMACIE',(60,255,140),0),('KARAOKÉ',(190,80,255),1),('HÔTEL',(255,50,60),1),('ARCADE',(60,220,255),1),('BAR',(255,60,160),1),('LAVERIE',(90,170,255),0),('CLUB ZÉRO',(255,60,90),0)]
        SI=[(lambda q:(img_np('ens%d'%i,q[0]),q[1],v,len(t)))(enseigne(t,c,v)) for i,(t,c,v) in enumerate(SG)]; ho=[x for x in SI if not x[2]]; ve=[x for x in SI if x[2]]; ih=iv=0; w.cars=[]
        for sx in(-1,1):
            z=-120
            while z<300:
                l=r(24,34); h=r(46,120); x=sx*(30+r(20,30)/2); c=R.choice([(.055,.050,.062),(.080,.055,.050),(.045,.055,.070),(.070,.065,.060)])+(5,); X=sx*30; L.append((*b,mtx((sx*(30+12),h/2+13,z+l/2),s=(24,h,l-1.2)),c)); L.append((*b,mtx((sx*(30+12.4),6.5,z+l/2),s=(24,13,l-1.2)),(.030,.030,.036,3))); D.append((*b,mtx((X-sx*.2,13.2,z+l/2),s=(2.2,1.0,l-.6)),(.05,.05,.06,3)))
                # vitrine
                VT.append((np.array([[X-sx*.12,1.6,z+2.2],[X-sx*.12,1.6,z+l-7],[X-sx*.12,10.6,z+l-7],[X-sx*.12,10.6,z+2.2]]),np.array([[0,1,2,3]]),mtx(),R.choice([(1,.62,.30),(.55,.80,1),(1,.40,.55),(.75,1,.85),(1,.75,.45)])+(1,))); D.append((*b,mtx((X-sx*.25,5.6,z+l-4),s=(.4,9.4,3.8)),(.05,.035,.03,4)))
                for q in range(5): D.append((*b,mtx((X-sx*.22,6,z+2.2+(l-9.2)*q/4),s=(.35,9.6,.30)),(.025,.025,.03,3)))
                D.append((*b,mtx((X-sx*1.9,11.4,z+l/2-2.4),(0,0,sx*.28),(4.2,.25,l-8)),R.choice([(.30,.03,.04),(.05,.10,.20),(.04,.16,.10),(.25,.16,.04)])+(1,)))
                for q in range(R.randint(3,7)): yy=17+4.6*R.randint(0,int(h/5.5)); zz=z+r(3,l-3); D.append((*b,mtx((X-sx*.9,yy,zz),s=(1.7,2.0,2.8)),(.30,.30,.31,1))); D.append((*gcyl(.75,.75,.1,14),mtx((X-sx*1.78,yy,zz),(0,0,pi/2)),(.04,.04,.045,3)))
                D.append((*gcyl(.28,.28,h,7),mtx((X-sx*.4,h/2+13,z+l-1.6)),(.10,.09,.09,3)))
                im,ar,_,n=ho[ih%len(ho)]; ih+=1; hy=1.35; w.panneau(G,im,3.2,(X-sx*1.5,14.9,z+l/2-2),-sx*pi/2,hy*ar,hy)
                im,ar,_,n=ve[iv%len(ve)]; iv+=1; hy=1.9*n; [w.panneau(G,im,3.0,(X-sx*3.6,25+r(0,8)*0+hy*.35,z+l-.8+m*.32),0 if m>0 else pi,hy*ar,hy) for m in(-1,1)]; D.append((*b,mtx((X-sx*3.6,25+hy*.35,z+l-.8),s=(hy*ar*2+.3,hy*2+.3,.55)),(.02,.02,.025,3))); z+=l
        add(merged(L,'imm'),fm,None,G); add(merged(D,'det'),K.toy,None,G)
        s=new('vitrine'); g=s.n('NewGeometry',out=0); p=s.xyz(g); a=s.n('Attribute',attribute_name='col'); n=s.n('TexWhiteNoise',out=0,i_Vector=s.n('CombineXYZ',i_0=s.ma('FLOOR',s.mul(p[1],1.1)),i_1=s.ma('FLOOR',s.mul(p[2],.62)))); sh=s.ma('GREATER_THAN',s.ma('FRACT',s.mul(p[2],.62)),.10); hh=s.ss(p[2],10.5,2); q=s.mul(s.mul(s.lin(n,0,1,.25,1.2),s.lin(sh,0,1,.15,1)),s.lin(hh,0,1,1.35,.55)); w.vit=s; s.k=s.n('Value',out=0); s.k.default_value=1.5; m=s.out(s.n('Emission',i_0=a,i_1=s.mul(q,s.k))); m.cycles.emission_sampling='NONE'; add(merged(VT,'vitr'),m,None,G)
        # ecran geant + lampadaires + cables + voitures
        w.aff=w.panneau(G,img_np('affiche',affiche()),2.4,(19.5,42,118),pi+.36,10,14.5); add(merged([(*b,mtx((19.85,42,118.9),(0,.36,0),(21,30.2,1.2)),(.02,.02,.03,3))]),K.toy,None,G); L=[]; w.lamp=[]
        for i in range(7):
            sx=(-1)**i; x=sx*13.6; z=-40+i*26; L.append((*gtube([(x,0,z),(x,19,z),(x-sx*1.2,21,z),(x-sx*5.2,21.6,z)],[.34,.22,.20,.16],8),mtx(),(.05,.05,.06,3))); L.append((*b,mtx((x-sx*5.4,21.5,z),s=(3.0,.35,1.1)),(.06,.06,.07,3))); m=glow((.75,.88,1),14,'lampe'); add(merged([(*b,mtx((x-sx*5.4,21.28,z),s=(2.6,.12,.8)),(1,1,1,1))]),m,None,G); l=bpy.data.lights.new('rue','SPOT'); l.color=(.70,.84,1); l.spot_size=2.1; l.spot_blend=.9; l.shadow_soft_size=.8; o=bpy.data.objects.new('rue',l); bpy.context.scene.collection.objects.link(o); o.parent=G; o.location=(x-sx*5.4,21,z); o.rotation_mode='QUATERNION'; o.rotation_quaternion=look(V(0,1,0),V(0,0,.001)); w.lamp.append((l,m))
        for i in range(9): z=-30+i*24; y=34+6*sin(i*2.1); L.append((*gtube([(-29.8+59.6*u,y-7*sin(pi*u)+3*sin(i)*u,z+8*sin(i*3)*u) for u in np.linspace(0,1,15)],.07,4),mtx(),(.012,.012,.014,3)))
        # distributeur, poubelles, cartons
        L.append((*b,mtx((-26.2,4.6,18),s=(3.4,8.2,5)),(.50,.05,.07,4))); add(merged([(*b,mtx((-24.45,5.6,18),s=(.1,4.6,4.2)),(1,1,1,1))]),glow((.75,.92,1),2.6,'distri'),None,G)
        for x,z,k in((24.5,30,1),(25.4,33,.9),(-25,46,1),(25.6,-10,1.1)): L.append((*gcyl(1.4*k,1.2*k,3.8*k,14),mtx((x,2.4*k,z)),(.10,.12,.13,2))); L.append((*gcyl(1.55*k,1.55*k,.3,14),mtx((x,4.35*k,z)),(.16,.17,.18,2)))
        add(merged(L,'mobil'),K.toy,None,G)
        for i,(x,z,ry,c) in enumerate(((-7.4,64,0,(.16,.02,.03)),(7.6,20,pi,(.05,.07,.12)),(7.6,96,pi,(.16,.15,.15)),(-7.4,-34,0,(.03,.03,.035)))):
            def rc(V_,C,c=c): k=(abs(C[:,0]-.10)<.01)&(abs(C[:,2]-.12)<.01); C[k,:3]=c; return C
            g=grp((x,0,z),G); g.rotation_quaternion=XYZ(0,ry,0); add(part('voiture',rc,'v%d'%i),K.toy,None,g); w.cars.append((g,V(x,0,z),ry)); e=glow((1,.05,.03),3.0,'feux'); [add(mesh_from(np.array([[-.85,-.2,0],[-.85,.2,0],[.85,.2,0],[.85,-.2,0]]),np.array([[0,1,2,3]])),e,(m*2.75,3.15,-9.56),g) for m in(-1,1)]
    def toit(w):
        G=w.G['toit']; K=w.K; b=gbox(); add(merged([(*b,mtx((0,-20,8),s=(96,40,84)),(1,1,1,1)),(*b,mtx((0,1.4,49.5),s=(96,3.4,1.6)),(1,1,1,1)),(*b,mtx((-47,1.4,8),s=(1.6,3.4,84)),(1,1,1,1)),(*b,mtx((47,1.4,8),s=(1.6,3.4,84)),(1,1,1,1))]),beton((.22,.20,.21)),None,G); L=[]
        for i in range(13): L.append((*gcyl(.22,.22,17,8),mtx((-48+i*8,8.5,49.5)),(.20,.21,.22,2)))
        for y in(4,16.6): L.append((*gtube([(-48,y,49.5),(48,y,49.5)],.17,6),mtx(),(.20,.21,.22,2)))
        s=new('grillage'); g=s.n('NewGeometry',out=0); p=s.xyz(g); f=lambda q:s.ma('LESS_THAN',s.ma('ABSOLUTE',s.addm(s.ma('FRACT',s.mul(q,.62)),-.5)),.055); a=s.ma('MAXIMUM',f(s.addm(p[0],p[2])),f(s.ma('SUBTRACT',p[0],p[2]))); add(mesh_from(np.array([[-48,3,49.5],[48,3,49.5],[48,16.6,49.5],[-48,16.6,49.5]]),np.array([[0,3,2,1]])),s.out(s.n('MixShader',i_0=a,i_1=s.n('BsdfTransparent'),i_2=s.bsdf((.12,.13,.14),.4,.6))),None,G)
        # chateau d'eau, clims, cabane d'escalier, conduits
        L+=[(*gcyl(7,7,13,24),mtx((-31,19,30)),(.26,.13,.08,2)),(*gcyl(.2,7.6,3.4,24),mtx((-31,27.2,30)),(.18,.10,.07,2))]+[(*gtube([(-31+m*5,0,30+q*5),(-31+m*4.6,13,30+q*4.6)],.4,6),mtx(),(.12,.10,.10,2)) for m in(-1,1) for q in(-1,1)]; L+=[(*gcyl(7.08,7.08,.35,24),mtx((-31,y,30)),(.12,.07,.05,2)) for y in(14.5,19,23.5)]
        for x,z,k in((26,38,1),(35,37,1.2),(-40,8,1.1)): L.append((*b,mtx((x,2.6*k,z),s=(6*k,5.2*k,5*k)),(.32,.32,.33,1))); L.append((*gcyl(1.9*k,1.9*k,.2,18),mtx((x,2.8*k,z-2.55*k),(pi/2,0,0)),(.05,.05,.055,3)))
        L+=[(*b,mtx((36,8,10),s=(17,16,16)),(.24,.21,.20,5)),(*b,mtx((36,16.6,10),s=(19,1.2,18)),(.14,.13,.13,5)),(*b,mtx((27.4,5.2,10),s=(.3,10,6)),(.10,.20,.24,4))]+[(*gtube([(-44,1.2,42),(10,1.2,42)],.6,8),mtx(),(.18,.17,.17,2))]; add(merged(L,'toitd'),K.toy,None,G); add(merged([(*b,mtx((27.2,12,10),s=(.5,.8,2.2)),(1,1,1,1))]),glow((1,.70,.35),12,'porte'),None,G)
    def cuisine(w):
        G=w.G['cuisine']; K=w.K; b=gbox(); mur=plain((.46,.30,.19),.9,0,.2,.5,.25); sol=plain((.20,.10,.05),.45,0,.3,.5,.4,(5,1,.6)); A=[];f=lambda p,s_,c,r=(0,0,0):A.append((*b,mtx(p,r,s_),c)); WD=(.24,.12,.055,5); CR=(.62,.55,.44,1)
        # murs avec fenetre au fond (z=20), ouverte sur la ville
        M=[(*b,mtx((-14,11,20.5),s=(20,24,1)),(1,)*4),(*b,mtx((16,11,20.5),s=(16,24,1)),(1,)*4),(*b,mtx((2,3.4,20.5),s=(12,7,1)),(1,)*4),(*b,mtx((2,20.6,20.5),s=(12,5,1)),(1,)*4),(*b,mtx((-22,11,0),s=(1,24,44)),(1,)*4),(*b,mtx((22,11,0),s=(1,24,44)),(1,)*4),(*b,mtx((0,23,0),s=(46,1,44)),(1,)*4),(*b,mtx((0,11,-22.5),s=(46,24,1)),(1,)*4)]; add(merged(M,'murs'),mur,None,G); X_=[(*b,mtx((x,y,21.6),s=(sx,sy,1.2)),(.12,.075,.07,5)) for x,y,sx,sy in((-54,12,100,190),(58,12,100,190),(2,-42.6,12,100),(2,68,12,100))]; add(merged(X_,'ext'),facade(9,13,.30,1.1,'facade3')[0],None,G); f((-12,7.5,-21.8),(8,15,.4),(.16,.08,.045,5)); f((-12,7.5,-21.7),(9.2,16.2,.2),CR); f((-9.2,7.4,-21.4),(.4,.4,.5),GO); f((8,13,-21.8),(6,4.4,.3),WD); f((8,13,-21.7),(5.2,3.6,.3),(.60,.50,.36,1)); f((12,3.5,-19.5),(9,7,4),WD); add(merged([(*b,mtx((0,-.5,0),s=(46,1,44)),(1,)*4)]),sol,None,G)
        for x in(-4,2,8): f((x,12.5,20.1),(.45,11.4,.5),CR)
        for y in(6.9,12.4,18.1): f((2,y,20.1),(12.4,.45,.5),CR)
        f((2,6.7,19.2),(13.4,.5,2.4),WD); [f((-22+m,1,0),(.6,2,44),WD) for m in(.6,)]
        # plan de travail, meubles hauts, frigo, etagere
        f((-13,3.1,17.4),(17,6.2,5),(.20,.27,.27,5)); f((-13,6.4,17.2),(17.4,.5,5.6),WD); [f((-19.6+i*4.3,3.2,14.85),(3.8,5.2,.2),(.24,.32,.32,5)) for i in range(4)]; [f((-18.2+i*4.3,4.6,14.6),(.2,1.2,.2),GO) for i in range(4)]; f((-14,17,18),(14,6,3.6),(.20,.27,.27,5)); [f((-19+i*5,17,16.1),(4.4,5.2,.2),(.24,.32,.32,5)) for i in range(3)]
        f((15.5,8,16.8),(7,16,6),(.62,.60,.54,4)); f((15.5,11.2,13.75),(7.05,.16,.1),(.10,.10,.10,3)); [f((12.7,y,13.55),(.25,2.4,.3),(.6,.6,.6,2)) for y in(8.6,13.4)]
        f((-19.5,12,6),(4,.4,12),WD)
        for i in range(9): c=[(.42,.10,.06),(.50,.36,.12),(.12,.24,.20),(.52,.46,.36)][i%4]; A.append((*gcyl(.6,.6,1.5+.4*(i%3),12),mtx((-19.5,13+.2*(i%3),1+i*1.25)),c+(4,)))
        for x,k,c in((-9,1,(.55,.10,.07)),(-17,.8,(.10,.10,.11))): A.append((*gcyl(1.3*k,1.5*k,1.9*k,18),mtx((x,7.7,17)),c+(4,))); A.append((*gtube([(x+1.4*k,7.6,17),(x+2.3*k,8.6*1,17)],[.3*k,.16*k],8),mtx(),c+(4,)))
        # table et bols
        TX,TZ=1.5,3.5; f((TX,5.0,TZ),(15,.55,8.5),WD); [f((TX+m*6.4,2.4,TZ+q*3.2),(.8,4.8,.8),WD) for m in(-1,1) for q in(-1,1)]; w.bols=[]
        for x in(-2.6,5.2): A.append((*revol([(.0,5.3),(.7,5.3),(1.35,6.0),(1.55,6.7),(1.42,6.7),(1.2,6.1),(.0,5.75)],18),mtx((x,0,2.8)),(.24,.34,.46,4))); A.append((*gcyl(1.30,1.30,.06,18),mtx((x,6.42,2.8)),(.50,.22,.05,4))); w.bols.append((x,6.6,2.8))
        A.append((*revol([(0,5.28),(1.0,5.28),(1.5,7.2),(1.3,7.2),(0,7)],16),mtx((9.2,0,16.8)+(0,0,0) if 0 else (6,1.6,18.6)),(.46,.18,.08,5)))
        for i in range(16): a=i*2.4; l=1.5+.9*sin(i*3); A.append((*gtube([(6,8.6,18.6),(6+sin(a)*l*.5,8.8+l,18.6+cos(a)*l*.3),(6+sin(a)*l,8.6+l*.9,18.6+cos(a)*l*.6)],[.05,.14,.02],5),mtx(),(.06,.20,.07,1)))
        add(merged(A,'meubles'),K.toy,None,G)
        o=add(quad(),papier_mat(img_np('dessin',dessin())),(15.2,14.0,13.70),G,(1.9,1.45,1)); o.rotation_quaternion=XYZ(0,pi,.05)
        # suspension
        w.sus=grp((TX,21,2.5),G); add(merged([(*gcyl(.06,.06,5,6),mtx((0,-1.2,0)),(.02,.02,.02,3)),(*gcyl(.5,2.6,1.8,24),mtx((0,-4.4,0)),(.62,.16,.05,4))]),K.toy,None,w.sus); add(smooth(mesh_from(*(lambda v,T:(v*.75,T))(*gsph(14,10)))),glow((1,.62,.28),16,'ampoule'),(0,-5.1,0),w.sus); l=bpy.data.lights.new('sus','POINT'); l.color=(1,.60,.30); l.shadow_soft_size=1.2; l.energy=1.5e4; w.susL=bpy.data.objects.new('sus',l); bpy.context.scene.collection.objects.link(w.susL); w.susL.parent=w.sus; w.susL.location=(0,-6.1,0)
        s=new('vapeur'); v=s.obj(); n=s.noise(s.addm(0,0) if 0 else v,.9,4); s.off=n; w.sv=s; lw=s.n('LayerWeight',out=1,i_Blend=.5); a=s.mul(s.mul(s.ma('POWER',s.ma('SUBTRACT',1,lw),2),s.ss(n,.42,.68)),.30); m=s.out(s.n('MixShader',i_0=a,i_1=s.n('BsdfTransparent'),i_2=s.n('Emission',i_0=(1,.80,.60),i_1=.8)),False); m.cycles.emission_sampling='NONE'; vv,T=gsph(14,10); w.vap=[add(smooth(mesh_from(vv*np.array([.95,2.3,.95]),T)),m,(x,y+2.2,z),G) for x,y,z in w.bols]; [setattr(o,'visible_shadow',False) for o in w.vap]
    def hopital(w):
        G=w.G['hopital']; K=w.K; b=gbox(); A=[];f=lambda p,s_,c,r=(0,0,0):A.append((*b,mtx(p,r,s_),c)); mur=plain((.18,.26,.29),.8,0,.1,.5,.2); M=[(*b,mtx((-16,11,20.5),s=(16,24,1)),(1,)*4),(*b,mtx((17,11,20.5),s=(14,24,1)),(1,)*4),(*b,mtx((1,3.0,20.5),s=(18,6,1)),(1,)*4),(*b,mtx((1,21,20.5),s=(18,4,1)),(1,)*4),(*b,mtx((-24,11,0),s=(1,24,44)),(1,)*4),(*b,mtx((24,11,0),s=(1,24,44)),(1,)*4),(*b,mtx((0,23,0),s=(48,1,44)),(1,)*4)]; add(merged(M,'mursh'),mur,None,G); s=new('lino'); g=s.n('NewGeometry',out=0); n=s.noise(g,.3,3); add(merged([(*b,mtx((0,-.5,0),s=(48,1,44)),(1,)*4)]),s.out(s.bsdf(s.mix(s.lin(n,.3,.7),(.07,.10,.115),(.12,.16,.18)),.16,0,spec=.5)),None,G)
        for i in range(16): f((1,18.6-i*.80,19.4),(17.6,.10,.7),(.40,.44,.46,1),(.55,0,0))
        # lit : tete vers -x
        f((3,3.4,9),(17,.7,8.2),(.45,.48,.50,2)); f((3,4.4,9),(16.6,1.5,7.8),(.62,.66,.68,1)); [f((x,1.6,9+q*3.6),(.45,3.2,.45),(.40,.42,.44,2)) for x in(-4.6,10.6) for q in(-1,1)]; f((-5.9,6.4,9),(.5,5.4,8.2),(.45,.48,.50,2)); f((11.6,5.2,9),(.4,3.4,8.2),(.45,.48,.50,2)); [f((3,6.6,9+q*4.0),(9,.25,.25),(.5,.52,.54,2)) for q in(-1,)]
        # moniteur, perfusion
        f((-11.5,5,13),(4.6,10,4),(.35,.38,.40,1)); f((-11.5,12.6,13),(6.4,5.2,1.6),(.10,.11,.12,3)); A.append((*gtube([(8.6,0,14.6),(8.6,17.6,14.6),(7.2,17.9,14.6)],.14,8),mtx(),(.5,.52,.54,2))); A.append((*b,mtx((7.2,15.8,14.6),s=(1.8,3.2,.6)),(.55,.65,.68,4))); A.append((*gtube([(7.2,14.2,14.6),(6.9,10,13.6),(5.4,7.6,11.5),(4.2,6.6,10)],.055,5),mtx(),(.60,.66,.68,4)))
        # tabouret + vase
        A.append((*gcyl(2.1,2.1,.6,20),mtx((1.5,2.5,-1.2)),(.10,.12,.14,3))); A.append((*gcyl(.3,.3,2.4,10),mtx((1.5,1.2,-1.2)),(.45,.47,.5,2))); add(merged(A,'hop'),K.toy,None,G); w.ecg=bpy.data.images.new('ecg',384,256); w.ecm,w.ecs=ecran_mat(w.ecg,2.6,'ecg'); o=add(quad(),w.ecm,(-11.5,12.6,12.15),G,(2.95,2.3,1)); o.rotation_quaternion=XYZ(0,pi,0)
        # le drap
        nx,nz=60,34; X=np.linspace(-1,1,nx); Z=np.linspace(-1,1,nz); GX,GZ=np.meshgrid(X,Z); bod=np.exp(-(GZ/.42)**4)*(1.5+.35*np.exp(-((GX+.45)/.35)**2))-1.0*np.exp(-((GX-1)/.12)**2)*0; H=5.25+bod+.10*np.sin(GX*19+GZ*7)*np.sin(GZ*11)+.06*np.sin(GX*41+3*GZ)-np.clip(abs(GZ)-.88,0,1)*22; w.drapz=add(smooth(mesh_from(np.stack([4.2+GX*7.2,H,9+GZ*4.25],2).reshape(-1,3),grid(nx,nz)[:,::-1],None,'drap')),plain((.42,.52,.56),.9,0,.3,1.2,.18),None,G)
    def trace_ecg(w,t):
        if getattr(w,'ecg_t',None)==round(t,3): return
        w.ecg_t=round(t,3)
        im=Image.new('RGB',(768,512),(2,10,12)); d=ImageDraw.Draw(im); [d.line([(x,0),(x,512)],fill=(4,26,28)) for x in range(0,768,48)]; [d.line([(0,y),(768,y)],fill=(4,26,28)) for y in range(0,512,48)]
        def e(p): p=p%1; return 90*exp_(-((p-.30)/.018)**2)-34*exp_(-((p-.345)/.02)**2)-18*exp_(-((p-.26)/.016)**2)+16*exp_(-((p-.60)/.05)**2)+8*exp_(-((p-.14)/.03)**2)
        hd=(t*230)%768
        for a,b,c in((0,hd,1),(hd+46,768,.5)):
            pts=[(x,220-e((t-((hd-x)%768)/230)/1.6)*1.35) for x in np.arange(a,b,3)]
            if len(pts)>1: d.line(pts,fill=tuple(int(q*c) for q in(80,255,170)),width=7,joint='curve')
        F=lambda s_:ImageFont.truetype(B_,s_); d.text((40,430),'38',font=F(110),fill=(80,255,170),anchor='lm'); d.text((420,430),'81/52',font=F(70),fill=(90,190,255),anchor='lm'); a=np.asarray(im.resize((384,256),Image.LANCZOS),'f4')/255; b=bpy.data.images.new('ecg',384,256); b.pixels.foreach_set(np.concatenate([a,np.ones((256,384,1),'f4')],2)[::-1].ravel()); b.update(); w.ecs.tx.image=b; bpy.data.images.remove(w.ecg); w.ecg=b
    # --- effets
    def fx(w):
        W=w.W; rm=glow((.62,.74,1),.55,'pluie'); w.pl=Pluie(W,1500,rm,1,0); w.pl2=Pluie(W,420,rm,2,0); w.pm=rm; w.ec=Eclabous(W,420,glow((.60,.72,.95),.55,'eclab'),3,0); w.braise=glow((1,.22,.06),12,'braise'); w.et=Flakes(W,420,w.braise,4); w.et2=Flakes(W,420,w.braise,5); w.pou=Flakes(W,420,glow((.30,.32,.42),.6,'poudre',True),6); w.gouttes=Flakes(W,700,plain((.35,.45,.62),.05,0,0,1,0,spec=.9),7); w.gmat=glow((.55,.68,1),1.0,'goutte'); w.gouttes.o.data.materials[0]=w.gmat
        w.viol=glow((.55,.16,1),11,'violet'); w.fv=Fils(W,16,14,w.viol); w.fr=Fils(W,60,22,w.braise); w.fr2=Fils(W,16,14,w.braise); w.blanc=glow((1,.86,.70),14,'blanc'); w.fb=Fils(W,10,14,w.blanc)
        # onde + anneaux
        a=np.linspace(0,2*pi,97); v=np.array([[sin(q),y,cos(q)] for y in(0,1) for q in a]); wm=new('onde'); y=wm.xyz(wm.obj())[1]; n=wm.noise(wm.scale(wm.obj(),(6,.5,6)),2.0,3); al=wm.mul(wm.ma('POWER',wm.ma('SUBTRACT',1,y),2.2),wm.lin(n,.35,.65,.25,1.3)); wm.k=wm.n('Value',out=0); wm.c=wm.n('RGB'); wm.out(wm.n('MixShader',i_0=wm.ma('MINIMUM',wm.mul(al,wm.k),1),i_1=wm.n('BsdfTransparent'),i_2=wm.n('Emission',i_0=wm.c,i_1=wm.mul(wm.k,3.2))),False); wm.m.cycles.emission_sampling='NONE'; w.om=wm; w.onde_=add(mesh_from(v,[[i,i+1,i+98,i+97] for i in range(96)]),wm.m,None,W); w.onde_.visible_shadow=False
        # pilier de lumiere
        s=new('pilier'); y=s.xyz(s.obj())[1]; n=s.noise(s.scale(s.obj(),(3,.25,3)),1.5,4); s.tt=s.n('Value',out=0); lw=s.n('LayerWeight',out=1,i_Blend=.5); a=s.mul(s.mul(s.ma('POWER',s.ma('SUBTRACT',1,lw),1.5),s.lin(n,.35,.65,.25,1.4)),s.ma('POWER',s.ma('SUBTRACT',1,y),1.3)); s.k=s.n('Value',out=0); s.c=s.n('RGB'); s.c.default_value=(1,.10,.04,1); e=s.n('Emission',i_0=s.c,i_1=s.mul(a,s.mul(s.k,5))); s.out(s.n('AddShader',i_0=s.n('BsdfTransparent'),i_1=e),False); s.m.cycles.emission_sampling='NONE'; w.pi=s; w.pil=add(smooth(mesh_from(v,[[i,i+1,i+98,i+97] for i in range(96)])),s.m,None,W); w.pil.visible_shadow=False
        # fissures lumineuses au sol
        rs=np.random.RandomState(5); vv=[];F=[]
        def br(p,a,l,wd,dep=0):
            m=8; o=len(vv)
            for i in range(m+1):
                u=i/m; h=wd*(1-u)**.8; q=(p[0]+sin(a)*l*u,p[1]+cos(a)*l*u); vv.extend([(q[0]+cos(a)*h,.05,q[1]-sin(a)*h),(q[0]-cos(a)*h,.05,q[1]+sin(a)*h)]); a+=rs.randn()*.16
                if i in(3,5) and dep<2: br(q,a+rs.choice([-1,1])*rs.uniform(.5,.9),l*.45,wd*.55,dep+1); 
            idx.append((o,m))
        idx=[]
        # (les branches recursives ecrivent au milieu : on stocke chaque tronc a part)
        T=[]
        def tronc(p,a,l,wd,dep=0):
            m=8; P=[]; kids=[]
            for i in range(m+1):
                u=i/m; h=wd*(1-u)**.8+.01; q=(p[0],p[1]); P+= [(q[0]+cos(a)*h,.05,q[1]-sin(a)*h),(q[0]-cos(a)*h,.05,q[1]+sin(a)*h)]; p=(p[0]+sin(a)*l/m,p[1]+cos(a)*l/m); a+=rs.randn()*.20
                if i in(2,4,6) and dep<2: kids.append((q,a+rs.choice([-1,1])*rs.uniform(.4,.9),l*.45,wd*.5,dep+1))
            T.append(P); [tronc(*k) for k in kids]
        for i in range(11): tronc((0,0),i/11*2*pi+rs.rand()*.4,rs.uniform(12,22),.34)
        for P in T: o=len(vv); vv.extend(P); F.extend([[o+2*i,o+2*i+1,o+2*i+3,o+2*i+2] for i in range(8)])
        s=new('fiss'); d=s.n('VectorMath',out=1,operation='LENGTH',i_0=s.obj()); s.R=s.n('Value',out=0); s.k=s.n('Value',out=0); s.c=s.n('RGB'); s.c.default_value=(1,.13,.04,1); s.out(s.n('MixShader',i_0=s.ma('LESS_THAN',d,s.R),i_1=s.n('BsdfTransparent'),i_2=s.n('Emission',i_0=s.c,i_1=s.mul(s.k,s.lin(d,0,20,16,4)))),False); s.m.cycles.emission_sampling='NONE'; w.fi=s; w.fis=add(mesh_from(vv,F),s.m,None,W); w.fis.visible_shadow=False
        # bulle de gravite
        s=new('bulle'); lw=s.n('LayerWeight',out=1,i_Blend=.35); n=s.noise(s.obj(),2.2,4); s.k=s.n('Value',out=0); e=s.mul(s.mul(s.ma('POWER',lw,2.2),s.lin(n,.35,.65,.2,1.5)),s.mul(s.k,2.6)); s.out(s.n('AddShader',i_0=s.n('BsdfTransparent',i_0=(.86,.80,.95)),i_1=s.n('Emission',i_0=(.42,.10,1),i_1=e)),False); s.m.cycles.emission_sampling='NONE'; w.bu=s; w.bul=add(smooth(mesh_from(*gsph(40,28))),s.m,None,W); w.bul.visible_shadow=False
        w.cail=[]; 
        for i in range(26): o=add(geo('rock%d'%(i%4)),plain((.10,.10,.12),.7) if i==0 else w.cail[0].data.materials[0],None,W); w.cail.append(o)
        w.parti=[w.pl.o,w.pl2.o,w.ec.o,w.et.o,w.et2.o,w.pou.o,w.gouttes.o,w.fv.o,w.fr.o,w.fr2.o,w.fb.o,w.onde_,w.pil,w.fis,w.bul]+w.cail
    def onde(w,u,c,col=(1,.2,.08),v=60,h=5,life=1.2,k=1.3):
        if 0<u<life: R=2+v*(1-math.exp(-u*2.2)); w.onde_.hide_render=False; w.onde_.location=c; w.onde_.scale=(R,h*(1-.5*u/life),R); w.om.k.default_value=k*(1-u/life)**1.4; w.om.c.default_value=(*col,1)
    def pilier(w,c,r,h,k,col=(1,.10,.04)): 
        if k>.01: w.pil.hide_render=False; w.pil.location=c; w.pil.scale=(r,h,r); w.pi.k.default_value=k; w.pi.c.default_value=(*col,1)
    def fissures(w,c,R,k,col=(1,.13,.04),s=1): 
        if k>.01: w.fis.hide_render=False; w.fis.location=c; w.fis.scale=(s,1,s); w.fi.R.default_value=R; w.fi.k.default_value=k; w.fi.c.default_value=(*col,1)
    def bulle(w,c,r,k): 
        if k>.01: w.bul.hide_render=False; w.bul.location=c; w.bul.scale=(r,)*3; w.bu.k.default_value=k
    def cailloux(w,t,c,b,y,sz=.35,n=26):
        """cailloux qui flottent ; y = hauteur moyenne (fonction de la gravite)"""
        for i,o in enumerate(w.cail[:n]): q=np.random.RandomState(i+3).rand(8); o.hide_render=False; s=sz*(.35+1.3*q[3]**2); o.scale=(s,s*(.6+.6*q[4]),s); o.location=(c[0]+(q[0]-.5)*b[0],max(s*.5,y*(.25+1.5*q[1])+.25*sin(t*1.4+i)),c[2]+(q[2]-.5)*b[2]); o.rotation_quaternion=XYZ(q[5]*6+t*(q[6]-.5)*1.6*min(1,y),q[7]*6+t*.7*min(1,y),i)
    MOODS=dict(
     nuit=dict(top=(.012,.010,.050),hor=(.040,.018,.085),cl=(.030,.018,.062),amb=(.042,.040,.100),fr=(.12,.006,.022),sun=(.55,.60,1),se=.5,sd=(-.5,1,.9),fog=(.030,.020,.075),fd=.0030,neon=1,fk=1),
     soir=dict(top=(.060,.040,.150),hor=(1.05,.34,.10),cl=(.62,.17,.16),amb=(.17,.105,.160),fr=(.55,.03,.05),sun=(1,.50,.20),se=4.2,sd=(.55,.34,1.0),fog=(.55,.20,.13),fd=.0011,neon=.7,fk=.8),
     maison=dict(top=(.012,.010,.050),hor=(.05,.02,.09),cl=(.035,.02,.07),amb=(.075,.045,.045),fr=(.16,.008,.03),sun=(.5,.6,1),se=.0,sd=(-.5,1,.9),fog=(.05,.03,.05),fd=.0010,neon=1,fk=.8),
     attaque=dict(top=(.006,.005,.026),hor=(.034,.012,.070),cl=(.022,.010,.045),amb=(.030,.026,.070),fr=(.14,.006,.03),sun=(.50,.45,1),se=.5,sd=(-.4,1,1.0),fog=(.026,.013,.060),fd=.0048,neon=.75,fk=1),
     rage=dict(top=(.012,.002,.004),hor=(.10,.007,.005),cl=(.05,.004,.004),amb=(.050,.014,.018),fr=(.45,.012,.008),sun=(1,.25,.12),se=.7,sd=(-.4,.8,1.0),fog=(.050,.005,.006),fd=.0050,neon=.35,fk=1.8),
     hopital=dict(top=(.008,.010,.030),hor=(.06,.03,.08),cl=(.04,.03,.07),amb=(.022,.040,.050),fr=(.40,.02,.06),sun=(.5,.7,1),se=0,sd=(-.4,.8,1),fog=(.015,.03,.04),fd=.0010,neon=.8,fk=.8),
     vide=dict(top=(.002,.001,.002),hor=(.030,.003,.004),cl=(.020,.002,.003),amb=(.018,.006,.008),fr=(.0,.0,.0),sun=(1,.25,.12),se=0,sd=(-.4,.8,1),fog=(.02,.002,.003),fd=.004,neon=0,fk=0))
    def mood(w,a,b=None,x=0):
        A=w.MOODS[a]; B=w.MOODS[b or a]; f=lambda k:tuple(mixf(p,q,x) for p,q in zip(A[k],B[k])) if hasattr(A[k],'__len__') else mixf(A[k],B[k],x); s=w.sk
        for n,k in((s.top,'top'),(s.hor,'hor'),(s.cl,'cl'),(s.amb,'amb'),(s.fr,'fr')): n.default_value=(*f(k),1)
        w.sun.color=f('sun'); w.sun.energy=f('se'); w.suno.hide_render=f('se')<=.001; FOG['col'].default_value=(*f('fog'),1); FOG['den'].default_value=-f('fd'); FOG['h'].default_value=-.004; w.sundir(f('sd')); w.neon(f('neon')); w.frm.k.default_value=f('fk'); w.has.k.default_value=.55*f('fk')
    def neon(w,k):
        for o,s,q in w.neons: s.k.default_value=q*k
        w.fa.lum.default_value=1.25*k; w.fl_.lum.default_value=1.5*k; w.vit.k.default_value=1.5*k
        for l,m in w.lamp: l.energy=2.2e4*k; setglow(m,None,14*k)
    def decor(w,*noms):
        for k,g in w.G.items(): 
            v=k in noms
            for o in g.children_recursive: o.hide_render=not v
        w.G['loin'].location=(0,-70,0) if 'toit' in noms else (0,-46,-20) if ('cuisine' in noms or 'hopital' in noms) else (0,0,0)
    def lumieres(w):
        for o,l in w.keys: o.hide_render=True
    def lum(w,i,p,t,e,col=(1,.8,.6),size=6):
        o,l=w.keys[i]; o.location=p; o.rotation_quaternion=look(V(p),V(t)); l.energy=e*100; l.color=col; l.size=size; o.hide_render=e<=0
    def sundir(w,d): w.suno.rotation_quaternion=look(V(d),V(0,0,0))

    def camera(w,p,t,fov=35,roll=0,fd=None,blur=0):
        p=V(p); t=V(t); w.co.location=p; w.co.rotation_quaternion=look(p,t)@XYZ(0,0,roll); w.cam.angle_y=math.radians(fov); w.cam.dof.use_dof=blur>0
        if blur>0: w.cam.dof.focus_distance=fd or (t-p).length; f=w.cam.lens/1000; w.cam.dof.aperture_fstop=max(.0001,f/(2*blur))
    def camAt(w,an,s,dist,yaw,pitch,fov,blur=0,roll=0,fd=None):
        """place le point an sur (x,y) de l'image (0-1) ; yaw 0 = regarde +z"""
        t=math.tan(math.radians(fov)/2); f=V(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch)); r=f.cross(V(0,1,0)).normalized(); u=r.cross(f); p=V(an)-f*dist-r*((s[0]-.5)*2*t*.5625*dist)-u*((.5-s[1])*2*t*dist); w.camera(p,p+f*50,fov,roll,fd or dist,blur); return p