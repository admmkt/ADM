"""Desenha o personagem em T-pose ou com os braços em qualquer ângulo. uso: tpose.py saida.png"""
import numpy as np,cv2,sys;from pecas import *;from frente import frente,CX
def malha(D,T,P,Q,cor=1.):
    """desenha a tira T na imagem D (float BGRA pré-multiplicada): P e Q são as bordas de cima e de baixo, por coluna"""
    n=len(P);NVv=9;v=np.linspace(0,1,NVv);G=P[:,None]*(1-v)[None,:,None]+Q[:,None]*v[None,:,None];mx=np.full(D.shape[:2],-1,np.float32);my=mx.copy();iu=np.linspace(0,T.shape[0]-1,n);iv=v*(T.shape[1]-1)
    for i in range(n-1):
        for j in range(NVv-1):
            for tri in(((i,j),(i+1,j),(i,j+1)),((i+1,j),(i+1,j+1),(i,j+1))):
                p=np.array([G[a,b] for a,b in tri]);x0,y0=np.maximum(np.floor(p.min(0)).astype(int)-1,0);x1=min(int(p[:,0].max())+2,D.shape[1]);y1=min(int(p[:,1].max())+2,D.shape[0])
                if x1<=x0 or y1<=y0:continue
                d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
                if abs(d)<1e-6:continue
                X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1));b=((X-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(Y-p[0,1]))/d;c=((p[1,0]-p[0,0])*(Y-p[0,1])-(X-p[0,0])*(p[1,1]-p[0,1]))/d;k=(b>=-.02)&(c>=-.02)&(b+c<=1.02);U=[iu[a] for a,_ in tri];V=[iv[b_] for _,b_ in tri]
                mx[Y[k],X[k]]=(V[0]+b*(V[1]-V[0])+c*(V[2]-V[0]))[k];my[Y[k],X[k]]=(U[0]+b*(U[1]-U[0])+c*(U[2]-U[0]))[k]
    t=T.copy();t[...,:3]*=t[...,3:]/255;R=cv2.remap(t.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*(mx>=0)[...,None];R=np.clip(R,0,255);D[:]=R+D*(1-R[...,3:]/255)
RECOLHE=1.
def giro_mao(ang):
    """0 = braço para baixo (dorso à vista, polegar para dentro); 1 = braço aberto ou erguido (palma à frente, polegar para cima e para a cabeça)"""
    return float(SS(62,40,np.float64(ang[0]+ang[1])))
def mao(b,ang):
    """textura da tira com a mão já girada no punho"""
    if giro_mao(ang)<=.5:return b['T']
    if 'Tg' not in b:
        T=b['T'];s=SS(b['punho']+1,b['punho']+9,np.linspace(0,b['fim'],len(T)))[:,None,None];b['Tg']=(T*(1-s)+T[:,::-1]*s).astype(T.dtype)
    return b['Tg']
def linha(OM,lado,b,ang,E,cai=.5):
    """linha central do braço: ang=(ombro, cotovelo, punho) em graus; 0 = horizontal, positivo = para baixo"""
    s=OM[0 if lado=='e' else 1];O,I=np.array(s,float);sg=-1 if lado=='e' else 1;u=np.linspace(0,b['fim'],110);w=np.interp(u,b['u'],b['w']);w0=np.linalg.norm(O-I);a=np.radians(ang[0])*SS(0,b['manga']*.8+8,u)+np.radians(ang[1])*SS(b['cotovelo']-w[45]*.6,b['cotovelo']+w[45]*.6,u)+np.radians(ang[2])*SS(b['punho']-12,b['punho']+14,u)
    wm=np.interp(b['manga']+6,b['u'],b['w']);c0=(O+I)/2;alvo=O[1]+wm/2+w0*.03;du=np.gradient(u);dirx,diry=np.cos(a),np.sin(a);cx=c0[0]+sg*np.r_[0,np.cumsum(dirx[1:]*du[1:])];cy=c0[1]+(alvo-c0[1])*SS(0,b['manga']*.7+6,u)+np.r_[0,np.cumsum(diry[1:]*du[1:])]
    h=np.clip(ang[0]/70,0,1)*RECOLHE*SS(0,b['manga']*.75,u);cx=cx-sg*h*b['manga']*.24;cy=cy+h*b['manga']*.13   # braço abaixado: o ombro recolhe e desce
    N=np.c_[-diry*-sg*-1*0+diry*sg,-dirx];P=np.c_[cx,cy]+N*w[:,None]/2;Q=np.c_[cx,cy]-N*w[:,None]/2
    g=giro_mao(ang);f=1-(1-max(.45,abs(np.cos(np.pi*g))))*SS(b['punho']-4,b['punho']+14,u)[:,None];C_=(P+Q)/2;P,Q=C_+(P-C_)*f,C_+(Q-C_)*f   # no meio do giro a mão aparece de lado
    k=(1-SS(0,b['manga']*.75+4,u))[:,None];g0=np.radians(max(ang[0],0)*cai);P0=O+np.c_[sg*u*.95*np.cos(g0),u*np.sin(g0)];Q0=I+np.c_[sg*u*.55,u*0];P[0],Q[0]=O,I;P=P*(1-k)+(P0*k+P*0);Q=Q*(1-k)+Q0*k
    return P,Q
PESCOCO=dict(teo=(215,222),caio=(185,222),bento=(245,232),lia=(180,232),nina=(200,242),dora=(195,285))
def personagem(q,esq=(0,0,0),dir=(0,0,0),E=2.,W=1300,H=1090,cabeca=0.,quadril=0.,ossos=0.,_m={}):
    if q not in _m:
        from rig import alisa,RELOGIO
        _m[q]=(frente(q),tira(q,'e'),tira(q,'d'));alisa(_m[q][1]);q in RELOGIO or alisa(_m[q][2])
    (c,xs),be,bd=_m[q];D=np.zeros((int(H*E),int(W*E),4),np.float32);ox=W/2-(xs[0][0][0]+xs[1][0][0])/2;oy=H-14-np.where(c[...,3]>128)[0].max();M=np.float32([[E,0,ox*E],[0,E,oy*E]]);p=c.copy();p[...,:3]*=p[...,3:]/255;C=np.clip(cv2.warpAffine(p,M,(D.shape[1],D.shape[0]),flags=cv2.INTER_CUBIC),0,255)
    if cabeca: # a cabeça tomba no pescoço
        nx,ny=np.float32((CX+ox)*E),np.float32((PESCOCO[q][1]+oy)*E);Y,X=np.mgrid[:D.shape[0],:D.shape[1]].astype(np.float32);a=np.radians(cabeca)*SS(ny+14*E,ny-34*E,Y).astype(np.float32);co,se=np.cos(a),np.sin(a);C=cv2.remap(C.astype(np.float32),(nx+(X-nx)*co+(Y-ny)*se).astype(np.float32),(ny-(X-nx)*se+(Y-ny)*co).astype(np.float32),cv2.INTER_CUBIC).clip(0,255)
    D[:]=C;L=[]
    for l,b,a in(('e',be,esq),('d',bd,dir)):
        P,Q=linha(xs,l,b,a,E);malha(D,mao(b,a),(P+[ox,oy])*E,(Q+[ox,oy])*E);u=np.linspace(0,b['fim'],110);k=[int(np.searchsorted(u,v)) for v in(b['manga']*.25,b['cotovelo'],b['punho'])]+[107];L.append((((P+Q)/2+[ox,oy])*E,k))
    if ossos: # esqueleto por cima
        G=D.copy();cor=(0,176,255,255);n=np.array([CX+ox,PESCOCO[q][1]+oy])*E;pt=lambda v:tuple(np.round(v).astype(int).tolist());j=[n]
        for M_,k in L:
            cv2.line(G,pt(n),pt(M_[k[0]]),cor,max(2,int(5*E)),cv2.LINE_AA);j+= [M_[i] for i in k]
            for a_,b_ in zip(k,k[1:]):cv2.line(G,pt(M_[a_]),pt(M_[b_]),cor,max(2,int(5*E)),cv2.LINE_AA)
        for v in j:cv2.circle(G,pt(v),int(11*E),(20,16,14,255),-1,cv2.LINE_AA);cv2.circle(G,pt(v),int(8*E),cor,-1,cv2.LINE_AA)
        D=D*(1-ossos)+G*ossos
    if quadril: # peso do corpo de uma perna para a outra
        Y,X=np.mgrid[:D.shape[0],:D.shape[1]].astype(np.float32);D=cv2.remap(D.astype(np.float32),(X-quadril*E*SS(H*E*.97,H*E*.35,Y)).astype(np.float32),Y,cv2.INTER_LINEAR)
    return D
def sobre(D,cor=(58,48,44)):
    return (D[...,:3]+np.array(cor,np.float32)*(1-D[...,3:]/255)).clip(0,255).astype(np.uint8)
if __name__=='__main__':
    L=[personagem(q,E=1.) for q in('teo','caio','bento','lia','nina','dora')];cv2.imwrite(sys.argv[1],np.vstack([np.hstack([sobre(x,(160,150,130)) for x in L[:3]]),np.hstack([sobre(x,(160,150,130)) for x in L[3:]])]))
