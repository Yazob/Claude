# squelette du skill (IK deux os, mains, marche) porte en Python + personnages
from mats import *
from core import _c
from PIL import Image, ImageDraw
import random
sin,cos,pi=math.sin,math.cos,math.pi
mixf=lambda a,b,t:a+(b-a)*t; cl=lambda x:min(1,max(0,x))
def ss(a,b,x): x=cl((x-a)/(b-a)); return x*x*(3-2*x)
eo=lambda x:1-(1-cl(x))**3
def io(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
nz=lambda t,s=0:.5*sin(t*1.7+s*5.1)+.3*sin(t*2.9+s*2.3+1)+.2*sin(t*4.7+s*7.7+2)
def key(t,K):
    if t<=K[0][0]: return K[0][1]
    for i in range(1,len(K)):
        if t<K[i][0]:
            a=K[i-1]; b=K[i]; x=(t-a[0])/(b[0]-a[0]); e=b[2] if len(b)>2 else 's'; x=1-(1-x)**3 if e=='o' else x**3 if e=='i' else x if e=='l' else x*x*(3-2*x)
            return tuple(mixf(p,q,x) for p,q in zip(a[1],b[1])) if hasattr(a[1],'__len__') else mixf(a[1],b[1],x)
    return K[-1][1]
V=lambda *a:Vector(a[0]) if len(a)==1 else Vector(a)
XYZ=lambda x,y,z:Euler((x,y,z),'ZYX').to_quaternion()   # ordre three.js 'XYZ'
YXZ=lambda x,y,z:Euler((x,y,z),'ZXY').to_quaternion()   # ordre three.js 'YXZ'
def basis(x,y,z): return Matrix((x,y,z)).transposed()
def frame(d,f): z=d.cross(f).normalized(); return basis(d,z.cross(d),z)
def limb(sh,el,S,T,pole,u0,v0,f0):
    l1,l2=u0.length,v0.length; d=T-S; L=d.length; n=d/(L or 1); L=min((l1+l2)*.9995,max(L,abs(l1-l2)+.06)); a=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-a*a)); p=(pole-n*pole.dot(n)).normalized()
    E=n*a+p*h; d1=E.normalized(); d2=(n*L-E).normalized(); f=-p; f=(f-d1*f.dot(d1)).normalized(); a1=u0.normalized(); g0=(f0-a1*f0.dot(a1)).normalized()
    qs=(frame(d1,f)@frame(a1,g0).inverted()).to_quaternion(); sh.rotation_quaternion=qs; e2=d2.copy(); e2.rotate(qs.inverted()); qe=v0.normalized().rotation_difference(e2); el.rotation_quaternion=qe; return qs@qe
def handQ(f,p): F=f.normalized(); P=(p-F*p.dot(F)).normalized(); return basis(-F.cross(P),-F,P).to_quaternion()
class Arm:
    def ik(a,T,pole=(.55,-.1,-1),f=(0,-1,0),p=(-1,0,0),h=None):
        S=a.S+V(0,a.lift,0); a.sh.location=S; q=limb(a.sh,a.el,S,V(T),V(pole),a.u0,a.v0,V(0,0,1)); w=handQ(V(f),V(p)); a.wr.rotation_quaternion=q.inverted()@w@a.qh.inverted()
        if h: a.set(h)
class Leg: pass
HANDS='relax fist open point cup'.split()
class Char:
    def __init__(H,W,skinm,up,fo,bootm,pants,sx=2.6,hs=1.16,ls=1,boot='nBoot',toy=None,mk=None,skc=(.55,.355,.25)):
        H.root=grp(None,W,'root'); H.hips=grp((0,5.45,0),H.root); H.torso=grp(None,H.hips); H.neck=grp((0,5.42,0),H.torso); H.head=grp(None,H.neck); H.arm=[]; H.leg=[]; H.soft=[]
        H.t=0
        add(cylm(.86,.92,1.5,24),skinm,(0,.05,0),H.neck)
        for s in(-1,1):
            a=Arm(); a.side=grp(None,H.torso); a.side.scale=(s,1,1); a.S=V(sx,4.05,0); a.lift=0; a.sh=grp(a.S,a.side); add(up,toy,None,a.sh); a.u0=V(.4,-1.95,0); a.v0=V(-.05,-1.8,0); a.el=grp(a.u0,a.sh); add(fo,toy,None,a.el); a.wr=grp(a.v0,a.el)
            a.hs={k:add(geo('hand_'+k),skinm,None,a.wr,hs) for k in HANDS}; a.qh=XYZ(0,-pi/2,0)
            for o in a.hs.values(): o.rotation_quaternion=a.qh
            def st(n,a=a):
                a.cur=n
                for k,o in a.hs.items(): o.hide_render=k!=n
            a.set=st; st('relax'); H.arm.append(a)
            l=Leg(); l.s=s; l.side=grp(None,H.hips); l.side.scale=(s,1,1); l.S=V(1.03,0,0); l.hip=grp(l.S,l.side); add(geo('thigh2'),pants,None,l.hip,ls); l.u0=V(.02,-2.4,0); l.v0=V(0,-1.83,0); l.knee=grp(l.u0,l.hip); add(geo('shin'),pants,None,l.knee,ls); l.ank=grp(l.v0,l.knee); add(bootm,toy,None,l.ank); H.leg.append(l)
    def legik(H,i,T,x=0,y=.12,z=0):
        l=H.leg[i]; qh=H.hips.rotation_quaternion.copy(); p=V(T)-H.hips.location; p.rotate(qh.inverted()); p.x*=l.s; q=limb(l.hip,l.knee,l.S,p,V(.14,0,1),l.u0,l.v0,V(0,0,-1))
        if l.s<0: qh.y*=-1; qh.z*=-1
        l.ank.rotation_quaternion=(qh@q).inverted()@YXZ(x,y,z)
    def headPose(H,rx,ry,rz): H.head.rotation_quaternion=YXZ(rx,ry,rz); b=max(0,rx); H.head.location=(sin(ry)*b*.95,b*.5+max(0,-rx)*.1,cos(ry)*b*1.15)
    def stand(H,t,k=1,x=0,y=0,z=0,yaw=0,lean=0,tw=0,tz=0,hx=0,hz=0,feet=((-1.03,1.22,0),(1.03,1.22,0)),ft=(0,0)):
        n=lambda f,s:k*nz(t*f,s); H.t=t
        H.hips.location=(x+.2*n(.5,1),5.45-.05-.06*abs(n(.5,1))-.025*k*sin(t*2)+y,z+.05*n(.43,5)); H.hips.rotation_quaternion=XYZ(hx,yaw+.03*n(.37,2),-.022*n(.5,1)+hz); H.torso.rotation_quaternion=XYZ(lean+.018*k*sin(t*2+.6),tw+.05*n(.45,3),tz+.035*n(.5,1)); H.headPose(0,0,0)
        for a in H.arm: a.lift=.05*k*sin(t*2+.3)
        for i in(0,1): H.legik(i,feet[i],ft[i])
    AMP=.56
    def walk(H,ph,k=1,t=0):
        H.t=t; AMP=H.AMP; hA=lambda a:-AMP*sin(a)-.03; kA=lambda a:.07+1.12*max(0,cos(a+.3))**1.25+.13*max(0,cos(a-pi*.72))**4
        tA=lambda a:key((((a-pi/2)/(2*pi))%1+1)%1,[(0,-.3),(.08,0),(.32,0),(.5,.62),(.62,.55),(.8,.02),(.93,-.3),(1,-.3)]); lo=9
        for i,l in enumerate(H.leg):
            a=ph+(pi if i else 0); h,q,tt=hA(a),kA(a),tA(a); l.hip.rotation_quaternion=XYZ(h,0,.02); l.knee.rotation_quaternion=XYZ(q,0,-.02); l.ank.rotation_quaternion=XYZ(tt-h-q,.1,0); y=-2.4*cos(h)-1.83*cos(h+q); lo=min(lo,y+min(-1.22*cos(tt)-2.05*sin(tt),-1.22*cos(tt)+.95*sin(tt)))
        H.hips.location=(.26*cos(ph)*k,-lo,0); H.hips.rotation_quaternion=XYZ(.03,.11*sin(ph)*k,.055*cos(ph)*k); H.torso.rotation_quaternion=XYZ(.035+.03*cos(ph*2+.6),-.22*sin(ph)*k,-.08*cos(ph)*k); H.headPose(-.02+.025*cos(ph*2+1.2),.12*sin(ph)*k,.045*cos(ph)*k)
        for i,a in enumerate(H.arm): a.lift=.09*cos(ph*2+.5)
    def walkZ(H,ph):
        AMP=H.AMP; hA=lambda a:-AMP*sin(a)-.03; kA=lambda a:.07+1.12*max(0,cos(a+.3))**1.25+.13*max(0,cos(a-pi*.72))**4; zr=lambda a:-(2.4*sin(hA(a))+1.83*sin(hA(a)+kA(a))); DS=zr(pi/2)-zr(pi*1.5); n=math.floor((ph-pi/2)/pi); a=ph-n*pi; return n*DS+zr(pi/2)-zr(a)
    def armW(H,i,p,f,pm,h='relax',pole=None):
        bpy.context.view_layer.update(); iv=H.torso.matrix_world.inverted()@Y2Z; m=1 if i else -1; q=iv@V(p); r=iv.to_3x3()
        d=lambda w:(lambda e:(e.x*m,e.y,e.z))((r@V(w)).normalized()); H.arm[i].ik((q.x*m,q.y,q.z),pole=d(pole) if pole else (.7,-.2,-.8),f=d(f),p=d(pm),h=h)
    def grip(H,ob,i,p,d,P=(-1,0,-.15),z=(0,0,1),pole=(.9,-.3,-.6),hs=1.16,s=None):
        """la main i serre un manche : p = point de prise, d = direction du manche (repere torse)"""
        m=1 if i else -1; D=V(d[0]*m,d[1],d[2]).normalized(); pn=V(P[0]*m,P[1],P[2]); pn=(pn-D*pn.dot(D)).normalized(); f=D.cross(pn)*(s if s is not None else (-1 if d[1]<0 else 1)*m); q=handQ(f,pn); w=V(0,-.92,.46)*1.10; w.rotate(q); H.arm[i].ik(V(p[0]*m,p[1],p[2])-w,pole=pole,f=f,p=pn,h='fist')
        ob.location=p; y=V(d).normalized(); zz=V(z); zz=(zz-y*zz.dot(y)).normalized(); ob.rotation_quaternion=basis(y.cross(zz),y,zz).to_quaternion()
_cy={}
def cylm(r0,r1,h,n=24,cap=True):
    k=(r0,r1,h,n)
    if k not in _cy:
        a=np.arange(n)*2*pi/n; P=[[r0*sin(x),h/2,r0*cos(x)] for x in a]+[[r1*sin(x),-h/2,r1*cos(x)] for x in a]+[[0,h/2,0],[0,-h/2,0]]; T=[]
        for i in range(n):
            j=(i+1)%n; T+=[[i,n+i,n+j],[i,n+j,j],[2*n,i,j],[2*n+1,n+j,n+i]]
        m=mesh_from(P,T,None,'cyl',False); 
        fl=np.zeros(len(T),bool); fl[0::4]=fl[1::4]=True; m.polygons.foreach_set('use_smooth',fl); _cy[k]=m
    return _cy[k]
def rec(mp):
    """remplace les couleurs d'une forme : liste (test sur rgb,kind)->couleur"""
    def f(V_,C): return mp(V_,C.copy())
    return f
def part(name,recol=None,key=''):
    k=(name,'p'+key)
    if k not in _c:
        V_,C,T=raw(name); C=recol(V_,C) if recol else C; m=mesh_from(V_,T,C,name+key); a=m.attributes.new('pbr','FLOAT_COLOR','POINT'); a.data.foreach_set('color',pbr(C).ravel()); _c[k]=m
    return _c[k]
# ---------- visages dessines
SZ=512
class Face:
    def __init__(s,name,style): s.img=bpy.data.images.new(name,SZ,SZ,alpha=True); s.img.colorspace_settings.name='sRGB'; s.st=style; s.last=None
    def draw(s,**o):
        p=dict(eye=1,look=(0,0),brow=0,slant=0,mouth=0,smile=0,pupil=1,wide=1,iris=None,tear=0); p.update(o); k=tuple((a,tuple(np.round(b,2)) if hasattr(b,'__len__') else (round(b,2) if b is not None else 0)) for a,b in sorted(p.items()))
        if k==s.last: return
        s.last=k; Q=2; n=SZ*Q; im=Image.new('RGBA',(n,n),(0,0,0,0)); s.st(im,p,n)
        im=im.resize((SZ,SZ),Image.LANCZOS); a=np.asarray(im,'f4')/255; s.push(a[::-1].ravel())
def _push(s,px):
    # une nouvelle image a chaque changement : sinon Cycles garde l'expression de l'image d'avant
    if not hasattr(s,'nodes'): s.nodes=[n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image==s.img]
    b=bpy.data.images.new(s.img.name.split('.')[0],SZ,SZ,alpha=True); b.colorspace_settings.name='sRGB'; b.pixels.foreach_set(px); b.update()
    for n in s.nodes: n.image=b
    bpy.data.images.remove(s.img); s.img=b
Face.push=_push
def eyes_style(iris=((255,190,70),(150,70,10)),line=(38,24,26),brow=(92,84,98),girl=False,cy=.565,ex=.235,skinl=(150,80,60)):
    def f(im,p,n):
        d=ImageDraw.Draw(im); u=n/2.6; Y=lambda y:n*(1-y); cxs=(.5-ex,.5+ex); ew=.110*n*(1.06 if girl else 1); eh=.146*n*(1.06 if girl else 1)*p['wide']
        for i,cx in enumerate(cxs):
            m=1 if i else -1; X=cx*n; yy=Y(cy); op=max(0,p['eye'])
            if op<.08: 
                d.arc([X-ew,yy-eh*.5,X+ew,yy+eh*.45],20,160,fill=line,width=int(.014*n)); 
            else:
                ey=Image.new('RGBA',im.size,(0,0,0,0)); e=ImageDraw.Draw(ey); e.rounded_rectangle([X-ew,yy-eh,X+ew,yy+eh],radius=ew*.92,fill=(250,246,240,255)); e.pieslice([X-ew,yy-eh*1.25,X+ew,yy-eh*.2],180,360,fill=(205,200,215,255)) if 0 else None
                ix,iy=X+p['look'][0]*ew*.45,yy-p['look'][1]*eh*.4; r=ew*.74*(1+.0*p['pupil']); rr=r*1.12
                c0,c1=p['iris'] or iris
                e.ellipse([ix-r-4,iy-rr-4,ix+r+4,iy+rr+4],fill=line+(255,))
                for q in range(24):
                    z=1-q/24; c=tuple(int(mixf(a,b,z)) for a,b in zip(c0,c1)); e.ellipse([ix-r*z*.97,iy-rr*z*.97+rr*.10*(1-z),ix+r*z*.97,iy+rr*z*.97+rr*.10*(1-z)],fill=c+(255,))
                pr=r*.46*p['pupil']; e.ellipse([ix-pr,iy-pr*1.15,ix+pr,iy+pr*1.15],fill=(16,9,12,255)); h=r*.30; e.ellipse([ix-r*.48-h,iy-rr*.48-h,ix-r*.48+h,iy-rr*.48+h],fill=(255,255,255,255)); h*=.5; e.ellipse([ix+r*.42-h,iy+rr*.40-h,ix+r*.42+h,iy+rr*.40+h],fill=(255,240,220,220))
                # paupiere : coupe le haut et le bas
                top=yy-eh+2*eh*(1-op)*.86; sl=-p['slant']*ew*.9*m; bot=yy+eh-2*eh*(1-op)*.14; mask=Image.new('L',im.size,0); md=ImageDraw.Draw(mask); md.polygon([(X-ew*1.2,top-sl),(X+ew*1.2,top+sl),(X+ew*1.2,bot),(X-ew*1.2,bot)],fill=255)
                sh=Image.new('RGBA',im.size,(0,0,0,0)); sd=ImageDraw.Draw(sh); sd.polygon([(X-ew*1.2,top-sl),(X+ew*1.2,top+sl),(X+ew*1.2,top+sl+eh*.34),(X-ew*1.2,top-sl+eh*.34)],fill=(60,40,70,90)); a=ey.getchannel('A'); from PIL import ImageChops
                ey.alpha_composite(sh); ey.putalpha(ImageChops.multiply(a,mask)); im.alpha_composite(ey); d=ImageDraw.Draw(im); w=int(.020*n); hw=math.sqrt(max(.1,1-max(0,(yy-top)/eh-.35)**2*1.2))*ew*1.08
                pts=[(X-hw+q/12*2*hw,top+(q/6-1)*sl+eh*.16*((q/6-1)**2)*(1 if op>.6 else .3)) for q in range(13)]; d.line(pts,fill=line,width=w,joint='curve'); 
                for q in(pts[0],pts[-1]): d.ellipse([q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2],fill=line)
                if girl:
                    ox=X+m*hw; oy=pts[-1 if m>0 else 0][1]
                    for q in(0,1): d.line([(ox,oy+q*8),(ox+m*.035*n,oy-.022*n+q*.022*n)],fill=line,width=int(.012*n))
            by=Y(cy)-eh*1.0-.050*n-p['brow']*.05*n; sl=-p['slant']*.062*n*m; bw=.105*n; w=int((.020 if girl else .030)*n); pts=[(X-bw+q/10*2*bw,by+(q/5-1)*sl+.014*n*((q/5-1)**2)) for q in range(11)]; d.line(pts,fill=brow,width=w,joint='curve')
            for q in(pts[0],pts[-1]): d.ellipse([q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2],fill=brow)
        # nez, joues, bouche
        X=.5*n; d.arc([X-.018*n,Y(.40)-.012*n,X+.018*n,Y(.40)+.014*n],10,170,fill=skinl+(150,),width=int(.008*n))
        for m in(-1,1):
            for q in range(10): z=1-q/10; d2=Image.new('RGBA',im.size,(0,0,0,0)) if 0 else None
        my=Y(.265); mo=p['mouth']; mw=(.088 if not girl else .06)*n*(1-.15*mo)
        if mo>.06:
            h=.085*n*mo+.012*n; d.rounded_rectangle([X-mw*.8,my-h*.5,X+mw*.8,my+h],radius=min(mw*.8,h*.72),fill=(70,18,24,255),outline=line,width=int(.008*n)); 
            if mo>.25: d.rounded_rectangle([X-mw*.55,my-h*.5+.006*n,X+mw*.55,my-h*.5+.022*n],radius=6,fill=(245,240,235,255)); d.pieslice([X-mw*.5,my+h*.35,X+mw*.5,my+h*1.1],180,360,fill=(200,80,80,255))
        else:
            sm=p['smile']; pts=[(X-mw+q/12*2*mw,my-sm*.060*n*((q/6-1)**2)+sm*.012*n+(.010*n*(q/6-1) if sm>.2 and not girl else 0)*-1) for q in range(13)]; d.line(pts,fill=line,width=int(.014*n),joint='curve')
    return f
# ---------- bouts de tissu qui bougent (pans du manteau, echarpe)
class Skirt:
    def __init__(s,H,mat,top,nv=9,len_=4.2,flare=.17,th=.09): 
        s.H=H; s.top=np.array(top,'f4'); s.nv=nv; s.len=len_; s.fl=flare; s.nu=len(top); l=np.hypot(s.top[:,0],s.top[:,2]*1.4)[:,None]; s.outw=np.stack([s.top[:,0],0*s.top[:,0],s.top[:,2]*1.4],1)/l; F=[]
        for j in range(nv-1):
            for i in range(s.nu-1): a=j*s.nu+i; F.append([a,a+1,a+s.nu+1,a+s.nu])
        m=mesh_from(np.zeros((nv*s.nu,3)),F,None,'skirt'); s.o=add(m,mat,None,H.torso); s.o.modifiers.new('s','SOLIDIFY').thickness=th; s.m=s.o.data; s.pose()
    def pose(s,t=0,wind=(0,0),lift=0,sway=0):
        v=np.linspace(0,1,s.nv)[:,None]; u=np.linspace(0,1,s.nu)[None]; P=np.repeat(s.top[None],s.nv,0); d=s.len*v*(1+.03*np.cos(u*12.6)); fl=(s.fl+.03*np.sin(u*25+1)+.02*np.sin(t*2.1+u*9)+lift*.55)*d; 
        g=(.6+.4*np.sin(t*3.6-v*2.6+u*3)); P=P+np.stack([s.outw[None,:,0]*fl+wind[0]*g*d*v*.35+sway*v*v,-d*(1-.35*lift),s.outw[None,:,2]*fl+wind[1]*g*d*v*.35],2)
        # les jambes poussent le tissu
        for l in s.H.leg:
            k=V(l.u0); k.rotate(l.hip.rotation_quaternion); kx=(l.S.x+k.x)*l.s; kz=k.z
            for sg in(1,-1):
                w=np.exp(-((P[:,:,0]-kx)/1.3)**2)*np.clip(d/3.0,0,1)*(np.sign(P[:,:,2])==sg); lim=kz*np.clip(d/2.4,0,1.5)+sg*1.18; P[:,:,2]=np.where(w>0,np.where(sg*(P[:,:,2]-lim)<0,mixf(P[:,:,2],lim,w),P[:,:,2]),P[:,:,2])
        s.m.vertices.foreach_set('co',P.astype('f4').ravel()); s.m.update()
class Ribbon:
    """pan d'echarpe : ruban epais accroche a un point du torse, vague qui descend"""
    def __init__(s,H,mat,at,len_=4.2,w=.95,n=16,parent=None,th=.26): 
        s.n=n; s.at=V(at); s.len=len_; s.w=w; F=[]
        for i in range(n-1):
            for j in range(3): a=i*4+j; F.append([a,a+1,a+5,a+4])
        m=mesh_from(np.zeros((n*4,3)),F,None,'rib'); s.o=add(m,mat,None,parent or H.torso); mo=s.o.modifiers.new('s','SOLIDIFY'); mo.thickness=th; mo.offset=0; b=s.o.modifiers.new('b','SUBSURF'); b.levels=b.render_levels=1; s.pose()
    def pose(s,t=0,wind=(0,0,0),amp=1,rest=(0,-1,.12)):
        w=V(wind); P=[]; p=s.at.copy(); h=s.len/(s.n-1)
        for i in range(s.n):
            u=i/(s.n-1); d=V(rest)+w*(.35+.65*u)*(.75+.25*sin(t*3.1-u*3))+V(.22*sin(t*3.7-u*5.2),0,.18*sin(t*4.3-u*4.6+1))*amp*u; d.normalize(); sd=V(1,0,0)-d*d.x if abs(d.x)<.92 else V(0,0,1)-d*d.z; sd=(sd+V(0,0,.35*sin(t*2.7-u*4)*amp*min(1,w.length))).normalized(); sd=(sd-d*sd.dot(d)).normalized(); nn=sd.cross(d); W=s.w*(.80+.2*u)
            for j in range(4): q=j/3*2-1; P.append(p+sd*q*W*.5+nn*.05*(q*q))
            p=p+d*h
        s.o.data.vertices.foreach_set('co',np.array([tuple(x) for x in P],'f4').ravel()); s.o.data.update()
def ring(w,d,n,gap,cnt,y):
    f=lambda a:(lambda r:(sin(a)*r,cos(a)*r))(1/((abs(sin(a))/w)**n+(abs(cos(a))/d)**n)**(1/n)); a0=0
    while f(a0)[0]<gap: a0+=.002
    A=[f(a0+(2*pi-2*a0)*i/900) for i in range(901)]; D=np.cumsum([0]+[math.dist(A[i],A[i+1]) for i in range(900)]); return [(lambda p:(p[0],y,p[1]))(A[min(900,int(np.searchsorted(D,D[-1]*i/(cnt-1))))]) for i in range(cnt)]
