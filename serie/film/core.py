# base : chargement des formes du skill, materiaux, rendu Cycles
import bpy, numpy as np, math, os, struct
from mathutils import Matrix, Vector, Quaternion, Euler
HERE=os.path.dirname(os.path.abspath(__file__)); BAKE=os.path.join(HERE,'../../reel/engine/bake')
# repere three (y haut, z avant) -> blender (z haut) : (x,y,z)->(x,-z,y)
Y2Z=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.transparent_max_bounces=6; c.volume_bounces=0
    c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3; c.use_adaptive_sampling=True; c.adaptive_threshold=.04
    s.render.use_persistent_data=True; s.render.threads_mode='AUTO'
    return s
def raw(name):
    b=open(f'{BAKE}/{name}.bin','rb').read(); v,t,c,_=struct.unpack('4I',b[:16]); q=16
    V=np.frombuffer(b,'<f4',v*3,q).reshape(-1,3); q+=v*12; q+=v*12
    C=np.frombuffer(b,'<f4',v*4,q).reshape(-1,4) if c else np.zeros((v,4),'f4'); q+=v*16 if c else 0
    T=np.frombuffer(b,'<u4',t,q).reshape(-1,3).astype('i4'); return V.copy(),C.copy(),T
_c={}
def mesh_from(V,T,C=None,name='m',smooth=True):
    m=bpy.data.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set('co',np.asarray(V,'f4').ravel())
    T=np.asarray(T,'i4'); k=T.shape[1]; m.loops.add(T.size); m.loops.foreach_set('vertex_index',T.ravel()); m.polygons.add(len(T)); m.polygons.foreach_set('loop_start',np.arange(0,T.size,k,dtype='i4'))
    if C is not None:
        a=m.attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.asarray(C,'f4').ravel())
    m.update(calc_edges=True); m.validate()
    if smooth: m.polygons.foreach_set('use_smooth',np.ones(len(T),bool))
    return m
def geo(name,recol=None,key=''):
    k=(name,key)
    if k not in _c:
        V,C,T=raw(name)
        if recol: C=recol(V,C)
        _c[k]=mesh_from(V,T,C,name+key)
    return _c[k]
def grp(p=None,parent=None,name='g'):
    o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o); o.rotation_mode='QUATERNION'
    if p is not None: o.location=p
    if parent: o.parent=parent
    return o
def add(me,mat=None,p=None,parent=None,s=None,r=None,name='o'):
    if me.materials and mat: me=me.copy(); me.materials.clear()
    if mat: me.materials.append(mat)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.rotation_mode='QUATERNION'
    if p is not None: o.location=p
    if s is not None: o.scale=(s,s,s) if not hasattr(s,'__len__') else s
    if r is not None: o.rotation_quaternion=Euler(r).to_quaternion()
    if parent: o.parent=parent
    return o
