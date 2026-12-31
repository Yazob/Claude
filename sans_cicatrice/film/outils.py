# formes simples et fusion
from rig import *
from core import _c
def mtx(p=(0,0,0),r=(0,0,0),s=(1,1,1)): return Matrix.LocRotScale(V(p),XYZ(*r),V(s))
def merged(L,name='mg'):
    """L = [(verts,faces tri/quad,matrix,couleur rgb,kind)]"""
    Vs=[];Ts=[];Cs=[];o=0
    for v,f,m,c in L:
        v=np.asarray(v,'f4'); M=np.array(m,'f4'); Vs.append(v@M[:3,:3].T+M[:3,3]); f=np.asarray(f); f=f if f.shape[1]==3 else np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]); 
        if np.linalg.det(M[:3,:3])<0: f=f[:,::-1]
        Ts.append(f+o); Cs.append(np.tile(np.array(c,'f4'),(len(v),1))); o+=len(v)
    C=np.concatenate(Cs); m=mesh_from(np.concatenate(Vs),np.concatenate(Ts),C,name,False); a=m.attributes.new('pbr','FLOAT_COLOR','POINT'); a.data.foreach_set('color',pbr(C).ravel()); return m
def gbox(): v=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); return v,np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
def gcyl(r0,r1,h,n=16):
    a=np.arange(n)*2*pi/n; v=np.array([[r0*sin(x),h/2,r0*cos(x)] for x in a]+[[r1*sin(x),-h/2,r1*cos(x)] for x in a]+[[0,h/2,0],[0,-h/2,0]]); T=[]
    for i in range(n): j=(i+1)%n; T+=[[i,n+i,n+j],[i,n+j,j],[2*n,i,j],[2*n+1,n+j,n+i]]
    return v,np.array(T)
def gsph(n=12,m=8):
    v=[[sin(pi*j/m)*sin(2*pi*i/n),cos(pi*j/m),sin(pi*j/m)*cos(2*pi*i/n)] for j in range(m+1) for i in range(n)]; T=[]
    for j in range(m):
        for i in range(n): k=(i+1)%n; T+=[[j*n+i,(j+1)*n+i,(j+1)*n+k],[j*n+i,(j+1)*n+k,j*n+k]]
    return np.array(v),np.array(T)
def gtube(P,r,n=8):
    P=[V(p) for p in P]; v=[];T=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=d.cross(V(.3,.2,1)).normalized(); b=d.cross(a); rr=r[i] if hasattr(r,'__len__') else r
        for k in range(n): t=2*pi*k/n; v.append(tuple(p+a*cos(t)*rr+b*sin(t)*rr))
    for i in range(len(P)-1):
        for k in range(n): l=(k+1)%n; T+=[[i*n+k,i*n+l,(i+1)*n+l],[i*n+k,(i+1)*n+l,(i+1)*n+k]]
    return np.array(v),np.array(T)
IR=(.055,.055,.065,3); GO=(.80,.48,.13,2)
def frange(a,b,n): return [a+(b-a)*i/(n-1) for i in range(n)]
def revol(P,n=20):
    """surface de revolution : P = [(rayon,y)]"""
    v=[(r*sin(2*pi*i/n),y,r*cos(2*pi*i/n)) for r,y in P for i in range(n)]; F=[[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n] for j in range(len(P)-1) for i in range(n)]; return np.array(v),np.array(F)
def smooth(m): m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool)); return m
