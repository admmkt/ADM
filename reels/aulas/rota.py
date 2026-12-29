"""Caso de uso do app Rota Segura do Goes: rua à noite, celulares com as telas do app e a decupagem."""
import os,math,functools,numpy as np,cv2
from filmes import A,C,P,F,AQUI
import efeitos as E
from textos import cola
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
def vulto_(K,I,p,t,q):
    """silhueta de capuz andando ao fundo, contra a névoa; p['vulto'](t): aproximação de 0 a 1"""
    neblina(K,I,p,t,q)
    if not p.get('vulto'):return
    u=p['vulto'](t);c=p['cam'];y=40-9*u;X,Y,d,k=K.proj(c,(4.9-.9*u,y,0));M=K.camada(c,q,d);k*=M[0,0];X,Y=M[0,0]*X+M[0,2],M[1,1]*Y+M[1,2];w=t*5.2*(1 if u<1 else 0);s=math.sin(w);b=.10*abs(math.cos(w));m=np.zeros((K.H,K.W),np.uint8)
    T=lambda ps:[np.array([[(X+a*k)*16,(Y-(z+b)*k)*16] for a,z in ps],np.int32)];pol=lambda ps:cv2.fillPoly(m,T(ps),255,cv2.LINE_AA,4)
    for l,f in((-1,max(0,s)*.45),(1,max(0,-s)*.45)):pol([(l*.12,4.9),(l*1.15,4.9),(l*1.02,2.4),(l*.98,.35+f),(l*1.25,.05+f),(l*.32,.05+f),(l*.36,2.4)])
    pol([(-1.18,4.2),(1.18,4.2),(1.3,5.6),(1.42,7.4),(1.25,8.1),(.75,8.5),(-.75,8.5),(-1.25,8.1),(-1.42,7.4),(-1.3,5.6)])
    for l in(-1,1):pol([(l*1.1,8.15),(l*1.55,7.6),(l*1.82,6.3),(l*1.5,5.1),(l*1.05,4.9),(l*1.0,5.4),(l*1.3,6.2),(l*1.0,7.4)])
    pol([(1.02*math.sin(a)*(1-.10*math.cos(a)),9.35+(1.28 if math.cos(a)>0 else 1.15)*math.cos(a)) for a in np.linspace(0,2*math.pi,48)])
    g=cv2.GaussianBlur(m,(0,0),2.6).astype(np.float32)[...,None]/255;h=cv2.GaussianBlur(m,(0,0),8).astype(np.float32)[...,None]/255;I*=1-g;I+=g*(np.array([9,11,18],np.float32)+np.array([70,86,120],np.float32)*np.clip(1-h*1.12,0,1))
def cena_rua(t0,t1,at,tit,cam=None,vulto=None,**k):
    """vulto(t): distância percorrida pela sombra atrás dela, 0 a 1; None: rua vazia"""
    return P(t0,t1,'rua',cam or C(0,8.2,9.2,D=20,alt=8.6),at,tit,k.pop('mov',((0,0,0,1),(0,0,1.2,1))),vulto=vulto,dfundo=46,semfeixe=True,fundo=vulto_,foco=(1.3,.5,0),**k)
def rota(T,m):
    L=lambda x=0,**k:A('lia',x,0,0,rua,amb=.32,emi=.012,**k)
    G=[(0,'junto','solto',{})]
    a=[cena_rua(T[0],T[1],[L(olha=0)],[('Uma rua escura.',0),('Um dia comum.',1)])]
    a.append(cena_rua(T[1],T[2],[L(-1.3,olha=7,sob=.2,medo=1.,gestos=G)],[('Tem alguém',0),('me seguindo.',1)],vulto=lambda t:S_((t-T[1])/3.8)))
    a.append(cena_rua(T[2],T[3],[L(-1.9,olha=8,sob=.1,medo=.8,gestos=G)],[('Um toque.',0),('Só isso.',1)],vulto=lambda t:1.,ov=[('fone','botao',735,980,900,-4)]))
    a.append(P(T[3],T[4],'direcao',C(0,8.6,8.4),[A('caio',-1.75,0,0,sirene,olha=7,sob=.6,medo=.7)],[('No silencioso?',0),('Toca mesmo assim.',1)],ov=[('fone','alarme',735,1000,880,4)]))
    a.append(P(T[4],T[5],'direcao',C(0,8.2,10.4),[A('caio',-2.6,0,6,olha=6),A('bento',2.5,-.2,-5,olha=-6)],[('Localização',0),('ao vivo.',1)],ov=[('fone','mapa',540,1010,760,0)]))
    a.append(cena_rua(T[5],T[6],[L(0),A('caio',-3.3,.6,0,rua,amb=.32,emi=.012,olha=6),A('bento',3.5,.8,0,rua,amb=.32,emi=.012,olha=-6)],[('A ajuda',0),('chegou.',1)],C(0,8.0,12.6,D=26,alt=8.6)))
    a.append(cena_rua(T[6],T[7],[L(-1.75)],[('Cadastre antes',0),('de precisar.',1)],ov=[('fone','contatos',735,980,900,-3)]))
    a.append(cena_rua(T[7],T[8],[L(0)],[('Quem recebe',0),('o seu alerta?',1)],fim='admmkt.github.io/rota-segura'))
    return a
F['rota-segura']=rota
