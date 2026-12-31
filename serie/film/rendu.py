# rendu : python rendu.py still OUT t1 t2 ... | python rendu.py video OUT part n  (images EXR lineaires, reprise automatique)
import sys,time; sys.path.insert(0,'.')
import ep1; from ep1 import *
mode,out=sys.argv[1:3]; RES=tuple(int(x) for x in os.environ.get('RES','540x960').split('x')); SPP=int(os.environ.get('SPP','8')); MB=os.environ.get('MB','0')=='1'
os.makedirs(out,exist_ok=True); F=Film(RES,SPP); sc=F.w.s; T0=time.time(); G={}
hid={o.name for o in bpy.data.objects if o.hide_render}
def full(t):
    show_tower(F,True)
    for h in F.w.houses:
        for o in h.g.children: o.hide_render=False
    F.pose(t); return dict(F.g)
def go(t,f):
    if MB: 
        sc.render.use_motion_blur=True
    sc.frame_set(int(t*24)) if not MB else None
    g=full(t); sc.render.filepath=f; bpy.ops.render.render(write_still=True); json.dump(g,open(f.replace('.exr','.json'),'w'))
if mode=='still':
    for a in sys.argv[3:]: t=float(a); k=time.time(); go(t,f'{out}/{t:06.2f}.exr'); print(a,round(time.time()-k,1),flush=True)
else:
    p,n=int(sys.argv[3]),int(sys.argv[4]); a=float(sys.argv[5]) if len(sys.argv)>5 else 0; b=float(sys.argv[6]) if len(sys.argv)>6 else S[-1]['b']; A,B=round(a*24),round(b*24); ST=int(os.environ.get('STEP','1')); L=[i for i in range(A,B,ST) if (i//24)%n==p]; k=time.time(); d=0
    for i in L:
        f=f'{out}/{i:05d}.exr'
        if os.path.exists(f.replace('.exr','.json')): continue
        go(i/24,f); d+=1
        if d%24==0: print(i,d,len(L),round((time.time()-k)/d,2),'s/image',flush=True)
