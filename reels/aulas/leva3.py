"""Decupagem: corte escondido, ritmo do corte, fundo verde, doze camadas."""
import math,numpy as np,cv2
from filmes import A,C,P,F
import efeitos as E
from efeitos import tv,lousa,de_banco,AMB,PAPEL,APAG,cola,linha,caixa
from leva1 import professor,dupla,fecho,M0,E_
from leva2 import CAM_P
# ---------- corredor em que se anda
def passo_(a,h,t,p,f=2.,k=1.):
    """andar: sobe e desce a cada passo, com balanço"""
    w=t*f*math.pi;h['dz']=.13*k*abs(math.sin(w));h['incl']=h.get('incl',0)*.3+1.6*k*math.sin(w);c=h['cab'];h['cab']=(c[0]*.5,c[1]*.5+1.4*k*math.sin(2*w),c[2]*.5-1.8*k*math.sin(w))
def corredor(t0,t1,tit,tempo,tomada='a',q='caio',W=6.6,cz=7.7,vel=2.6,col=(1.35,3.5,5.25),let=2.4,ak=None,zlet=0,**k):
    """tempo(t)-> relógio da caminhada; col: instantes em que a coluna cobre a lente; let: quando o letreiro passa"""
    def an(nc,t,p):
        u=tempo(t)
        if nc=='parede':return dict(x=-((u*vel)%2.)+1.)
        if nc=='letreiro':return dict(x=min(14,max(-14,-(u-let)*vel)),z=zlet)
        x=min((-(u-c)*vel*4.4 for c in col),key=abs);return dict(x=max(-13,min(13,x)),borrao=24)
    a=A(q,-.2,0,-5,fala=False,perfil=.55,anda=lambda t:tempo(t)*(1. if vel<4 else 1.55),passo=1. if vel<4 else 2.1,fn=lambda a,h,t,p:passo_(a,h,tempo(t)*(1. if vel<4 else 1.55),p,k=1. if vel<4 else 2.1),**(ak or {}));return P(t0,t1,'corredor',C(0,cz,W),[a],tit,((0,0,0,1),(0,0,0,1)),tomada=tomada,camadas={'parede':(12.5,.8),'letreiro':(12,.8),'coluna':(-9,0)},anima=an,semfeixe=True,foco=(0,0,0),**k)
def escondido(T,m):
    AZ=dict(roupa='#3f74b8',rig='frio');CT=3.5
    def dupla_(t0,t1,tit,tempo,**k):
        """a cena com o corte: antes da coluna a tomada 1, depois a 2"""
        lim=next((t0+i/60 for i in range(int((t1-t0)*60)) if tempo(t0+i/60)>=CT),t1);r=[]
        if lim>t0+.05:r.append(corredor(t0,min(lim,t1),tit,tempo,**k))
        if lim<t1-.05:r.append(corredor(lim,t1,tit,tempo,'b',ak=AZ,let=4.7,**k))
        return r
    L=dupla_(T[0],T[1],[('Tem um corte',0),('escondido aqui.',1)],lambda t:t-T[0])
    L+=dupla_(T[1],T[2],[('Viu?',0),('Olha de novo.',1)],lambda t:2.3+(t-T[1])*.55,ov=[('botoes',['replay · 0,5x'],'replay · 0,5x')])
    ti=[('O corte está aqui:',0),('na coluna.',1)];tp=lambda t:3.5-.55*(1-E_((t-T[2])/2.2))+1e-3*0+(0 if t<T[2]+3.6 else (t-T[2]-3.6)*.6);L.append(corredor(T[2],T[2]+3.6,ti,lambda t:min(3.499,tp(t)),ov=[('marca',T[2]+2.25)]));L.append(corredor(T[2]+3.6,T[3],ti,tp,'b',ak=AZ,let=4.7))
    def emenda(Lz,t,d):
        u=E_((t-.5)/.9)
        for i,(n,c,x) in enumerate((('gravação 1',(200,120,30),40-60*(1-u)),('gravação 2',(70,110,160),500+60*(1-u)))):Lz.ret(x,120,400,180,c,12);Lz.txt(x+200,180,n,40,(255,255,255),'h','c')
        Lz.ret(428,90,84,240,(60,54,66),6);Lz.txt(470,40,'coluna',32,PAPEL,al='c');X=60+820*((t*.35)%1);Lz.lin([(60,400),(880,400)],(90,70,30),6);Lz.pol([(X,384),(X+34,400),(X,416)],AMB);Lz.circ(X-8,400,14,AMB);Lz.txt(470,440,'o movimento continua',34,AMB,al='c')
    L.append(professor(T[3],T[4],'ilha','nina',[('Duas gravações.',0),('O cérebro emenda.',1)],tv(lousa(emenda))))
    a,d=m['cenas'][4][2],m['cenas'][4][3]
    def compara(K,t,p):
        from leva1 import lado
        I=lado(('ta','tb'),('gravação 1','gravação 2'),h=600,cy=800,z=1.,yl=14)(K,t,p)
        for f,(x1,y1,x2,y2,r,s) in zip((.44,.62,.8),((225,440,700,440,88,'camisa'),(226,143,694,143,0,'letreiro'),(112,340,785,340,48,'luz'))):
            k=min(1,max(0,(t-a-d*f)/.2))
            if k>0 and not r:[cv2.rectangle(I,(int(x-156*(1.2-.2*k)),int(y-64*(1.2-.2*k))),(int(x+156*(1.2-.2*k)),int(y+64*(1.2-.2*k))),tuple(float(v) for v in AMB),6,cv2.LINE_AA) for x,y in((x1,y1),(x2,y2))]
            elif k>0:[cv2.circle(I,(int(x),int(y)),int(r*(1.4-.4*k)),tuple(float(v) for v in AMB),6,cv2.LINE_AA) for x,y in((x1,y1),(x2,y2))]
        return I
    L.append(professor(T[4],T[5],'ilha','nina',[('Mudaram',0),('três coisas.',1)],tv(compara,y=490)))
    def passos(Lz,t,d):
        for i,(n,s) in enumerate((('1','cobre a lente'),('2','corta nesse quadro'),('3','retoma o movimento'))):
            k=E_((t-.4-1.05*i)/.3);y=70+i*142
            if k>0:Lz.ret(60,y,88,88,AMB,14);Lz.txt(104,y+12,n,54,(15,12,9),'h','c');Lz.txt(180,y+16,s,48,PAPEL,'h')
    L.append(professor(T[5],T[6],'ilha','nina',[('Pra fazer:',0),('três passos.',1)],tv(lousa(passos))))
    L+=dupla_(T[6],T[7],[('Hitchcock já',0),('fazia isso.',1)],lambda t:(t-T[6])*1.05,ov=[('mono','> Festim Diabólico (1948)')])
    L.append(fecho(T[7],T[8],'ilha',['nina','teo'],[('Quantas mudanças',0),('você viu?',1)],'comenta sem olhar os outros'))
    b=corredor(0,2.2,None,lambda t:2.4+.0*t,col=(-9,),let=2.4,zlet=1.5);b.update(banco=True,nome='ta');L.append(b);b=corredor(0,2.2,None,lambda t:4.7,'b',ak=AZ,col=(-9,),let=4.7,zlet=1.5);b.update(banco=True,nome='tb');L.append(b);return L
F['corte-escondido']=escondido
def marca_(K,I,p,t,t0,a):
    if t>=a:k=min(1,(t-a)/.15);cv2.rectangle(I,(40,480),(1040,1420),tuple(float(v) for v in AMB),8,cv2.LINE_AA);E.selo(K,I,p,t,a,'corte aqui',1310)
E.marca=marca_
# ---------- ritmo
def ritmo(T,m):
    CT={0:[1.3,2.1,2.6,2.96,3.32,3.68],2:[1,2,3],3:[.36*i for i in range(1,10)],6:[2.7,3.06,3.42,3.78,4.14]};L=[]
    def b(nome,q,W,cz,**k):x=corredor(0,4.6,None,lambda t:t+.3,q=q,W=W,cz=cz,vel=7.,col=k.pop('col',(-9,)),let=k.pop('let',2.),**k);x.update(banco=True,nome=nome);return x
    bs=[b('medio','teo',6.4,7.8,ak=dict(sob=.7,olha=0,folego=.34)),b('rosto','teo',3.5,8.5,largo=1.7,ak=dict(sob=1.,olha=-7,folego=.42)),b('vilao','bento',6.6,7.8,tomada='b',ak=dict(sob=-.9)),b('olhos','bento',3.4,8.6,largo=1.7,tomada='b',ak=dict(sob=-1.)),b('geral','teo',9.6,7.6,ak=dict(sob=.6,folego=.34),col=(1.2,3.2))]
    SEQ=['medio','vilao','rosto','olhos','geral','vilao','rosto','medio','olhos','rosto','vilao']
    def tela(cs,t0):
        def f(K,p,t):
            u=t-t0;i=sum(u>=c for c in cs);return K.cena3d(K.BANCO[SEQ[i%len(SEQ)]],min(4.55,u%4.6))
        return f
    def tl(cs,d):return ('blocos',cs,d)
    def livre(i,tit,**k):
        cs=CT.get(i,[]);d=T[i+1]-T[i];return P(T[i],T[i+1],'corredor',C(0,7.8,6.4),[],tit,((0,0,0,1),(0,0,0,1)),tela=tela(cs,T[i]),ov=[tl(cs,d)],banco_=True,**k)
    L=[livre(0,[('Mesma perseguição.',0),('Outro corte.',1)]),livre(1,[('Plano longo:',0),('ele tem tempo.',1)]),livre(2,[('Um corte por segundo:',0),('pressa.',1)]),livre(3,[('Cortes bem curtos:',0),('coração dispara.',1)])]
    L.append(dupla(T[4],T[5],'ilha','nina','teo',[('Ninguém correu mais.',0),('O plano encurtou.',1)]))
    def barras(Lz,t,d):
        for y,n,w in((60,'tudo rápido',[30]*22),(300,'com contraste',[330,60,30,30,170,40,30])):
            Lz.txt(60,y,n,38,PAPEL);x=60
            for i,q in enumerate(w):Lz.ret(x,y+58,q+4,104,AMB if i%2==0 else (150,96,12),6);x+=q+8
            X=60+820*((t/d*1.05)%1);Lz.lin([(X,y+48),(X,y+172)],(255,255,255),5)
    L.append(professor(T[5],T[6],'ilha','nina',[('Se tudo é rápido,',0),('nada é rápido.',1)],tv(lousa(barras))))
    L.append(livre(6,[('Segura longo.',0),('Depois acelera.',1)]));L.append(fecho(T[7],T[8],'ilha',['nina','teo','bento'],[('Conta os cortes',0),('da próxima cena.',1)],'salva pra sua próxima edição'))
    return L+bs
F['ritmo-do-corte']=ritmo
def blocos(K,I,p,t,t0,cs,d):
    u=t-p['t0'];b=[0]+[c for c in cs if c<d]+[d];x0,w=60,960
    for i,(a,c) in enumerate(zip(b,b[1:])):
        X,Y=x0+w*a/d,x0+w*c/d-6;on=a<=u<c;cv2.rectangle(I,(int(X),1345),(int(Y),1405),tuple(float(v) for v in(AMB if on else (120,80,16) if a<u else (52,42,28))),-1)
    X=int(x0+w*u/d);cv2.line(I,(X,1330),(X,1420),(255.,255.,255.),6,cv2.LINE_AA)
E.blocos=blocos
# ---------- fundo verde
VD='#1fae45'
def verde(T,m):
    c0=m['cenas'][0][2]+.62*m['cenas'][0][3];cam=dict(x=0,z=7.8,W=7.0,D=36,alt=7.8)
    def pais(t0,t1,tit,sumir,at='teo',set='paisagem',**k):
        a=[A(at,0,0,0,roupa=None if sumir else k.pop('roupa',VD),sumir=sumir,fala=k.pop('fala',False),sob=.6 if sumir else 0)];z=dict(cam)
        if set=='paisagem':z.update(D=26,W=7.4);k.update(camadas={n:v for n,v in CAM_P.items() if n!='poste'},dfundo=400,semfeixe=True,foco=(0,0,0))
        return P(t0,t1,set,z,a,tit,k.pop('mov',((-.25,0,0,1.02),(.25,0,1.5,1.02))),**k)
    ti=[('Camisa verde',0),('no fundo verde.',1)];L=[pais(T[0],c0,ti,False),pais(c0,T[1],ti,True)]
    def apaga(K,t,p):
        u=t-p['t0'];a=E.de_banco('pano',.6,900)(K,t,p);n='pais' if u<3.1 else 'trem'
        if u<2.3:return a
        b=E.de_banco(n,.6,900)(K,t,p);k=E_((u-2.3)/.45);x=np.arange(940)[None,:,None];q=(x<940*k*1.02);return np.where(q,b,a).astype(np.float32)
    L.append(professor(T[1],T[2],'producao','dora',[('Apaga uma cor.',0),('Põe o cenário.',1)],tv(apaga,brilho=.82)))
    import colorsys
    def tons(Lz,t,d):
        cx,cy,r=470,262,190
        for i in range(120):a=math.radians(i*3);b=math.radians(i*3+3.6);c=tuple(int(v*255) for v in colorsys.hsv_to_rgb(i/120,.85,.92));Lz.pol([(cx+r*math.cos(a),cy-r*math.sin(a)),(cx+r*math.cos(b),cy-r*math.sin(b)),(cx+(r-58)*math.cos(b),cy-(r-58)*math.sin(b)),(cx+(r-58)*math.cos(a),cy-(r-58)*math.sin(a))],c)
        for g,n,s,x in((20,'pele',(232,150,105),760),(135,'verde',(31,174,69),180)):
            a=math.radians(g);X,Y=cx+(r-29)*math.cos(a),cy-(r-29)*math.sin(a);Lz.circ(X,Y,36,(255,255,255));Lz.circ(X,Y,28,s);Lz.txt(x+(30 if g<90 else -30),Y-28,n,44,PAPEL,'h','l' if g<90 else 'r')
        k=E_((t-1.1)/.7)
        if k>0:n=int(24*k)+1;Lz.lin([(cx+92*math.cos(math.radians(20+115*i/24)),cy-92*math.sin(math.radians(20+115*i/24))) for i in range(n+1)],AMB,9);Lz.txt(cx,cy-24,'longe',40,AMB,'h','c')
    L.append(professor(T[2],T[3],'producao','dora',[('Por que verde?',0),('Longe da pele.',1)],tv(lousa(tons))))
    def bayer(Lz,t,d):
        n=int(E_((t-.3)/1.6)*50)
        for i in range(50):
            x,y=i%10,i//10;c=(40,190,80) if (x+y)%2==0 else (220,60,50) if y%2==0 else (60,100,220);on=i<n;Lz.ret(40+x*58,40+y*88,52,82,c if on else (40,34,28),8)
        for i,(s,v,c) in enumerate((('verde','50%',(40,190,80)),('vermelho','25%',(220,60,50)),('azul','25%',(80,120,235)))):
            if t>1.5+.3*i:Lz.txt(660,60+i*145,s,34,PAPEL);Lz.txt(660,98+i*145,v,66,c,'h')
    L.append(professor(T[3],T[4],'producao','dora',[('A câmera capta',0),('mais verde.',1)],tv(lousa(bayer))))
    c=m['cenas'][4][2]+.5*m['cenas'][4][3];ti=[('Roupa verde?',0),('Usa o azul.',1)]
    L.append(professor(T[4],c,'producao','dora',ti,tv(de_banco('pano',.6,900),brilho=.82)));L.append(P(c,T[5],'verde',cam,[A('teo',0,0,0,roupa=VD,fala=False)],ti,M0,pano='#1d56c8',semfeixe=True))
    c=m['cenas'][5][2]+.3*m['cenas'][5][3];ti=[('Pano esticado,',0),('luz por igual.',1)];L.append(P(T[5],c,'verde',C(0,8.4,8.6),[A('dora',0,0,0)],ti,M0,vinco=.30,semfeixe=True));L.append(P(c,T[6],'verde',C(0,8.4,8.6),[A('dora',0,0,0)],ti,M0,vinco=0,semfeixe=True))
    def longe(Lz,t,d):
        u=E_((t-1.)/1.2);x=250+330*u;Lz.ret(110,40,34,430,(31,174,69),6);Lz.txt(127,474,'pano',30,PAPEL,al='c');g=1-u;c=tuple(int(a*(1-.55*g)+b*.55*g) for a,b in zip((222,150,105),(40,220,80)));s=tuple(int(a*(1-.55*g)+b*.55*g) for a,b in zip((236,226,208),(40,220,80)))
        for i in range(4):Lz.lin([(150,110+i*90),(x-90,150+i*70)],tuple(int(v*(.25+.75*g)) for v in (31,174,69)),5)
        Lz.circ(x,170,66,c);Lz.pol([(x-110,440),(x-66,262),(x+66,262),(x+110,440)],s);Lz.cam(860,230,180,PAPEL,1.35);Lz.txt(x,466,'você',30,PAPEL,al='c');Lz.txt(900,40,'reflete' if u<.5 else 'limpo',44,(90,230,110) if u<.5 else AMB,'h','r')
    L.append(professor(T[6],T[7],'producao','dora',[('Fica longe',0),('do pano.',1)],tv(lousa(longe))))
    a=T[7]+1.75;ti=[('E você,',0),('iria pra onde?',1)];L.append(pais(T[7],a,ti,False,roupa='#e9e2d4',fala=True));L.append(fecho(a,T[8],'producao',['dora','teo'],ti,'comenta o lugar'))
    L.append(dict(P(0,4,'verde',cam,[A('teo',0,0,0,roupa='#e9e2d4',fala=False)],None,((0,0,0,1),(0,0,0,1)),semfeixe=True),banco=True,nome='pano'));L.append(dict(pais(0,4,None,False,roupa='#e9e2d4',mov=((0,0,0,1),(0,0,0,1))),banco=True,nome='pais'))
    L.append(dict(P(0,4,'estacao',cam,[A('teo',0,0,0,roupa='#e9e2d4',fala=False)],None,((0,0,0,1),(0,0,0,1)),largo=1.5,camadas={'trem':(8,0)},anima=lambda nc,t,p:dict(x=(t*6)%3.2-1.6,borrao=9,luz=.62),brilho=.2,semfeixe=True),banco=True,nome='trem'));return L
F['fundo-verde']=verde
# ---------- doze camadas
IT=['Material físico','Mapa de normais','Mapa alfa','Sombras','Luz da imagem','Emissivo','Reflexo planar','Partículas','Verniz','Luz volumétrica','Brilho HDR','Desfoque de movimento']
def doze(T,m):
    cam=C(0,8.7,10.4);FX=[((6.3,5.6,14.),(-2.4,0,2),.19,(170,150,255),.50),((-6.8,6,15),(1.5,0,2),.16,(255,190,90),.26)]
    def pl(t0,t1,n,tit,**k):
        r='cru' if n<1 else 'chapado' if n<4 else 'aula';return P(t0,t1,'ilha',cam,[A('nina',0,0,0,r,cinza=n<1,emi=.5 if n<1 else .30 if n<4 else .035,amb=.42)],tit,k.pop('mov',((-.18,0,0,1),(.18,0,1.2,1))),passo=min(n,9) if n not in(8,) else 7,gris=n<1,semfeixe=n<10,sempoeira=n<8,brilho=0. if n<11 else 1.15,foco=(0,0,0) if n<12 else (1.,.4,0),feixes=FX,ov=[('conta',n)] if k.get('ct',1) else [],**{a:b for a,b in k.items() if a!='ct'})
    L=[pl(T[0],T[1],0,[('Só código.',0),('Faltam 12 itens.',1)])]
    for i in range(1,12):L.append(pl(T[i],T[i+1],i,[(f'{i}. {IT[i-1]}',1)]))
    L.append(pl(T[12],T[13],12,[('12. Desfoque',0),('de movimento',1)],camf=lambda t,p:(1.15*math.sin((t-T[12])*3.4)*min(1,(t-T[12])*2),0,1.5,1.06)))
    def ad(K,p,t):
        a=K.cena3d(K.BANCO['antes'],min(3.9,t-T[13]));b=K.cena3d(K.BANCO['depois'],min(3.9,t-T[13]));b=K.acaba(b,dict(brilho=1.15),t);u=t-T[13];x=int(K.W*(.5+.42*math.sin(u*1.75-.3)));a[:,x:]=b[:,x:];cv2.line(a,(x,0),(x,K.H),tuple(float(v) for v in AMB),8);return a
    L.append(P(T[13],T[14],'ilha',cam,[],[('Antes',0),('e depois.',1)],M0,tela=ad,brilho=0.,ov=[]))
    L.append(fecho(T[14],T[15],'ilha',['nina','lia'],[('Qual mudou',0),('mais?',1)],'comenta o número'))
    L.append(dict(pl(0,4,0,None,ct=0,mov=((0,0,0,1),(0,0,1,1))),banco=True,nome='antes'));L.append(dict(pl(0,4,12,None,ct=0,mov=((0,0,0,1),(0,0,1,1))),banco=True,nome='depois'));return L
F['doze-camadas']=doze
def conta(K,I,p,t,t0,n):
    for i in range(12):
        x=60+i*80;on=i<n;s=1+.35*max(0,1-(t-p['t0'])/.3)*(i==n-1);cola(I,caixa(68,68,str(i+1),on),x,1345,1,s)
E.conta=conta
