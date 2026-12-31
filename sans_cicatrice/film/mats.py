from core import *
from core import _c
def noise_img(d):
    n=f'bruit{d}'; im=bpy.data.images.get(n)
    if im: return im
    N=1024; r=np.random.RandomState(7+d); out=np.zeros((N,N),'f4'); a=1; tot=0
    for o in range(d+1):
        L=32*2**o
        if L>N//2: break
        ang=r.rand(L,L)*2*np.pi; gx,gy=np.cos(ang),np.sin(ang); t=np.arange(N)*L/N; i=t.astype(int); f=t-i; j=(i+1)%L; u=f*f*f*(f*(f*6-15)+10)
        g=lambda ii,jj,fx,fy: gx[np.ix_(jj,ii)]*fx[None]+gy[np.ix_(jj,ii)]*fy[:,None]
        p=(g(i,i,f,f)*(1-u)[None]+g(j,i,f-1,f)*u[None])*(1-u)[:,None]+(g(i,j,f,f-1)*(1-u)[None]+g(j,j,f-1,f-1)*u[None])*u[:,None]; out+=a*p; tot+=a; a*=.55
    out=.5+out/out.std()*.095; im=bpy.data.images.new(n,N,N,float_buffer=True,is_data=True); im.pixels.foreach_set(np.stack([out,out,out,np.ones_like(out)],2).astype('f4').ravel()); im.update(); im.pack(); return im
class NT:
    """petit langage pour les noeuds"""
    def __init__(s,m): 
        s.m=m; s.t=m.node_tree; s.t.nodes.clear()
    def n(s,ty,out=0,**k):
        x=s.t.nodes.new('ShaderNode'+ty)
        for a,v in k.items():
            if a.startswith('i_'):
                key=a[2:]; key=int(key) if key.isdigit() else key.replace('_',' ')
                s.put(x.inputs[key],v)
            else: setattr(x,a,v)
        return x.outputs[out] if out is not None else x
    def put(s,inp,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,inp)
        elif v is not None:
            if hasattr(v,'__len__') and len(v)==3 and inp.type=='RGBA': v=(*v,1)
            inp.default_value=v
    def ma(s,op,a,b=0,c=0): return s.n('Math',operation=op,i_0=a,i_1=b,i_2=c)
    def mul(s,a,b): return s.ma('MULTIPLY',a,b)
    def addm(s,a,b): return s.ma('ADD',a,b)
    def ss(s,x,a,b): return s.n('MapRange',interpolation_type='SMOOTHSTEP',i_Value=x,i_From_Min=a,i_From_Max=b)
    def lin(s,x,a,b,c=0,d=1): return s.n('MapRange',i_Value=x,i_From_Min=a,i_From_Max=b,i_To_Min=c,i_To_Max=d)
    def mix(s,f,a,b,mode='MIX'):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode; s.put(x.inputs[0],f); s.put(x.inputs[6],a); s.put(x.inputs[7],b); return x.outputs[2]
    def obj(s): return s.n('TexCoord',out=3)
    def scale(s,v,k): return s.n('VectorMath',operation='MULTIPLY',i_0=v,i_1=k)
    def xyz(s,v):
        x=s.n('SeparateXYZ',out=None,i_0=v); return x.outputs
    def noise(s,v,sc,d=3,r=.55):
        # bruit precalcule (image repetee) : beaucoup plus rapide que le bruit calcule
        q=s.xyz(v); k=sc/32; x=s.ma('MULTIPLY_ADD',q[0],k,s.mul(q[2],.683*k)); y=s.ma('MULTIPLY_ADD',q[1],k,s.mul(q[2],.731*k)); return s.n('SeparateColor',out=0,i_0=s.n('TexImage',image=noise_img(min(5,int(d))),i_Vector=s.n('CombineXYZ',i_0=x,i_1=y)))
    def bump(s,h,st=.3,d=.1): return s.n('Bump',i_Height=h,i_Strength=st,i_Distance=d)
    def bsdf(s,col,rough=.8,metal=0,nor=None,emit=None,es=0,sheen=0,spec=.3,coat=0,sss=0):
        x=s.n('BsdfPrincipled',out=None); P=x.inputs; s.put(P['Base Color'],col); s.put(P['Roughness'],rough); s.put(P['Metallic'],metal); s.put(P['Specular IOR Level'],spec)
        if nor is not None: s.put(P['Normal'],nor)
        if emit is not None: s.put(P['Emission Color'],emit); s.put(P['Emission Strength'],es)
        if sheen: s.put(P['Sheen Weight'],sheen); P['Sheen Roughness'].default_value=.4
        if coat: s.put(P['Coat Weight'],coat); P['Coat Roughness'].default_value=.15
        if sss: P['Subsurface Weight'].default_value=sss; P['Subsurface Radius'].default_value=(1,.35,.2); P['Subsurface Scale'].default_value=.25
        return x.outputs[0]
    def out(s,sh,fog=True):
        o=s.t.nodes.new('ShaderNodeOutputMaterial'); 
        if fog:
            g=s.t.nodes.new('ShaderNodeGroup'); g.node_tree=fog_group(); s.t.links.new(sh,g.inputs[0]); sh=g.outputs[0]
        s.t.links.new(sh,o.inputs[0]); return s.m
FOG={}
def fog_group():
    g=bpy.data.node_groups.get('Fog')
    if g: return g
    g=bpy.data.node_groups.new('Fog','ShaderNodeTree'); g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
    N=g.nodes; L=g.links; i=N.new('NodeGroupInput'); o=N.new('NodeGroupOutput'); cd=N.new('ShaderNodeCameraData'); lp=N.new('ShaderNodeLightPath'); ge=N.new('ShaderNodeNewGeometry'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Position'],sx.inputs[0])
    def M(op,a,b=0,c=0):
        m=N.new('ShaderNodeMath'); m.operation=op
        for k,v in enumerate((a,b,c)):
            if isinstance(v,(int,float)): m.inputs[k].default_value=v
            else: L.new(v,m.inputs[k])
        return m
    den=M('MULTIPLY',cd.outputs['View Distance'],-.002); FOG['den']=den.inputs[1]
    hf=M('MULTIPLY',sx.outputs[2],-.012); FOG['h']=hf.inputs[1]; hx=M('EXPONENT',hf.outputs[0]); hc=M('MINIMUM',hx.outputs[0],1.0)
    e=M('EXPONENT',M('MULTIPLY',den.outputs[0],hc.outputs[0]).outputs[0]); f=M('SUBTRACT',1.0,e.outputs[0]); f2=M('MULTIPLY',f.outputs[0],lp.outputs['Is Camera Ray'])
    em=N.new('ShaderNodeEmission'); FOG['col']=em.inputs[0]; em.inputs[0].default_value=(.02,.03,.07,1)
    mx=N.new('ShaderNodeMixShader'); L.new(f2.outputs[0],mx.inputs[0]); L.new(i.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0]); return g
def new(name): 
    m=bpy.data.materials.new(name); m.use_nodes=True; return NT(m)
KIND={0:(0,.8,.6),1:(0,.85,1),2:(1,.28,.05),3:(0,.42,.35),4:(0,.2,.0),5:(0,.55,.1)}
def pbr(C):
    k=np.clip(np.floor(C[:,3]+.5),0,5).astype(int); T=np.array([KIND[i] for i in range(6)],'f4'); return np.concatenate([T[k],np.ones((len(C),1),'f4')],1)
def toy():
    s=new('toy'); o=s.obj(); a=s.n('Attribute',attribute_name='col'); k=s.xyz(s.n('Attribute',out=1,attribute_name='pbr')); n=s.noise(o,1.3,4); f=s.noise(o,26,2)
    c=s.mix(1,a,s.n('CombineColor',i_0=(v:=s.lin(n,.3,.7,.62,1.25)),i_1=v,i_2=v),'MULTIPLY'); fine=s.lin(f,.3,.7,.85,1.12); c=s.mix(k[2],c,s.mix(1,c,s.n('CombineColor',i_0=fine,i_1=fine,i_2=fine),'MULTIPLY'))
    b=s.bump(s.addm(s.mul(f,k[2]),s.mul(s.noise(o,3.2,3),.8)),.35,.10); return s.out(s.bsdf(c,k[1],k[0],b,sheen=.15))
def knit(col,sc=(2.3,2.6),tint=None):
    # mailles en V, colonnes autour du corps
    s=new('knit'); o=s.obj(); x=s.xyz(o); ang=s.mul(s.ma('ARCTAN2',x[0],x[2]),1.75*sc[0]); fr=s.ma('PINGPONG',ang,.5); cx=s.mul(fr,2)
    row=s.addm(s.mul(x[1],sc[1]*1.25),s.mul(cx,.55)); st=s.ma('PINGPONG',row,.5); st=s.mul(st,2)
    h=s.mul(s.ma('POWER',s.ma('SINE',s.mul(cx,3.1416)),.6),s.addm(.45,s.mul(s.ma('SINE',s.mul(st,3.1416)),.55))); f=s.noise(o,30,2)
    sh=s.lin(h,0,1,.38,1.08); v=s.mul(sh,s.lin(f,.3,.7,.8,1.15)); c=s.mix(1,col,s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY')
    return s.out(s.bsdf(c,.95,0,s.bump(s.addm(h,s.mul(f,.25)),.8,.16),sheen=.5,spec=.1))
def wool(col):
    # echarpe : grosses cotes
    s=new('wool'); o=s.obj(); x=s.xyz(o); a=s.ma('ARCTAN2',x[0],x[2]); q=s.addm(s.mul(a,9),s.mul(x[1],1.0)); st=s.ma('ABSOLUTE',s.ma('SINE',q)); w=s.ma('ABSOLUTE',s.ma('SINE',s.addm(s.mul(x[1],11),s.mul(a,2)))); f=s.noise(o,24,2); h=s.addm(s.mul(st,.5),s.mul(s.mul(w,st),.5))
    v=s.mul(s.lin(h,0,1,.42,1.1),s.lin(f,.3,.7,.75,1.2)); c=s.mix(1,col,s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); return s.out(s.bsdf(c,.95,0,s.bump(s.addm(h,s.mul(f,.3)),.8,.18),sheen=.6,spec=.1))
def hair(col,rough=.45,dark=.35):
    s=new('hair'); o=s.obj(); n=s.noise(s.scale(o,(6,.9,6)),1.6,4,.6); n2=s.noise(s.scale(o,(17,1.6,17)),1.4,2); v=s.mul(s.lin(n,.3,.7,dark,1.2),s.lin(n2,.3,.7,.75,1.15)); c=s.mix(1,col,s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); return s.out(s.bsdf(c,rough,0,s.bump(s.addm(n,s.mul(n2,.6)),.55,.12),spec=.45))
def skin(col,img=None,nape=False):
    s=new('skin'); o=s.obj(); c=s.mix(s.lin(s.noise(o,1.2,2),.3,.7),tuple(x*.93 for x in col),tuple(min(1,x*1.06) for x in col)); em=(0,0,0); es=0
    if img:
        x=s.xyz(o); uv=s.n('CombineXYZ',i_0=s.lin(x[0],-1.3,1.3),i_1=s.lin(x[1],0,2.6)); t=s.n('TexImage',out=None,image=img,extension='EXTEND',i_Vector=uv); fr=s.ma('GREATER_THAN',x[2],.2); a=s.mul(t.outputs[1],fr); c=s.mix(a,c,t.outputs[0]); em=t.outputs[0]; c=s.mix(s.ma('LESS_THAN',x[2],-.55),c,(.10,.10,.12)) if nape else c; es=s.mul(a,s.n('Value',out=0)); s.glow=[n for n in s.t.nodes if n.bl_idname=='ShaderNodeValue'][-1].outputs[0]; s.glow.default_value=.12
    m=s.out(s.bsdf(c,.5,0,s.bump(s.noise(o,40,2),.06,.03),em,es,sss=.12,spec=.35)); 
    return (m,s.glow) if img else m
def plain(col,rough=.8,metal=0,bump=.25,sc=2.0,var=.35,streak=None,spec=.3):
    s=new('plain'); o=s.obj(); q=s.scale(o,streak) if streak else o; n=s.noise(q,sc,5,.6); v=s.lin(n,.25,.75,1-var,1+var); c=s.mix(1,col,s.n('CombineColor',i_0=v,i_1=v,i_2=v),'MULTIPLY'); return s.out(s.bsdf(c,rough,metal,s.bump(n,bump,.25),spec=spec))
def glow(col,k=1,name='glow',fog=False):
    s=new(name); e=s.n('Emission',i_0=col,i_1=k); s.out(e,fog); s.m['k']=0; s.m.cycles.emission_sampling='NONE'; return s.m
def setglow(m,col=None,k=None):
    e=next(n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeEmission')
    if col is not None: e.inputs[0].default_value=(*col,1)
    if k is not None: e.inputs[1].default_value=k
