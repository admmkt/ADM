"""Decupagem dos vídeos da Mel (personagem 3D)."""
import math,numpy as np,cv2
from filmes import A,C,P,F
import efeitos as E
from efeitos import AMB,PAPEL,APAG,cola,linha,caixa,larg
from leva1 import M0,E_
import mel_atua as Z
NOMES=['antecipa','estica','atraso','ritmo']
def pulo_vivo(T,m):
    W=16.;cj=C(0,340*W/1080+.15,W);cam=lambda w,z:C(0,z,w);CC=Z.C_;mel=lambda fn,x=0,**k:A('mel',x,0,0,fn=fn,olha=0,**k)
    fim=lambda i:m['falas'][i]['a']+m['falas'][i]['d'];ini=lambda i:m['falas'][i]['a'];conta=lambda n:('botoes',NOMES,NOMES[:n])
    def palavra(i,s):   # instante aproximado em que a fala i chega ao trecho s
        f=m['falas'][i];return f['a']+f['d']*f['s'].index(s)/len(f['s'])
    cic=lambda t,t0,d=.0:(t-t0+d)%CC
    L=[P(0,T[1],'animacao',cj,[mel(lambda t:Z.pulo(cic(t,0,.42),vida=0),-3.9),mel(lambda t:Z.pulo(cic(t,0,.42)),3.9)],[('É o mesmo pulo.',0),('Só um parece vivo.',1)],((0,0,0,1),(0,0,1.6,1)),ov=[('etiquetas',['sem vida','com vida'],1350)],props='limpo')]
    # apresentação
    a=ini(1);q=palavra(1,'O segredo');q4=palavra(1,'quatro')
    def ap(t):P_=Z.vivo(t,m,dict(brE=Z.gesto(t,[(0,Z.CINT),(q,Z.ABRE),(q+1.2,Z.CINT)]),brD=Z.gesto(t,[(0,Z.ACENO(t)),(a+1.0,Z.PEITO),(q4-.25,Z.QUATRO)])));return P_
    L.append(P(T[1],T[2],'animacao',cam(9.6,7.0),[mel(ap)],[('Animação viva:',0),('quatro truques.',1)],M0))
    # 1 antecipação: o tempo quase para no agachamento
    desce=palavra(2,'Antes')
    def t1(t):
        s=t-T[2];K=[(0,0),(.35,.20),(desce-T[2]-.1,.24),(desce-T[2]+.75,.60),(fim(2)-T[2]+.1,.74),(fim(2)-T[2]+1.15,CC)];return float(np.interp(s,*zip(*K))) if s<K[-1][0] else (s-K[-1][0])%CC
    L.append(P(T[2],T[3],'animacao',cj,[mel(lambda t:Z.pulo(t1(t),ante=1))],[('1. Antecipação:',0),('desce pra subir.',1)],((0,0,0,1),(0,0,2.5,1)),ov=[conta(1),('seta_mel',lambda t:t1(t))]))
    # 2 estica e amassa: pausa nos dois extremos
    e1=palavra(3,'Estica no ar');e2=palavra(3,'amassa na')
    K2=[(0,.0),(max(.3,e1-T[3]-1.15),.45),(e1-T[3]-.1,Z.U0+.0),(e1-T[3]+.55,Z.U0+.05),(e2-T[3]-.1,Z.U1+.03),(e2-T[3]+.12,Z.U1+.10),(e2-T[3]+.95,Z.U1+.17),(e2-T[3]+1.7,CC)]
    t2=lambda t:float(np.interp(t-T[3],*zip(*K2)))
    L.append(P(T[3],T[4],'animacao',cj,[mel(lambda t:Z.pulo(t2(t)))],[('2. Estica',0),('e amassa.',1)],((0,0,0,1),(0,0,2.5,1)),ov=[conta(2),('rotulos',[(e1-.05,e1+.75,'estica'),(e2,e2+.95,'amassa')])]))
    # 3 atraso: gira e para; o cabelo e os braços chegam depois
    p0=palavra(4,'O corpo');V=[T[4]+.45,T[4]+1.35,p0+.25,p0+1.6,p0+2.9]
    def giro(t):
        g=0
        for i,v in enumerate(V):alvo=(34 if i%2==0 else -34);k=Z.SS(0,.24,t-v);g=g+(alvo-g)*k
        return g
    def at(t):
        d=Z.segue(giro,t);h=max(-1,min(1,d/52));g=giro(t);br=lambda s:Z.B((.52+.30*abs(h),.12+.55*h*s,-.70+.25*abs(h)),(.6,-1,.1),garra=.1,leque=.4);return Z.vivo(t,m,dict(giro=g,cabelo=(-.30*h,.05*abs(h),.05*abs(h),.14*abs(h)),brE=br(1),brD=br(-1),olhar=(.5*h,0)),.4)
    L.append(P(T[4],T[5],'animacao',cam(9.6,7.0),[mel(at)],[('3. Atraso: o cabelo',0),('chega depois.',1)],((0,0,0,1),(0,0,2.5,1)),ov=[conta(3)],giros=V))
    # 4 ritmo: rastro de bolinhas em tempos iguais
    r0=ini(5);VEL=.62;t5=lambda t:((t-T[5])*VEL+.35)%CC
    L.append(P(T[5],T[6],'animacao',cj,[mel(lambda t:Z.pulo(t5(t)),-2.6)],[('4. Ritmo: devagar',0),('em cima, rápido embaixo.',1)],((0,0,0,1),(0,0,1.5,1)),ov=[conta(4),('rastro',lambda t:t5(t))],props='limpo'))
    # tudo junto, com rodopio
    def roda(t):
        u=cic(t,T[6],.42);n=int((t-T[6]+.42)/CC);P_=Z.pulo(u)
        if n%2==1:P_['giro']=360*Z.SS(Z.U0-.06,Z.U1+.02,u)
        return P_
    L.append(P(T[6],T[7],'animacao',cj,[mel(lambda t:Z.pulo(cic(t,T[6],.42),vida=0),-3.9),mel(roda,3.9)],[('Junta tudo.',0),('Olha a diferença!',1)],((0,0,0,1),(0,0,1.6,1)),ov=[('etiquetas',['sem vida','com vida'],1350)],props='limpo'))
    # o livro
    lv=palavra(7,'do livro')
    def livro(t):
        k=Z.SS(0,.4,t-lv+.35);b=lambda s:Z.mix(Z.ABRE if s else Z.CINT,Z.B((.19,.66,-.50),(1,-.5,-.5),dir=(-.12,.75,.5),palma=(-1,-.12,.05),garra=.42,polegar=-6.),k);return dict(Z.vivo(t,m,dict(brE=b(0),brD=b(1)),1-.6*k),livro=k)
    L.append(P(T[7],T[8],'animacao',cam(9.6,7.0),[mel(livro)],[('São parte dos 12',0),('princípios da animação.',1)],M0,ov=[('mono','> The Illusion of Life (Disney, 1981)')]))
    s0=ini(8);pr=palavra(8,'procura')
    L.append(P(T[8],T[9],'animacao',C(0,7.9,11.6),[mel(lambda t:Z.vivo(t,m,dict(brE=Z.gesto(t,[(0,Z.CINT),(pr+.7,Z.ABRE)]),brD=Z.gesto(t,[(0,Z.ABRE),(pr-.2,Z.QUATRO),(fim(8)-.5,Z.ACENO(t))]))))],[('Procura os quatro',0),('no próximo desenho.',1)],((0,0,0,1),(0,0,4,1)),fim='salva pra não esquecer'))
    return L
F['pulo-vivo']=pulo_vivo
# ---- gráficos
def _px(K,p,t,x,z):
    c=p['cam'];q=K.mov(p,t);M=K.camada(c,q,c['D']);X,Y,_,_=K.proj(c,(x,0,z));return M[0,0]*X+M[0,2],M[1,1]*Y+M[1,2]
def seta_mel(K,I,p,t,t0,fn):
    u=fn(t);k=Z.SS(.24,.42,u)*(1-Z.SS(.76,.82,u));s=Z.SS(Z.U0-.04,Z.U0+.06,u)*(1-Z.SS(1.2,1.35,u))
    for a,cima in((k,0),(s,1)):
        if a<.02:continue
        for x in(-4.6,4.6):
            X,Y=_px(K,p,t,x,6.);d=-1 if cima else 1;Y+=d*(12*math.sin(t*9));L=np.zeros((K.H,K.W),np.float32);q=np.array([[-20,-95*d],[20,-95*d],[20,15*d],[62,15*d],[0,95*d],[-62,15*d],[-20,15*d]],np.float32)+np.float32([X,Y]);cv2.fillPoly(L,[np.round(q*16).astype(np.int32)],float(a),cv2.LINE_AA,4);b=cv2.GaussianBlur(L,(0,0),14);I+=(255-np.clip(I,0,255))*b[...,None]*np.array(AMB,np.float32)/255*.5;I*=1-L[...,None];I+=L[...,None]*np.array(AMB,np.float32)
def rotulos(K,I,p,t,t0,ls):
    for a,b,s in ls:
        k=K.sai3((t-a)/.18)*(1-min(1,max(0,(t-b)/.12)))
        if k>.01:
            w=int(larg(s,'mb',38))+90;cola(I,caixa(w,92,s,True),K.W-w-70,640,k,.8+.2*k)
def rastro(K,I,p,t,t0,fn):
    """uma bolinha a cada intervalo igual: juntas no topo, separadas embaixo"""
    u=fn(t);x=1.9;n=11
    for i in range(n+1):
        ui=Z.U0+(Z.U1-Z.U0)*i/n;h=Z.altura(ui)
        if u>=ui and i<=n:
            X,Y=_px(K,p,t,x+(0 if i<=n/2 else 1.8),4.0+h*2.75*2.6);k=min(1,(u-ui)/.03)*(1-Z.SS(2.1,2.28,u));r=17+12*max(0,1-(u-ui)/.06)
            if k>0:L=np.zeros((K.H,K.W),np.float32);cv2.circle(L,(int(X*16),int(Y*16)),int(r*16),float(k),-1,cv2.LINE_AA,4);b=cv2.GaussianBlur(L[::4,::4],(0,0),3);I+=(255-np.clip(I,0,255))*cv2.resize(b,(K.W,K.H))[...,None]*np.array(AMB,np.float32)/255*.5;I*=1-L[...,None];I+=L[...,None]*np.array(AMB if i<=n/2 else PAPEL,np.float32)
    for dx,s in((0,'sobe'),(1.8,'desce')):
        X,Y=_px(K,p,t,x+dx,3.2);a=linha(s,'mb',36,AMB if dx==0 else PAPEL);cola(I,a,X-a.shape[1]/2,Y,min(1,(t-p['t0'])/.3))
E.seta_mel=seta_mel;E.rotulos=rotulos;E.rastro=rastro
