import sys,time; sys.path.insert(0,'.')
from monde import *
t0=time.time(); w=World((432,768),int(sys.argv[2]) if len(sys.argv)>2 else 24); print('build',round(time.time()-t0,1)); E=Elio(w.W,w.K); print('elio',round(time.time()-t0,1))
O=sys.argv[1]; s=w.s; s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='JPEG'; s.view_settings.exposure=.6
w.tower.dial.time(11.9); [l.set(.3) for l in w.lamps]; E.root.rotation_quaternion=XYZ(0,pi,0); E.idle(.5); w.fl.snow(1,(0,14,20),(60,40,90)); w.fl2.snow(1,(0,12,-20),(20,24,24),sz=.06)
for o in(w.sp,w.sp2,w.du): o.o.hide_render=True
def go(n): t0=time.time(); s.render.filepath=f'{O}_{n}.jpg'; bpy.ops.render.render(write_still=True); print(n,round(time.time()-t0,1))
w.keylight((0,0,0),(0,0,1),0)
w.camAt((0,13,0),(.5,.70),34,0,.16,44,.2); go('a')
w.camAt((0,97*1.12,195),(.5,.45),95,.12,.25,42); go('b')
w.camAt((0,9,30),(.5,.5),50,pi-.35,-.12,50); go('c')
