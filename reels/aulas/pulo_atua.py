"""O pulo com e sem cada truque da animação, no rig do elenco. Tempos em segundos; distâncias do corpo em pontos da arte (100 = 1 unidade do cenário)."""
import math,functools,numpy as np
SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
ZERO=dict(esq=(77,-6,4),dir=(77,-6,4),bacia=(0,0,0),tronco=0.,resp=.5,cabeca=0.,vira=0.,acena=0.,perfil=0.,pe_e=(0,0,0),pe_d=(0,0,0),abre=.55,pisca=0.,olhar=(0,0),sob=0.,boca=0.,larga=.75,z=0.,dx=0.,estica=1.,cabelo=(0,0))
def mix(a,b,k):return {q:(tuple(x+(y-x)*k for x,y in zip(a[q],b[q])) if isinstance(a[q],tuple) else a[q]+(b[q]-a[q])*k) for q in ZERO}
def pose(b=None,pe=None,**k):
    P={**ZERO,**k}
    if b:P['esq']=P['dir']=b
    if pe:P['pe_e']=pe;P['pe_d']=(-pe[0],pe[1],-pe[2])
    return P
NEU=pose()
ENC=pose((52,52,4),bacia=(0,112,0),acena=-1.5,sob=-.5,olhar=(0,-.5),estica=.93)
SAI=pose((62,-6,4),pe=(6,10,0),bacia=(0,-6,0),boca=.45,sob=.7,olhar=(0,-.5),estica=1.17)
TOPO=pose((-20,-58,0),pe=(-16,-78,16),boca=.9,larga=.9,sob=1.,tronco=1.,cabeca=2.,estica=1.02)
CAI=pose((-34,-26,0),pe=(4,-6,0),boca=.6,sob=.8,olhar=(0,.7),estica=1.13)
BAT=pose((18,-34,0),bacia=(0,124,0),pisca=.9,sob=-.4,estica=.84,acena=3.)
SOB=pose((60,-12,2),bacia=(0,-3,0),sob=.6,estica=1.04)
C_=2.3;U0,U1=.86,1.50;ALT=2.1   # ciclo, saída do chão, chegada, altura em unidades
KEY=[(0.,NEU),(.22,NEU),(.56,ENC),(.76,ENC),(U0,SAI),(1.10,TOPO),(1.24,TOPO),(U1-.02,CAI),(U1+.09,BAT),(U1+.17,BAT),(1.98,SOB),(2.22,NEU),(C_,NEU)]
def altura(u,ritmo=True):
    k=(u-U0)/(U1-U0)
    if not 0<k<1:return 0.
    return ALT*(1-(2*k-1)**2) if ritmo else ALT*(1-abs(2*k-1))
def corpo(u):
    i=min(max(j for j in range(len(KEY)) if KEY[j][0]<=u+1e-9),len(KEY)-2);a,b=KEY[i],KEY[i+1];return mix(a[1],b[1],SS(a[0],b[0],u))
def pulo(u,vida=1):
    """pose no instante u do ciclo; vida=0 é o boneco duro"""
    u=min(max(u,0),C_-1e-6)
    if not vida:return dict(NEU,z=altura(u,False))
    P=corpo(u);P['z']=altura(u);Q=corpo(max(0,u-.07));P['esq'],P['dir']=Q['esq'],Q['dir'];P['cabelo']=(0,mola(u));return P
@functools.lru_cache(None)
def _mola():
    dt=1/240;h=lambda u:100*altura(u)-corpo(u)['bacia'][1]+700*(corpo(u)['estica']-1);y,v=h(0),0.;o=[]
    for i in range(int(2*C_/dt)):H=h((i*dt)%C_);v+=dt*(210*(H-y)-9*v);y+=dt*v;o.append(H-y)
    return o[len(o)//2:]
def mola(u):o=_mola();return float(np.clip(-.20*o[min(len(o)-1,int(u*240))],-26,26))   # + sobe o cabelo
def segue(f,t,k=95,c=5.5,ini=1.6):
    """quanto uma mola presa ao sinal f(t) ficou para trás"""
    dt=1/120;n=int(ini/dt);y=f(t-ini);v=0.
    for i in range(n+1):s=f(t-ini+i*dt);v+=dt*(k*(s-y)-c*v);y+=dt*v
    return f(t)-y
def fala(t,m,P):
    """boca, sobrancelha e piscada pela narração, por cima de qualquer pose"""
    f=min(len(m['boca'])-1,int(t*30))
    if any(q['a']-.02<=t<q['a']+q['d'] for q in m['falas']):b=float(m['boca'][f]);P=dict(P,boca=min(1,b*.92) if b>.05 else 0.,larga=float(m['larga'][f]),sob=P['sob']+.4*b,acena=P['acena']+2.5*b)
    c=(t/2.6+.4)%1*2.6;return dict(P,pisca=max(P['pisca'],0 if c>.24 else c/.07 if c<.07 else max(0,1-max(0,c-.11)/.13)))
def lados(t,m,V,larg):
    """vai de um lado para o outro em passos rápidos e para; o cabelo e os braços chegam depois"""
    def x(s):
        g=-larg*.0
        for i,v in enumerate(V):g+=((larg if i%2==0 else -larg)-g)*SS(0,.30,s-v)
        return g
    d=segue(x,t,150,6.5);ch=100*d;h=max(-1,min(1,d/.9));z=0.;ag=0.
    for v in V:
        u=(t-v)/.30;z=max(z,.42*math.sin(math.pi*u)) if 0<u<1 else z;ag=max(ag,SS(-.16,-.02,t-v)*(1-SS(0,.08,t-v)),SS(.28,.36,t-v)*(1-SS(.40,.72,t-v)))
    b=lambda s:(70-34*max(0,s),-10-28*max(0,s)+18*max(0,-s),4-10*s);vv=(x(t+.02)-x(t-.02))/.04;w=max(-1,min(1,vv/14))
    P=dict(NEU,dx=x(t),z=z,bacia=(0,8+44*ag,0),esq=b(h),dir=b(-h),tronco=-4*h,cabeca=3*h+1.2*math.sin(t*1.7),cabelo=(max(-46,min(46,-.62*ch)),0),pe_e=(10*w,-26*abs(w),12*w),pe_d=(10*w,-26*abs(w),12*w),olhar=(.5*w,0),sob=.2);return fala(t,m,P)
