# sous-titres au rythme de la voix + carton de fin. textes : soustitres.json = [[debut, fin, "mots", style]]
import numpy as np,json,os,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H_=os.path.dirname(os.path.abspath(__file__)); fn=lambda f:os.path.join(H_,'fonts',f)
W,H=1080,1920; T=json.load(open(fn('../soustitres.json'))) if os.path.exists(fn('../soustitres.json')) else []
def font(f,s,w):
    F=ImageFont.truetype(fn(f),s)
    try: F.set_variation_by_axes([w])
    except Exception: pass
    return F
#        police, taille, graisse, haut du degrade, bas, contour, y
ST=dict(n=('CormorantGaramond.ttf',104,700,(255,255,255),(236,232,226),(14,12,26),1372),
 h=('CormorantGaramond.ttf',108,700,(255,255,255),(236,232,226),(14,12,26),382),
 H=('Cinzel.ttf',104,900,(255,240,190),(238,178,84),(26,12,6),382),
 c=('Cinzel.ttf',108,900,(255,240,190),(238,178,84),(26,12,6),1366),
 d=('CormorantGaramond-Italic.ttf',98,600,(248,246,255),(214,216,238),(12,12,28),1372),
 e=('CormorantGaramond-Italic.ttf',112,700,(255,255,255),(226,232,246),(10,12,28),1372),
 v=('Cinzel.ttf',124,900,(240,250,255),(128,196,255),(4,14,44),1350))
@lru_cache(300)
def art(tx,st,k):
    f,s,w,c0,c1,ol,y=ST[st]; s=int(s*k); F=font(f,s,w); L=tx.split('|')
    while max(F.getlength(l) for l in L)>940: s-=3; F=font(f,s,w)
    lh=int(s*1.02); hh=lh*len(L)+160; m=Image.new('L',(W,hh),0); o=Image.new('L',(W,hh),0); d=ImageDraw.Draw(m); e=ImageDraw.Draw(o); sw=max(5,int(s*.065))
    for i,l in enumerate(L): p=(W/2,80+lh*(i+.5)); d.text(p,l,font=F,fill=255,anchor='mm'); e.text(p,l,font=F,fill=255,anchor='mm',stroke_width=sw)
    sh=np.asarray(o.filter(ImageFilter.GaussianBlur(14)),'f4')/255; o=np.asarray(o.filter(ImageFilter.GaussianBlur(.8)),'f4')/255; m=np.asarray(m,'f4')/255
    g=np.clip((np.arange(hh)-80)/(lh*len(L)),0,1)[:,None,None]; g=(g*len(L)%1) if len(L)>1 else g; col=(np.array(c0)*(1-g)+np.array(c1)*g)/255; gl=np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.GaussianBlur(26)),'f4')/255 if st=='v' else None
    return m[...,None],o[...,None],sh[...,None],col.astype('f4'),np.array(ol,'f4')/255,y-hh//2,gl
def put(x,a,al=1,dy=0):
    m,o,sh,col,ol,y,gl=a; y=int(y+dy); h=m.shape[0]; R=x[y:y+h]
    if gl is not None: R=R+gl[...,None]*np.array([.15,.40,.85],'f4')*.9*al
    R=R*(1-sh*.55*al); R=R*(1-o*al)+ol*o*al; R=R*(1-m*al)+col*m*al; x[y:y+h]=R; return x
def caps(x,t):
    x=x.astype('f4').copy(); f=t*24
    for a,b,tx,st in T:
        if a-1e-4<=t<b: k=(1.07,1.03)[int((t-a)*24+.01)] if (t-a)*24<1.99 else 1; put(x,art(tx,st,k))
    if t>=75.0: x=titre(x,t-75.0)
    return x
@lru_cache(4)
def lettres():
    """le titre, lettre par lettre"""
    out=[]
    for tx,s,y in(('LA',74,1085),('TREIZIÈME',150,1205),('HEURE',206,1372)):
        F=font('Cinzel.ttf',s,900); sp=s*.05; w=sum(F.getlength(c)+sp for c in tx)-sp; X=W/2-w/2
        for c in tx: out.append((c,F,X,y,s)); X+=F.getlength(c)+sp
    return out
def titre(x,s):
    out=min(1,max(0,(4.45-s)/.3)); m=np.zeros((H,W),'f4'); L=lettres()
    for i,(c,F,X,y,sz) in enumerate(L):
        q=np.clip((s-.55-.055*i)/.35,0,1)
        if q<=0: continue
        im=Image.new('L',(int(F.getlength(c))+60,int(sz*1.7)),0); ImageDraw.Draw(im).text((30,im.height*.5),c,font=F,fill=255,anchor='lm'); q=float(q); b=(1-q)*14
        if b>.4: im=im.filter(ImageFilter.GaussianBlur(b))
        a=np.asarray(im,'f4')/255*q; Y0=int(y-im.height/2+(1-q)*26); X0=int(X-30); x0=max(0,X0); a=a[:,x0-X0:]; a=a[:,:W-x0]; m[Y0:Y0+a.shape[0],x0:x0+a.shape[1]]=np.maximum(m[Y0:Y0+a.shape[0],x0:x0+a.shape[1]],a)
    g=cv2.GaussianBlur(m,(0,0),22)+.6*cv2.GaussianBlur(m,(0,0),60); d=cv2.GaussianBlur(np.clip(m*1.2,0,1),(0,0),6); yy=np.clip((np.arange(H)-1060)/430,0,1)[:,None,None]; xx=np.arange(W)[None,:,None]; sw=np.exp(-((xx+.35*np.arange(H)[:,None,None]-(s-1.35)*1500-300)/70.)**2); col=np.array([1,.95,.80])*(1-yy)+np.array([.96,.70,.34])*yy; col=np.clip(col+sw*.6,0,1.2)
    x=x*(1-.55*np.clip(d*1.6,0,1)[...,None]*out); x=x+g[...,None]*np.array([.42,.22,.07])*out; x=x*(1-m[...,None]*out)+col*m[...,None]*out
    q=min(1,max(0,(s-1.55)/.35))*out
    if q>0:
        l=int(330*q); x[1494:1497,W//2-l:W//2+l]=x[1494:1497,W//2-l:W//2+l]*(1-.8*q)+np.array([1,.80,.45])*.8*q; put(x,art1('É P I S O D E   1','Cinzel.ttf',44,700,1545),q); put(x,art1('Le treizième coup','CormorantGaramond-Italic.ttf',88,600,1620),q)
    q=min(1,max(0,(s-2.7)/.35))*out
    if q>0: put(x,art1('à suivre…','CormorantGaramond-Italic.ttf',60,600,1730),q*.85)
    return x
@lru_cache(9)
def art1(tx,f,s,w,y):
    F=font(f,s,w); m=Image.new('L',(W,200),0); ImageDraw.Draw(m).text((W/2,100),tx,font=F,fill=255,anchor='mm'); o=np.asarray(m.filter(ImageFilter.GaussianBlur(5)),'f4')/255; m=np.asarray(m,'f4')/255; return m[...,None],np.clip(o,0,1)[...,None]*.5,o[...,None],np.ones((200,1,3),'f4')*np.array([1,.93,.80],'f4'),np.array([.02,.02,.05],'f4'),y-100,None
if __name__=='__main__':
    R=[]
    for tx,st in(("Dans mon village",'h'),("TREIZE FOIS",'H'),("Et lui…",'n'),("Encore une.",'e'),("IRIS !",'c'),("TU ES|EN RETARD",'v')): x=np.ones((H,W,3),'f4')*np.array([.12,.15,.3]); x[:, :540]*=3; put(x,art(tx,st,1)); R.append(x)
    for s in(.9,1.6,3.4): R.append(titre(np.ones((H,W,3),'f4')*np.array([.03,.05,.13],'f4'),s))
    cv2.imwrite('/tmp/claude-0/s/056476967043/scratchpad/cap.jpg',np.hstack([cv2.resize(np.clip(r,0,1)*255,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA) for r in R])[...,::-1])
