"""Caso de uso do app Rota Segura do Goes: rua à noite, celulares com as telas do app e a decupagem."""
import os,math,functools,numpy as np,cv2
from filmes import A,C,P,F,AQUI
import efeitos as E
from textos import cola,linha,PAPEL
S_=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
def rua(a,t,p):
    x,y=a['x'],a['y'];al=(x,y,8.2)
    return [((x-6,y-11,15.5),al,1750,2.6,'#ffd9a4'),((x+9,y-9,9),al,420,7,'#7fa0ff'),((x+6.5,y+6.5,14.5),(x,y,8),1500,2.2,'#ffb45c'),((x-6.5,y+6.5,13.5),(x,y,8),1100,2.2,'#6f93ff')]
def sirene(a,t,p):
    x,y=a['x'],a['y'];al=(x,y,8.2);k=.5+.5*math.cos((t-p['t0'])*2*math.pi*1.6)
    return [((x-7,y-12,15.5),al,1500,3.6,'#ffeeda'),((x+3,y-9,5.5),al,620*k,3.,'#ff2a24'),((x+6.5,y+6.5,14.5),(x,y,8),1150,2.2,'#ffb84a'),((x-6.5,y+6.5,13.5),(x,y,8),950,2.2,'#ffb84a')]
@functools.lru_cache(None)
def aparelho(nome,h):
    """celular de frente com a tela do app; devolve RGBA pré-multiplicado com sombra"""
    a=cv2.imread(f'{AQUI}/telas/{nome}.png')[...,::-1];w=round(h*a.shape[1]/a.shape[0]);a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);b=round(h*.016);s=70;W,H=w+2*b+2*s,h+2*b+2*s
    def rr(x0,y0,x1,y1,r):
        m=np.zeros((H*2,W*2),np.uint8);q=[int(v*2) for v in(x0,y0,x1,y1)];r=int(r*2);cv2.rectangle(m,(q[0]+r,q[1]),(q[2]-r,q[3]),255,-1);cv2.rectangle(m,(q[0],q[1]+r),(q[2],q[3]-r),255,-1)
        for X in(q[0]+r,q[2]-r):
            for Y in(q[1]+r,q[3]-r):cv2.circle(m,(X,Y),r,255,-1)
        return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
    e=h*.05;f0=rr(s-3,s-3,W-s+3,H-s+3,e+b+3);f1=rr(s,s,W-s,H-s,e+b);t=rr(s+b,s+b,s+b+w,s+b+h,e);T=np.zeros((H,W,3),np.float32);T[s+b:s+b+h,s+b:s+b+w]=a
    c=np.linspace(168,96,H)[:,None,None]*np.ones((1,W,3),np.float32);c=c*(1-f1)+f1*np.array([12,12,14.]);c=c*(1-t)+T*t;so=cv2.GaussianBlur(f0,(0,0),24)[...,None]*.75;al=f0+so*(1-f0);return np.dstack([c*f0,al*255]).astype(np.float32)
def fone(K,I,p,t,t0,nome,x=540,y=1000,h=1000,ang=0.,ini=0.,troca=()):
    """celular em primeiro plano (x,y = centro). troca: [(segundo, tela)]"""
    u=t-t0-ini
    if u<=0:return
    for s,n in troca:
        if u>=s:nome=n
    a=aparelho(nome,h);k=K.sai3(u/.4);H,W=a.shape[:2];tr=4*math.sin(t*70) if nome=='alarme' and (t*1.6)%1<.5 else 0
    M=cv2.getRotationMatrix2D((W/2,H/2),ang+1.2*math.sin(t*1.3),1);M[0,2]+=x-W/2+tr;M[1,2]+=y-H/2+(1-k)*900+6*math.sin(t*1.7)
    b=cv2.warpAffine(a,M,(K.W,K.H),flags=cv2.INTER_LINEAR);I*=1-b[...,3:]/255;I+=b[...,:3]
E.fone=fone
def neblina(K,I,p,t,q):
    """névoa iluminada no fim da rua: recorta o vulto"""
    c=p['cam'];x,y,_,_=K.proj(c,(2.2,60,9));M=K.camada(c,q,c['D']+60);x,y=M[0,0]*x+M[0,2],M[1,1]*y+M[1,2];r=np.roll(E.RUIDO,(int(t*3),int(t*9)),(0,1));r=cv2.resize(r,(K.W,K.W));r=np.vstack([r,r[::-1]])[:K.H];g=np.exp(-((K.X_-x)/330)**2-((K.Y_-y)/300)**2)*(1+.12*r)
    I+=(255-np.clip(I,0,255))*g[...,None]*np.array([.34,.42,.62],np.float32)
def silhueta(K,I,q,p,x,y,z,esc=1.,passo=0.,anda=0.,luz=(70,86,120),sentado=False):
    """pessoa de capuz, sem rosto. passo: fase da caminhada"""
    c=p['cam'];X,Y,d,k=K.proj(c,(x,y,z));M=K.camada(c,q,d);k*=M[0,0]*esc;X,Y=M[0,0]*X+M[0,2],M[1,1]*Y+M[1,2];s=math.sin(passo)*anda;b=.10*abs(math.cos(passo))*anda;m=np.zeros((K.H,K.W),np.uint8)
    T=lambda ps:[np.array([[(X+a*k)*16,(Y-(z+b)*k)*16] for a,z in ps],np.int32)];pol=lambda ps:cv2.fillPoly(m,T(ps),255,cv2.LINE_AA,4)
    if sentado:pol([(-1.35,-3),(1.35,-3),(1.3,5.6),(-1.3,5.6)])
    for l,f in() if sentado else ((-1,max(0,s)*.45),(1,max(0,-s)*.45)):pol([(l*.12,4.9),(l*1.15,4.9),(l*1.02,2.4),(l*.98,.35+f),(l*1.25,.05+f),(l*.32,.05+f),(l*.36,2.4)])
    pol([(-1.18,4.2),(1.18,4.2),(1.3,5.6),(1.42,7.4),(1.25,8.1),(.75,8.5),(-.75,8.5),(-1.25,8.1),(-1.42,7.4),(-1.3,5.6)])
    for l in(-1,1):pol([(l*1.1,8.15),(l*1.55,7.6),(l*1.82,6.3),(l*1.5,5.1),(l*1.05,4.9),(l*1.0,5.4),(l*1.3,6.2),(l*1.0,7.4)])
    pol([(1.02*math.sin(a)*(1-.10*math.cos(a)),9.35+(1.28 if math.cos(a)>0 else 1.15)*math.cos(a)) for a in np.linspace(0,2*math.pi,48)])
    g=cv2.GaussianBlur(m,(0,0),2.6).astype(np.float32)[...,None]/255;h=cv2.GaussianBlur(m,(0,0),8).astype(np.float32)[...,None]/255;I*=1-g;I+=g*(np.array([9,11,18],np.float32)+np.array(luz,np.float32)*np.clip(1-h*1.12,0,1))
def vulto_(K,I,p,t,q):
    """silhueta andando ao fundo, contra a névoa; p['vulto'](t): aproximação de 0 a 1"""
    neblina(K,I,p,t,q)
    if p.get('vulto'):u=p['vulto'](t);silhueta(K,I,q,p,4.9-.9*u,40-9*u,0,1.,t*5.2,float(u<1))
def cena_rua(t0,t1,at,tit,cam=None,vulto=None,**k):
    """vulto(t): distância percorrida pela sombra atrás dela, 0 a 1; None: rua vazia"""
    return P(t0,t1,'rua',cam or C(0,8.2,9.2,D=20,alt=8.6),at,tit,k.pop('mov',((0,0,0,1),(0,0,1.2,1))),vulto=vulto,dfundo=46,semfeixe=True,fundo=vulto_,foco=(1.3,.5,0),**k)
def aviso(K,I,p,t,t0,ls,y=470,tam=30,ini=.2):
    """linhas pequenas de aviso"""
    k=min(1,(t-t0-ini)/.3)
    if k>0:
        for i,l in enumerate(ls):cola(I,linha(l,'mb',tam,PAPEL),32,y+i*tam*1.35,k)
E.aviso=aviso
@functools.lru_cache(None)
def _marca():
    a=cv2.imread(f'{AQUI}/telas/marca.png',-1).astype(np.float32);a=a[...,[2,1,0,3]];a[...,:3]*=a[...,3:]/255;return cv2.resize(a,(620,round(620*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
def marca(K,I,p,t,t0):
    """marca do app, aviso e assinatura do fecho"""
    k=(t-t0-.7)/.35
    if k<=0:return
    a=_marca();cola(I,a,60,484+(1-K.sai3(k))*30,min(1,k))
    A_=linha('PIRES','h',46,(255,176,0));B=linha('film_','h',46,PAPEL);w=A_.shape[1]+B.shape[1]-48;cola(I,A_,(K.W-w)/2,1672,min(1,k));cola(I,B,(K.W-w)/2+A_.shape[1]-48,1672,min(1,k))
E.marca=marca
def sombra(K,I,p,t,t0):
    """escurece o alto do quadro, para a marca e o aviso ficarem legíveis"""
    k=min(1,max(0,(t-t0-.3)/.5))*.82;I*=1-k*np.clip((900-K.Y_)/170,0,1)[...,None]
E.sombra=sombra
AVISO=['Cena simulada. Precisa de internet','nos dois celulares. Emergência: 190.']
def rota(T,m):
    L=lambda x=0,**k:A('lia',x,0,0,rua,amb=.32,emi=.012,**k)
    J=[(0,'junto','solto',{})];pal=lambda i,f:m['cenas'][i][2]+m['cenas'][i][3]*f
    def anda(t,p):u=(t-p['t0'])/(p['t1']-p['t0']);return (0,0,3.4-6.8*u,1.03)
    a=[cena_rua(T[0],T[1],[L(0,anda=lambda t:t*.92,passo=1.)],[('Uma noite',0),('como outra.',1)],camf=anda,qa=lambda t,p:(0,0,0,1.),ov=[('aviso',['cena simulada'])])]
    a.append(cena_rua(T[1],T[2],[L(-1.3,olha=7,sob=.2,medo=1.,gestos=J)],[('Tem alguém',0),('me seguindo.',1)],vulto=lambda t:S_((t-T[1])/(T[2]-T[1]))*.8))
    q=pal(2,.36)-T[2];a.append(cena_rua(T[2],T[3],[L(-1.9,olha=8,sob=.1,medo=.9,gestos=J)],[('Um toque.',0),('Só isso.',1)],vulto=lambda t:.8+.2*S_((t-T[2])/3),ov=[('fone','botao',735,980,900,-4,0.,((q,'toque'),(q+.35,'escura'),(q+1.5,'enviando')))]))
    a.append(P(T[3],T[4],'direcao',C(0,8.6,8.4),[A('caio',-1.75,0,0,sirene,olha=7,sob=.5,medo=1.25)],[('No silencioso?',0),('Toca mesmo assim.',1)],ov=[('fone','alarme',735,1000,880,4)]))
    a.append(P(T[4],T[5],'direcao',C(0,8.2,10.4),[A('caio',-2.75,0,6,olha=6,medo=.75),A('bento',2.6,-.2,-5,olha=-6,medo=.75)],[('Localização',0),('ao vivo.',1)],ov=[('fone','mapa0',540,980,700,0,0.,((1.2,'mapa1'),(2.4,'mapa2'),(3.6,'mapa3')))]))
    a.append(cena_rua(T[5],T[6],[L(0),A('caio',-3.45,.6,0,rua,amb=.32,emi=.012,olha=6),A('bento',3.6,.8,0,rua,amb=.32,emi=.012,olha=-6)],[('A ajuda',0),('chegou.',1)],C(0,8.0,12.6,D=26,alt=8.6)))
    a.append(cena_rua(T[6],T[7],[L(-1.75)],[('Cadastre antes',0),('de precisar.',1)],ov=[('fone','contatos',735,980,900,-3)]))
    a.append(cena_rua(T[7],T[8],[L(0)],[('Quem recebe',0),('o seu alerta?',1)],fim='admmkt.github.io/rota-segura',ov=[('marca',),('aviso',AVISO,640,30,1.1)]))
    return a
F['rota-segura']=rota
PISCA=lambda t:(max(0,math.sin(t*7.5))**2,max(0,-math.sin(t*7.5))**2)
def viatura(a,t,p):
    """luz da rua com o giroflex vermelho e azul da polícia, fora de quadro"""
    x,y=a['x'],a['y'];al=(x,y,8.2);r,b=PISCA(t);return rua(a,t,p)[:1]+[((x+9,y-7,9),al,300+900*b,5,'#4a78ff'),((x-9,y-3,9),al,60+800*r,5,'#ff3a30'),((x+6.5,y+6.5,14.5),(x,y,8),700+1100*b,2.2,'#5a86ff'),((x-6.5,y+6.5,13.5),(x,y,8),500+1100*r,2.2,'#ff5040')]
def giroflex(K,I,p,t,q):
    """clarão da viatura nas laterais"""
    r,b=PISCA(t)
    for x,k,c in((-60,r,(1.,.16,.12)),(K.W+60,b,(.2,.36,1.))):g=np.exp(-((K.X_-x)/300)**2-((K.Y_-900)/620)**2)*k*.8;I+=(255-np.clip(I,0,255))*g[...,None]*np.array(c,np.float32)
def volante(a,t,p):
    x,y=a['x'],a['y'];al=(x,y,8.2);k=.5+.5*math.sin(t*2.1)
    return [((x-6,y-11,14.5),al,1500,2.6,'#ffe0b4'),((x+8,y-9,9),al,330+260*k,5,'#7fa0ff'),((x+6.5,y+6.5,13.5),(x,y,8),900+700*k,2.2,'#ffb45c'),((x-6.5,y+6.5,12.5),(x,y,8),800,2.2,'#6f93ff')]
def fora(K,I,p,t,q):
    """claridade da rua no vidro de trás: recorta o passageiro"""
    c=p['cam'];x,y,_,_=K.proj(c,(-1.5,40,9));k=.8+.2*math.sin(t*2.1);g=np.exp(-((K.X_-x)/420)**2-((K.Y_-y)/330)**2);I+=(255-np.clip(I,0,255))*g[...,None]*np.array([.50,.40,.30],np.float32)*k
def cena_carro(t0,t1,tit,passageiro=None,medo=0.,cam=None,**k):
    """Téo ao volante, de frente, visto pelo para-brisa; passageiro(t): o quanto se inclina para a frente, 0 a 1"""
    def entre(K,I,p,t,q,nc):
        if nc=='casco' and passageiro:u=passageiro(t);silhueta(K,I,q,p,-.75+.25*u+.05*math.sin(t*1.7),5.6-2.6*u,-.9-.1*u+.06*math.sin(t*9),1.04,luz=(170,130,86),sentado=True)
    def an(nc,t,p):return dict(z=.035*math.sin(t*9)+.02*math.sin(t*23),x=.02*math.sin(t*5))
    g=[(0,'volante','volante',dict(olha=k.pop('olha',0)))]
    return P(t0,t1,'carro_dentro',cam or C(.75,8.0,9.4,D=20,alt=8.6),[A('teo',2.7,0,0,volante,amb=.32,emi=.012,medo=medo,sob=.2,gestos=g)],tit,k.pop('mov',((0,0,0,1),(0,0,1.,1))),camadas={'casco':(7,1.6),'bancos':(1.6,.6),'painel':(-3,.4)},anima=an,entre=entre,fundo=fora,qa=lambda t,p:(-.02*math.sin(t*5),1.35-.03*math.sin(t*9),0,1.),dfundo=80,semfeixe=True,foco=(5.,0,0),**k)
def motorista(T,m):
    pal=lambda i,f:m['cenas'][i][2]+m['cenas'][i][3]*f;q=pal(2,.68)-T[2]
    a=[cena_carro(T[0],T[1],[('Última corrida',0),('da noite.',1)],lambda t:0.,ov=[('aviso',['cena simulada'])])]
    a.append(cena_carro(T[1],T[2],[('Mudou o destino.',0),('Algo errado.',1)],lambda t:S_((t-T[1]-.4)/2.2),medo=1.,olha=-7))
    a.append(cena_carro(T[2],T[3],[('Por cima do app',0),('de corrida.',1)],lambda t:1.,medo=1.,ov=[('fone','corrida',340,980,900,4,0.,((q,'corrida_toque'),(q+.35,'escura'),(q+1.15,'corrida_env')))]))
    a.append(P(T[3],T[4],'producao',C(0,8.6,8.8),[A('dora',-1.95,0,0,sirene,olha=7,sob=.5,medo=1.2)],[('Carro, cor e placa',0),('no alerta.',1)],ov=[('fone','alarme_teo',740,1000,880,4)]))
    casa=lambda i,tit,ov,**k:P(T[i],T[i+1],'producao',C(0,8.6,8.8),[A('dora',-1.95,0,0,olha=7,**k)],tit,ov=ov)
    a.append(casa(4,[('O carro dele,',0),('ao vivo.',1)],[('fone','mapa0',740,1000,880,3,0.,((1.2,'mapa1'),(2.5,'mapa2'),(3.8,'mapa3')))],sob=.2,medo=1.35))
    a.append(casa(5,[('Celular desligado?',0),('Fica o último ponto.',1)],[('fone','mapa2',740,1000,880,3,0.,((pal(5,.5)-T[5],'historico'),))],sob=.2,medo=1.35))
    a.append(cena_rua(T[6],T[7],[A('teo',-1.9,0,0,viatura,amb=.32,emi=.012,olha=6),A('dora',2.1,.2,0,viatura,amb=.32,emi=.012,olha=-6)],[('Encontrado.',0),('Está bem.',1)],C(0,8.0,10.4,D=26,alt=8.6),frente=giroflex))
    a.append(cena_carro(T[7],T[8],[('Cadastre o carro',0),('e os contatos.',1)],fim='admmkt.github.io/rota-segura',ov=[('sombra',),('fone','veiculo',290,1125,670,3,.3),('marca',),('aviso',AVISO,640,30,1.1)]))
    return a
F['rota-motorista']=motorista
