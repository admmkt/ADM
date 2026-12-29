"""Rig dos personagens: tira os braços do corpo, refaz o que estava escondido e remonta cada braço como tira com ombro, cotovelo e punho.
Coordenadas nos recortes (r-*.png). Estação = (borda de fora, borda de dentro[, largura final]), do ombro aos dedos."""
import numpy as np,cv2,os
REC=os.environ.get('RECORTES',os.path.dirname(os.path.abspath(__file__))+'/../elenco/recortes')
ARQ=dict(teo='m-magro',caio='m',bento='m-robusto',lia='f-magra',nina='f',dora='f-robusta')
_c={}
def arte(q):
    if q not in _c:
        a=cv2.imread(f'{REC}/r-{ARQ[q]}.png',-1).astype(np.float32);_c[q]=a
    return _c[q].copy()
SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---- braços: lista de trechos (arte, tipo, escala, estações)
TEO_ANTE=[((83,375),(129,380)),((75,400),(116,400)),((72,425),(115,430)),((71,450),(110,455)),((72,480),(103,480)),((71,505),(102,505))]
TEO_MAO=[((71,505),(102,505)),((69,525),(118,518)),((67,550),(134,546)),((67,571),(137,574)),((76,593),(132,592)),((98,610),(120,610))]
BR=dict(
 teo=[('teo','pano',1,[((123,250),(153,326)),((104,290),(147,345)),((83,349),(137,367))]),('teo','pele',1,[((87,353),(134,369))]+TEO_ANTE),('teo','pele',1,TEO_MAO)],
 caio=[('caio','pano',1,[((271,262),(262,336)),((293,300),(264,338),62),((311,348),(267,341),60)]),('teo','pele',1.12,[((87,353),(134,369))]+TEO_ANTE),('teo','pele',1.12,TEO_MAO)],
 bento=[('bento','pano',1,[((95,250),(161,385)),((55,300),(158,405)),((27,360),(150,422)),((12,417),(143,437))]),('bento','pele',1,[((17,418),(135,436)),((16,440),(127,450)),((19,475),(134,465)),((38,515),(142,492),104),((62,548),(150,517),94),((86,574),(162,534),84)]),('teo','pele',1.5,[((71,450),(110,455),84),((72,480),(103,480),68),((71,505),(102,505),57)]),('teo','pele',1.75,TEO_MAO)],
 lia=[('lia','pele',1,[((128,240),(141,302)),((108,250),(124,298)),((85,275),(108,312)),((56,305),(84,334)),((38,325),(65,349))]),('lia','pele',1,[((28,366),(64,352)),((60,398),(87,376)),((95,425),(108,402),27),((111,436),(121,413),25)]),('teo','pele',.80,TEO_MAO)],
 nina=[('nina','pano',1,[((122,253),(140,318)),((100,272),(130,326)),((80,299),(119,335))]),('nina','pele',1,[((79,302),(117,335)),((65,320),(100,346)),((48,344),(80,366))]),('nina','pele',1,[((34,383),(76,374)),((60,415),(96,397)),((95,447),(119,427),27),((112,458),(127,435),25)]),('teo','pele',.84,TEO_MAO)],
 dora=[('dora','pano',1,[((90,300),(141,395)),((58,340),(138,410)),((42,365),(135,418)),((29,400),(128,427))]),('dora','pele',1,[((32,398),(124,424)),((26,425),(115,441)),((25,455),(107,457)),((40,490),(119,477),78),((64,521),(135,496),70),((86,542),(145,509),61)]),('teo','pele',1.2,[((71,450),(110,455),61),((72,480),(103,480),48),((71,505),(102,505),41)]),('teo','pele',1.32,TEO_MAO)])
# relógio no braço direito da imagem: (arte, estações, posição antes do punho)
RELOGIO=dict(teo=('teo',[((328,501),(289,508)),((333,532),(294,535))],1.05),lia=('lia',[((302,490),(273,495)),((304,517),(277,516))],1.12))
# ombros: costura (fora, dentro) esquerda e direita da imagem
OMB=dict(teo=(((123,250),(153,326)),((281,262),(272,335))),caio=(((98,248),(136,328)),((271,262),(262,336))),bento=(((95,250),(161,385)),((374,262),(402,385))),lia=(((128,240),(141,302)),((249,246),(257,302))),nina=(((122,253),(140,318)),((262,262),(276,325))),dora=(((90,300),(141,395)),((302,318),(331,388))))
# corpo sem braços: polígonos a apagar e a refazer (polígono, de onde vem a cor)
TIRA=dict(
 teo=[[(112,246),(146,326),(152,340),(152,350),(158,370),(160,420),(152,470),(150,500),(141,540),(135,552),(134,575),(116,612),(50,630),(50,246)],[(290,255),(279,300),(276,330),(270,345),(270,400),(277,432),(283,472),(285,500),(290,560),(294,600),(294,660),(350,660),(350,255)],[(212,578),(214,600),(209,632),(198,632),(203,600)]],
 caio=[[(88,240),(128,330),(150,330),(262,340),(262,456),(112,456),(40,456),(40,240)],[(280,255),(270,300),(268,336),(262,345),(262,456),(335,456),(335,255)],[(98,288),(170,288),(192,328),(275,328),(330,380),(300,432),(235,424),(130,414),(80,414)]],
 bento=[[(84,246),(154,385),(148,420),(143,460),(150,485),(170,536),(118,609),(100,612),(60,612),(0,480),(0,246)],[(384,255),(398,330),(402,385),(404,430),(408,480),(411,520),(412,560),(424,582),(431,604),(431,640),(470,640),(470,255)],[(90,812),(103,812),(108,840),(113,870),(119,903),(126,928),(119,946),(90,946)]],
 lia=[[(118,236),(136,304),(124,301),(109,315),(85,338),(67,352),(125,405),(150,392),(186,390),(198,400),(196,432),(165,442),(130,447),(112,455),(5,365),(5,345),(55,300),(85,270),(106,246)],[(256,244),(262,300),(256,310),(249,335),(246,360),(244,385),(254,393),(257,415),(265,445),(271,480),(278,520),(287,560),(287,620),(330,620),(330,335),(269,335),(262,270)],[(191,540),(193,590),(181,590),(186,560)]],
 nina=[[(112,246),(134,318),(138,322),(125,340),(80,372),(130,430),(165,405),(205,412),(203,448),(185,464),(133,478),(105,480),(8,385),(8,340),(70,280)],[(285,331),(276,332),(262,350),(262,400),(270,400),(274,420),(290,450),(297,490),(299,540),(297,600),(294,630),(350,640),(350,338)]],
 dora=[[(80,290),(134,395),(138,425),(137,450),(126,456),(112,462),(120,474),(150,506),(103,558),(80,556),(0,480),(0,290)],[(335,413),(311,436),(311,470),(323,480),(327,497),(343,520),(349,560),(351,600),(352,636),(390,640),(390,413)]])
FAZ=dict(
 teo=[],
 caio=[([(98,250),(271,262),(266,336),(262,370),(262,385),(265,464),(111,464),(114,385),(114,385),(121,350),(130,325)],[[(110,258),(266,264),(262,290),(200,290),(180,275),(110,275)],[(125,464),(255,464),(255,480),(125,480)]],0)],
 bento=[([(158,380),(151,410),(145,440),(142,470),(143,500),(152,531),(210,545),(210,380)],[(160,400),(215,400),(215,495),(165,495)],0),([(151,530),(130,552),(112,580),(99,616),(128,616),(190,548),(176,528)],[(130,560),(260,600),(260,640),(110,640)],0)],
 lia=[([(141,306),(128,232),(104,235),(70,262),(50,296),(56,312),(66,328),(80,340),(98,344),(116,322)],[(40,220),(120,200),(140,350),(60,350)],(-6,-58)),([(164,383),(150,408),(138,430),(126,452),(200,470),(215,415),(200,388)],[(145,440),(205,440),(205,520),(140,520)],0),([(253,240),(266,262),(274,330),(264,324),(250,308),(256,300)],[(262,260),(310,260),(300,330),(270,330)],(25,0))],
 nina=[([(167,402),(152,425),(138,450),(122,486),(200,490),(212,420)],[(150,474),(200,474),(212,440),(228,440),(228,540),(145,540)],0)],
 dora=[([(123,470),(103,504),(86,535),(74,572),(112,572),(165,515),(162,482),(150,472)],[(112,575),(150,540),(170,500),(200,500),(200,600),(112,600)],0)])
def pol(S,p,f=1.2):
    m=np.zeros(S,np.uint8);cv2.fillPoly(m,[np.round(np.array(p)*16).astype(np.int32)],255,cv2.LINE_AA,4);return cv2.GaussianBlur(m,(0,0),f).astype(np.float32)/255
def espalha(I,w,alvo):
    """cor lisa para a área alvo: média das amostras válidas pesada pela distância"""
    B=np.zeros_like(I);L=cv2.GaussianBlur(I,(0,0),1.5);yy,xx=np.nonzero(w);k=np.random.default_rng(1).permutation(len(yy))[:900];yy,xx=yy[k],xx[k];c=L[yy,xx];Y,X=np.nonzero(alvo)
    for a in range(0,len(Y),4000):d=((Y[a:a+4000,None]-yy)**2+(X[a:a+4000,None]-xx)**2+30.)**-1.6;B[Y[a:a+4000],X[a:a+4000]]=d@c/d.sum(1,keepdims=True)
    return B
def pele(c):return SS(18,48,c[...,2]-c[...,0])*SS(80,120,c[...,2])
# x inicial, x final, y no começo, y no fim, coluna modelo, y do topo nela, altura
FAIXA=dict(nina=(168,209,399,405,218,402,29),lia=(164,203,384,391,204,391,25))
def corpo(q):
    a=arte(q);S=a.shape[:2];C=a[...,:3];A=a[...,3]/255;t=np.zeros(S,np.float32);y=np.arange(S[0])[:,None]
    for p in TIRA[q]:t=np.maximum(t,pol(S,p,.7))
    # restos de pele colados no contorno do braço e fundo cinza preso entre mechas e pernas
    if q in('teo','bento','dora','nina'):t=np.maximum(t,cv2.GaussianBlur(((cv2.dilate(t,np.ones((15,15)))>.5)&(pele(C)>.4)&(y>dict(nina=397,teo=478,bento=600).get(q,380))).astype(np.float32),(0,0),.8))
    v=C.max(-1);L=C.mean(-1);dp=np.sqrt(np.maximum(cv2.blur(L*L,(5,5))-cv2.blur(L,(5,5))**2,0));cinza=(C[...,0]-C[...,2]>-3)&(dp<4)&(v>45)&(v<130)&(y<dict(teo=860,lia=880,bento=230,caio=230,nina=245,dora=290)[q]);cinza=cv2.morphologyEx(cinza.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
    # cresce do miolo liso até a borda da mecha
    nt=((np.abs(C-C.mean(-1,keepdims=True)).max(-1)<13)&(C[...,2]-C[...,0]<12)&(v>50)&(v<105)&(y<dict(dora=290,teo=225,bento=215,caio=215).get(q,235))).astype(np.uint8);n_,l_=cv2.connectedComponents(nt);cont=np.bincount(l_[(cinza>0)&(dp<3)],minlength=n_);cont[0]=0;cinza=np.maximum(cinza,(cont[l_]>10).astype(np.uint8))
    if q=='lia':cinza[230:420,140:270]=0  # blusa roxa
    A=A*(1-cv2.GaussianBlur(cv2.dilate(cinza,np.ones((3,3))).astype(np.float32),(0,0),.8))
    ok=(cv2.dilate(t,np.ones((9,9)))<.02)&(A>.98);falta=np.maximum(t,1-a[...,3]/255);A=A*(1-t);rng=np.random.default_rng(3)
    for p,src,des in FAZ[q]:
        w=(ok&(np.max([pol(S,z) for z in (src if isinstance(src[0][0],tuple) else [src])],0)>.5)).astype(np.float32);m=pol(S,p,.7);B=espalha(C,w,m>0);hf=C-cv2.GaussianBlur(C,(0,0),5 if des else 3);s=hf[w>0].std()*.5;n=cv2.GaussianBlur(rng.normal(0,1,S).astype(np.float32),(0,0),.8)
        if des:B+=np.roll(hf*w[...,None],(-des[1],-des[0]),(0,1))
        else:B+=(n/n.std()*min(s,2.5))[...,None]
        k=np.clip(cv2.GaussianBlur(cv2.dilate(falta,np.ones((7,7))),(0,0),3)*1.3,0,1)*(m>0);C=C*(1-k[...,None])+B*k[...,None];A=np.maximum(A,m)
    if q in FAIXA: # cós ou cinto que a mão cobria: repete a coluna vizinha
        x0,x1,ya,yb,cx,cy,h=FAIXA[q]
        for x in range(x0,x1):
            y0=ya+(yb-ya)*(x-x0)/(x1-x0);f=np.clip((x1-x)/4,0,1);Y=np.arange(int(y0),int(y0)+h);col=np.stack([np.interp(Y-y0+cy,np.arange(S[0]),arte(q)[:,cx,c]) for c in range(3)],-1);dentro=A[Y,x]>.5 ;g=(np.clip((Y-y0)/2,0,1)*np.clip((y0+h-Y)/3,0,1)*f)[:,None];C[Y,x]=C[Y,x]*(1-g)+col*g;A[Y,x]=np.maximum(A[Y,x],g[:,0])
    n,l,st,_=cv2.connectedComponentsWithStats((A>.25).astype(np.uint8));g=1+st[1:,4].argmax();A=A*cv2.GaussianBlur(cv2.dilate((l==g).astype(np.uint8),np.ones((3,3))).astype(np.float32),(0,0),.6)
    return np.dstack([np.clip(C,0,255),np.clip(A,0,1)*255])
NV=96;UP=3
def tira(q,lado):
    """tira esticada RGBA (v = de cima para baixo), com estações finais (distância, largura) e juntas"""
    partes=[];dist=0;D=[];W=[]
    for i,(src,tipo,esc,est) in enumerate(BR[q]):
        a=arte(src);O=np.array([e[0] for e in est],float);I=np.array([e[1] for e in est],float);w=np.array([e[2] if len(e)>2 else np.linalg.norm(np.subtract(e[0],e[1]))*esc for e in est]);M=(O+I)/2;d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(M,axis=0),axis=1))]*esc
        n=max(2,int(d[-1]*UP));u=np.linspace(0,d[-1],n);f=lambda P:np.c_[np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1])];o,ii=f(O),f(I);v=(np.arange(NV)+.5)/NV;X=(o[:,None]*(1-v)[None,:,None]+ii[:,None]*v[None,:,None]).astype(np.float32);pre=a.copy();pre[...,:3]*=pre[...,3:]/255;T=cv2.remap(pre,X[...,0],X[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT);al=np.clip(T[...,3:],0,255);T=np.dstack([np.clip(T[...,:3]/np.maximum(al/255,.02),0,255),al])
        if tipo=='pele':T[...,3]*=pele(T)
        g=SS(0,.035,v)*SS(0,.035,1-v);T[...,3]*=g[None]
        partes.append([T,dist+u,np.interp(u,d,w),tipo]);dist+=d[-1]
    # cor da pele igual entre trechos vizinhos e emenda suave
    for k in range(1,len(partes)):
        A_,B_=partes[k-1],partes[k]
        if A_[3]==B_[3]=='pele':
            na,nb=min(24,len(A_[0])),min(24,len(B_[0]));fa=A_[0][-na:][:,24:72].reshape(-1,4);fb=B_[0][:nb][:,24:72].reshape(-1,4);r=np.median(fa[fa[:,3]>200][:,:3],0)-np.median(fb[fb[:,3]>200][:,:3],0);B_[0][...,:3]=np.clip(B_[0][...,:3]+r,0,255)
            m=min(30,len(A_[0])//2,len(B_[0])//2);pa=A_[0][-1:].copy();pb=B_[0][:1].copy();h=(pa+pb)/2;x=np.linspace(0,1,m)[:,None,None]**1.5;A_[0][-m:]=A_[0][-m:]*(1-x)+h*x;B_[0][:m]=B_[0][:m]*x[::1]+h*(1-x)
    T=np.concatenate([p[0] for p in partes]);u=np.concatenate([p[1] for p in partes]);w=np.concatenate([p[2] for p in partes]);w=np.r_[w[:1],cv2.GaussianBlur(w[1:].astype(np.float32).reshape(-1,1),(1,0),1,sigmaY=22,borderType=cv2.BORDER_REPLICATE).ravel()]
    k=dict(bento=.84,dora=.95).get(q,1.);punho=float(partes[-1][1][0])*k;manga=float(partes[0][1][-1])*k
    if lado=='d' and q in RELOGIO:
        src,est,k=RELOGIO[q];a=arte(src);O=np.array([e[0] for e in est],float);I=np.array([e[1] for e in est],float);L=int(np.linalg.norm((O+I)[0]-(O+I)[1])/2*UP*(1 if q=='teo' else 1.2));j=np.searchsorted(u,punho)-L-4;v=(np.arange(NV)+.5)/NV
        s=np.linspace(0,1,L)[:,None,None];o=O[0]*(1-s)+O[1]*s;ii=I[0]*(1-s)+I[1]*s;X=(o*(1-v)[None,:,None]+ii*v[None,:,None]).astype(np.float32);R=cv2.remap(a,X[...,0],X[...,1],cv2.INTER_CUBIC);esc_=SS(150,95,R[...,2])if 0 else 1-SS(105,150,R[...,2]);m=np.clip(cv2.GaussianBlur(cv2.morphologyEx(esc_*R[...,3]/255,cv2.MORPH_CLOSE,np.ones((15,15))),(0,0),1.2),0,1)[...,None];base=T[j:j+L];w[j-6:j+L+6]*=k;T[j:j+L]=np.dstack([base[...,:3]*(1-m)+R[...,:3]*m,np.maximum(base[...,3],m[...,0]*255)])
    u=u*dict(bento=.84,dora=.95).get(q,1.);return dict(T=T,u=u,w=w,punho=punho,manga=manga,fim=float(u[-1]),cotovelo=float(np.clip(punho*.52,manga,punho)))
