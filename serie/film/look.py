import sys,time; sys.path.insert(0,'.')
from cast import *
s=reset(); W=grp(); W.matrix_world=Y2Z; W.rotation_mode='QUATERNION'; W.rotation_quaternion=Y2Z.to_quaternion(); K=Kit()
FOG.get('den'); fog_group(); FOG['den'].default_value=0
which=sys.argv[1]; out=sys.argv[2]
if which=='elio': C=[Elio(W,K)]; C[0].expr(eye=.8,smile=.4)
elif which=='iris': C=[Iris(W,K)]; C[0].expr(eye=1,mouth=.5,brow=.4)
elif which=='guard': C=[Guard(W,K)]; C[0].expr(eye=.5)
cams={'full':((0,8.6,40),(0,8.6,0),30),'34':((22,10,30),(0,8,0),30),'back':((-14,10,-36),(0,8,0),30),'face':((3,12.6,15),(0,12.2,0),26)}
if which=='iris': cams={'full':((0,5.6,28),(0,5.6,0),30),'face':((2,8.2,11),(0,8.0,0),26)}
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); co.parent=W; co.rotation_mode='QUATERNION'; s.camera=co; cam.sensor_fit='VERTICAL'
g=add(mesh_from(np.array([[-200,0,-200],[200,0,-200],[200,0,200],[-200,0,200]]),np.array([[0,3,2,1]]),None,'g',False),plain((.35,.4,.5)),None,W)
l=bpy.data.lights.new('s','SUN'); l.energy=2.2; l.angle=.15; l.color=(.6,.75,1); lo=bpy.data.objects.new('s',l); s.collection.objects.link(lo); lo.rotation_euler=(.9,0,.9)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.22,1)
s.render.resolution_x=360; s.render.resolution_y=640; s.cycles.samples=24; s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='JPEG'
for n,(p,t,f) in cams.items():
    co.location=p; d=V(t)-V(p); co.rotation_quaternion=(lambda f:(lambda r:basis(r,r.cross(f),-f).to_quaternion())(f.cross(V(0,1,0)).normalized()))(d.normalized()); cam.angle_y=math.radians(f); s.render.filepath=f'{out}_{n}.jpg'; t0=time.time(); bpy.ops.render.render(write_still=True); print(n,round(time.time()-t0,1))
