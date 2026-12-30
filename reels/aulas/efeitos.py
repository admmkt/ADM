"""Feixes volumétricos, poeira e gráficos sobre a imagem. K é o módulo comp."""
import math,functools,numpy as np,cv2
from textos import *
_n=np.tile(np.random.default_rng(9).normal(size=(600,600)).astype(np.float32),(2,2));RUIDO=cv2.GaussianBlur(_n,(0,0),14)[300:900,300:900];RUIDO/=RUIDO.std()
# (origem, alvo, abertura, cor, força)
FEIXE={'animacao':[((-6.4,6,16),(2,0,2),.17,(255,196,114),.38)],'luz':[((5.3,3.7,13.9),(-1,0,3),.17,(255,190,70),.42),((-6.2,3.,10.2),(1,-1,6),.30,(255,226,180),.16)],'direcao':[((6,8,14.5),(-2,0,2),.17,(255,184,74),.4)],'camera':[((6.4,5,15.5),(-2,0,2),.17,(255,192,102),.36)],'som':[((-6.4,5,16),(2,0,2),.16,(111,214,192),.34)],'ilha':[((6.4,6,16),(-2,0,2),.17,(154,134,255),.36)],'producao':[((-6.4,6,16),(2,0,2),.17,(255,154,90),.38)]}
def feixes(K,I,p,t,q,f):
    if p.get('semfeixe'):return
    e=.25 if p.get('escuro') else .55 if p.get('lampada') else 1.
    for o,al,ab,cor,fo in p.get('feixes') or FEIXE.get(p['set'],[]):
        c=p['cam'];a=K.proj(c,o);b=K.proj(c,al);M=K.camada(c,q,c['D']+2);T=lambda z:((M[0,0]*z[0]+M[0,2])/4,(M[1,1]*z[1]+M[1,2])/4);x0,y0=T(a);x1,y1=T(b);d=math.hypot(x1-x0,y1-y0);ux,uy=(x1-x0)/d,(y1-y0)/d;X,Y=K.X_[:K.H//4,:K.W//4]-x0,K.Y_[:K.H//4,:K.W//4]-y0;u=X*ux+Y*uy;v=-X*uy+Y*ux;w=6+np.maximum(u,0)*ab*1.35;g=np.exp(-(v/w)**2*1.6)*np.clip(u/12,0,1)*np.exp(-np.maximum(u,0)/(d*.75))*(.55+.45*np.cos(v/w*7)*.4+.25);r=np.roll(RUIDO,(int(t*9),int(-t*14)),(0,1))[:K.H//4,:K.W//4];g=np.clip(g*(1+.22*r),0,1)*fo*f*e;g=cv2.resize(g.astype(np.float32),(K.W,K.H))[...,None];I+=(255-np.clip(I,0,255))*g*(np.array(cor,np.float32)/255)
_r=np.random.default_rng(4);PO=np.c_[_r.uniform(-9,9,130),_r.uniform(-24,9,130),_r.uniform(0,20,130),_r.uniform(.5,1.3,130),_r.uniform(0,6.3,130)]
def poeira(K,I,p,t,q):
    if p.get('sempoeira'):return
    c=p['cam'];L=np.zeros((K.H//2,K.W//2),np.float32)
    for x,y,z,s,f in PO:
        x=c['x']+((x+.35*math.sin(t*.5+f)+t*.12+9)%18-9)*c['W']/10;z=c['z']+((z+.25*math.sin(t*.7+f*2)+t*.10)%20-10)*c['W']/10;X,Y,d,k=K.proj(c,(x,y,z));M=K.camada(c,q,d);X,Y=(M[0,0]*X+M[0,2])/2,(M[1,1]*Y+M[1,2])/2;b=abs(d-c['D'])/c['D'];r=(.8+s*.5+b*9)*(10/c['W'])**.5;br=(.5+.5*math.sin(t*1.7*s+f*3))*.65/(1+(b*3.2)**2)
        if 0<X<K.W//2 and 0<Y<K.H//2:cv2.circle(L,(int(X*16),int(Y*16)),max(12,int(r*16)),float(br),-1,cv2.LINE_AA,4)
    L=cv2.resize(cv2.GaussianBlur(L,(0,0),1.),(K.W,K.H))[...,None];I+=(255-np.clip(I,0,255))*L*np.array([1,.80,.48],np.float32)*(.4 if p.get('escuro') else .62)
def botoes(K,I,p,t,t0,nomes,on):
    n=len(nomes);w=(960-16*(n-1))//n
    for i,s in enumerate(nomes):cola(I,caixa(w,84,s,on==s or (isinstance(on,(list,tuple)) and s in on)),60+i*(w+16),1340,1,1+.06*max(0,1-(t-t0)/.25)*(on==s))
def mono(K,I,p,t,t0,s,y=None):
    u=(t-t0-.5);y=y or 466
    if u>0:n=int(u*34);cola(I,linha(s[:n]+('_' if t%1<.55 else ''),'mb',36,PAPEL),32,y)
def grade(K,I,p,t,t0,ids,nomes):
    for j,(i,s) in enumerate(zip(ids,nomes)):
        u=(t-t0-.1-.16*j)/.25
        if u<=0:continue
        q=K.planos[i];im=mini(K,i,(q['t0']+q['t1'])/2);x,y=60+(j%2)*488,452+(j//2)*298;a=np.dstack([im,np.full(im.shape[:2],255,np.float32)]);cola(I,a,x,y,min(1,u*2),1+.12*(1-K.sai3(u)));cola(I,caixa(170,54,s,True),x+12,y+218,min(1,u*2))
@functools.lru_cache(None)
def mini(K,i,t,w=472,h=286,cx=540,cy=850,z=1.):
    a=np.clip(K.acaba(K.cena3d(K.planos[i],t),K.planos[i],t),0,255).astype(np.float32);ww=900/z;hh=ww*h/w;r=a[int(cy-hh/2):int(cy+hh/2),int(cx-ww/2):int(cx+ww/2)];r=cv2.resize(r,(w,h),interpolation=cv2.INTER_AREA);cv2.rectangle(r,(0,0),(w-1,h-1),tuple(float(v) for v in LINHA),4);return r
def lanterna(K,I,p,t,t0):
    w=-1.2+(t-p['t0'])*1.75;c=p['cam'];X,Y,d,k=K.proj(c,(math.sin(w)*1.75,-3.,8.5+math.cos(w)*2.3));M=K.camada(c,K.mov(p,t),d);x,y=M[0,0]*X+M[0,2],M[1,1]*Y+M[1,2];cx,cy=K.W/2,860;g=np.exp(-(((K.X_-x)**2+(K.Y_-y)**2)/(2*70**2)))[...,None];I+=(255-I)*g*np.array([.88,.94,1.])*.95
    an=math.atan2(cy-y,cx-x);R=lambda a,b:(x+a*math.cos(an)-b*math.sin(an),y+a*math.sin(an)+b*math.cos(an));P=lambda l:[np.array([R(*q) for q in l],np.float32).reshape(-1,1,2).__mul__(16).astype(np.int32)];cv2.fillPoly(I,P([(-128,-36),(8,-36),(8,36),(-128,36)]),(34,32,38),cv2.LINE_AA,4);cv2.polylines(I,P([(-128,-36),(8,-36),(8,36),(-128,36)]),True,(150,146,156),4,cv2.LINE_AA,4);q=R(-10,-14);cv2.circle(I,(int(q[0]),int(q[1])),11,(255,255,255),-1,cv2.LINE_AA)
def fim(K,I,p,t,t0,s):
    u=(t-t0-.9)/.3
    if u>0:
        tm=40
        while larg('> '+s,'mb',tm)>940:tm-=2
        a=linha('> '+s,'mb',tm,PAPEL);cola(I,a,(K.W-a.shape[1])/2,1590,min(1,u))

# ---------- cor de cinema
def _tom(x,som,luz,sat=1.,con=1.,exp=1.):
    x=np.clip(x*exp,0,1);l=(x@np.array([.3,.59,.11],np.float32))[...,None];y=l+(x-l)*sat;y=(y-.42)*con+.42;k=np.clip(l*1.25,0,1);return np.clip(y*(np.array(som,np.float32)*(1-k)+np.array(luz,np.float32)*k),0,1)
TOM=dict(romance=lambda x:_tom(x**.86,(1.12,.92,.74),(1.16,1.0,.76),1.12,.94,1.06),terror=lambda x:_tom(x,(.42,.86,.52),(.72,1.12,.62),.45,1.25,.62),ficcao=lambda x:_tom(x,(.34,.52,1.45),(1.32,.62,1.25),.75,1.16,.92),matrix=lambda x:_tom(x,(.45,.95,.55),(.72,1.16,.62),.6,1.12,.88),neutro=lambda x:x)
def cores(x,p,t):
    g=p['cor'](t,p) if callable(p['cor']) else p['cor']
    if isinstance(g,str):return TOM[g](x)
    if g and g[0]=='faixas':
        n=len(g[1]);w=x.shape[1]//n;y=x.copy()
        for i,s in enumerate(g[1]):
            y[:,i*w:(i+1)*w]=TOM[s](x[:,i*w:(i+1)*w])
            if i:y[:,i*w-3:i*w+3]=(.94,.9,.82)
        return y
    return sum(k*TOM[s](x) for s,k in g if k>.01)
# ---------- telão do estúdio
def telao(K,I,t,p,q,im,x=70,y=498,w=940,prof=8.,brilho=1.):
    """im: imagem RGB; x,y,w em pixels do quadro final com a câmera parada"""
    h=round(im.shape[0]*w/im.shape[1]);c=p['cam'];M=K.camada(c,q,c['D']+prof);M0=K.camada(c,(0,0,0,1),c['D']+prof);T=lambda X,Y:((X-M0[0,2])/M0[0,0]*M[0,0]+M[0,2],(Y-M0[1,2])/M0[1,1]*M[1,1]+M[1,2]);a=T(x,y);b=T(x+w,y+h);P=lambda e:np.array([[a[0]-e,a[1]-e],[b[0]+e,a[1]-e],[b[0]+e,b[1]+e],[a[0]-e,b[1]+e]],np.float32)
    # halo do telão na parede
    g=np.zeros((K.H//8,K.W//8,3),np.float32);md=im.reshape(-1,3).mean(0)*.55+np.array([40,28,8]);cv2.fillPoly(g,[(P(20)/8).astype(np.int32)],tuple(float(v) for v in md));g=cv2.resize(cv2.GaussianBlur(g,(0,0),16),(K.W,K.H));I+=(255-np.clip(I,0,255))*g/255*.55
    cv2.fillPoly(I,[(P(17)*16).astype(np.int32)],(20,19,23),cv2.LINE_AA,4);cv2.polylines(I,[(P(17)*16).astype(np.int32)],True,(74,70,80),3,cv2.LINE_AA,4);A=np.float32([[(b[0]-a[0])/im.shape[1],0,a[0]],[0,(b[1]-a[1])/im.shape[0],a[1]]]);r=cv2.warpAffine(np.dstack([im.astype(np.float32)*brilho,np.full(im.shape[:2],255,np.float32)]),A,(K.W,K.H),flags=cv2.INTER_AREA if w<im.shape[1] else cv2.INTER_LINEAR);k=r[...,3:]/255;I*=1-k;I+=r[...,:3]
def tv(fn,**k):
    """fundo de plano com telão; fn(K,t,p)->imagem"""
    return lambda K,I,p,t,q:telao(K,I,t,p,q,fn(K,t,p),**k)
def de_banco(nome,h=.56,cy=900,z=1.,cor=None,w=940):
    """conteúdo do telão: outro plano filmado; h: proporção altura/largura"""
    def f(K,t,p):
        b=K.BANCO[nome];d=b['t1']-b['t0'];tb=b['t0']+min(d-1e-3,(t-p['t0'])%d);x=K.acaba(K.cena3d(b,tb),dict(b,brilho=0),tb) # o brilho entra uma vez só, no quadro final
        if cor:x=TOM[cor(t,p) if callable(cor) else cor](np.clip(x,0,255).astype(np.float32)/255)*255
        ww=K.W/z;hh=ww*h;y0=int(max(0,cy-hh/2));x0=int((K.W-ww)/2);return cv2.resize(np.clip(x[y0:int(y0+hh),x0:int(x0+ww)],0,255),(w,round(w*h)),interpolation=cv2.INTER_AREA)
    return f
# ---------- desenho técnico (telão)
class Lousa:
    """desenho em âmbar sobre preto, com suavização"""
    def __init__(s,w=940,h=526,grade=True):
        from PIL import Image,ImageDraw
        s.e=2;s.w,s.h=w,h;s.im=Image.new('RGB',(w*2,h*2),(15,12,9));s.d=ImageDraw.Draw(s.im)
        if grade:
            for x in range(0,w,47):s.d.line((x*2,0,x*2,h*2),fill=(30,24,16),width=2)
            for y in range(0,h,47):s.d.line((0,y*2,w*2,y*2),fill=(30,24,16),width=2)
    def lin(s,ps,c=AMB,l=5):s.d.line([(x*2,y*2) for x,y in ps],fill=c,width=l*2,joint='curve')
    def pol(s,ps,c=AMB):s.d.polygon([(x*2,y*2) for x,y in ps],fill=c)
    def circ(s,x,y,r,c=AMB,l=0):s.d.ellipse(((x-r)*2,(y-r)*2,(x+r)*2,(y+r)*2),fill=None if l else c,outline=c if l else None,width=l*2)
    def ret(s,x,y,w,h,c=AMB,r=8,l=0):s.d.rounded_rectangle((x*2,y*2,(x+w)*2,(y+h)*2),r*2,fill=None if l else c,outline=c if l else None,width=l*2)
    def txt(s,x,y,t,z=34,c=PAPEL,k='mb',al='l'):f=fonte(k,z*2);w=f.getlength(t);s.d.text((x*2-(w/2 if al=='c' else w if al=='r' else 0),y*2),t,font=f,fill=c)
    def cam(s,x,y,a=0,c=PAPEL,z=1.):
        r=math.radians(a);R=lambda u,v:(x+(u*math.cos(r)-v*math.sin(r))*z,y+(u*math.sin(r)+v*math.cos(r))*z);s.pol([R(-34,-20),R(12,-20),R(12,20),R(-34,20)],c);s.pol([R(12,-9),R(32,-20),R(32,20),R(12,9)],c)
    def fecha(s):
        from PIL import Image
        return np.asarray(s.im.resize((s.w,s.h),Image.LANCZOS)).astype(np.float32)
def lousa(fn,w=940,h=526):
    def f(K,t,p):L=Lousa(w,h);fn(L,t-p['t0'],p['t1']-p['t0']);return L.fecha()
    return f
def etiquetas(K,I,p,t,t0,ls,y=470):
    """rótulos lado a lado"""
    n=len(ls);w=K.W//n
    for i,s in enumerate(ls):
        k=K.sai3((t-t0-.35-.12*i)/.25);lw=int(larg(s,'mb',36))+44;cola(I,caixa(lw,66,s,True),i*w+(w-lw)/2,y,k)
