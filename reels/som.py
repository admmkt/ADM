# Trilha e efeitos sintetizados (sem direitos de terceiros) + narração. Uso: python3 som.py <reel> <saida.wav>
import numpy as np,sys,json,wave
reel,out=sys.argv[1:3]; SR=48000; T0=json.load(open(f'voz/{reel}.json')); D=T0[-1][0]+T0[-1][1]; N=round(SR*D)
M=np.zeros((N+SR*5,2)); X=M.copy(); rng=np.random.default_rng(7)      # M: música · X: efeitos
def add(b,t,x,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,len(b)-i)]; b[i:i+len(x),0]+=x*g*(1-max(0,pan)); b[i:i+len(x),1]+=x*g*(1+min(0,pan))
T=lambda d:np.arange(int(d*SR))/SR
lp=lambda x,k:np.convolve(x,np.ones(k)/k,'same')
n=lambda m:440*2**((m-69)/12)
def click(): t=T(.09); return lp(rng.normal(size=len(t)),5)*np.exp(-t*85)+.5*np.sin(2*np.pi*190*t)*np.exp(-t*60)
def thump(): t=T(.55); return np.sin(2*np.pi*(48*t+5.5*(1-np.exp(-t*22))))*np.exp(-t*8)+.25*lp(rng.normal(size=len(t)),9)*np.exp(-t*60)
def bell(f,d=1.8,k=2.6): t=T(d); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k*m**.7) for m,a in((1,1),(2,.35),(3.01,.16)))*np.minimum(1,t*300)
def pad(ms,d): t=T(d); e=np.minimum(1,t/.4)*np.clip((d-t)/.5,0,1); return sum(np.sin(2*np.pi*n(m)*t)+.4*np.sin(2*np.pi*n(m)*1.004*t)+.2*np.sin(4*np.pi*n(m)*t) for m in ms)*e/len(ms)
def swoosh(d=.5): t=T(d); return lp(rng.normal(size=len(t)),14)*np.sin(np.pi*t/d)**2
def glide(a,b,d): # tensão que sobe ou desce junto com o movimento de câmera
    t=T(d); k=t/d; k=k*k*(3-2*k); f=n(a)*2**((b-a)/12*k); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.5*np.sin(1.5*ph)+.3*np.sin(2.01*ph))*np.sin(np.pi*np.minimum(1,t/d))**.5
def step(): t=T(.12); return lp(rng.normal(size=len(t)),40)*np.exp(-t*45)*3+.4*np.sin(2*np.pi*85*t)*np.exp(-t*40)
def typing(a,k):
    for i in range(k): add(X,a+i/34,click()[:1800],.07,rng.uniform(-.3,.3))
s=[c[0] for c in T0]
CH=[(45,52,57,60),(41,48,57,60),(45,52,57,64),(43,50,59,62),(41,48,57,64),(43,50,59,62),(45,52,60,64),(45,52,59,64)]
CH=(CH*3)[:len(s)]
if reel=='cor-e-historia': CH=[(45,52,57,60),(48,55,60,64),(44,50,53,59),(45,52,59,66),(45,52,57,60),(44,50,53,59),(43,50,58,62),(45,52,59,64)]
if reel=='rota-segura': CH=[(45,52,57,60),(44,50,53,59),(44,50,56,59),(41,47,53,56),(45,52,57,60),(48,55,60,64),(43,50,59,62),(48,55,64,67)]
if reel=='rota-motorista': CH=[(45,52,57,64),(44,50,53,59),(44,50,56,59),(41,47,53,56),(45,52,57,60),(44,51,56,59),(48,55,60,64),(48,55,64,67)]
TENSO=dict([('rota-segura',4),('rota-motorista',5)]).get(reel,0)   # cenas do começo sem arpejo
for i,(a,d,_,_) in enumerate(T0): add(M,a,pad(CH[i],d+.5),.11,-.15); add(M,a+.01,pad([m+12 for m in CH[i][1:]],d+.5),.03,.3)
b=0; ARP=[0,2,1,3,2,1,3,2]
while b*.25<s[-1]:
    t=b*.25; i=max(j for j in range(len(s)) if s[j]<=t+1e-6)
    if b%2==0: u=T(.22); add(M,t,np.sin(2*np.pi*55*u)*np.exp(-u*16),.2 if b%8==0 else .1)
    if i>=TENSO: add(M,t,bell(n(CH[i][ARP[b%8]]+12),.5,9),.045,.4*np.sin(b))
    b+=1
for a in s[1:]: add(X,a,click(),.5)
for i,m in enumerate((57,64,71,76)): add(X,s[-1]+.5+i*.09,bell(n(m),3,1.3),.10,-.3+i*.2)
typing(s[-1]+1.1,26)
if reel=='dolly-zoom':
    add(X,.25,glide(45,64,2.7),.11); add(X,2.98,thump(),.7); add(X,s[1]+.3,glide(64,45,2.7),.07)
    add(X,s[2]+.7,swoosh(2),.5); add(X,s[3]+.6,swoosh(1.9),.5); add(X,s[4]+.35,glide(45,62,1.75),.10); add(X,s[4]+2.3,glide(62,45,1.5),.08)
    for i in range(3): add(X,s[5]+.9+i*.5,bell(n(76+i*3)),.06)
    add(X,s[6]+.4,glide(45,69,3),.10); typing(s[6]+.4,42)
elif reel=='corte-escondido':
    def walk(a,t0,t1,r=1): # pés tocam o chão a cada meio ciclo
        for q in np.arange(np.ceil(t0*2)/2,t1,.5): add(X,a+(q-t0)/r,step(),.5,.15*(-1)**int(q*2))
    walk(0,0,5.6); walk(s[1],1.9,3.75,.62)
    for c in(1.35,3.3,5.05): add(X,c-.3,swoosh(.6 if c!=3.3 else 1),.5)
    add(X,s[1]+.8,swoosh(1.8),.5); add(X,s[2],swoosh(2.2),.5); add(X,s[2]+2.25,thump(),.85); add(X,s[2]+2.25,click(),.6)
    walk(s[3],3.32,3.32+4.7*.8,.8)
    for k,m in zip((.44,.62,.8),(69,72,76)): add(X,T0[4][2]+T0[4][3]*k,bell(n(m)),.12); add(X,T0[4][2]+T0[4][3]*k,click(),.4)
    for k in(.16,.4,.68): add(X,T0[5][2]+T0[5][3]*k,thump(),.4)
    walk(s[6],0,5.6); typing(s[6]+.5,38)
elif reel=='cor-e-historia':
    for i in range(1,6): add(X,i*.64,click(),.55)
    for i,m in enumerate((72,76,79,84)): add(X,s[1]+i*.09,bell(n(m)),.09,-.3+i*.2)
    add(X,s[2],glide(50,44,2.6),.10); add(X,s[2],thump(),.7)
    for i,m in enumerate((69,76,81,88)): add(X,s[3]+i*.06,bell(n(m),1.2,5),.09,.3-i*.2)
    add(X,s[4]+.05,swoosh(.5),.8); add(X,s[4]+1.2,swoosh(2.6),.35)
    q=T0[5][2]; add(X,q+.75,glide(64,57,.9),.07); add(X,q+1.75,glide(57,44,1),.10); add(X,q+2.5,thump(),.7)
    add(X,s[6]+.5,swoosh(.9),.7); typing(s[6]+.4,34)
elif reel=='angulo-e-poder':
    add(X,.35,glide(64,40,2.6),.11); add(X,2.85,thump(),.9)
    add(X,s[1],thump(),.9); add(X,s[1],glide(40,45,3.4),.06); add(X,s[2],bell(n(84),2,2),.09); add(X,s[2]+.15,bell(n(83),2,2),.06); add(X,s[3],bell(n(69)),.09)
    add(X,s[4]+.4,glide(45,64,1.4),.08); add(X,s[4]+2.4,glide(64,45,1.4),.08)
    v0,d0=T0[5][2:]; add(X,s[5],thump(),.6); add(X,v0+d0*.32,swoosh(.4),.7); add(X,v0+d0*.72,thump(),.8); add(X,v0+d0*.72,click(),.5)
    add(X,s[6],thump(),.7); typing(s[6]+.4,31)
elif reel=='match-cut':
    def corte(t,g=1): add(X,t-.35,swoosh(.38),.6*g); add(X,t,thump(),.8*g); add(X,t,click(),.6*g)
    add(X,.1,glide(45,64,1.3),.09); corte(1.35)
    for t in(.95,1.9,2.85): corte(s[1]+t,.6)
    for k,m in zip((.3,.55,.8),(69,72,76)): q=T0[2][2]+T0[2][3]*k; add(X,q,bell(n(m)),.12); add(X,q,click(),.4)
    corte(T0[3][2]+T0[3][3]*.86); add(X,T0[3][2]+T0[3][3]*.86,bell(n(81),2.4),.08)
    add(X,s[4]+.1,swoosh(1.3),.4); corte(T0[4][2]+T0[4][3]*.5); typing(s[4]+.5,27)
    for t in(.9,2.7): add(X,s[5]+t,thump(),.5); add(X,s[5]+t,bell(n(53)),.12); add(X,s[5]+t,bell(n(54)),.12)
    add(X,s[6]+.1,glide(45,64,1.6),.08); corte(s[6]+1.7); typing(s[6]+.4,32)
elif reel=='quatro-luzes':
    add(X,.1,glide(45,57,3),.08)
    for i,m in((1,76),(2,64),(3,40),(4,45)): add(X,s[i]+.02,swoosh(.45),.6); add(X,s[i]+.46,click(),.8); add(X,s[i]+.46,bell(n(m),2,2),.10)
    add(X,s[3]+.46,thump(),.9); add(X,s[3]+.46,glide(41,39,2.8),.11); typing(s[4]+.6,26)
    for i in range(4): add(X,s[5]+.1+i*.16,click(),.7)
    add(X,s[6]+.35,click(),1); add(X,s[6]+.35,thump(),.6); add(X,s[6]+.6,swoosh(3.4),.3)
elif reel=='foco-segredo':
    def foca(t,d=.9,u=1): add(X,t,glide(52 if u else 64,64 if u else 52,d),.08); add(X,t,swoosh(d),.35)
    def bip(t): add(X,t,bell(n(88),.25,14),.10); add(X,t+.11,bell(n(88),.25,14),.10)
    foca(s[1]+.55); bip(s[1]+1.6); foca(s[2]+.9,1.1); foca(s[2]+2.9,1,0)
    for i in range(3): bip(s[3]+.12+i*1.15)
    foca(s[4]+.5); foca(s[4]+2.6,.9,0); typing(s[4]+.4,33)
    for k in(.2,.48,.72): add(X,T0[5][2]+T0[5][3]*k,thump(),.4)
    for k in(.42,.76): add(X,T0[6][2]+T0[6][3]*k,click(),.8); bip(T0[6][2]+T0[6][3]*k+.12)
elif reel=='rota-motorista':
    def coracao(a,b,k=.85):
        for q in np.arange(a,b,k): add(X,q,thump(),.42); add(X,q+.2,thump(),.26)
    def sirene(t0,d,g=1): t=T(d); f=900+420*np.sin(2*np.pi*1.6*t-np.pi/2); ph=2*np.pi*np.cumsum(f)/SR; add(X,t0,(np.sin(ph)+.35*np.sin(3*ph)+.2*np.sin(5*ph))*np.minimum(1,t*30)*np.clip((d-t)/.08,0,1)*np.interp(t0+t,[v for x in T0 for v in(x[2]-.1,x[2],x[2]+x[3],x[2]+x[3]+.15)],[1,.2,.2,1]*len(T0)),.13*g)   # a sirene baixa enquanto alguém fala
    def carro(t0,d,g=1): t=T(d); add(X,t0,(np.sin(2*np.pi*46*t+.5*np.sin(2*np.pi*2*t))+.5*np.sin(2*np.pi*92*t)+lp(rng.normal(size=len(t)),60)*1.6)*np.minimum(1,t*3)*np.clip((d-t)/.25,0,1),.07*g)
    carro(0,s[3]); carro(s[7],T0[7][1],.7); add(X,s[1]+.3,glide(40,46,3.6),.10); coracao(s[1]+.6,s[2]+2.4); q=T0[2][2]+T0[2][3]*.68; add(X,q,click(),1.1); add(X,q,thump(),.9); add(X,q+.35,swoosh(.5),.5)
    sirene(s[3]+.04,T0[3][1]-.1)
    for k in range(4): add(X,s[4]+.05+k*1.25,bell(n(81),.5,8),.10)
    add(X,s[5]+.05,glide(57,45,1.),.09); q=T0[5][2]+T0[5][3]*.5; add(X,q,click(),.8); add(X,q,bell(n(76),1.4,3),.09)
    for i,m in enumerate((60,67,72,76)): add(X,s[6]+.05+i*.1,bell(n(m),2.6,1.6),.09,-.3+i*.2)
elif reel=='rota-segura':
    def coracao(a,b,k=.85):
        for q in np.arange(a,b,k): add(X,q,thump(),.42); add(X,q+.2,thump(),.26)
    def sirene(t0,d,g=1): t=T(d); f=900+420*np.sin(2*np.pi*1.6*t-np.pi/2); ph=2*np.pi*np.cumsum(f)/SR; add(X,t0,(np.sin(ph)+.35*np.sin(3*ph)+.2*np.sin(5*ph))*np.minimum(1,t*30)*np.clip((d-t)/.08,0,1)*np.interp(t0+t,[v for x in T0 for v in(x[2]-.1,x[2],x[2]+x[3],x[2]+x[3]+.15)],[1,.2,.2,1]*len(T0)),.13*g)   # a sirene baixa enquanto alguém fala
    for i,q in enumerate(np.arange(.27,s[1]-.1,.5435)): add(X,q,step(),.55,.15*(-1)**i)
    for i,q in enumerate(np.arange(s[1]+.2,s[2]+.9,.62)): add(X,q,step(),.32+.05*i,.55)
    add(X,s[1],glide(40,46,3.4),.09); coracao(s[1]+.6,s[2]+.9); q=T0[2][2]+T0[2][3]*.36; add(X,q,click(),1.1); add(X,q,thump(),.9); add(X,q+.35,swoosh(.5),.5)
    sirene(s[3]+.04,T0[3][1]-.1); add(X,s[4],click(),.6)
    for k in range(4): add(X,s[4]+.05+k*1.2,bell(n(81),.5,8),.10)
    for i,m in enumerate((60,67,72,76)): add(X,s[5]+.05+i*.1,bell(n(m),2.6,1.6),.09,-.3+i*.2)
    for k in(.3,.6): add(X,T0[6][2]+T0[6][3]*k*.5,click(),.5)
elif reel=='som-antes':
    def trem(t0,d,ent,sai=.25,g=1): # rodas nos trilhos, ronco grave e buzina
        t=T(d); x=lp(rng.normal(size=len(t)),60)*2.2+.35*np.sin(2*np.pi*46*t+2*np.sin(2*np.pi*5.5*t))
        for q in np.arange(0,d-.2,.42):
            for o in(0,.11): i=int((q+o)*SR); c=step()*1.1; x[i:i+len(c)]+=c[:len(x)-i]
        add(X,t0,x*np.minimum(1,t/ent)**1.5*np.clip((d-t)/sai,0,1),.5*g)
    def buzina(t0,g=1): t=T(1); add(X,t0,sum(np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t) for f in(311,370,466))*np.minimum(1,t*18)*np.clip((1-t)/.35,0,1),.05*g)
    def relogio(a,b):
        for q in np.arange(a,b,.5): add(X,q,click()[:1500],.22)
    trem(.1,4.25,.7,.25,1.25); buzina(.55,1.3)
    q=T0[1][2]+T0[1][3]*.38; add(X,q,swoosh(.8),.6); add(X,q+.8,click(),.9); add(X,q+.8,bell(n(69)),.1)
    relogio(s[2],s[2]+2); trem(s[2]+2.1,2.05,.01); add(X,s[2]+2.1,thump(),.8)
    relogio(s[3],s[3]+.7); trem(s[3]+.7,3.6,2); buzina(s[3]+2.7,.8)
    trem(s[4],3.7,.05,1.4,.65); relogio(s[4]+3.6,s[4]+4.4)
    q=T0[6][2]; add(X,q+T0[6][3]*.18,click(),.9); add(X,q+T0[6][3]*.62,swoosh(.9),.6); add(X,q+T0[6][3]*.62+.9,click(),.9)
elif reel=='ritmo-do-corte':
    def passos(a,b):
        for i,q in enumerate(np.arange(a,b,1/3)): add(X,q,step(),.45,.2*(-1)**i)
    CT={0:[1.3,2.1,2.6,2.96,3.32,3.68],2:[1,2,3],3:[.36*i for i in range(1,10)],6:[2.7,3.06,3.42,3.78,4.14]}
    for i in(0,1,2,3,6): passos(s[i],s[i]+T0[i][1]); [(add(X,s[i]+c,thump(),.5),add(X,s[i]+c,click(),.45)) for c in CT.get(i,[])]
    add(X,s[1],glide(45,46,3.7),.06); add(X,s[3],glide(52,69,3.5),.09); add(X,s[6]+.3,glide(40,45,2.4),.09); add(X,s[6]+2.7,glide(57,69,1.8),.09)
    for i in range(3): add(X,s[4]+.1+i*.3,click(),.7)
    add(X,s[5]+1.7,glide(45,64,1.2),.08)
elif reel=='paralaxe':
    add(X,1.4,swoosh(.8),.7); add(X,1.4,bell(n(76),2.4),.09); add(X,1.0,click(),.6)
    for q in(.4,2.0): add(X,s[1]+q,swoosh(1.4),.35)
    for q in np.arange(s[2]+.2,s[2]+4.4,1150/1500): add(X,q,swoosh(.3),.55)
    for i in range(5): add(X,s[3]+.6+i*.2,click(),.7,-.4+i*.2); add(X,s[3]+.6+i*.2,bell(n(69+i*3),1,4),.05)
    add(X,s[4]+.3,swoosh(.7),.6); q=T0[4][2]+T0[4][3]*.1+.6; add(X,q,glide(57,69,1.1),.07)
    for i,m in enumerate((76,81)): add(X,q+1.1+i*.09,bell(n(m)),.1)
    add(X,s[5]+.3,glide(52,64,3.4),.07); add(X,s[5]+.3,swoosh(3.4),.35)
    for i in range(5): add(X,s[6]+.1+i*.14,bell(n(88+i),.6,9),.06); add(X,s[6]+.1+i*.14,click(),.5)
    typing(s[6]+.5,38)
elif reel=='roda-ao-contrario':
    def motor(t0,d,g=1): t=T(d); add(X,t0,(np.sin(2*np.pi*58*t)+.6*np.sin(2*np.pi*87*t+np.sin(2*np.pi*7*t))+lp(rng.normal(size=len(t)),30)*1.2)*np.minimum(1,t*6)*np.clip((d-t)/.3,0,1),.10*g)
    motor(.05,3.7); motor(s[1],4,1.1); motor(s[5],4.4); add(X,s[1]+.3,swoosh(1.2),.6)
    for q in np.arange(s[2]+.1,s[2]+4.6,.2): add(X,q,click(),.45)
    add(X,s[3]+.7,glide(45,69,2.2),.09); add(X,s[3]+2.9,click(),.8); add(X,s[4]+.7,glide(69,57,.9),.10); add(X,s[4]+1.6,bell(n(81)),.1)
    add(X,s[5]+.05,thump(),.6)
    for q in np.arange(s[6],s[6]+4.4,.115): add(X,q,step(),.28)
elif reel=='fundo-verde':
    q=T0[0][2]+T0[0][3]*.62; add(X,q-.35,swoosh(.38),.6); add(X,q,thump(),.9); add(X,q,click(),.7)
    add(X,s[1]+.4,swoosh(1.3),.7); add(X,s[1]+2.3,click(),.9); add(X,s[1]+3.1,click(),.9); add(X,s[1]+2.3,bell(n(76)),.08)
    for i in range(5): add(X,s[2]+.5+i*.12,bell(n(69+i*2),1,4),.07)
    add(X,T0[2][2]+T0[2][3]*.1,bell(n(57),2),.11)
    for i in range(17): add(X,s[3]+.1+i*.05,click(),.3)
    q=T0[4][2]+T0[4][3]*.5; add(X,q,click(),.9); add(X,q,thump(),.5)
    q=T0[5][2]+T0[5][3]*.3; add(X,s[5]+.1,bell(n(53)),.1); add(X,s[5]+.1,bell(n(54)),.1); add(X,q,swoosh(.6),.7); add(X,q+.6,bell(n(76)),.09); add(X,q+.69,bell(n(81)),.09)
    add(X,T0[6][2]+T0[6][3]*.05+.7,glide(50,62,1.4),.08)
elif reel=='selfie-engana':
    add(X,.05,glide(57,45,1.5),.10); add(X,1.5,glide(45,57,1.5),.08); add(X,3,glide(57,48,1),.07)
    add(X,s[1],glide(52,41,.9),.10); add(X,s[1]+.7,thump(),.8); add(X,s[2]+.1,swoosh(1.3),.6); add(X,s[2]+1.4,bell(n(76)),.09)
    add(X,T0[3][2]+T0[3][3]*.45,thump(),.8); add(X,T0[3][2]+T0[3][3]*.6,bell(n(72)),.1)
    for k in(.1,.7): add(X,T0[4][2]+T0[4][3]*k,click(),.8); add(X,T0[4][2]+T0[4][3]*k,swoosh(.3),.4)
    add(X,s[5]+1.2,click(),1.2); add(X,s[5]+1.28,click(),.9)
    q=T0[6][2]+T0[6][3]*.38; add(X,q,step(),.9); add(X,q+.5,step(),.9); add(X,T0[6][2]+T0[6][3]*.8,glide(57,69,.6),.09)
elif reel=='doze-camadas':
    def motor(t0,d,g=1): t=T(d); add(X,t0,(np.sin(2*np.pi*52*t+.6*np.sin(2*np.pi*3*t))+.6*np.sin(2*np.pi*78*t)+.35*np.sin(2*np.pi*156*t+np.sin(2*np.pi*9*t))+lp(rng.normal(size=len(t)),40))*np.minimum(1,t*3)*np.clip((d-t)/.5,0,1),.055*g)
    motor(.05,s[13]-.1); motor(s[13],s[14]-s[13]+.5,.8)
    esc=[57,60,62,64,67,69,72,74,76,79,81,84]
    for i in range(1,13): add(X,s[i]+.12,click(),.9); add(X,s[i]+.1,swoosh(.5),.45); add(X,s[i]+.35,bell(n(esc[i-1]),1.6,3),.09)
    add(X,s[4]+.35,thump(),.8); add(X,s[5]+.1,glide(45,57,1.4),.08); add(X,s[6]+.35,thump(),.5)
    for i in range(6): add(X,s[6]+.3+i*.09,click(),.35,rng.uniform(-.5,.5))
    def chuva(t0,d,g): # ruído filtrado + pingos
        t=T(d); w=rng.normal(size=len(t)); w=w-lp(w,9); add(X,t0,w*np.minimum(1,t/.6)*np.clip((d-t)/.4,0,1),.035*g)
        for q in rng.uniform(0,d-.3,int(d*26)): add(X,t0+q,click()[:900],.10*g*rng.uniform(.3,1),rng.uniform(-.7,.7))
    chuva(s[8]+.1,s[13]-s[8],1); chuva(s[13]+.4,s[14]-s[13]+1.5,.8)
    add(X,s[10]+.1,glide(40,52,2),.07); add(X,s[11]+.2,bell(n(88),3,1.2),.07); add(X,s[12]+.1,glide(45,69,1.2),.10); add(X,s[12]+1.2,thump(),1)
    add(X,s[13]+.1,swoosh(.8),.6); add(X,s[13]+1,swoosh(1),.5); add(X,s[13]+2.1,swoosh(1.3),.7)
else:
    for c in(1.07,2.14): add(X,c,click(),.6)
    add(X,s[1]+1.1,bell(n(58)),.10); add(X,s[1]+1.1,bell(n(59)),.10); add(X,s[3]+1.1,glide(57,69,.9),.07); add(X,s[3]+1.6,bell(n(76)),.1)
    q=T0[4]; add(X,q[2]+q[3]*.36,click(),.6); add(X,q[2]+q[3]*.68,click(),.6)
    for i,m in enumerate((72,76,79)): add(X,q[2]+q[3]*.68+i*.07,bell(n(m)),.08)
    add(X,s[5]+.45,swoosh(1.15),.7); add(X,s[5]+1.03,thump(),.7); add(X,s[5]+1.03,bell(n(53)),.12); add(X,s[5]+1.03,bell(n(54)),.12)
    for i in(1,2,3): add(X,s[6]+i*1.15,click(),.6)
w=wave.open(f'voz/{reel}.wav'); v=np.frombuffer(w.readframes(-1),'<i2')/32768; v=np.interp(np.arange(int(len(v)*SR/w.getframerate()))*w.getframerate()/SR,np.arange(len(v)),v)[:N]; v=np.pad(v,(0,N-len(v)))
e=np.zeros(N) # abaixa a música enquanto a voz fala
for _,_,a,d in T0: e[max(0,int((a-.12)*SR)):int((a+d+.05)*SR)]=1
k=int(.18*SR); c=np.cumsum(np.concatenate([np.zeros(k),e,np.zeros(k)])); e=(c[k:k+N]-c[:N])/k
def room(x):
    y=x.copy()
    for d,g in((.071,.16),(.113,.12),(.167,.08)): j=int(d*SR); y[j:]+=x[:-j,::-1]*g
    return y
v=v/np.sqrt((v[np.abs(v)>.02]**2).mean())*.17
x=room(M[:N])*(1.0-.55*e)[:,None]*.75+room(X[:N])*(1-.35*e)[:,None]*.75+v[:,None]
f=int(.7*SR); x[-f:]*=np.linspace(1,0,f)[:,None]; x=np.tanh(x*1.2); x*=.85/np.abs(x).max()
o=wave.open(out,'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((x*32767).astype('<i2').tobytes())
