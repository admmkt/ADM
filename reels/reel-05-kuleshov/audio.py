# Trilha e efeitos 100% sintetizados (sem direitos de terceiros). Uso: python3 audio.py saida.wav
import numpy as np, sys, wave
SR=48000; D=30.5; N=int(SR*D); L=np.zeros(N+SR*4); R=L.copy(); rng=np.random.default_rng(5)
def add(t,x,g=1,pan=0):
    i=int(t*SR); x=x[:len(L)-i]; L[i:i+len(x)]+=x*g*(1-max(0,pan)); R[i:i+len(x)]+=x*g*(1+min(0,pan))
T=lambda d:np.arange(int(d*SR))/SR
def lp(x,k): # média móvel, passa-baixa simples
    return np.convolve(x,np.ones(k)/k,'same')
def click():
    t=T(.09); return lp(rng.normal(size=len(t)),5)*np.exp(-t*85)+.5*np.sin(2*np.pi*190*t)*np.exp(-t*60)
def thump():
    t=T(.55); return np.sin(2*np.pi*(48*t+5.5*(1-np.exp(-t*22))))*np.exp(-t*8)+.25*lp(rng.normal(size=len(t)),9)*np.exp(-t*60)
def bell(f,d=1.8,k=2.6):
    t=T(d); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k*m**.7) for m,a in((1,1),(2,.35),(3.01,.16)))*np.minimum(1,t*300)
def pad(fs,d):
    t=T(d); e=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6); return sum(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*1.004*t)+.2*np.sin(4*np.pi*f*t) for f in fs)*e/len(fs)
def swoosh(d=.5):
    t=T(d); return lp(rng.normal(size=len(t)),14)*np.sin(np.pi*t/d)**2
n=lambda m:440*2**((m-69)/12)
# base: pulso grave + acordes por seção
for a,b,ch in((0,13.7,(45,52,57)),(13.7,16.9,(41,48,57)),(16.9,23,(45,52,60)),(23,27,(41,48,57,64)),(27,30.5,(45,52,59,64))):
    d=b-a+.5; add(a,pad([n(m) for m in ch],d),.10,-.15); add(a+.01,pad([n(m+12) for m in ch],d),.028,.3)
k=0
while k*.5<27:
    t=T(.22); 
    if not 16.3<k*.5<17.2: add(k*.5,np.sin(2*np.pi*55*t)*np.exp(-t*16),.20 if k%4==0 else .10)
    k+=1
for c in(2.8,4.4,6.4,8,10,11.7,13.7,20,23,27): add(c,click(),.55)
for c in(13.92,14.14): add(c,click(),.4)
for c in(4.65,8.25,11.95): add(c,thump(),.6)
# sopa: duas notas abertas · foto: caixinha de música · celular: vibração
for i,m in enumerate((69,73,76)): add(3+i*.12,bell(n(m)),.09,-.2+i*.2)
for i,m in enumerate((81,79,76,72)): add(6.55+i*.33,bell(n(m),1.6,3),.09,.3-i*.2)
for c in(10.05,10.5,10.95,11.4):
    t=T(.26); add(c,np.sign(np.sin(2*np.pi*95*t))*lp(np.ones(len(t)),200)*(.6+.4*np.sin(2*np.pi*24*t)),.055)
add(16.75,swoosh(.6),1.1); add(17.3,thump(),.85)
for i,m in enumerate((57,64,69,72)): add(17.3+i*.05,bell(n(m),2.6,1.6),.10,-.3+i*.2)
def typing(a,s):
    for i in range(len(s)): add(a+i/34,click()[:1800],.10,rng.uniform(-.3,.3))
typing(17.9,'> nenhum traço mudou'); typing(23.4,'> o sentido nasce do corte'); typing(28.2,'> manda pra quem ama cinema')
for i,m in enumerate((69,72,76)): add(23.55+i*.5,click(),.4); add(23.77+i*.5,bell(n(m)),.12)
for i,m in enumerate((57,64,71,76)): add(27.5+i*.09,bell(n(m),3,1.3),.11,-.3+i*.2)
x=np.stack([L,R],1)[:N]
for dl,g in((.071,.16),(.113,.12),(.167,.08)):  # ambiência curta
    j=int(dl*SR); y=np.zeros_like(x); y[j:]=x[:-j,::-1]; x=x+y*g
f=int(.7*SR); x[-f:]*=np.linspace(1,0,f)[:,None]
x=np.tanh(x*1.3); x*=.89/np.abs(x).max()
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
