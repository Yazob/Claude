import sys,time; sys.path.insert(0,'.')
from monde import *
w=World((540,960),12); E=Elio(w.W,w.K); s=w.s; c=s.cycles; s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='JPEG'; E.root.rotation_quaternion=XYZ(0,pi,0); E.idle(.5); w.fl.snow(1,(0,14,20),(60,40,90)); w.fl2.snow(1,(0,12,-20),(20,24,24),sz=.06); w.keylight((0,0,0),(0,0,1),0)
for o in(w.sp,w.sp2,w.du): o.o.hide_render=True
w.camAt((0,9,30),(.5,.5),50,pi-.35,-.12,50)
k=[0]
def go(n):
    k[0]+=.04; E.idle(.5+k[0]); w.fl.snow(1+k[0],(0,14,20),(60,40,90)); t0=time.time(); s.render.filepath=f'/tmp/claude-0/s/056476967043/scratchpad/look/p_{n}.jpg'; bpy.ops.render.render(write_still=True); print(n,round(time.time()-t0,1),flush=True)
c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=1; c.use_adaptive_sampling=False
go('first'); go('base'); c.samples=8; go('s8')
