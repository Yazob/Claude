# une seule table pour tout : voix (morceaux et instants), sous-titres, bruitages -> voix/voix.json, film/soustitres.json, sound.json
import json,numpy as np,librosa,os
D=os.path.dirname(os.path.abspath(__file__)); V=[]; T=[]; H1,H2,H3,H4,TT,FIN=8.55,35.95,78.95,91.5,117.25,121.5
P=dict(a=dict(room='small',gain=1.2),e=dict(room='small',gain=1.15),l=dict(room='small',gain=1.15),d=dict(room='small',gain=1.2),m=dict(room='small',gain=1.05,pitch=.9))
def say(f,a,b,at,*caps,**o):
    """morceau a-b du fichier f place a l'instant at ; caps = (mots, style, fraction de fin)"""
    w=f[0]; p={**P[w],**o}; k=p.get('speed',1); L=(b-a)/k; y,sr=librosa.load(f'{D}/voix/choix3/{f}.wav',sr=16000); y=y[int(a*sr):int(b*sr)]; h=int(sr/50*k); e=np.array([np.sqrt((y[i:i+h]**2).mean()) if len(y[i:i+h]) else 0 for i in range(0,len(y),h)]); e=np.convolve(np.pad(e,1,'edge'),[.25,.5,.25],'valid'); e=np.clip((e/np.percentile(e,92)-.10)*1.15,0,1)**.75
    V.append(dict(file=f'voix/choix3/{f}.wav',**{'from':max(0,a),'to':b,'at':at},who=w,len=round(L,3),env=[round(float(q),2) for q in e],**p)); q=at
    for i,c in enumerate(caps): z=at+L*c[2] if len(c)>2 else at+L+.18; T.append([round(q,3),round(z,3),c[0],c[1]]); q=z
# voix v3 : Elias = voix 2 du casting, jeu naturel (voix/gen4.py)
say('a1',.05,2.27,.02,('À VALCENDRE,','H',.34),('tout le monde naît','h',.70),('avec un pouvoir.','h'))
say('a1',2.64,4.02,3.95,('Les plus forts','n',.40),('deviennent CHASSEURS.','c'))
say('a1',4.24,4.82,6.25,('Des héros.','n'),gain=1.5); say('a1',5.34,6.17,7.20,('Presque des DIEUX.','c'))
say('a1',6.59,7.28,9.75,('Et les faibles ?','n')); say('a1',7.59,8.24,10.85,('Les faibles…','d')); say('a1',8.36,8.98,11.85,('on les oublie.','d'))
say('a1',9.30,10.35,13.45,("Moi, c'est ELIAS.",'v')); say('a1',10.55,11.53,14.95,('Et mon pouvoir à moi…','n')); say('a1',11.64,12.30,16.50,('il est NUL.','c'))
say('a1',12.59,13.23,17.90,('Je guéris.','v'),gain=1.35); say('a1',13.33,13.85,19.05,("C'est tout.",'n'),gain=1.75)
say('a2b',0,.86,20.50,('Mais la douleur…','d'),gain=1.5); say('a2b',1.03,1.58,21.98,('elle,','n'),gain=1.45); say('a2b',1.86,2.69,22.60,('je la sens','n'),gain=1.45); say('a2b',2.78,3.60,23.42,('EN ENTIER.','c'),gain=1.5)
say('d1',0,1.47,24.58,('Alors, le cafard ?','p')); say('d1',1.77,2.54,26.75,('On recommence ?','p'),speed=.92)
say('m1',0,.80,28.10,('VAS-Y !','c',.38),('LÂCHE-TOI !','c'),speed=.85); say('m1',1.0,1.51,29.70,('De toute façon,','e'),speed=.9); say('m1',1.51,2.43,30.75,('demain','e',.30),('il a PLUS RIEN !','c'),speed=.9); say('m1',2.49,3.0,32.02,('HA HA HA !','c'),speed=.9)
say('a3',0,.72,33.30,('Ils sont CINQ.','c'),gain=1.35); say('a3',1.04,2.05,34.45,('Et ils ont compris un truc.','n'))
say('a3',2.26,2.78,37.25,('Sur moi…','d'),gain=1.7); say('a3',2.78,4.05,38.10,('ça laisse pas','n',.48),('de CICATRICE.','v'),gain=1.75); say('a3',4.38,5.43,39.95,("Alors ils s'arrêtent",'n',.62),('JAMAIS.','c'))
say('l1',0,.67,42.95,('Elias ?','e')); say('l1',1.68,2.78,44.50,("T'es rentré tard,",'e',.62),('mon cœur.','e'),speed=.85); say('l1',2.78,3.24,46.70,('Attends…','e'),speed=.9); say('l1',3.55,4.32,47.55,("C'est quoi, ce SANG ?",'e'),speed=.85)
say('e1',0,.92,48.95,("C'est rien, maman.",'e')); say('e1',1.29,2.28,50.0,('Je suis tombé.','e'),gain=1.55)
say('e2',0,1.54,51.20,('Un jour,','e',.25),('je serai CHASSEUR.','v'),speed=.92); say('e2',1.83,2.29,53.38,('Et toi…','e'),gain=1.8); say('e2',2.65,4.28,54.05,("t'auras plus jamais",'e',.38),('besoin de travailler.','e'),speed=.9,gain=1.5); say('e2',4.54,5.40,56.35,('Je te le promets.','v'),gain=1.45)
say('l2',0,1.26,57.95,('Reste en vie,','e',.50),('Elias.','e')); say('l2',2.02,3.15,60.0,("C'est tout ce que",'e',.50),('je te demande.','e'))
say('d2',0,1.60,66.10,('Tu guéris de tout,','p',.60),("c'est ça ?",'p')); say('d2',2.17,3.41,68.05,('On va voir','p',.40),('si tu guéris…','p')); say('d2',3.41,3.90,69.95,('DE ÇA.','p'),gain=1.4,room='hall')
say('e3',0,.41,71.70,('Non…','e')); say('e3',.72,1.20,72.25,('pas elle.','e')); say('e3',1.45,1.93,73.05,('PAS ELLE !','c')); say('e3',1.96,2.42,74.0,('Maman !','c')); say('e3',2.47,3.04,74.66,('MAMAN !!','c'),gain=1.5,room='hall',speed=.8)
say('l3',0,.68,75.92,('Elias…','e')); say('l3',1.37,2.45,76.95,('Ferme les yeux,','e',.55),('mon cœur.','e'),speed=.85)
say('d3',.23,2.10,95.25,("C'est…",'e',.37),("C'est QUOI, ce truc ?!",'c'))
say('a4',0,1.04,101.35,('Les médecins ont dit :','d')); say('a4',1.26,3.42,102.60,('elle ne se réveillera','n',.50),('peut-être JAMAIS.','c'),gain=1.45); say('a4',3.66,4.59,105.0,('La police a dit :','D'),gain=1.4); say('a4',4.68,5.78,106.0,("c'était un ACCIDENT.",'H'),gain=1.5)
say('a5',0,.46,107.45,('Et moi ?','d'),gain=1.95); say('a5',.94,1.68,108.35,("J'ai rien dit.",'n'),gain=1.5); say('a5',2.40,3.56,109.60,("J'ai juste COMPTÉ.",'c'),gain=1.5)
for (a,b),z,n in zip(((0.01, 0.33), (1.03, 1.45), (2.11, 2.46), (3.31, 3.7), (4.27, 4.73)),(111.0,112.05,113.1,114.15,115.25),('UN.','DEUX.','TROIS.','QUATRE.','CINQ.')): say('e4',a,b,z+.08,(n,'c'),room='hall',gain=1.6)
T.sort()
for a,b in zip(T,T[1:]): a[1]=min(a[1],b[0])
CUTS=(9.55,13.35,17.7,20.45,24.35,28,32.7,35.95,37,41.45,44.35,47.65,50.75,53.3,55.1,57.35,60.8,62.15,66,68.05,70.45,72.8,75.55,78.83,95.05,97.55,101.25,104,107.25,111,112.05,113.1,114.15,115.25,116.55)
for a in T:  # un mot ne deborde pas sur le plan suivant
    for c in CUTS:
        if c-.02<a[1]<c+.32 and a[0]<c-.3: a[1]=c
json.dump(V,open(D+'/voix/voix.json','w')); json.dump(T,open(D+'/film/soustitres.json','w'),ensure_ascii=False)
F=[dict(file='son/musique.flac',at=0,gain=.55)]; fx=lambda do,at,g,**o:F.append(dict(do=do,at=round(at,3),gain=g,**o)); son=lambda f,at,g,**o:F.append(dict(file=f'son/{f}.wav',at=round(at,3),gain=g,**o))
# --- 0-13 : plongee dans la ville, la bete, le chasseur
son('pluie',0,.30,len=20.4); son('ville',0,.42,len=20.4); son('fracture',0,.20,len=6); fx('whoosh',.05,.30,len=2.2); fx('whoosh',1.5,.26,len=1.6); fx('whoosh',2.8,.35,len=1.1); fx('sparkle',2.9,.05,len=1.0)
son('bete',4.35,.30,len=4.0); fx('rumble',4.3,.35,len=3.6); fx('step',4.6,.3); fx('step',5.0,.3); fx('step',5.4,.3); fx('ring',5.0,.10,len=1.6,freq=1480,echo=.5); fx('cloth',5.6,.25)
fx('boom',5.90,.50,len=.5); fx('crack',5.92,.35); fx('whoosh',5.92,.65,len=.9); fx('ring',6.6,.10,len=1.4,freq=1760); fx('heart',7.35,.5,dry=True); fx('heart',7.95,.5,dry=True); fx('riser',7.4,.22,len=1.12)
son('choc',H1,.85,len=4.5); fx('hit',H1,1.0); fx('crash',H1,.6,len=2.2); fx('glass',H1+.03,.30); fx('ring',H1,.22,len=2.0,freq=880); son('bete',H1+.12,.50,len=2.4,pan=.2)
for k in range(5): fx('crash',9.75+.55*k,.045,len=.9,pan=.5*(-1)**k)     # la foule qui applaudit, loin
son('neon',9.5,.10,len=8.2); fx('step',11.0,.10,pan=-.4); fx('step',11.45,.10,pan=-.3); fx('step',12.1,.10,pan=.4)
# --- 13-24 : Elias, la main, le toit
son('orange',14.3,.10); fx('heart',16.9,.28,dry=True); son('guerison',17.85,.38); fx('sparkle',18.1,.10,len=1.6); fx('ring',19.9,.07,len=1.4,freq=1318,echo=.5)
fx('wind',20.4,.22,len=21); fx('whoosh',20.75,.6,len=.75); fx('hit',21.50,.85); fx('boom',21.50,.85,len=1.6); fx('crash',21.50,.55,len=1.3); fx('ring',21.52,.30,len=1.3,freq=410); fx('ring',21.55,.18,len=1.0,freq=655,pan=.3); fx('glass',21.55,.10); fx('cloth',21.6,.4); fx('step',22.0,.35)
fx('step',24.6,.28); fx('step',25.3,.30); fx('step',26.0,.28); fx('cloth',25.9,.18)
# --- 28-37 : la bande, la gravite, l'os
fx('fire',28.05,.25,len=1.2); fx('cloth',28.4,.3); fx('tick',30.7,.10); fx('cloth',31.6,.12)
son('gravite_prise',32.72,.70); son('gravite',32.9,.75,len=3.1); fx('crack',33.4,.10,pan=.4); fx('crack',34.3,.12,pan=-.4); son('aspire',34.35,.45,len=1.6); fx('riser',34.8,.22,len=1.14)
son('os_casse',H2,1.15); fx('boom',H2,.95,len=2.0); fx('hit',H2,.9); fx('ring',H2+.02,.12,len=1.2,freq=2217); son('acouphene',H2+.1,.12,len=1.8); fx('hit',36.52,.5); fx('boom',36.52,.6,len=1.4); fx('crash',36.52,.3,len=1.0)
son('guerison',37.05,.55); son('os1',37.5,.30); fx('sparkle',37.3,.14,len=2.0); fx('ring',38.5,.10,len=1.8,freq=880,echo=.5)
fx('whoosh',38.7,.30,len=1.6); son('pluie',39.6,.32,len=2.6); fx('rumble',39.2,.22,len=2.2)
# --- 41-62 : la vitre, la cuisine
son('pluie',41.45,.30,len=1.5); fx('whoosh',41.5,.35,len=1.4); fx('glass',42.72,.06); son('pluie_vitre',42.6,.30,len=13.9); son('pluie_vitre',55.6,.30,len=5.5); son('tendre',42.7,.62,len=19.6)
fx('step',43.2,.14); fx('ring',43.75,.05,len=.6,freq=1900); fx('step',43.9,.12); fx('cloth',45.8,.14); fx('heart',47.5,.30,dry=True); fx('cloth',49.0,.10); fx('cloth',55.2,.14); fx('cloth',57.5,.30); fx('cloth',58.1,.18); fx('heart',59.2,.22,dry=True); fx('heart',60.0,.22,dry=True)
son('pluie',60.8,.30,len=18.1); son('ville',61.4,.32,len=17.5)
# --- 62-79 : le parapluie, la gravite, maman
son('parapluie',62.25,.70); fx('whoosh',62.2,.35,len=1.2); [fx('step',62.6+.46*k,.18,pan=.15*(-1)**k) for k in range(8)]; fx('boom',64.5,.55,len=2.4); fx('rumble',64.5,.40,len=3.4); fx('heart',65.2,.4,dry=True)
fx('cloth',66.3,.12); fx('ring',68.0,.05,len=1.4,freq=587,echo=.6); son('aspire',68.55,.60,len=1.6); fx('riser',69.0,.25,len=1.15)
son('gravite_prise',70.42,1.05); fx('boom',70.42,.9,len=2.4); son('gravite',70.5,.95,len=7.5); son('gravite',75.6,.75,len=3.2); fx('glass',70.7,.16,echo=.5); fx('crack',71.3,.30,pan=-.4); fx('crack',72.2,.35,pan=.4); fx('crack',73.6,.40,pan=-.3); fx('rumble',72.8,.55,len=3.0); fx('sparkle',71.0,.07,len=3)
fx('heart',75.7,.5,dry=True); fx('heart',76.6,.5,dry=True); fx('heart',77.4,.5,dry=True); fx('riser',77.3,.42,len=1.62); son('aspire',77.0,.70)
son('choc',H3,1.25,len=6.5); fx('hit',H3,1.1); fx('crash',H3,.9,len=2.6); fx('glass',H3+.05,.45,echo=.3); fx('crack',H3+.08,.5,pan=.4); fx('rumble',H3+.1,.8,len=2.2)
# --- 81-87 : le silence
son('acouphene',79.6,.34,len=6); son('pluie',81.4,.16,len=6.4); son('parapluie',82.3,.16); son('orange',83.2,.30); son('orange',83.75,.18); son('deuil',81.6,.22,len=5.6); fx('heart',84.6,.45,dry=True); fx('heart',85.7,.6,dry=True); fx('heart',86.35,.7,dry=True); fx('heart',86.85,.85,dry=True); fx('riser',86.3,.30,len=1.1); fx('ring',86.25,.14,len=1.4,freq=233)
# --- 87.4-95 : LA TRANSFORMATION (montee de 4,1 s calee sur le coup)
son('transfo',H4-4.10,1.05); fx('fire',87.4,.55,len=4.0); son('os_casse',87.62,.95); fx('hit',87.62,.7); son('os3',88.20,.85,pan=-.3); fx('whoosh',88.5,.4,len=.5); son('os2',88.75,.75,pan=.3); son('os4',89.35,.85); fx('whoosh',89.7,.55,len=.8); fx('riser',90.1,.55,len=1.38); son('aspire',89.98,.85)
son('choc',H4,1.25,len=8); fx('hit',H4,1.1); fx('boom',H4,1.1,len=3.0); fx('crash',H4,.8,len=3.0); fx('crack',H4+.05,.6,pan=-.3); fx('crack',H4+.18,.5,pan=.4); fx('glass',H4+.1,.40,echo=.3); son('rugit',H4+.55,1.15,len=5.0); fx('fire',H4+.3,.45,len=3.4); son('pluie',92.6,.26,len=8.6); son('souffle',93.6,.55)
# --- 95-101 : la peur, le bond, la poussiere
fx('step',95.5,.3); fx('step',95.95,.28); son('souffle',95.2,.30); [fx('boom',97.6+.17*k,.30+.05*k,len=.5) for k in range(6)]; [fx('crack',97.62+.17*k,.18,pan=.3*(-1)**k) for k in range(6)]; son('rugit',97.55,.80,len=1.2); fx('whoosh',97.9,.7,len=.8); fx('hit',98.57,.6); fx('boom',98.57,.8,len=1.8)
fx('freeze',98.95,.45,len=1.6); fx('sparkle',99.2,.12,len=1.8); fx('cloth',99.7,.35); fx('step',99.75,.4); son('sirene',99.0,.34,len=8.5); fx('heart',100.2,.35,dry=True)
# --- 101-111 : l'hopital
son('deuil',101.2,.60,len=10); son('neon',101.2,.10,len=9)
n=0
for k in range(62,70):
    z=1.6*(k+.30)
    if 101.3<z<110.6: son('bip',z,.26 if z<104 else .17)
son('pluie_vitre',101.2,.20,len=9.6); fx('wind',109.0,.16,len=2.2); fx('riser',109.9,.22,len=1.1); fx('heart',109.2,.35,dry=True)
# --- 111-121.5 : il compte, le titre
for k,z in enumerate((111.0,112.05,113.1,114.15,115.25)): son('compte',z,.62+.06*k,len=2.6 if k==4 else 1.6); fx('boom',z,.45+.06*k,len=1.0)
fx('fire',111,.18,len=6); son('aspire',115.25,.45,len=1.3); fx('hit',116.55,.7); fx('ring',116.62,.20,len=1.6,freq=233); son('os2',116.62,.5); fx('riser',116.6,.30,len=.64)
son('choc',TT,1.05,len=4.2); fx('hit',TT,.9); fx('crash',TT,.5,len=2.0); son('fracture',TT,.40,len=4.2); son('os_casse',TT+1.22,.55); fx('sparkle',TT+1.3,.12,len=1.0)
for k in range(7): fx('tick',TT+1.8+.09*k,.16,pan=.35-.11*k)
fx('whoosh',TT+2.6,.40,len=1.6)
json.dump(dict(length=FIN,voices=[{k:v for k,v in q.items() if k not in('who','len','env')} for q in V],fx=F,slow=[[7.0,H1-.02],[34.9,H2-.02]],duck=1.5,music=dict(hits=[H1,H2,H4,TT],cuts=[dict(at=0,len=FIN,gain=1,**{'from':0})],file='son/morceau_cale.wav',gain=.5)),open(D+'/sound.json','w'),ensure_ascii=False,indent=0)
print(len(V),'voix',len(T),'sous-titres',len(F),'bruits'); bad=[(a['at']+a['len'],b['at'],a['file'][-8:]) for a,b in zip(V,V[1:]) if a['at']+a['len']>b['at']+.02]; print('chevauchements',bad); print('parole',round(sum(v['len'] for v in V)/FIN*100),'%')
