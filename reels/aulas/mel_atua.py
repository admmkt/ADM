"""Atuação da Mel: o pulo com e sem cada truque da animação, conversa, gestos e o balanço do cabelo. Tempos em segundos."""
import math,functools,numpy as np
SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def mix(a,b,k):
    if isinstance(a,dict) or isinstance(b,dict):
        a,b=a or {},b or {};return {q:mix(a.get(q,ZERO.get(q)),b.get(q,ZERO.get(q)),k) for q in {*a,*b}}
    if a is None or b is None:return b if k>.5 else a
    if isinstance(a,(tuple,list)):return tuple(x+(y-x)*k for x,y in zip(a,b))
    return a+(b-a)*k
ZERO=dict(baixa=0.,qx=0.,qy=0.,quad=(0,0,0),col=(0,0,0),cab=(0,0,0),estica=1.,z=0.,x=0.,giro=0.,incl=0.,rola=0.,sobr=0.,brava=0.,sorri=.5,boca=0.,larga=.5,pisca=0.,feliz=0.,olhar=(0,0),peE=(0,0,0,0),peD=(0,0,0,0),joelho=.28,alvo=(.42,.10,-.80),cot=(.5,-1,0),garra=.25,aponta=0.,leque=0.,cabelo=(0,0,0,0),ombro=0.)
B=lambda alvo,cot=(.5,-1,0),**k:dict(alvo=alvo,cot=cot,garra=k.pop('garra',.25),**k)
def dois(b,**k):return {**ZERO,'brE':b,'brD':b,**k}
# ---- poses do pulo
NEU=dois(B((.40,.10,-.82)),sorri=.5)
ENC=dois(B((.50,-.62,-.52),(.5,-.2,.6)),baixa=.44,qy=.05,quad=(15,0,0),col=(18,0,0),cab=(-26,0,0),sorri=.1,sobr=-.5,olhar=(0,.6),estica=.90)
SAI=dois(B((.42,.12,.90),(1,-.3,.1),garra=.05,leque=.6),cab=(-8,0,0),peE=(-.03,-.05,0,30),peD=(-.03,-.05,0,30),baixa=-.05,sorri=.9,boca=.5,sobr=.6,olhar=(0,.5),estica=1.17)
TOPO=dois(B((.80,.12,.52),(.4,-.6,-.8),garra=0.,leque=1.),peE=(.10,-.18,.34,34),peD=(.05,.12,.24,14),joelho=.7,sorri=1.,boca=.85,sobr=1.,cab=(-3,0,5),col=(-5,0,0),estica=1.)
CAI=dois(B((.66,.05,.80),(1,-.3,.1),garra=0.,leque=1.),peE=(.02,.05,0,-8),peD=(.02,.05,0,-8),sorri=.8,boca=.6,sobr=.9,cab=(10,0,0),olhar=(0,-.6),estica=1.13)
BAT=dois(B((.72,.40,-.42),(.8,-.5,.4),garra=.1,leque=.6),baixa=.50,qy=.04,quad=(12,0,0),col=(16,0,0),cab=(-10,0,0),joelho=.5,pisca=.9,sorri=.8,boca=.12,sobr=-.4,estica=.80)
SOB=dois(B((.52,.20,-.76)),sorri=1.,sobr=.7,estica=1.05,baixa=-.03,cab=(-4,0,0))
C_=2.3;U0,U1=.86,1.50;ALT=.80   # ciclo, saída do chão, chegada, altura
KEY=[(0.,NEU),(.22,NEU),(.56,ENC),(.76,ENC),(U0,SAI),(1.10,TOPO),(1.24,TOPO),(U1-.02,CAI),(U1+.09,BAT),(U1+.17,BAT),(1.98,SOB),(2.22,NEU),(C_,NEU)]
def altura(u,ritmo=True):
    k=(u-U0)/(U1-U0)
    if not 0<k<1:return 0.
    return ALT*(1-(2*k-1)**2) if ritmo else ALT*(1-abs(2*k-1))
def corpo(u,ante,amassa):
    i=max(j for j in range(len(KEY)) if KEY[j][0]<=u+1e-9);i=min(i,len(KEY)-2);a,b=KEY[i],KEY[i+1];P=mix(a[1],b[1],SS(a[0],b[0],u))
    if not ante and u<U0:P=mix(NEU,SAI,SS(U0-.10,U0,u))
    if not amassa:P['estica']=1.
    return P
def pulo(u,ante=1,amassa=1,atraso=1,ritmo=1,vida=1):
    """pose no instante u do ciclo; vida=0 é o boneco duro"""
    u=min(max(u,0),C_-1e-6)
    if not vida:return dict(dois(B((.36,.05,-.86)),sorri=.12,garra=.2),z=altura(u,False))
    P=corpo(u,ante,amassa);P['z']=altura(u,ritmo)
    if atraso:
        Q=corpo(max(0,u-.07),ante,amassa)
        for l in('brE','brD'):P[l]=Q[l]
        P['cabelo']=(0,0,mola('p',round(u,4),ante,amassa,ritmo),0);P['cabelo']=(0,0,P['cabelo'][2],.5*max(0,P['cabelo'][2]))
    return P
@functools.lru_cache(None)
def _mola_pulo(ante,amassa,ritmo):
    dt=1/240;h=lambda u:3.2*corpo(u%C_,ante,amassa)['estica']-corpo(u%C_,ante,amassa)['baixa']+altura(u%C_,ritmo);y,v=h(0),0.;o=[]
    for i in range(int(2*C_/dt)):
        H=h(i*dt);v+=dt*(210*(H-y)-9*v);y+=dt*v;o.append(H-y)
    return o[len(o)//2:]
def mola(k,u,*a):o=_mola_pulo(*a);return float(np.clip(-.55*o[min(len(o)-1,int(u*240))],-.10,.20))
def segue(f,t,k=95,c=5.5,ini=1.6):
    """atraso de mola de um sinal f(t): devolve f - mola"""
    dt=1/120;n=int(ini/dt);y=f(t-ini);v=0.
    for i in range(n+1):s=f(t-ini+i*dt);v+=dt*(k*(s-y)-c*v);y+=dt*v
    return f(t)-y
# ---- conversa
rnd=lambda n:(math.sin(n*127.1+11.7)*43758.5453)%1
def vivo(t,m,base=None,forca=1.):
    """respiração, peso trocando de perna, cabeça que acompanha a fala, piscadas e boca"""
    BO,L=m['boca'],m['larga'];f=min(len(BO)-1,int(t*30));fala=[q for q in m['falas'] if q['a']-.02<=t<q['a']+q['d']];env=float(np.mean(BO[max(0,f-5):f+6])) if fala else 0.;w=lambda v,k:.6*math.sin(t*v+k)+.4*math.sin(t*v*1.7+k*2.3)
    n=t/2.4+.3;i=int(n);u=(n-i)*2.4-rnd(i)*1.2;pis=max(0,1-abs(u-.10)/.10) if 0<u<.2 else 0;qx=.055*math.sin(t*1.15+.6)*forca
    def cx(s):g=min(len(BO)-1,max(0,int(s*30)));return .6*math.sin(s*1.9)+.4*math.sin(s*3.2)
    P=dois(B((.40,.12,-.80)),qx=qx,quad=(0,-38*qx,0),baixa=.012+.012*math.sin(t*2.1),col=(1.5*math.sin(t*2.1)+3*env,34*qx+1.6*w(1.3,.2),2.5*w(.8,1)),cab=(-5*env+2*w(1.1,.7),6*w(.9,.3)*forca,-26*qx+3.2*w(1.5,.4)),boca=float(BO[f]) if fala else 0.,larga=float(L[f]) if fala else .5,pisca=pis,sorri=.62+.2*w(.7,2),sobr=.55*env*1.6+.15*w(1.2,.5),olhar=(.18*w(.8,.1),.05),cabelo=(.035*math.sin(t*1.9-.8),0,.012*math.sin(t*4.2),0))
    if base:
        for k,v in base.items():
            if k in('brE','brD'):P[k]=v
            elif isinstance(v,tuple):P[k]=tuple(a+b for a,b in zip(P.get(k,ZERO[k]),v))
            else:P[k]=v
    return P
def gesto(t,ls):
    """ls=[(t, braço)]: passa de um gesto ao outro com acento, sem parar seco"""
    a=ls[0][1]
    for t0,b in ls[1:]:
        k=SS(0,.34,t-t0);k+=.10*math.sin(math.pi*min(1,max(0,(t-t0-.26)/.36)))
        a=mix(a,b,k) if t>t0 else a
    w=.018*math.sin(t*2.7);a=dict(a);a['alvo']=(a['alvo'][0]+w,a['alvo'][1],a['alvo'][2]+.02*math.sin(t*3.4+1));return a
SOLTO=B((.40,.12,-.80),dir=(.05,.25,-1),palma=(-1,0,0));CINT=B((.30,-.02,-.60),(1,-.55,0),dir=(-.9,.35,-.35),palma=(-.2,-.9,-.1),garra=.5)
ACENO=lambda t:B((.50+.09*math.sin(t*9),.34,.12),(.9,-.2,-.9),dir=(.25+.45*math.sin(t*9),.05,1),palma=(0,1,.05),garra=.03,leque=1.,polegar=-10.)
QUATRO=B((.42,.42,.06),(.9,-.2,-.9),dir=(.12,.05,1),palma=(0,1,0),garra=0.,leque=1.,polegar=62.);ABRE=B((.62,.42,-.22),(.8,-.5,-.6),dir=(.75,.55,.35),palma=(-.15,.35,1),garra=.12,leque=.5,polegar=0.);UM=B((.36,.42,.05),(.9,-.2,-.9),dir=(.05,.05,1),palma=(0,1,0),garra=.95,aponta=1.);PEITO=B((.02,.46,-.32),(.9,-.4,-.4),dir=(-.9,-.05,.35),palma=(-.05,-1,0),garra=.12,leque=.2)
