"""Rig do corpo inteiro: bacia, tronco, pescoço, cabeça, quadris, joelhos, tornozelos, braços, olhos, sobrancelhas e boca.
A arte de frente vira uma malha só, presa aos ossos com pesos suaves. As medidas são (distância do eixo, y) na arte."""
import math
from tpose import *
JUNTA=dict( # cintura, virilha, quadril, joelho, tornozelo
 teo=(465,565,(38,520),(58,705),(84,892)),caio=(485,597,(40,545),(68,760),(92,962)),bento=(545,668,(62,640),(76,800),(78,925)),
 lia=(392,512,(42,480),(64,700),(80,900)),nina=(405,575,(45,500),(64,700),(77,908)),dora=(465,618,(62,580),(66,790),(52,985)))
ROSTO=dict( # olho (centro x, y, alto, baixo, canto de dentro, canto de fora), boca (meia largura, y do canto, y do meio), queixo
 teo=((25.5,120,108,133,12,38),(27,158.5,169),201),caio=((25.5,121,109.5,134,12,39),(28,161,172),208),bento=((24,126,113.5,136,12,37),(27,160,171),232),
 lia=((27,121,106,134,13,42),(26,157,167),197),nina=((27,132,117.6,145.5,13,42),(24,169,179),208),dora=((28,184,169,198.6,14,43),(27,222,231.5),270))
EIXO_X=dict(teo=.5,caio=.25,bento=.55,lia=.45,nina=.45,dora=.5) # centro do corpo na arte, em unidades do cenário
FEM=('lia','nina','dora');XM=340;U=2.
NEUTRA=dict(esq=(0,0,0),dir=(0,0,0),bacia=(0,0,0),tronco=0.,resp=0.,cabeca=0.,vira=0.,acena=0.,perfil=0.,pe_e=(0,0,0),pe_d=(0,0,0),abre=.5,pisca=0.,olhar=(0,0),sob=0.,boca=0.,larga=.5,ossos=0.,estica=1.,cabelo=(0,0))
def rot(a):a=np.radians(a);return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
def gira(c,a,t=(0,0),s=(1,1)): # transformação 2x3 em volta de c
    R=rot(a)@np.diag(s);c=np.array(c,float);return np.c_[R,c+np.array(t,float)-R@c]
def junta(A,B):return np.c_[A[:,:2]@B[:,:2],A[:,:2]@B[:,2]+A[:,2]]
def osso(a0,b0,a,b): # leva o osso a0-b0 para a-b: gira e encurta no comprimento
    a0,b0,a,b=[np.array(v,float) for v in(a0,b0,a,b)];d0,d=b0-a0,b-a;l0,l=np.linalg.norm(d0),np.linalg.norm(d);d0/=l0;d/=l;n0,n=np.array([-d0[1],d0[0]]),np.array([-d[1],d[0]]);R=np.outer(d,d0)*l/l0+np.outer(n,n0);return np.c_[R,a-R@a0]
ap=lambda M,p:np.asarray(p,float)@M[:,:2].T+M[:,2]
def ossos_de(q,p):
    """matrizes de cada osso e posição das juntas; x relativo ao eixo"""
    ci,vi,h,k,t=JUNTA[q];bx,by,ba=p['bacia'];Mb=gira((0,ci+30),ba,(bx,by));Mt=junta(Mb,gira((0,ci),p['tronco'],s=(1+.012*p['resp'],1+.014*p['resp'])));n=PESCOCO[q][1];Mc=junta(Mt,gira((0,n),p['cabeca'],(0,-1.2*p['resp'])));M=dict(b=Mb,t=Mt,c=Mc);J=dict(bacia=ap(Mb,(0,ci+30)),peito=ap(Mt,(0,(ci+n)/2-20)),pescoco=ap(Mt,(0,n)),testa=ap(Mc,(0,ROSTO[q][0][1]-30)))
    for l,sg in(('e',-1),('d',1)):
        H0,K0,A0=[np.array((sg*v[0],v[1]),float) for v in(h,k,t)];dx,dy,ang=p['pe_'+l];H=ap(Mb,H0);A=A0+[dx,dy];L1,L2=np.linalg.norm(K0-H0),np.linalg.norm(A0-K0);r=L1/(L1+L2);nn=lambda d:np.array([d[1],-d[0]])/np.linalg.norm(d)*sg;o0=(K0-H0-(A0-H0)*r)@nn(A0-H0);D0,D=np.linalg.norm(A0-H0),np.linalg.norm(A-H)
        K=H+(A-H)*r+nn(A-H)*(o0+p['abre']*L1*np.sqrt(max(0.,1-(D/D0)**2)));Mp=gira(A0,ang,(dx,dy));M['x'+l],M['s'+l],M['p'+l]=osso(H0,K0,H,K),osso(K0,A0,K,A),Mp;J['perna_'+l]=[H,K,A,ap(Mp,A0+[sg*10,50])]
    return M,J
def pesos(q,X,Y):
    ci,vi,h,k,t=JUNTA[q];n=PESCOCO[q][1];w={};alto=1-SS(ci-60,ci+12,Y);c=1-SS(n-34,n+14,Y);w['c']=c;w['t']=alto*(1-c);d=np.abs(X);cx=SS(vi-62+30*(1-np.clip(d/60,0,1)),vi+42,Y);jo=SS(k[1]-34,k[1]+34,Y);to=SS(t[1]-14,t[1]+12,Y);w['b']=(1-alto)*(1-cx);w['x']=cx*(1-jo);w['s']=cx*jo*(1-to);w['p']=cx*jo*to;return w
def triang(img,V0,V1,F,size):
    """desenha a textura pela malha: V0 na textura, V1 na saída"""
    ids=np.zeros(size[::-1],np.int32);P=np.round(V1*16).astype(np.int32)
    for i,f in enumerate(F):cv2.fillConvexPoly(ids,P[f],i+1,cv2.LINE_8,4)
    a,b,c=V1[F[:,0]],V1[F[:,1]],V1[F[:,2]];A=np.stack([np.c_[a,np.ones(len(a))],np.c_[b,np.ones(len(a))],np.c_[c,np.ones(len(a))]],1);ruim=np.abs(np.linalg.det(A))<1e-3;A[ruim]=np.eye(3);T=np.linalg.inv(A)@V0[F];y,x=np.nonzero(ids);i=ids[y,x]-1;r=np.einsum('ij,ijk->ik',np.c_[x,y,np.ones(len(x))],T[i]);mx=np.full(ids.shape,-9,np.float32);my=mx.copy();mx[y,x],my[y,x]=r[:,0],r[:,1];return cv2.remap(img,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
_c={}
# sobras do desenho que só aparecem quando as pernas se abrem: (y0, y1, distância do eixo de, até, brilho máximo)
SOBRA=dict(teo=[(538,612,0,15,46)],lia=[(508,575,0,12,44)],dora=[(986,1054,0,11,999)],bento=[(792,870,120,140,999),(984,1000,115,140,999)])
def limpa(q,c):
    X=np.abs(np.arange(c.shape[1])-XM)[None];Y=np.arange(c.shape[0])[:,None]
    for a,b,x0,x1,l in SOBRA.get(q,[]):
        m=((Y>=a)&(Y<b)&(X>=x0)&(X<x1)&(c[...,:3].mean(-1)<l)&(c[...,3]>0)).astype(np.uint8)
        if l<999:m=cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3))),np.ones((3,3)))
        c[...,3]*=1-cv2.GaussianBlur(m.astype(np.float32),(0,0),.7)
    return c
def alisa(b):
    """contorno do antebraço e do punho sem farpas: a borda de cada lado vira uma curva contínua (só corta, nunca acrescenta)"""
    T=b['T']=b['T'].copy();n,m=T.shape[:2];r=(n-1)/b['fim'];a=T[...,3]>110;v=(np.arange(m)+.5)/m;u=np.arange(n)/r;ok=SS(b['manga']+8,b['manga']+20,u)*(1-SS(b['punho']+20,b['punho']+34,u));ha=a.any(1);lo=np.where(ha,a.argmax(1),0)/m;hi=np.where(ha,m-a[:,::-1].argmax(1),m)/m;k=int(11*r)|1;sg=5*r
    env=lambda x:cv2.GaussianBlur(cv2.dilate(x.astype(np.float32).reshape(-1,1),np.ones((k,1)),borderType=cv2.BORDER_REPLICATE),(1,0),1,sigmaY=sg,borderType=cv2.BORDER_REPLICATE).ravel()
    L,H=env(lo)*ok,1-env(1-hi)*ok;g=np.clip((v[None]-L[:,None])/.05,0,1)*np.clip((H[:,None]-v[None])/.05,0,1);g=1-(1-g)*ok[:,None];T[:]=(T*(g[...,None] if T[...,:3][T[...,3]<1].max(initial=0)<=1 else np.dstack([np.ones_like(g)]*3+[g]))).astype(T.dtype)
def carrega(q):
    if q in _c:return _c[q]
    c,xs=frente(q);c=limpa(q,c[:,CX-XM:CX+XM].copy());c[...,:3]*=c[...,3:]/255;T=cv2.resize(c,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC).clip(0,255);T[...,:3]=np.minimum(T[...,:3],T[...,3:]);S=[]
    al=cv2.dilate((c[...,3]>3).astype(np.uint8),np.ones((5,5)));h=c.shape[0];ps=8
    if q=='nina':al[:300]=np.maximum(al[:300],cv2.dilate(al[:300],np.ones((61,85))))   # espaço para o cabelo balançar
    for lado in(-1,1):
        gx=np.arange(0,XM+1,ps)*lado;gy=np.arange(0,h+ps,ps);X,Y=np.meshgrid(gx.astype(float),gy.astype(float));V=np.c_[X.ravel(),Y.ravel()];n=len(gx);F=[]
        for i in range(len(gy)-1):
            for j in range(n-1):
                x0=XM+min(gx[j],gx[j+1])
                if al[gy[i]:gy[i+1]+1,x0:x0+ps+1].any():a=i*n+j;F+=[(a,a+1,a+n),(a+1,a+n+1,a+n)]
        F=np.array(F);u,inv=np.unique(F,return_inverse=True);V=V[u];S.append((V,inv.reshape(F.shape),pesos(q,V[:,0],V[:,1])))
    be,bd=tira(q,'e'),tira(q,'d')
    for l,b in(('e',be),('d',bd)):
        if not(l=='d' and q in RELOGIO):alisa(b)
    if q=='lia': # pele com pele: a sombra da emenda do ombro sai
        for b in(be,bd):b['T'][:24]=b['T'][24:25]
    _c[q]=(T,xs,S,be,bd,int(np.where(c[...,3]>128)[0].max()));return _c[q]
_r={}
def veste(q,cor=None,sumir=False):
    """texturas (corpo, braço e, braço d) com a camisa de outra cor, ou sem a camisa (efeito de fundo verde)"""
    T,xs,S,be,bd,sola=carrega(q)
    if not cor and not sumir:return T,be['T'],bd['T']
    k=(q,cor,sumir)
    if k in _r:return _r[k]
    ci=JUNTA[q][0];n=PESCOCO[q][1];h,w=T.shape[:2];a=np.maximum(T[...,3:],1);c=T[...,:3]/a*255;V,m_=c.max(-1),c.min(-1);s=(V-m_)/np.maximum(V,1);Y=np.arange(h)[:,None]/U
    if q=='caio':M=(V<104)&(Y>n-14)&(Y<ci+36)&~((c[...,0]>c[...,2]*.97)&(Y>ci-20))
    else:M=((s<.40)&(V>105)&(Y>n-14)&(Y<ci+30))|((Y>n+62)&(Y<ci-6)&(np.abs(np.arange(w)/U-XM)[None]<90))
    M=(M&(T[...,3]>60)).astype(np.uint8);M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((5,5)));M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((25,25)));nc,lb,st,_=cv2.connectedComponentsWithStats(M);M=(lb==1+st[1:,4].argmax()).astype(np.uint8);M=cv2.dilate(M,np.ones((5,5)));M=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.2)
    def novo(T,M):
        T=T.astype(np.float32).copy()
        if sumir:return T*(1-M[...,None])
        a=T[...,3:];c=T[...,:3]/np.maximum(a,1)*255;l=c.max(-1);md=np.median(l[(M>.9)&(a[...,0]>200)]);alvo=np.array([int(cor[i:i+2],16) for i in(5,3,1)],float);x=np.clip(alvo*np.clip(l/md,.3,1.45)[...,None],0,255);T[...,:3]=T[...,:3]*(1-M[...,None])+x*a/255*M[...,None];return T
    L=[novo(T,M)]
    for b in(be,bd):
        t=b['T'];pre=t[...,:3][t[...,3]<1].max(initial=0)<=1;u=np.linspace(0,b['fim'],len(t));m=np.repeat((1-SS(b['manga']-1,b['manga']+1.5,u))[:,None],t.shape[1],1).astype(np.float32)
        if not pre:t=t.astype(np.float32).copy();t[...,:3]*=t[...,3:]/255
        c=t[...,:3]/np.maximum(t[...,3:],1)*255;sm=(c.max(-1)-c.min(-1))/np.maximum(c.max(-1),1);pele=(sm>.45) if q!='caio' else (c.max(-1)>120);m*=1-cv2.GaussianBlur(cv2.morphologyEx((pele&(u[:,None]>b['manga']*.6)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))).astype(np.float32),(0,0),1);r=novo(t,m)
        if not pre:r[...,:3]=np.clip(r[...,:3]/np.maximum(r[...,3:],1)*255,0,255)
        L.append(r.astype(b['T'].dtype))
    _r[k]=tuple(L);return _r[k]
def pinta(I,pol,cor,op=1.,f=0.):
    """preenche um polígono (coordenadas da arte) na textura do rosto; I pré-multiplicada e opaca ali"""
    m=np.zeros(I.shape[:2],np.uint8);cv2.fillPoly(m,[np.round((np.asarray(pol)+[XM,0])*U*16).astype(np.int32)],255,cv2.LINE_AA,4);m=(cv2.GaussianBlur(m,(0,0),f) if f else m).astype(np.float32)[...,None]/255*op;I[...,:3]=I[...,:3]*(1-m)+np.asarray(cor,np.float32)*m
def face(q,T,p):
    (ex,ey,et,eb,ei,eo),(bw,b0,b1),qx=ROSTO[q];y1=int((qx+30)*U);I=T[:y1].copy();Y,X=np.mgrid[:y1,:I.shape[1]].astype(np.float32);X=X/U-XM;Y=Y/U;dx=np.zeros_like(X);dy=np.zeros_like(X);boca,la=np.clip(p['boca'],0,1),p['larga']
    # virar e acenar: os traços deslizam dentro do contorno do rosto
    if p['vira'] or p['acena']:my=(ey+b1)/2-4;k=np.exp(-(np.abs(X)/52)**4-(np.abs(Y-my)/50)**4);dx-=p['vira']*k*(1-.25*(X/52)**2);dy-=p['acena']*k
    fx=-dx.copy();fy=-dy.copy()
    for sg in(-1,1):
        if p['sob']:k=np.exp(-((X-sg*ex)/21)**4-((Y-(et-15))/9)**4);dy+=p['sob']*3.4*k*(1 if p['sob']>-.3 else 1.25+.95*np.clip((ex-np.abs(X))/13,-1,1))
        if any(p['olhar']):r=((X-sg*(ei+eo-3)/2)/((eo-ei)/2-1))**2+((Y-(et+eb)/2-1)/((eb-et)/2))**2;k=np.clip(1-r**1.6,0,1)**.7;dx-=p['olhar'][0]*3.4*k;dy-=p['olhar'][1]*2.4*k
    ov=np.array([p['vira']*.96,p['acena']*.97]);g=0.
    if boca>.04:
        esc=.62+.42*la;g=boca*(19-4*la);x=X-ov[0];yb=Y-ov[1];k=np.exp(-(np.abs(x)/36)**6-(np.abs(yb-b1+3)/16)**4);dx+=(x/esc-x)*k;w=bw*esc;u=np.clip(np.abs(x)/w,0,1);ym=b0+(b1-b0)*(1-u*u)+0.;gp=g*np.clip(1-u**2.4,0,1)**.65;lat=np.exp(-(np.abs(x)/50)**4);cai=(1-SS(b1+2,qx+16,yb));dy-=np.where(yb>ym+gp*.3,.8*np.maximum(gp,g*.28*lat)*cai,0);dy+=np.where(yb<=ym+gp*.3,.2*gp*SS(b1-16,b1-6,yb),0)
    if np.abs(dx).max()+np.abs(dy).max()>1e-3:I=cv2.remap(I,((X+dx+XM)*U).astype(np.float32),((Y+dy)*U).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if boca>.04:
        w=bw*esc*1.0;u=np.linspace(-1,1,41);ym=b0+(b1-b0)*(1-u*u);gp=g*np.clip(1-np.abs(u)**2.4,0,1)**.65;x=u*w;C=lambda s,i:np.r_[np.c_[x,ym+s],np.c_[x,ym+i][::-1]]+ov;f=q in FEM;lab=(62,70,186) if f else (62,84,172)
        esp=(1.9 if f else 1.1)*np.clip(1-np.abs(u)**4,.1,1);pinta(I,C(-.2*gp-esp,.8*gp+esp*1.5),lab,min(1,boca*5),.9);buraco=C(-.2*gp,.8*gp);A=I.copy();pinta(A,buraco,(26,20,70))
        if g>4:
            t=np.linspace(0,2*np.pi,30);pinta(A,np.c_[np.cos(t)*w*.62,b1+.86*g+np.sin(t)*g*.42]+ov,(92,100,206),1,1.2);pinta(A,C(-.2*gp-1,-.2*gp+np.minimum(gp*.30,3.4)),(212,226,238))
        m=np.zeros(I.shape[:2],np.uint8);cv2.fillPoly(m,[np.round((buraco+[XM,0])*U*16).astype(np.int32)],255,cv2.LINE_AA,4);m=m[...,None]/255*min(1,boca*6);I=I*(1-m)+A*m
    if p['pisca']>.03:
        for sg in(-1,1):
            u=np.linspace(-1,1,41);m=(ei+eo)/2;r=(eo-ei)/2+1.2;x=sg*(m+u*r);ar=np.clip(1-np.abs(u)**2.5,0,1)**.55;c=(et+eb)/2+2;pi=p['pisca'];top=c-(c-et+2.2)*ar;bai=c+(eb-c+1.2)*ar;lid=top+(c+(eb-c)*.62*ar-top)*pi;ce=sg*m+ov[0];xs=int((ce+XM)*U);am=lambda y:I[int((y+ov[1])*U)-4:int((y+ov[1])*U)+4,xs-14:xs+14,:3].reshape(-1,3).mean(0);c1,c2=am(et-5),am(eb+7)
            if pi>.6:pinta(I,np.r_[np.c_[x,lid],np.c_[x,bai][::-1]]+ov,c2*.97,(pi-.6)/.4,1.2)
            n=8
            for k in range(n):a0,a1=k/n,(k+1)/n;pinta(I,np.r_[np.c_[x,top+(lid-top)*a0],np.c_[x,lid][::-1]]+ov,c1*(1-a1*.6)+c2*a1*.6,1,1.4)
            e=(1.9 if q in FEM else 1.3)*np.clip(ar,.3,1);v=np.abs(u)<.97;pinta(I,np.r_[np.c_[x,lid-e*.6][v],np.c_[x,lid+e*.6][v][::-1]]+ov,(24,28,46))
    R=T.copy();k=np.clip(((qx+30)-Y)/8,0,1)[...,None];R[:y1]=I.clip(0,255)*k+T[:y1]*(1-k);return R
def perfil(q,T,f):
    """vira a cabeça inteira para o lado f (-1..1): o rosto desliza, o lado de lá encurta e a orelha de cá aparece"""
    if abs(f)<.01:return T
    qx=ROSTO[q][2];y1=min(T.shape[0],int((qx+70)*U));I=T[:y1];Y,X=np.mgrid[:y1,:I.shape[1]].astype(np.float32);X=X/U-XM;Y=Y/U;s=np.sign(f);a=np.array([-150,-112,-82,-52,0,52,82,112,150.]);b=a+abs(f)*np.array([0,5,11,13,21,-1,-13,-9,0]);src=np.interp((X*s).ravel(),b,a).reshape(X.shape)*s;k=1-SS(qx-14,qx+42,Y);R=T.copy();R[:y1]=cv2.remap(I,((X+(src-X)*k+XM)*U).astype(np.float32),(Y*U).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);return R
_h={}
def mechas(q,T):
    """separa o cabelo da pele e da roupa (textura neutra): camada só de cabelo, completada por baixo da orelha, e a máscara do que fica parado"""
    if q not in _h:
        y1=int((PESCOCO[q][1]+70)*U);I=T[:y1];a=np.maximum(I[...,3:],1);c=I[...,:3]/a*255;V=c.max(-1);op=(I[...,3]>40);X=np.abs(np.arange(I.shape[1])/U-XM)[None]
        fixo=((V>150)&op).astype(np.uint8);fixo=cv2.morphologyEx(fixo,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));nc,lb,st,_=cv2.connectedComponentsWithStats(fixo);fixo=np.isin(lb,[i for i in range(1,nc) if st[i,4]>900]).astype(np.uint8);fixo=cv2.morphologyEx(fixo,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8));fixo=cv2.dilate(fixo,np.ones((5,5),np.uint8))
        Y=np.arange(y1)[:,None]/U;roupa=(fixo>0)&(Y>PESCOCO[q][1]-6);k=fixo.copy();k[roupa]=0;C=cv2.inpaint(c.clip(0,255).astype(np.uint8),cv2.dilate(k,np.ones((5,5),np.uint8)),6,cv2.INPAINT_TELEA).astype(np.float32);al=I[...,3].copy();al[roupa]=0;al[(Y>PESCOCO[q][1]+4)[:,0]]=0
        _h[q]=(np.dstack([C*al[...,None]/255,al]).astype(np.float32),cv2.GaussianBlur(fixo.astype(np.float32),(0,0),1.1)[...,None])
    return _h[q]
def balanca(q,T0,T,d):
    """cabelo solto: as mechas ao lado e abaixo do rosto vão para o lado (+ direita) e para cima (+), presas no alto da cabeça"""
    if max(abs(d[0]),abs(d[1]))<.3:return T
    H,fx=mechas(q,T0);n=PESCOCO[q][1];ey,qx=ROSTO[q][0][1],ROSTO[q][2];y1=len(H);I=T[:y1];Y,X=np.mgrid[:y1,:I.shape[1]].astype(np.float32);X=X/U-XM;Y=Y/U;a=np.abs(X);w=SS(ey-75,qx+10,Y)*SS(48,90,a);sg=np.sign(X);dx=w*(d[0]+sg*.45*abs(d[1]));dy=-w*d[1]
    M=cv2.remap(H,((X-dx+XM)*U).astype(np.float32),((Y-dy)*U).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    m=(SS(46,54,a)*SS(ey-78,ey-70,Y))[...,None].astype(np.float32);ab=(Y>n-6)[...,None]*np.minimum(1,fx+(Y>n+4)[...,None]);par=np.maximum(fx,ab)*(I[...,3:]/255)   # orelha, rosto e roupa por cima do cabelo que mexe
    N=I*par+M*(1-par*I[...,3:]/255);R=T.copy();R[:y1]=I*(1-m)+N*m;return R
def chao(q,E,H):return (H-14)*E
def boneco(q,p={},E=2.,W=1360,H=1130,tam=None,orig=None,roupa=None,sumir=False):
    """desenha o personagem na pose p (ver NEUTRA); BGRA pré-multiplicado. As solas ficam em H-14 na pose neutra.
    Com tam (pixels) e orig (pixel do eixo na sola), devolve as camadas separadas: corpo, braço esquerdo, braço direito; onde ficam os ombros; e a ponta do nariz"""
    p={**NEUTRA,**p};T,xs,S,be,bd,sola=carrega(q);T,te,td=veste(q,roupa,sumir);be,bd=[b if t is b['T'] else dict({k:v for k,v in b.items() if k!='Tg'},T=t) for b,t in((be,te),(bd,td))];M,J=ossos_de(q,p);o=np.array([W/2,H-14-sola],float) if orig is None else np.array([orig[0]/E,orig[1]/E-sola]);camadas=tam is not None;tam=tam or (int(W*E),int(H*E));T=balanca(q,T,perfil(q,face(q,T,p),p['perfil']),p['cabelo']);D=np.zeros((tam[1],tam[0],4),np.float32);ex,ey_=1/math.sqrt(p['estica']),p['estica'];tela=lambda v:((np.asarray(v)-[0,sola])*[ex,ey_]+[0,sola]+o)*E
    for l,(V,F,w) in zip('ed',S):
        V1=sum(w[k][:,None]*ap(M[k if k in M else k+l],V) for k in w);R=triang(T,(V+[XM,0])*U+(U-1)/2,tela(V1),F,tam);D=R+D*(1-R[...,3:]/255)
    L=[];cm=[D]
    for l,b,a in(('e',be,p['esq']),('d',bd,p['dir'])):
        P,Q=linha(xs,l,b,a,E,.15 if q=='caio' else .5);P,Q=[ap(M['t'],v-[CX,0]) for v in(P,Q)];D=np.zeros_like(D) if camadas else D;malha(D,mao(b,a),tela(P),tela(Q));cm.append(D);u=np.linspace(0,b['fim'],110);L.append([((P+Q)/2)[i] for i in [int(np.searchsorted(u,v)) for v in(b['manga']*.25,b['cotovelo'],b['punho'])]+[107]])
    if camadas:return cm,[tela(a[0]) for a in L],tela(ap(M['c'],(p['vira'],ROSTO[q][0][1]*.42+ROSTO[q][1][2]*.58+p['acena'])))
    if p['ossos']:
        G=D.copy();cor=(0,176,255,255);pt=lambda v:tuple(np.round(tela(v)).astype(int).tolist());j=J;cad=[[j['bacia'],j['peito'],j['pescoco'],j['testa']]]+[[j['bacia']]+j['perna_'+l] for l in 'ed']+[[j['pescoco']]+a for a in L]
        for c in cad:
            for a,b in zip(c,c[1:]):cv2.line(G,pt(a),pt(b),cor,max(2,int(5*E)),cv2.LINE_AA)
        for c in cad:
            for v in c:cv2.circle(G,pt(v),int(10*E),(20,16,14,255),-1,cv2.LINE_AA);cv2.circle(G,pt(v),int(7*E),cor,-1,cv2.LINE_AA)
        D=D*(1-p['ossos'])+G*p['ossos']
    return D
if __name__=='__main__': # folha de conferência: uso rig.py saida.png
    from multiprocessing import Pool
    B=dict(esq=(70,-8,4),dir=(70,-8,4));PS=[dict(ossos=1.),dict(B,bacia=(16,4,3),tronco=-5,cabeca=5,resp=1,pisca=1.),dict(B,bacia=(0,46,0),boca=.9,larga=.9),dict(B,bacia=(-16,3,-2),tronco=3,pe_d=(0,-58,10),dir=(20,-60,0),boca=.5,larga=.2,sob=1),dict(esq=(60,-90,0),dir=(60,-90,0),bacia=(20,16,0),pe_d=(46,0,-6),tronco=4,cabeca=-7,vira=7,olhar=(1,0),pisca=.0)]
    def um(q):
        L=[]
        for i,p in enumerate(PS):D=boneco(q,p,E=1.,W=880 if i==0 else 560);L.append(sobre(D,(160,150,130)))
        D=[sobre(boneco(q,p,E=2.,W=300)[(1116-carrega(q)[5]+50)*2-0:(1116-carrega(q)[5]+290)*2],(160,150,130)) for p in (PS[1],PS[2],PS[3],PS[4],dict(boca=.35,larga=.6,acena=4,sob=-1),dict(pisca=.5,olhar=(-1,.3)))];return np.hstack(L),np.hstack(D)
    with Pool(4) as p:R=p.map(um,list(ARQ),1)
    cv2.imwrite(sys.argv[1],cv2.resize(np.vstack([a for a,_ in R]),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA));cv2.imwrite(sys.argv[1].replace('.png','-r.png'),np.vstack([b for _,b in R]))
