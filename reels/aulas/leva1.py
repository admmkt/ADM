"""Decupagem: cor, selfie, foco, ângulo, regra dos 180°."""
import math
from filmes import A,C,P,F
import efeitos as E
from efeitos import tv,lousa,de_banco,AMB,PAPEL,APAG
import numpy as np
E_=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
M0=((0,0,0,1),(0,0,2.5,1))
def professor(t0,t1,set,q,tit,fundo=None,x=0,cz=10.25,W=7.4,outros=(),**k):
    """professor em meio corpo diante do telão"""
    return P(t0,t1,set,C(0,cz,W),[A(q,x,0,0,olha=0)]+list(outros),tit,k.pop('mov',M0),fundo=fundo,props='limpo' if fundo else None,**k)
def dupla(t0,t1,set,a,b,tit,W=8.6,cz=7.6,**k):
    return P(t0,t1,set,C(0,cz,W),[A(a,-2.05,0,6,olha=7),A(b,2.05,-.3,-5,olha=-6)],tit,k.pop('mov',M0),**k)
def fecho(t0,t1,set,at,tit,cta,**k):
    n=len(at);xs={1:[0],2:[-2.3,2.3],3:[-3.4,0,3.4]}[n];return P(t0,t1,set,C(0,8.6,11.6),[A(q,x,-.2*i,(5 if x<0 else -5 if x>0 else 0),olha=(5 if x<0 else -5 if x>0 else 0)) for i,(q,x) in enumerate(zip(at,xs))],tit,((0,0,0,1),(0,0,4,1)),fim=cta,**k)
def cor_e_historia(T,m):
    def cena(t0,t1,tit,cor,W=8.8,**k):return P(t0,t1,'escritorio',C(0,7.7,W),[A('caio',-2.1,0,6,olha=9,fala=False),A('nina',2.1,-.3,-4,olha=-9,fala=False)],tit,k.pop('mov',M0),cor=cor,**k)
    L=[cena(T[0],T[1],[('Mesma cena.',0),('Três filmes.',1)],lambda t,p:('faixas',['romance','terror','ficcao']) if t>.0 else 'neutro',ov=[('etiquetas',['romance','terror','ficção'])])]
    for i,(s,a,b) in enumerate((('romance','Quente e clara:','romance.'),('terror','Verde e escura:','terror.'),('ficcao','Azul com rosa:','ficção científica.')),1):
        L.append(cena(T[i],T[i+1],[(a,0),(b,1)],s,W=7.6,mov=((0,0,0,1),(.25*(-1)**i,0,4,1))))
    L.append(P(T[4],T[5],'luz',C(0,9.6,8.2),[A('lia',-1.9,0,6,olha=7),A('caio',2.0,-.2,-5,olha=-6)],[('Ninguém mexeu',0),('no cenário.',1)],M0,fundo=tv(de_banco('cena',.5,870)),props='limpo'))
    def esfria(t,p):u=E_((t-T[5]-.5)/2.6);return [('romance',1-u),('terror',u)]
    L.append(cena(T[5],T[6],[('A cor esfria.',0),('O clima muda.',1)],esfria,mov=((0,0,0,1),(0,0,6,1))))
    L.append(P(T[6],T[7],'luz',C(0,7.9,6.4),[A('lia',0,0,0)],[('Você sente antes',0),('de entender.',1)],M0,cor=lambda t,p:(lambda u:[('neutro',1-u),('matrix',u)])(E_((t-T[6]-.2)/.7)),fundo=chuva_codigo,ov=[('mono','> Matrix (1999)')]))
    L.append(fecho(T[7],T[8],'direcao',['lia','caio'],[('Define a cor',0),('antes de gravar.',1)],'salva pra usar na próxima cena'))
    L.append(dict(cena(0,4.4,None,'neutro',W=9.4),banco=True,nome='cena'));return L
F['cor-e-historia']=cor_e_historia
def chuva_codigo(K,I,p,t,q):
    G='01ABCDEF#$PIRESFILM<>/{}';k=min(1,(t-p['t0'])/.8);r=lambda n:(math.sin(n*127.1+11.7)*43758.5453)%1
    for i in range(27):
        h=int((t*12*(.35+r(i)*.5)+r(i+50)*70)%60)
        for j in range(12):
            y=h-j
            if 0<=y<48:E.cola(I,E.linha(G[int(r(i*31+y*7+int(t*2.4))*len(G))%len(G)],'mb',30,(120,255,150),0,False),i*40-22,y*40,k*(1-j/12)*.55)
# ---------- selfie
def selfie(T,m):
    D0=5.2
    def rosto(t0,t1,D,tit,quem='teo',W=3.9,**k):
        Df=D if callable(D) else (lambda t:D);c=C(0,8.25,W);return P(t0,t1,k.pop('set','luz'),c,[A(quem,-.42,0,0,fala=k.pop('fala',False),relevo=1.7,sob=k.pop('sob',0.),fn=lambda a,h,t,p:h.update(bojo=max(0,(1/Df(t)-1/36)/(1/4.3-1/36))))],tit,((0,0,0,1),(0,0,0,1)),camt=lambda t,p:C(0,8.25,W,D=Df(t)),qa=lambda t,p:(0,0,0,1),camf=lambda t,p:(0,0,0,1+.30*(1-1/(1+5/max(4,Df(t))))),props='limpo',**k)
    osc=lambda t:4.6*(36/4.6)**(.5+.5*math.cos(t*2.1))
    L=[rosto(T[0],T[1],osc,[('O rosto muda.',0),('Ninguém encostou.',1)],ov=[('distancia',osc)])]
    L.append(rosto(T[1],T[2],lambda t:4.3+.25*math.sin(t*2),[('De perto:',0),('o nariz cresce.',1)],sob=.5,ov=[('distancia',lambda t:4.3)]))
    L.append(rosto(T[2],T[3],lambda t:max(4.3,4.3*(36/4.3)**E_((t-T[2]-.2)/1.2)),[('De longe:',0),('tudo volta.',1)],ov=[('distancia',lambda t:max(4.3,4.3*(36/4.3)**E_((t-T[2]-.2)/1.2)))]))
    L.append(dupla(T[3],T[4],'luz','lia','teo',[('Não é a lente.',0),('É a distância.',1)]))
    def esquema(L,t,d):
        u=E_((t-1.0)/.8);cx=140+0*u;hx=430+250*0;P_=E.PAPEL
        for y,xh,a,b,s in((110,300,'20 cm','32 cm','orelha 60% mais longe'),(318,690,'200 cm','212 cm','orelha só 6% mais longe')):
            if y>200 and t<2.0:continue
            L.cam(80,y);L.circ(xh,y,70,(222,150,105));L.circ(xh-72,y+8,20,(240,170,125));L.circ(xh+4,y+4,22,(180,105,70));L.circ(xh-34,y-18,9,(20,14,10));L.lin([(118,y+8),(xh-94,y+8)],AMB,6);L.txt((118+xh-94)/2,y-44,a,30,AMB,al='c');L.lin([(118,y+100),(xh+4,y+100)],P_,4);L.lin([(xh+4,y+30),(xh+4,y+108)],P_,3);L.txt(min(xh+30,520),y+80,b+' · '+s if y<200 else '',28,P_)
            if y>200:L.txt(126,y+56,b+' · '+s,28,P_)
    L.append(professor(T[4],T[5],'luz','lia',[('Perto da câmera,',0),('o nariz vem antes.',1)],tv(lousa(esquema))))
    L.append(professor(T[5],T[6],'luz','lia',[('Selfie engana.',0),('Seu nariz não é assim.',1)],tv(de_banco('perto',.56,760))))
    dz=lambda t:4.6*(30/4.6)**(.5*E_((t-T[6]-1.35)/.45)+.5*E_((t-T[6]-2.0)/.45))
    L.append(rosto(T[6],T[7],dz,[('Dá dois passos',0),('e usa o zoom.',1)],set='camera',fala=True,ov=[('distancia',dz)]))
    L.append(P(T[7],T[8],'luz',C(0,8.6,11.6),[A('lia',-2.3,0,5,olha=5),A('teo',2.3,-.2,-5,olha=-5)],[('Tira as duas',0),('e compara.',1)],((0,0,0,1),(0,0,4,1)),fim='manda pra quem vive fazendo selfie'))
    b=rosto(0,3,lambda t:4.3,None,sob=.4);b.update(banco=True,nome='perto');L.append(b);return L
F['selfie-engana']=selfie
def distancia(K,I,p,t,t0,fn):
    d=fn(t)*6;s=f'{int(round(d/5)*5)} cm da câmera';E.cola(I,E.caixa(470,72,s,True),305,1340)
E.distancia=distancia
# ---------- foco
def foco(T,m):
    seq=lambda a,b,t0,d=.8:lambda t,p:(lambda u:tuple((np.array(x,dtype=object) if 0 else ([i*(1-u)+j*u for i,j in zip(x,y)] if isinstance(x,list) else x*(1-u)+y*u)) for x,y in zip(a,b)))(E_((t-t0)/d))
    at=lambda gt=None,gc=None:[A('teo',-1.35,-3,4,gestos=gt),A('nina',2.7,8.,-6,olha=-4,gestos=gc)];G=lambda t0,*g:[(t0+x[0],x[1],x[2],x[3] if len(x)>3 else {}) for x in g]
    FR=(9.,5.,[.3,8.5]);TR=(3.,2.,[8.5,.2]);c=C(0,7.9,6.9)
    L=[P(T[0],T[1],'camera',c,at(G(T[0],(0,'explica','solto'),(.85,'aberta','aberta',dict(sob=.5)),(2.05,'cintura','solto',dict(sob=.3,tomba=3))),G(T[0],(0,'cintura','solto'),(1.5,'acena','cintura',dict(sob=.6)),(3.,'cintura','solto'))),[('Você olhou',0),('pra onde eu mandei.',1)],((0,0,0,1),(0,0,1.5,1)),foco=FR),
       P(T[1],T[2],'camera',c,at(G(T[1],(0,'solto','solto'),(.2,'explica','solto'),(.95,'cintura','baixo',dict(olha=8,sob=.4)),(2.0,'cintura','solto',dict(olha=8,tomba=3)),(3.3,'solto','solto',dict(olha=2))),G(T[1],(0,'cintura','solto'),(.9,'acena','cintura',dict(olha=0,sob=.7,boca=.35,tomba=-4)),(2.7,'cintura','cintura',dict(olha=0,sob=.3)))),[('Ela estava ali',0),('o tempo todo.',1)],((0,0,1.5,1),(.2,0,3,1)),foco=seq(FR,TR,T[1]+.55),ov=[('mira',[(T[1]+1.4,790,860)])])]
    def esq(L,t,d):
        y=265;L.cam(70,y,0,PAPEL,1.3);u=.5-.5*math.cos(max(0,t-.6)*1.7);xf=250+520*u;L.pol([(110,y-12),(110,y+12),(900,y+190),(900,y-190)],(34,27,16));L.ret(xf-34,60,68,410,(92,64,8),4);L.lin([(xf,60),(xf,470)],AMB,6)
        for x,n in((250,'perto'),(510,'meio'),(770,'longe')):
            k=min(1,abs(x-xf)/130);r=44+26*k;c=tuple(int(a*(1-k)+b*k) for a,b in zip((255,232,190),(84,70,50)));L.circ(x,y-26,r*.62,c);L.pol([(x-r,y+76),(x-r*.6,y+14),(x+r*.6,y+14),(x+r,y+76)],c);L.txt(x,y+112,n,30,AMB if k<.4 else APAG,al='c')
    L.append(professor(T[2],T[3],'camera','teo',[('Uma distância nítida.',0),('O resto desfoca.',1)],tv(lousa(esq))))
    L.append(P(T[3],T[4],'camera',c,at(G(T[3],(0,'solto','solto',dict(olha=8)),(1.8,'cintura','solto',dict(olha=8,acena=2))),G(T[3],(0,'cintura','cintura',dict(olha=0)),(.2,'explica','cintura',dict(olha=0)),(1.25,'conta','cintura',dict(olha=0,sob=.4)),(2.1,'aberta','cintura',dict(olha=0)),(2.95,'cintura','cintura',dict(olha=-5,sob=.3)))),[('O olhar procura',0),('o que está nítido.',1)],((.2,0,3,1),(.5,0,9,1)),foco=TR))
    at2=[A('caio',1.5,-3,-5,fala=False,olha=0,gestos=G(T[4],(0,'peito','peito',dict(olha=1)),(3.,'solto','peito',dict(olha=-9,sob=.8,tomba=-3)),(3.6,'aberta','cintura',dict(olha=-9,sob=.8)))),A('dora',-2.6,8.5,5,olha=0,fala=False,gestos=G(T[4],(0,'cintura','cintura',dict(olha=7,sob=-.7)),(1.5,'explica','explica',dict(olha=0,sob=.8,boca=.3,tomba=4)),(2.7,'cintura','cintura',dict(olha=5,sob=.2)))) ]
    L.append(P(T[4],T[5],'neutro',c,at2,[('Revela um segredo',0),('sem cortar.',1)],((0,0,0,1),(-.2,0,3,1)),foco=lambda t,p:seq(FR,TR,T[4]+1.1)(t,p) if t<T[4]+2.9 else seq(TR,FR,T[4]+3.1)(t,p)))
    def passos(L,t,d):
        for i,(a,b) in enumerate((('1','abre a lente (f/1.8)'),('2','chega perto'),('3','afasta o fundo'))):
            k=E_((t-.55-.75*i)/.3);y=70+i*142
            if k>0:L.ret(60,y,88,88,AMB,14);L.txt(104,y+12,a,54,(15,12,9),'h','c');L.txt(180,y+16,b,48,PAPEL,'h')
    L.append(professor(T[5],T[6],'camera','teo',[('Pra desfocar:',0),('três passos.',1)],tv(lousa(passos))))
    t1,t2=T[6]+1.75,T[6]+2.75
    L.append(P(T[6],T[7],'camera',c,at(G(T[6],(0,'solto','solto'),(.25,'explica','solto'),(1.6,'aberta','aberta',dict(sob=.5)),(2.9,'cintura','baixo',dict(olha=8))),G(T[6],(0,'cintura','cintura',dict(olha=0)),(1.9,'cintura','solto'),(2.6,'acena','cintura',dict(olha=0,sob=.7,boca=.3)))),[('No celular:',0),('toca na tela.',1)],M0,foco=lambda t,p:seq(TR,FR,t1,.45)(t,p) if t<t2 else seq(FR,TR,t2,.45)(t,p),ov=[('mira',[(t1,330,860),(t2,790,860)]),('celular',)]))
    L.append(fecho(T[7],T[8],'camera',['teo','nina'],[('O foco decide',0),('o que o público sabe.',1)],'marca quem só filma no automático'));f=L[-1]['at'];f[0]['gestos']=G(T[7],(0,'explica','solto'),(1.,'aberta','aberta',dict(sob=.5)),(2.4,'acena','solto',dict(olha=0,sob=.5)));f[1]['gestos']=G(T[7],(0,'cintura','cintura'),(1.3,'cintura','solto',dict(olha=-6)),(2.6,'cintura','acena',dict(olha=0,sob=.5,boca=.25)));return L
F['foco-segredo']=foco
def mira(K,I,p,t,t0,ls):
    import cv2
    for a,x,y in ls:
        u=(t-a)/.25
        if 0<=t-a<1.3:
            s=int(110+50*(1-min(1,u)));o=min(1,(1.3-(t-a))*3)
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):cv2.polylines(I,[np.int32([(x+i*s,y+j*s-j*46),(x+i*s,y+j*s),(x+i*s-i*46,y+j*s)])],False,tuple(float(v)*o+60*(1-o) for v in AMB),7,cv2.LINE_AA)
E.mira=mira
def celular(K,I,p,t,t0):
    import cv2
    x0,y0,x1,y1=52,455,1028,1420;m=np.zeros((K.H,K.W),np.float32);cv2.rectangle(m,(x0,y0),(x1,y1),1.,-1);I*=(.16+.84*m)[...,None];cv2.rectangle(I,(x0,y0),(x1,y1),(30,29,34),22,cv2.LINE_AA);cv2.rectangle(I,(x0-11,y0-11),(x1+11,y1+11),(120,116,126),3,cv2.LINE_AA);cv2.circle(I,(540,y1-64),36,(245,245,245),-1,cv2.LINE_AA);cv2.circle(I,(540,y1-64),46,(245,245,245),4,cv2.LINE_AA)
E.celular=celular
# ---------- ângulo
def angulo(T,m):
    baixo=dict(x=0,z=8.4,W=8.2,D=17,alt=1.0);alto=dict(x=0,z=6.9,W=10.6,D=17,alt=16.5)
    s=lambda t0,t1,c,tit,q='bento',set='direcao',**k:P(t0,t1,set,dict(c),[A(q,0,0,0,fala=k.pop('fala',False),sob=k.pop('sob',0.),olha=0,gestos=[(t0-1,*(('cintura','cintura') if q=='bento' else ('solto','solto')),{})])],tit,k.pop('mov',((0,0,0,1),(0,0,1.2,1))),props='limpo',**k)
    L=[dupla(T[0],T[1],'direcao','caio','bento',[('Quem manda',0),('nessa cena?',1)]),
       s(T[1],T[2],baixo,[('Câmera baixa:',0),('gigante.',1)],sob=-.6),s(T[2],T[3],alto,[('Câmera alta:',0),('indefeso.',1)],sob=.8),
       s(T[3],T[4],C(0,7.6,6.6),[('Na altura dos olhos:',0),('iguais.',1)]),
       dupla(T[4],T[5],'direcao','bento','caio',[('Mesma pose.',0),('Outra câmera.',1)])]
    L.append(professor(T[5],T[6],'direcao','caio',[('No diálogo,',0),('mostra quem manda.',1)],tv(lado(('baixo','alto'),('de baixo: manda','de cima: obedece'),yl=22))))
    L.append(P(T[6],T[7],'direcao',dict(baixo,W=7.6),[A('caio',0,0,0)],[('Cidadão Kane',0),('filmou assim.',1)],((0,0,0,1),(0,0,1.5,1)),props='limpo',ov=[('mono','> 1941')]))
    L.append(fecho(T[7],T[8],'direcao',['caio','bento'],[('Antes de gravar:',0),('quem manda?',1)],'comenta: gigante ou indefeso?'))
    [b.update(gestos=[(L[i]['t0']-1,'cintura','cintura',{})]) for i in(0,4) for b in L[i]['at'] if b['q']=='bento'];b=s(0,3,dict(baixo,W=6.6),None,sob=-.6);b.update(banco=True,nome='baixo');L.append(b);b=s(0,3,dict(alto,W=8.2),None,q='teo',sob=.8);b.update(banco=True,nome='alto');L.append(b);return L
F['angulo-e-poder']=angulo
def lado(ns,rot,h=560,cy=860,z=1.25,yl=None):
    """dois planos lado a lado no telão"""
    fs=[de_banco(n,h/466,cy,z,w=466) for n in ns]
    def f(K,t,p):
        a=np.zeros((h,940,3),np.float32)
        for i,g in enumerate(fs):
            im=g(K,t,p)[:h];a[:im.shape[0],i*474:i*474+466]=im;q=E.linha(rot[i],'mb',30,PAPEL,3);E.cola(a,q,i*474+233-q.shape[1]/2,h-60 if yl is None else yl)
        return a
    return f
# ---------- regra dos 180
def regra(T,m):
    def close(t0,t1,q,vira,tit,x=0,**k):return P(t0,t1,k.pop('set','escritorio'),C(0,7.9,5.4),[A(q,(-.35 if vira else .35)+x,0,(-16 if vira else 16),espelho=vira,fala=False,olha=5,relevo=1.,perfil=-1 if vira else 1)],tit,((0,0,0,1),(0,0,1.,1)),**k)
    ti=[('Por que isso',0),('parece estranho?',1)];h=(T[0]+T[1])/2
    L=[close(T[0],h,'lia',False,ti),close(h,T[1],'teo',False,ti)]
    L.append(professor(T[1],T[2],'direcao','caio',[('Os dois olham',0),('pro mesmo lado.',1)],tv(lado(('lia-d','teo-d'),('plano 1  →','plano 2  →')))))
    par=lambda:[A('lia',-2.2,0,14,fala=False,olha=6,perfil=1),A('teo',2.2,0,-14,espelho=True,fala=False,olha=6,perfil=-1)]
    L.append(P(T[2],T[3],'escritorio',C(0,7.6,9.0),par(),[('Na sala, estão',0),('frente a frente.',1)],((0,0,0,1),(0,0,2.5,1))))
    def mapa(errado):
        def f(L,t,d):
            cx,cy=470,215;k=E_((t-.3)/.7);
            if errado:L.pol([(20,0),(920,0),(920,cy),(20,cy)],(52,18,14))
            else:L.pol([(20,cy),(920,cy),(920,526),(20,526)],(44,33,8))
            for i in range(int(23*k)):L.lin([(20+i*40,cy),(44+i*40,cy)],AMB,7)
            for x,n,c,s in((250,'LIA',(255,150,170),1),(690,'TÉO',(120,196,255),-1)):L.circ(x,cy,48,c);L.pol([(x+s*44,cy-18),(x+s*74,cy),(x+s*44,cy+18)],c);L.txt(x,cy-20,n,30,(15,12,9),'h','c')
            w=E_((t-.5)/2.2)*2*math.pi/2;a=(math.pi*.80-w*.6*math.pi/1.0*.35*3 if not errado else 0)
            if errado:a=math.pi*.5-E_((t-.4)/1.4)*math.pi
            else:a=math.pi*(.5+.30*math.cos(t*1.5))
            X,Y=cx+330*math.cos(a),cy+(235 if not errado or math.sin(a)>0 else 165)*math.sin(a);L.cam(X,Y,math.degrees(math.atan2(cy-Y,cx-X)),PAPEL if not errado or a>0 else (255,90,60),1.25);L.txt(36,470 if not errado else 24,'lado da câmera' if not errado else 'lado errado',32,AMB if not errado else (255,110,80))
        return f
    L.append(professor(T[3],T[4],'direcao','caio',[('Existe uma linha',0),('entre os dois.',1)],tv(lousa(mapa(False)))))
    c=T[4]+1.9;c2=(c+T[5])/2;ti=[('Do mesmo lado:',0),('um olha pro outro.',1)]
    L+=[professor(T[4],c,'direcao','caio',ti,tv(lousa(mapa(False)))),close(c,c2,'lia',False,ti),close(c2,T[5],'teo',True,ti)]
    c=T[5]+1.5;ti=[('Cruzou a linha?',0),('A conversa quebra.',1)]
    L+=[professor(T[5],c,'direcao','caio',ti,tv(lousa(mapa(True)))),close(c,c+1.1,'teo',True,ti),close(c+1.1,T[6],'lia',True,ti,cor=lambda t,p:'neutro')]
    L.append(P(T[6],T[7],'direcao',C(0,7.9,6.4),[A('caio',0,0,0)],[('Regra dos 180°',0),('Quebra só de propósito.',1)],M0))
    L.append(fecho(T[7],T[8],'direcao',['lia','caio','teo'],[('Escolhe um lado',0),('e fica nele.',1)],'salva antes de gravar diálogo'))
    for q in('lia','teo'):b=close(0,3,q,False,None);b.update(banco=True,nome=q+'-d');L.append(b)
    return L
F['regra-180']=regra
