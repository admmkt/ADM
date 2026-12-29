"""Decupagem das aulas. Cada plano: tempo, cenário, câmera, atores, movimento e textos. Lido pelo Blender (aula.py) e pela montagem (comp.py)."""
import json,os
from roteiros import PROF,R
AQUI=os.path.dirname(os.path.abspath(__file__))
def mov(reel):return json.load(open(f'{AQUI}/voz/{reel}.mov.json'))
def A(q,x=0,y=0,giro=0,rig='aula',olha=0,fala=True,sob=0.,cor=None,escala=1.,mudo=False,**k):return dict(q=q,x=x,y=y,giro=giro,rig=rig,olha=olha,fala=fala,sob=sob,cor=cor,escala=escala,**k)
def C(x=0,z=8,W=9,D=36,alt=None,**k):return dict(x=x,z=z,W=W,D=D,alt=z if alt is None else alt,**k)   # alt: altura da câmera (z é para onde ela aponta)
def P(t0,t1,set,cam,at,tit=None,mov=None,**k):return dict(t0=t0,t1=t1,set=set,cam=cam,at=at,tit=tit,mov=mov or ((0,0,0,1),(0,0,2.,1)),**k)
F={}
def filme(reel):
    m=mov(reel);T=[c[0] for c in m['cenas']];T.append(T[-1]+m['cenas'][-1][1]);pl=F[reel](T,m);pl.sort(key=lambda p:(bool(p.get('banco')),p['t0']))
    for i,p in enumerate(pl):p['i']=i
    tudo=pl;pl=[p for p in pl if not p.get('banco')]
    assert abs(pl[0]['t0'])<1e-6 and abs(pl[-1]['t1']-T[-1])<1e-6 and all(abs(a['t1']-b['t0'])<1e-6 for a,b in zip(pl,pl[1:])),'planos com buraco'
    return tudo,m
def quatro_luzes(T,m):
    BT=lambda s:('botoes',['frente','lado','baixo','cima'],s);L=[]
    L.append(P(0,T[1],'luz',C(0,7.9,9.4),[A('teo',2.1,0,-6,'orbita',olha=-8),A('lia',-2.3,-1,8,olha=8)],[('Herói ou vilão?',0),('Depende da luz.',1)],((0,0,-2,1),(0,0,2.5,1)),ov=[BT(None)]))
    for i,(s,a,b) in enumerate((('frente','Luz de frente:','confiável.'),('lado','Luz de lado:','esconde algo.'),('baixo','Luz de baixo:','vilão.'),('cima','Luz de cima:','mistério.')),1):
        c=T[i]+1.45;t=[(a,0),(b,1)]
        L.append(P(T[i],c,'luz',C(-.1,7.5,8.0),[A('teo',2.0,0,-6,s,olha=-8),A('lia',-2.0,-1,8,olha=10,sob=.3)],t,((0,0,0,1),(.3,0,3,1)),ov=[BT(s)]+([('mono','> O Poderoso Chefão (1972)')] if s=='cima' else [])))
        L.append(P(c,T[i+1],'luz',C(0,7.9,4.7),[A('teo',-.42,0,0,s,sob={'frente':.35,'lado':-.35,'baixo':-.8,'cima':-.2}[s],humor=s)],t,((0,-.1,0,1),(0,.1,5,1)),ov=[BT(s)]+([('mono','> O Poderoso Chefão (1972)')] if s=='cima' else []),lampada=s))
    L.append(P(T[5],T[6],'luz',C(0,10.3,7.0),[A('lia',0,-1,0,olha=0,sob=.3)],[('O rosto é o mesmo.',0),('A luz mudou.',1)],((0,0,0,1),(0,0,2,1)),ov=[('grade',[2,4,6,8],['frente','lado','baixo','cima'])]))
    c=T[6]+1.5
    L.append(P(T[6],c,'luz',C(0,8.1,5.6),[A('lia',0,0,0,'lanterna_baixo',olha=0,sob=.2)],[('Apaga tudo.',0),('Usa a lanterna.',1)],((0,0,0,1),(0,0,2,1)),escuro=.35,ov=[('mono','> quarto escuro + lanterna do celular')]))
    L.append(P(c,T[7],'luz',C(0,8.1,5.6),[A('teo',-.42,0,0,'lanterna',sob=-.1)],[('Apaga tudo.',0),('Usa a lanterna.',1)],((0,0,0,1),(0,0,2,1)),escuro=.2,ov=[('lanterna',),('mono','> quarto escuro + lanterna do celular')]))
    L.append(P(T[7],T[8],'luz',C(0,8.6,11.6),[A('teo',2.3,0,-6,olha=-6),A('lia',-2.3,-.6,8,olha=6)],[('Herói ou vilão?',0),('Você escolhe.',1)],((0,0,0,1),(0,0,4,1)),fim='salva e testa com a lanterna'))
    return L
F['quatro-luzes']=quatro_luzes
import importlib
for _m in('leva1','leva2','leva3','rota','retratos'):
    if os.path.exists(f'{AQUI}/{_m}.py'):importlib.import_module(_m)
