import sys,time; sys.path.insert(0,'.')
from core import *
s=reset(); names=sys.argv[1].split(',')
mt=bpy.data.materials.new('toy'); mt.use_nodes=True; n=mt.node_tree; b=n.nodes['Principled BSDF']; a=n.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; n.links.new(a.outputs['Color'],b.inputs['Base Color'])
root=grp(); root.matrix_world=Y2Z
W=8
for i,k in enumerate(names):
    V,C,T=raw(k); c=(V.max(0)+V.min(0))/2; sc=3.6/(V.max(0)-V.min(0)).max()
    if C[:,:3].max()<.01: C[:,:3]=.45
    add(mesh_from(V,T,C),mt,((i%W)*4-c[0]*sc,-(i//W)*4-c[1]*sc,-c[2]*sc),root,sc)
R=(len(names)-1)//W+1
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=W*4; co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); co.location=(W*2-2,-50,-(R-1)*2); co.rotation_euler=(math.pi/2,0,0); s.camera=co
l=bpy.data.lights.new('s','SUN'); l.energy=4; lo=bpy.data.objects.new('s',l); s.collection.objects.link(lo); lo.rotation_euler=(.8,.3,.4)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.4,.45,.55,1)
s.render.resolution_x=1400; s.render.resolution_y=int(1400*R/W); s.cycles.samples=16; s.render.filepath=sys.argv[2]; s.render.image_settings.file_format='JPEG'; s.view_settings.view_transform='AgX'
t=time.time(); bpy.ops.render.render(write_still=True); print('T',time.time()-t); t=time.time(); bpy.ops.render.render(write_still=True); print('T2',time.time()-t)
