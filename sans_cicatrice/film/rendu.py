# rendu : python rendu.py still OUT t1 t2 ... | python rendu.py video OUT part n [a b]  (images EXR lineaires, reprise automatique)
import sys,time; sys.path.insert(0,'.')
import ep1; from ep1 import *
mode,out=sys.argv[1:3]; RES=tuple(int(x) for x in os.environ.get('RES','576x1024').split('x')); SPP=int(os.environ.get('SPP','7')); MB=os.environ.get('MB','1')=='1'
os.makedirs(out,exist_ok=True); T0=time.time(); F=Film(RES,SPP); sc=F.w.s; sc.render.use_motion_blur=MB; sc.cycles.denoising_quality=os.environ.get('DQ','FAST'); print('pret',round(time.time()-T0,1),flush=True)
def go(i,f):
    sc.frame_set(i); g=dict(F.g); sc.render.filepath=f; bpy.ops.render.render(write_still=True); json.dump(g,open(f.replace('.exr','.json'),'w'))
if mode=='still':
    for a in sys.argv[3:]:
        i=round(float(a)*24); k=time.time()
        try: go(i,f'{out}/{i:05d}.exr'); print('@',a,round(time.time()-k,1),flush=True)
        except Exception as e: import traceback; print('ERREUR',a,traceback.format_exc()[-500:],flush=True)
else:
    p,n=int(sys.argv[3]),int(sys.argv[4]); a=float(sys.argv[5]) if len(sys.argv)>5 else 0; b=float(sys.argv[6]) if len(sys.argv)>6 else S[-1]['b']; A,B=round(a*24),round(b*24); ST=int(os.environ.get('STEP','1')); L=[i for i in range(A,B,ST) if (i//24)%n==p]; k=time.time(); d=0
    for i in L:
        f=f'{out}/{i:05d}.exr'
        if os.path.exists(f.replace('.exr','.json')): continue
        go(i,f); d+=1
        if d%24==0: print(i,d,len(L),round((time.time()-k)/d,2),'s/image',flush=True)
    print('FINI',p,flush=True)
