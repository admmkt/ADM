"""Decupagem: dolly zoom, paralaxe, roda, som antes, match cut."""
import math,numpy as np,cv2
from filmes import A,C,P,F
import efeitos as E
from efeitos import tv,lousa,de_banco,AMB,PAPEL,APAG,cola,linha,caixa,larg
from leva1 import professor,dupla,fecho,M0,E_
# ---------- dolly zoom
def dz_cena(t0,t1,estado,tit,q='caio',z=7.7,**k):
    """estado(t)->(distância da câmera, zoom)"""
    CD=C(0,z,5.1,D=7);CA=C(0,z,5.1,D=32)
    return P(t0,t1,k.pop('set','escritorio'),CD,[A(q,0,0,0,fala=k.pop('fala',False),sob=k.pop('sob',0.))],tit,cama=CA,camf=lambda t,p:(0,0,7-estado(t)[0],estado(t)[1]),qa=lambda t,p:(0,0,0,estado(t)[1]*7/estado(t)[0]),dmeio=4.4,semfeixe=True,foco=(1.2,.5,0),**k)
def dolly(T,m):
    def vai(a,b,L0=40.,L1=7.2):return lambda t:(lambda L:(L,L/7))(math.exp(math.log(L0)+(math.log(L1)-math.log(L0))*E_((t-a)/(b-a))))
    L=[dz_cena(T[0],T[1],vai(T[0]+.25,T[0]+2.95),[('Ele não se mexeu.',0),('O mundo, sim.',1)]),
       dz_cena(T[1],T[2],vai(T[1]+.3,T[1]+3.,7.2,40.),[('O rosto fica',0),('do mesmo tamanho.',1)],ov=[('regua',)])]
    L.append(professor(T[2],T[3],'camera','teo',[('Só a câmera chega:',0),('ele cresce.',1)],tv(de_banco('perto',.6,960),brilho=.7),ov=[('selo','câmera anda')]))
    L.append(professor(T[3],T[4],'camera','teo',[('Só o zoom abre:',0),('ele diminui.',1)],tv(de_banco('zoom',.6,960),brilho=.7),ov=[('selo','zoom abre')]))
    a=T[4];L.append(dz_cena(a,T[5],lambda t:vai(a+.35,a+2.1)(t) if t<a+2.2 else vai(a+2.3,a+3.8,7.2,40.)(t),[('Junta os dois:',0),('só o fundo muda.',1)],ov=[('botoes',['câmera anda','zoom abre'],['câmera anda','zoom abre'])]))
    def cone(Lz,t,d):
        u=E_((t-.6)/1.)*(1-E_((t-3.2)/.8));y=263;cx=90+430*u;ab=.16+.42*u;xf=860;h=(xf-cx)*math.tan(ab);Lz.pol([(cx+30,y),(xf,y-h),(xf,y+h)],(44,33,8));Lz.lin([(cx+30,y),(xf,y-h)],AMB,4);Lz.lin([(cx+30,y),(xf,y+h)],AMB,4);Lz.ret(xf,20,16,486,(90,70,40),4)
        for i in range(9):yy=45+i*54;on=abs(yy-y)<h;Lz.ret(xf-6,yy-19,42,38,AMB if on else (60,48,30),6)
        Lz.circ(650,y,46,(222,150,105));Lz.txt(650,y+54,'CAIO',28,PAPEL,al='c');Lz.cam(cx,y,0,PAPEL,1.35);Lz.txt(26,22,'cabe mais fundo' if u>.5 else 'cabe pouco fundo',34,AMB)
    L.append(professor(T[5],T[6],'camera','teo',[('De perto e aberta:',0),('cabe mais fundo.',1)],tv(lousa(cone))))
    L.append(dupla(T[6],T[7],'camera','teo','caio',[('O nome disso:',0),('dolly zoom.',1)],ov=[('mono','> Um Corpo que Cai (1958) · Tubarão (1975)')]))
    L.append(fecho(T[7],T[8],'camera',['teo','caio'],[('Vai andando',0),('e abrindo o zoom.',1)],'testa hoje e marca a gente'))
    p2=vai(1.,3.4,17.,9.5);L.append(dict(dz_cena(0,4.7,lambda t:(p2(t)[0],2.35),None,z=8.6),banco=True,nome='perto'));L.append(dict(dz_cena(0,3.3,lambda t:(11.5,3.0-1.55*E_((t-.7)/1.6)),None,z=8.6),banco=True,nome='zoom'));return L
F['dolly-zoom']=dolly
def regua(K,I,p,t,t0):
    k=min(1,(t-t0-.3)/.3)
    if k<=0:return
    for y in(436,858):
        for x in range(60,1020,44):cv2.line(I,(x,y),(int(x+26*k),y),tuple(float(v) for v in AMB),6,cv2.LINE_AA)
E.regua=regua
def selo(K,I,p,t,t0,s,y=1340):
    w=int(larg(s,'mb',36))+70;cola(I,caixa(w,76,s,True),(K.W-w)/2,y,min(1,(t-t0)/.2))
E.selo=selo
# ---------- paralaxe
CP=C(0,7.4,8.6,D=22);CAM_P={'montanha':(70,1.),'colina':(28,.6),'arvore':(11,.3),'poste':(4,0)}
def pais(t0,t1,tit,mov,at='teo',**k):
    a=[A(at,k.pop('x',1.3),0,-4,**k.pop('ak',{}))] if at else [];return P(t0,t1,'paisagem',CP,a,tit,mov,camadas=k.pop('camadas',CAM_P),dfundo=400,semfeixe=True,foco=(0,0,0),**k)
def paralaxe(T,m):
    L=[pais(T[0],T[1],[('Isto é uma foto.',0),('E ela se mexe.',1)],None,camf=lambda t,p:(-1.5*E_((t-1.2)/2.6)+.0,0,1.6*E_((t-1.2)/2.6),1.02),frente=moldura)]
    L.append(pais(T[1],T[2],[('O que está perto',0),('anda mais.',1)],None,camf=lambda t,p:(1.35*math.sin((t-T[1])*1.55),0,0,1.03),ov=[('setas',)]))
    def an(nc,t,p):
        u=t-T[2];v={'poste':(9.13,7.),'arvore':(5.6,4.2),'colina':(1.0,0),'montanha':(.10,0)}[nc];x=-u*v[0];return dict(x=(x%v[1])-v[1]/2 if v[1] else x+1.,borrao=26 if nc=='poste' else 9 if nc=='arvore' else 0)
    L.append(pais(T[2],T[3],[('O poste voa.',0),('A montanha fica.',1)],((0,0,0,1),(0,0,0,1)),anima=an,largo=2.,sobre=janela,x=1.9,ak=dict(olha=-4)))
    L.append(professor(T[3],T[4],'ilha','nina',[('Passo 1: recorta',0),('em camadas.',1)],tv(camadas_tv,y=492)))
    L.append(professor(T[4],T[5],'ilha','nina',[('Passo 2: preenche',0),('o buraco.',1)],tv(buraco_tv)))
    L.append(pais(T[5],T[6],[('Passo 3: cada camada',0),('na sua velocidade.',1)],None,camf=lambda t,p:(-1.5+3.0*E_((t-T[5]-.2)/3.7),0,0,1.03),ov=[('setas',)]))
    def vidro(Lz,t,d):
        Lz.cam(470,52,90,PAPEL,1.2);Lz.lin([(440,88),(250,500)],(70,56,20),3);Lz.lin([(500,88),(690,500)],(70,56,20),3)
        for i,(n,c,f) in enumerate((('perto',AMB,1.),('meio',(170,190,90),.5),('longe',(110,140,190),.18))):
            y=170+i*132;x=60*f*math.sin(t*1.8);Lz.pol([(190+x,y+44),(280+x,y-26),(740+x,y-26),(650+x,y+44)],tuple(int(v*.42) for v in c));Lz.lin([(190+x,y+44),(280+x,y-26),(740+x,y-26),(650+x,y+44),(190+x,y+44)],c,5);Lz.txt(770,y-14,n,32,c)
    L.append(professor(T[6],T[7],'camera','teo',[('Disney, 1937:',0),('placas de vidro.',1)],tv(lousa(vidro))))
    L.append(fecho(T[7],T[8],'camera',['teo','nina'],[('Escolhe uma foto',0),('e testa.',1)],'manda o resultado pra gente'))
    L.append(dict(pais(0,4,None,((0,0,0,1),(0,0,0,1))),banco=True,nome='foto'));L.append(dict(pais(0,4,None,((0,0,0,1),(0,0,0,1)),at=None),banco=True,nome='vazio'));return L
F['paralaxe']=paralaxe
def moldura(K,I,p,t,q):
    for a,c in(((24,480,1056,1420),(244,240,230)),):x0,y0,x1,y1=a;cv2.rectangle(I,(x0,y0),(x1,y1),c,26,cv2.LINE_AA)
    m=np.ones((K.H,K.W,1),np.float32);m[:466]=.16;m[1434:]=.16;I*=m
def janela(K,I,p,t,q):
    s=4*math.sin(t*9)+2*math.sin(t*23);m=np.ones((K.H,K.W),np.float32);r=[(60,520),(1020,520),(1020,1180),(60,1180)];k=np.zeros((K.H,K.W),np.uint8);cv2.fillPoly(k,[np.array([(110,500+s),(985,500+s),(1050,1215+s),(40,1215+s)],np.int32)],255);k=cv2.GaussianBlur(cv2.dilate(k,np.ones((41,41))),(0,0),1.5).astype(np.float32)[...,None]/255;I*=k;I+=(1-k)*np.array([26,23,24.])*(1+.5*np.clip(1-K.Y_/1900,0,1))[...,None];cv2.polylines(I,[np.array([(92,482+s),(1003,482+s),(1070,1233+s),(20,1233+s)],np.int32)],True,(74,66,58),6,cv2.LINE_AA)
def setas(K,I,p,t,t0):
    q=K.mov(p,t);c=p['cam']
    for n,d,y in(('longe',70,600),('meio',11,930),('perto',0,1290)):
        v=(K.camada(c,q,c['D']+d)[0,2]-K.camada(c,(0,0,0,1),c['D']+d)[0,2]);x=540+v*1.0;cv2.line(I,(540,y),(int(x),y),tuple(float(z) for z in AMB),12,cv2.LINE_AA);s=1 if v>0 else -1
        if abs(v)>14:cv2.fillPoly(I,[np.int32([(x+s*30,y),(x,y-24),(x,y+24)])],tuple(float(z) for z in AMB),cv2.LINE_AA)
        cola(I,caixa(150,56,n,False),60,y-28)
E.setas=setas
def _solo(K,nome,camada=None):
    b=K.BANCO[nome];I=np.zeros((K.H,K.W,3),np.float32);return b
def camadas_tv(K,t,p):
    """vista explodida: cada camada vira uma placa"""
    b=K.BANCO['foto'];u=E_((t-p['t0']-.45)/1.3);W,H=940,540;I=np.full((H,W,3),(17,14,12),np.float32);ls=[('céu',None,0),('montanha','montanha',1),('colina','colina',2),('árvore','arvore',3),('você','ator',4)]
    for n,k,i in ls:
        R=_carta(K,b['i'],k);w,h=R.shape[1],R.shape[0];x=(W-w)/2+(i-2)*142*u;y=(H-h)/2+(i-2)*18*u-6;a=R.copy();cv2.rectangle(a,(0,0),(w-1,h-1),(255*u,176*u,0,255*u) if u>.05 else (0,0,0,0),4) if u>.05 else 0;cola(I,a*1.,x,y,1.)
    return I
import functools
@functools.lru_cache(None)
def _carta(K,i,k):
    J=np.zeros((K.H,K.W,3),np.float32);p=K.planos[i];q=(0,0,0,1);c=p['cam']
    if k is None:a=cv2.warpAffine(K.placa(i,0),K.camada(c,q,400),(K.W,K.H))
    elif k=='ator':
        G=K.quadro_ator(i,0,K.tomados(i,0)[0]);x,y,_,_=K.json.load(open(f'{K.dq}/a{i:02d}-0.json'));s=1/K.meta['esc'];M=K.camada(c,q,c['D']);a=cv2.warpAffine(G,np.float32([[s*M[0,0],0,M[0,0]*x*s+M[0,2]],[0,s*M[1,1],M[1,1]*y*s+M[1,2]]]),(K.W,K.H))
    else:a=cv2.warpAffine(K.placa(i,0,'-'+k),K.camada(c,q,c['D']+CAM_P[k][0]),(K.W,K.H))
    a=a[330:1430];return np.clip(cv2.resize(a,(350,356),interpolation=cv2.INTER_AREA),0,255)
def buraco_tv(K,t,p):
    a=E.de_banco('vazio',.56,960)(K,t,p);b=K.BANCO['foto'];G=_mascara(K,b['i']);u=E_((t-p['t0']-1.2)/1.7);x=np.arange(940)[None,:,None];k=G*(x>940*u*1.05-1);I=a*(1-k)+k*np.array([18.,14,10]);e=cv2.morphologyEx((G[...,0]>.5).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((5,5)))[...,None]*(x>940*u);I=I*(1-e)+e*np.array(AMB,float)
    if 0<u<1:X=int(940*u);cv2.line(I,(X,0),(X,I.shape[0]),tuple(float(v) for v in AMB),6)
    return I.astype(np.float32)
@functools.lru_cache(None)
def _mascara(K,i):
    p=K.planos[i];c=p['cam'];G=K.quadro_ator(i,0,K.tomados(i,0)[0]);x,y,_,_=K.json.load(open(f'{K.dq}/a{i:02d}-0.json'));s=1/K.meta['esc'];M=K.camada(c,(0,0,0,1),c['D']);a=cv2.warpAffine(G[...,3],np.float32([[s*M[0,0],0,M[0,0]*x*s+M[0,2]],[0,s*M[1,1],M[1,1]*y*s+M[1,2]]]),(K.W,K.H));hh=K.W*.56;y0=int(960-hh/2);return cv2.resize(a[y0:int(y0+hh)],(940,round(940*.56)),interpolation=cv2.INTER_AREA)[...,None]/255
# ---------- roda
def roda(T,m):
    def close(t0,t1,vel,tit,x=0,**k):
        f=dict(faixa=22.,colina=.9);return P(t0,t1,'roda',C(0,5.6,11.2,D=30,alt=6.6),[],tit,((0,0,0,1),(0,0,1.5,1)),camadas={'colina':(38,2.),'faixa':(6,0),'roda':(1,0)},dfundo=300,semfeixe=True,foco=(0,0,0),anima=lambda nc,t,p:dict(rot=vel(t-t0),cx=0,cz=4.75) if nc=='roda' else dict(x=(-(t-t0)*f[nc])%6-3 if nc=='faixa' else 1.5-(t-t0)*f[nc],borrao=40 if nc=='faixa' else 0),largo=1.9,**k)
    # ângulo positivo na tela = anti-horário; carro anda para a direita (roda certa: horário)
    tras=lambda u:int(u*24)*15.*.55
    L=[close(T[0],T[1],tras,[('Por que a roda',0),('gira ao contrário?',1)],ov=[('gira',1)])]
    def an(nc,t,p):
        u=t-T[1]
        if nc in('r1','r2'):
            import cenarios_dados as D;return dict(rot=tras(u),cx=D.CARRO[nc][0],cz=D.CARRO[nc][1],z=.03*math.sin(u*11))
        if nc=='carro':return dict(z=.05*math.sin(u*11))
        return dict(x=(-u*9)%4.2-2.1,borrao=22) if nc=='arvore' else dict(x=2-u*.8)
    L.append(P(T[1],T[2],'carro',C(0,4.6,11.6,D=30,alt=5.),[],[('O carro vai pra frente.',0),('A câmera se confunde.',1)],((0,0,0,1),(0,0,1.5,1)),camadas={'colina':(46,2.),'arvore':(9,.5),'carro':(-1.5,0),'r1':(-1.6,0),'r2':(-1.6,0)},dfundo=300,semfeixe=True,foco=(0,0,0),largo=1.7,anima=an))
    def rod(Lz,x,y,r,a,cor=PAPEL):
        Lz.circ(x,y,r,(40,38,42));Lz.circ(x,y,r*.78,(20,19,22))
        for i in range(5):b=math.radians(a+i*72);Lz.lin([(x,y),(x+r*.74*math.cos(b),y+r*.74*math.sin(b))],AMB if i==0 else cor,max(3,int(r*.12)))
        Lz.circ(x,y,r*.16,AMB)
    def fita(Lz,t,d):
        x0=-(int(t*8)/8*150)%150-150;Lz.ret(0,70,940,300,(34,30,28),0)
        for i in range(9):
            x=x0+i*150
            for y in(82,334):[Lz.ret(x+8+q*37,y,20,22,(15,12,9),4) for q in range(4)]
            Lz.ret(x+6,120,138,198,(210,190,160),6);rod(Lz,x+75,218,52,-90-(i+int(t*8))*14)
        Lz.txt(470,408,'24 fotos por segundo',54,AMB,'h','c')
    L.append(professor(T[2],T[3],'camera','teo',[('Não é movimento.',0),('São 24 fotos.',1)],tv(lousa(fita))))
    def arco(Lz,x,y,r,a0,a1,c,l=12):
        n=max(2,int(abs(a1-a0)/4));ps=[(x+r*math.cos(math.radians(a0+(a1-a0)*i/n)),y+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)];Lz.lin(ps,c,l);e=math.radians(a1);s=1 if a1>a0 else -1;tx,ty=-math.sin(e)*s,math.cos(e)*s;nx,ny=math.cos(e),math.sin(e);X,Y=ps[-1];Lz.pol([(X+tx*34,Y+ty*34),(X+nx*22,Y+ny*22),(X-nx*22,Y-ny*22)],c)
    def volta(Lz,t,d):
        u=E_((t-.7)/2.);g=330*u;rod(Lz,250,250,150,-90);rod(Lz,690,250,150,-90+g);Lz.txt(250,452,'foto 1',36,PAPEL,al='c');Lz.txt(690,452,'foto 2',36,PAPEL,al='c');arco(Lz,690,250,190,-90,-90+max(3,g),AMB)
    L.append(professor(T[3],T[4],'camera','teo',[('Entre duas fotos:',0),('quase uma volta.',1)],tv(lousa(volta))))
    def curto(Lz,t,d):
        u=E_((t-.6)/.8);rod(Lz,470,262,150,-90+330);arco(Lz,470,262,190,-90,235,(92,70,24),8);arco(Lz,470,262,215,-90,-90-30*max(.1,u),(255,96,64),14);Lz.txt(36,60,'real',34,(150,116,50));Lz.txt(36,104,'330°',44,(150,116,50),'h');Lz.txt(904,60,'parece',34,(255,110,80),al='r');Lz.txt(904,104,'-30°',44,(255,110,80),'h','r')
    L.append(professor(T[4],T[5],'camera','teo',[('O cérebro escolhe',0),('o caminho curto.',1)],tv(lousa(curto))))
    L.append(close(T[5],T[6],lambda u:1.2*math.sin(u*9),[('No ritmo da câmera:',0),('ela para.',1)],ov=[('gira',0)]))
    def heli(Lz,t,d):
        x,y=470+20*math.sin(t*.9),290+10*math.sin(t*1.6);c=(217,138,16);Lz.pol([(x-60,y-16),(x-330,y-40),(x-330,y-60),(x-60,y-62)],c);Lz.pol([(x-345,y-110),(x-315,y-110),(x-318,y-30),(x-342,y-30)],AMB);Lz.d.ellipse(((x-130)*2,(y-80)*2,(x+150)*2,(y+72)*2),fill=c);Lz.d.pieslice(((x-10)*2,(y-70)*2,(x+146)*2,(y+58)*2),-88,62,fill=(26,40,60));Lz.lin([(x-90,y+110),(x+130,y+110)],PAPEL,9);[Lz.lin([(x+q,y+60),(x+q,y+110)],PAPEL,7) for q in(-50,70)];Lz.lin([(x,y-80),(x,y-118)],PAPEL,12);Lz.pol([(x-300,y-126),(x+300,y-126),(x+300,y-112),(x-300,y-112)],PAPEL);Lz.pol([(x-60,y-142),(x+70,y-100),(x+64,y-90),(x-66,y-132)],(170,160,140));Lz.txt(30,24,'hélice "parada"',36,AMB)
    L.append(professor(T[6],T[7],'producao','dora',[('A hélice congela',0),('no vídeo.',1)],tv(lousa(heli))))
    L.append(fecho(T[7],T[8],'camera',['teo','dora'],[('Filma um',0),('ventilador.',1)],'conta o que apareceu'));return L
F['roda-ao-contrario']=roda
def gira(K,I,p,t,t0,s):
    k=min(1,(t-t0-.4)/.3)
    if k<=0:return
    selo(K,I,p,t,t0+.4,'gira pra trás' if s else 'parece parada')
E.gira=gira
# ---------- som antes
def trem(t0,t1,tit,vel=17.,x0=-6.,**k):return P(t0,t1,'estacao',C(0,7.6,11.,D=30,alt=6.6),k.pop('at',[]),tit,((0,0,0,1),(0,0,1.,1)),camadas={'trem':(8,0)},anima=lambda nc,t,p:dict(x=((t-t0)*vel+x0)%3.2-1.6,borrao=30),semfeixe=True,largo=1.5,foco=(1.,0,0),**k)
def som_antes(T,m):
    quarto=lambda t0,t1,tit,**k:P(t0,t1,'escritorio',C(0,7.8,6.2),[A('teo',-.2,0,0,fala=False,olha=k.pop('olha',0),sob=.4)],tit,((0,0,0,1),(0,0,2.5,1)),**k)
    def lt(ini,cv,ca,s,t0=None):return ('linha',cv,ca,s)
    L=[quarto(T[0],T[0]+2.3,[('Você ouviu',0),('antes de ver.',1)],olha=9),trem(T[0]+2.3,T[1],[('Você ouviu',0),('antes de ver.',1)])]
    q=.22+.38*(m['cenas'][1][3])
    def tl(cv,ca,anim=None):
        def f(Lz,t,d):
            a=ca(t) if callable(ca) else ca;pista(Lz,cv,a,t/d)
        return f
    L.append(professor(T[1],T[2],'som','bento',[('Corte em J:',0),('o som entra antes.',1)],tv(lousa(tl(.56,lambda t:.56-.22*E_((t-q)/.8))))))
    ti=[('Sem ele:',0),('o corte dá um tranco.',1)];L+=[quarto(T[2],T[2]+2.1,ti,ov=[('fita',.5,.5,4.2)]),trem(T[2]+2.1,T[3],ti,ov=[('fita',.5,.5,4.2)])]
    d=T[4]-T[3];ti=[('Com ele:',0),('o ouvido puxa o olhar.',1)];L+=[quarto(T[3],T[3]+2.7,ti,olha=10,ov=[('fita',2.7/d,.7/d,d)]),trem(T[3]+2.7,T[4],ti,ov=[('fita',2.7/d,.7/d,d)])]
    d=T[5]-T[4];ti=[('Corte em L:',0),('o som continua.',1)];L+=[trem(T[4],T[4]+1.9,ti,ov=[('fita',1.9/d,3.6/d,d,1)]),P(T[4]+1.9,T[5],'som',C(0,7.8,6.2),[A('bento',0,0,0)],ti,M0,ov=[('fita',1.9/d,3.6/d,d,1)])]
    L.append(dupla(T[5],T[6],'ilha','nina','bento',[('Por isso o diálogo',0),('soa natural.',1)],W=9.4))
    a,dd=m['cenas'][6][2]-T[6],m['cenas'][6][3];s1,s2=a+dd*.18,a+dd*.62
    def faz(Lz,t,d):pista(Lz,.56,.56-.24*E_((t-s2)/.9),t/d,sep=E_((t-s1)/.3))
    L.append(professor(T[6],T[7],'som','bento',[('Separa o áudio.',0),('Começa antes.',1)],tv(lousa(faz))))
    L.append(fecho(T[7],T[8],'som',['bento','nina'],[('Fecha os olhos',0),('e escuta.',1)],'salva pra próxima edição'));return L
F['som-antes']=som_antes
V1,V2=(70,110,160),(200,120,30)
def pista(Lz,cv,ca,u,sep=1.,inv=False):
    x0,w=96,800;g=9*sep
    for y,n,c in((90,'V',cv),(290,'A',ca)):
        Lz.txt(48,y+46,n,52,PAPEL,'h','c');a,b=(V2,V1) if inv else (V1,V2);Lz.ret(x0,y,w*c-4,140,a,10);Lz.ret(x0+w*c+4,y,w*(1-c)-4,140,b,10)
        if n=='A':
            for i in range(66):
                x=x0+10+i*12;h=(.18 if (x-x0)/w<c else 1.)*(18+44*abs(math.sin(i*1.7)*math.cos(i*.6)));h=h if not inv else (62 if (x-x0)/w<c else 12)*(.3+.7*abs(math.sin(i*1.7)));Lz.lin([(x,y+70-h),(x,y+70+h)],(255,236,200),4)
    if sep<1:Lz.ret(x0-6,84,w+12,352,AMB,14,5)
    if abs(cv-ca)>.02:Lz.lin([(x0+w*cv,70),(x0+w*cv,260),(x0+w*ca,260),(x0+w*ca,450)],AMB,8)
    else:Lz.lin([(x0+w*cv,70),(x0+w*cv,450)],AMB,8)
    X=x0+w*min(1,u);Lz.lin([(X,62),(X,470)],(255,255,255),5);Lz.pol([(X-18,48),(X+18,48),(X,76)],(255,255,255))
def fita(K,I,p,t,t0,cv,ca,d,inv=0):
    Lz=E.Lousa(960,500,False);pista(Lz,cv,ca,(t-t0)/d,inv=bool(inv));a=cv2.resize(Lz.fecha(),(760,396),interpolation=cv2.INTER_AREA)[34:372];a=np.dstack([a,np.full(a.shape[:2],238,np.float32)]);cv2.rectangle(a,(0,0),(759,337),(*[float(v) for v in E.LINHA],255.),4);cola(I,a,160,1085)
E.fita=fita
# ---------- match cut
def obj(t0,t1,o,tit,rot,esc=1.,x=0,z=0,**k):return P(t0,t1,'objeto',C(0,k.pop('cz',8.),10.4,D=30),[],tit,((0,0,0,1),(0,0,0,1)),obj=o,props=o,camadas={'obj':(0,0)},dfundo=300 if o in('osso','nave','lua') else None,semfeixe=True,foco=(0,0,0),anima=lambda nc,t,p:dict(rot=rot(t),cx=0,cz=8,esc=esc(t) if callable(esc) else esc,x=x,z=z),**k)
def match(T,m):
    r0=lambda t:-150+118*E_((t-T[0])/1.35) if t<T[0]+1.35 else -32-16*(t-T[0]-1.35);z=1.
    ti=[('Um osso vira',0),('uma nave.',1)];c=T[0]+1.35;L=[obj(T[0],c,'osso',ti,r0),obj(c,T[1],'nave',ti,r0)]
    def troca(ps,cs,**k):
        fs=[E.de_banco(n,.62,960,1.0,**k) for n in ps]
        def f(K,t,p):
            i=sum(t-p['t0']>=c for c in cs);return fs[min(i,len(fs)-1)](K,t,p)
        return f
    L.append(professor(T[1],T[2],'ilha','nina',[('A forma continua.',0),('A história pula.',1)],tv(troca(['osso','nave','prato','lua'],[.95,1.9,2.85]),brilho=.85)))
    a,d=m['cenas'][2][2]-T[2],m['cenas'][2][3]
    def guia(K,t,p):
        u=t-p['t0'];I=troca(['osso','nave'],[2.4])(K,t,p).copy();h,w=I.shape[:2]
        for i,(f,s) in enumerate(((.3,'lugar'),(.55,'tamanho'),(.8,'ângulo'))):
            k=min(1,max(0,(u-a-d*f)/.2))
            if k<=0:continue
            A_=tuple(float(v) for v in AMB)
            if i==0:cv2.line(I,(w//2-60,h//2),(w//2+60,h//2),A_,5,cv2.LINE_AA);cv2.line(I,(w//2,h//2-60),(w//2,h//2+60),A_,5,cv2.LINE_AA)
            if i==1:cv2.circle(I,(w//2,h//2),int(275*k),A_,5,cv2.LINE_AA)
            if i==2:an=math.radians(-90+32);cv2.line(I,(int(w/2-275*math.cos(an)),int(h/2-275*math.sin(an))),(int(w/2+275*math.cos(an)),int(h/2+275*math.sin(an))),A_,5,cv2.LINE_AA)
            cola(I,caixa(176,54,s,True),14,14+i*62,k)
        return I
    L.append(professor(T[2],T[3],'ilha','nina',[('O segredo:',0),('tudo no mesmo lugar.',1)],tv(guia,brilho=.85)))
    c=m['cenas'][3][2]+.86*m['cenas'][3][3];ti=[('O prato',0),('vira a lua.',1)];L+=[obj(T[3],c,'prato',ti,lambda t:0,esc=lambda t:.94+.02*(t-T[3])),obj(c,T[4],'lua',ti,lambda t:0,esc=lambda t:1.185+.02*(t-c))]
    c=m['cenas'][4][2]+.5*m['cenas'][4][3];ti=[('O ralo vira',0),('um olho.',1)];L+=[obj(T[4],c,'ralo',ti,lambda t:10*(t-T[4])),obj(c,T[5],'olho',ti,lambda t:14-3.5*(t-T[4]) if t<T[4]+4 else 0,esc=1.25,ov=[('mono','> Psicose (1960)')])]
    L.append(professor(T[5],T[6],'ilha','nina',[('Se não encaixa,',0),('parece erro.',1)],tv(troca(['prato','claquete','prato'],[.9,2.7]),brilho=.85)))
    c=T[6]+1.7;r1=lambda t:-150+118*E_((t-T[6]-.1)/1.6) if t<c else -32-14*(t-c);ti=[('Um corte.',0),('Milhões de anos.',1)];L+=[obj(T[6],c,'osso',ti,r1,ov=[('mono','> 2001: Uma Odisseia no Espaço (1968)')]),obj(c,T[7],'nave',ti,r1,ov=[('mono','> 2001: Uma Odisseia no Espaço (1968)')])]
    L.append(fecho(T[7],T[8],'ilha',['nina','teo'],[('Procura duas',0),('formas iguais.',1)],'qual par você usaria?'))
    for o,r in(('osso',-32),('nave',-32),('prato',0),('lua',0)):L.append(dict(obj(0,4,o,None,lambda t,r=r:r,esc=.8 if r else .88 if o=='prato' else .87,brilho=.2),banco=True,nome=o))
    L.append(dict(obj(0,4,'claquete',None,lambda t:0,brilho=.2),banco=True,nome='claquete'));return L
F['match-cut']=match
