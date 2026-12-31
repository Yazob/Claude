# etalonnage + halo + sous-titres. python post.py still DIR out.jpg | python post.py video DIR out.mp4
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np,sys,json,glob,subprocess,math
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920; H1=31.40; H2=55.05
import OpenEXR
def rd(f):
    C=OpenEXR.File(f).channels(); k=next(iter(C)); return C[k].pixels[...,:3].astype('f4') if C[k].pixels.ndim==3 else np.stack([C[q].pixels for q in 'RGB'],2).astype('f4')
def agx(c):
    M=np.array([[.842479,.0784336,.0792237],[.0423282,.878469,.0791661],[.0423757,.0784336,.879142]],'f4'); I=np.array([[1.19688,-.0980209,-.0990297],[-.0528969,1.1519,-.0989612],[-.0529716,-.0980435,1.15107]],'f4')
    x=np.clip((np.log2(np.maximum(c@M.T,1e-10))+12.47393)/16.5,0,1); y=15.5*x**6-40.14*x**5+31.96*x**4-6.868*x**3+.4298*x**2+.1191*x-.00232; return np.clip(y@I.T,0,1)
def smooth(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
yy,xx=np.mgrid[0:H,0:W].astype('f4'); vg=np.hypot((xx/W-.5)*.86,yy/H-.5)*1.35; VG=smooth(vg,.98,.30)[...,None]
from soustitres import caps
def grade(f,t,cap=True):
    c=rd(f); g=json.load(open(f.replace('.exr','.json'))); c=np.nan_to_num(np.clip(c,0,80)); h,w=c.shape[:2]
    l=c.max(2,keepdims=True); b=c*smooth(l,.75,2.6); b=np.minimum(b,14); o=0; s=b
    for k,(r,a) in enumerate(((2,.16),(4,.13),(8,.10),(16,.08))): s=cv2.resize(b,(w//r,h//r),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(s,(0,0),3.2); o=o+a*cv2.resize(s,(w,h),interpolation=cv2.INTER_CUBIC)
    c0=np.maximum(o,0)*g['bloom']
    for X,Y,k,_ in g.get('ray',[]):   # rayons : la lumiere forte est etiree depuis sa source
        if k<.02: continue
        r=4; a=cv2.resize(b,(w//r,h//r),interpolation=cv2.INTER_AREA); hh,ww=a.shape[:2]; px,py=X*ww,Y*hh; yy_,xx_=np.mgrid[0:hh,0:ww].astype('f4'); d=np.hypot((xx_-px)/hh,(yy_-py)/hh); a=a*np.exp(-(d/.16)**2)[...,None]; an=np.arctan2(yy_-py,xx_-px); st=.55+.45*np.sin(an*9+t*.25)*np.sin(an*23-t*.4+1); S=0
        for i in range(36): z=1+i/36*3.2; S=S+cv2.warpAffine(a,np.float32([[z,0,px*(1-z)],[0,z,py*(1-z)]]),(ww,hh),flags=cv2.INTER_LINEAR)*(1-i/36)**1.6
        c0=c0+cv2.resize(cv2.GaussianBlur(S/13*st[...,None],(0,0),1.6),(w,h),interpolation=cv2.INTER_CUBIC)*k*.55
    c=(c+c0)*1.55*g['exp']; c=cv2.resize(c,(W,H),interpolation=cv2.INTER_LANCZOS4); c=np.maximum(c,0); zm=g.get('zoom',0)
    if zm>.004:  # flou de choc + couleurs qui s'ecartent
        S=0; n=14
        for i in range(n):
            q=1+zm*i/n; f=lambda z:np.float32([[z,0,W*.5*(1-z)],[0,z,H*.45*(1-z)]]); S=S+(cv2.warpAffine(c,f(q),(W,H),borderMode=cv2.BORDER_REPLICATE) if 1 else 0)
        S/=n; z=zm*.10; c=np.stack([cv2.warpAffine(S[...,0],f(1+z),(W,H),borderMode=cv2.BORDER_REPLICATE),S[...,1],cv2.warpAffine(S[...,2],f(1-z*.5),(W,H),borderMode=cv2.BORDER_REPLICATE)],2)
    fl=max(0,g['flash']); c=c*(.42+.58*VG)*(1+3*fl)+2.8*fl**1.7*np.array([.9,1.0,1.15],'f4'); x=agx(c)
    L=x@np.array([.2126,.7152,.0722],'f4'); L=L[...,None]; x=L+(x-L)*1.26; x=np.clip(x,0,1); x=x*.62+.38*(x*x*(3-2*x)); x=x+np.array([.0,.004,.012],'f4')*(1-L)
    bl=cv2.GaussianBlur(x,(0,0),1.5); x=x+(x-bl)*.55
    k=round(t*24)-math.ceil(H2*24)
    if -3<=k<0:  # images a l'encre, juste avant le grand coup
        q=k+3; m=smooth(cv2.GaussianBlur(L[...,0],(0,0),2),.30-.06*q,.38-.06*q); m=1-m if q%2 else m; a=np.arctan2(yy-H*.46,xx-W*.5); r=np.hypot(yy-H*.46,xx-W*.5); ray=(np.sin(a*61+q*9)+np.sin(a*37+q*5)>1.15-(r/1500))&(r>420); m=np.where(ray,1-m,m); x=m[...,None]*np.array([.96,.98,1],'f4')+.01
    r=np.random.RandomState(int(t*24)%97); n=cv2.GaussianBlur(r.randn(H//2,W//2).astype('f4'),(0,0),.8); x=x+cv2.resize(n,(W,H))[...,None]*.020*(1-.5*L)
    if t>75.0: x=x*min(1,(t-75.0)/.15)*min(1,max(0,(79.55-t)/.25))
    x=np.clip(x,0,1)
    if cap: x=caps(x,t)
    return (np.clip(x,0,1)*255+.5).astype('u1')
FI=S_=None
def one(a):
    f,t=a; r=grade(f,t); n=round(79.583*24)-round(t*24)  # la derniere image rejoint la premiere (boucle)
    if n<=5:
        global FI
        z=os.path.join(os.path.dirname(f),'00000.exr')
        if FI is None and os.path.exists(z): FI=grade(z,0,False).astype('f4')
        if FI is not None: k=(6-n)/6; r=np.clip(r*(1-k)+FI*k,0,255).astype('u1')
    return r
if __name__=='__main__':
    cv2.setNumThreads(1); mode,d,out=sys.argv[1:4]; F=sorted(glob.glob(d+'/*.exr'))
    if mode=='still':
        with Pool(4) as p: R=p.map(one,[(f,float(os.path.basename(f)[:-4])) for f in F])
        k=int(sys.argv[4]) if len(sys.argv)>4 else 6; z=float(sys.argv[5]) if len(sys.argv)>5 else .3; R=[cv2.resize(r,None,fx=z,fy=z,interpolation=cv2.INTER_AREA) for r in R]; R+= [R[0]*0]*((-len(R))%k); im=np.vstack([np.hstack(R[i:i+k]) for i in range(0,len(R),k)]); cv2.imwrite(out,im[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,90])
    else:
        fps=float(sys.argv[4]) if len(sys.argv)>4 else 24; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
        with Pool(4) as q:
            for r in q.imap(one,[(f,int(os.path.basename(f)[:-4])/24) for f in F],4): p.stdin.write(r.tobytes())
        p.stdin.close(); p.wait()
