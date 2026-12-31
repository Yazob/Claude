import sys,time; sys.path.insert(0,'.')
from cast import *
s=reset(); W=grp(); W.rotation_mode='QUATERNION'; W.rotation_quaternion=Y2Z.to_quaternion(); K=Kit(); fog_group(); FOG['den'].default_value=0
which,out=sys.argv[1:3]; cams={'full':((0,8.6,40),(0,8.6,0),30),'34':((24,10,30),(0,8,0),30),'face':((3,12.6,15),(0,12.4,0),28)}
if which=='elias': C=Elias(W,K); C.expr(eye=.75,brow=.3,slant=-.2,sang=0)
elif which=='monstre': C=Elias(W,K); C.monstre(1,1); C.expr(eye=.8,slant=.7,dents=1,fente=1,sang=.6); C.veines(1,.3); C.arm[0].ik((3.4,2.4,2.6),pole=(1,-.2,-.6),f=(-.2,-.3,1),p=(-.3,1,.2),h='open')
elif which=='elena': C=Elena(W,K); C.expr(eye=.8,smile=.7,brow=.4,slant=-.3); C.arm[0].ik((2.6,2.6,2.8),pole=(1,-.2,-.6),f=(-.6,.4,.8),p=(-.3,-.2,-1),h='open')
else:
    B=bande(W,K); i=int(which); C=B[i]; [setattr(o,'hide_render',True) for k,b in enumerate(B) if k!=i for o in b.objs]; C.expr(**[dict(eye=.62,rictus=1,slant=.35,look=(.1,0)),dict(eye=.7,mouth=.8,slant=.5),dict(eye=.45,smile=.3,slant=.1),dict(eye=.9,brow=.7,slant=-.5),dict(eye=.55,slant=.6,smile=.5)][i])
if len(sys.argv)>3: cams={k:cams[k] for k in sys.argv[3].split(',')}
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); co.parent=W; co.rotation_mode='QUATERNION'; s.camera=co; cam.sensor_fit='VERTICAL'
add(mesh_from(np.array([[-200,0,-200],[200,0,-200],[200,0,200],[-200,0,200]]),np.array([[0,3,2,1]]),None,'g',False),plain((.30,.32,.40)),None,W)
for e,c,r in((2.6,(1,.80,.62),(.9,0,.8)),(1.2,(.4,.55,1),(1.2,0,-2.2))): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=.15; l.color=c; lo=bpy.data.objects.new('s',l); s.collection.objects.link(lo); lo.rotation_euler=r
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.14,.16,.24,1)
s.render.resolution_x=360; s.render.resolution_y=640; s.cycles.samples=16; s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='JPEG'
for n,(p,t,f) in cams.items():
    co.location=p; d=(V(t)-V(p)).normalized(); r=d.cross(V(0,1,0)).normalized(); co.rotation_quaternion=basis(r,r.cross(d),-d).to_quaternion(); cam.angle_y=math.radians(f); s.render.filepath=f'{out}_{which}_{n}.jpg'; bpy.ops.render.render(write_still=True)
