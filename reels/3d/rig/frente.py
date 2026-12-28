"""Vira o personagem de 3/4 para a câmera. O eixo do corpo (nariz, gola, cinto, vão das pernas) vai para o centro e o lado bem visível vale para os dois.
EIXO: (y, x do eixo na arte, escala da largura)"""
from pecas import *
CX=700
EIXO=dict(
 teo=[(0,226,.92),(55,234,.86),(95,244,.79),(125,239,.78),(155,242,.76),(172,235,.78),(200,227,.82),(218,213,.92),(244,219,.80),(300,228,.74),(350,236,.70),(465,243,.72),(545,233,.79),(600,211,.90),(660,203,.90),(800,192,.90),(1004,180,.90)],
 caio=[(0,200,.92),(55,208,.86),(95,214,.79),(125,209,.78),(155,211,.76),(172,204,.78),(205,198,.82),(226,184,.92),(252,202,.82),(300,207,.81),(350,212,.80),(480,220,.72),(540,215,.77),(592,195,.90),(700,177,.90),(1040,155,.90)],
 bento=[(0,266,.92),(55,270,.86),(95,280,.78),(125,274,.77),(152,279,.75),(170,272,.78),(205,264,.82),(232,262,.84),(252,274,.80),(350,300,.82),(480,318,.75),(600,328,.71),(665,300,.82),(780,255,.90),(1040,235,.90)],
 lia=[(0,186,.95),(50,190,.92),(85,195,.84),(118,191,.82),(145,195,.80),(165,189,.82),(195,186,.86),(216,175,.95),(250,192,.86),(300,210,.83),(360,217,.75),(402,222,.73),(470,217,.74),(512,199,.88),(600,186,.92),(800,163,.90),(994,140,.90)],
 nina=[(0,210,.95),(60,214,.88),(95,220,.80),(130,214,.79),(155,217,.77),(175,211,.79),(205,204,.84),(226,190,.95),(258,208,.81),(330,228,.83),(390,237,.71),(415,243,.69),(480,235,.73),(545,214,.89),(600,203,.92),(800,175,.90),(1004,142,.90)],
 dora=[(0,186,.95),(60,192,.92),(112,218,.84),(145,222,.80),(180,217,.79),(205,220,.77),(232,214,.79),(262,207,.84),(284,190,.95),(312,218,.86),(345,235,.84),(400,255,.80),(445,264,.68),(480,281,.62),(545,276,.66),(612,250,.77),(700,248,.80),(798,230,.84),(916,213,.86),(982,195,.88),(1000,173,.90),(1054,172,.90)])
def eixo(q,n):
    e=np.array(EIXO[q],float);y=np.arange(n);f=lambda k:cv2.GaussianBlur(np.interp(y,e[:,0],e[:,k]).astype(np.float32)[:,None],(1,0),1,sigmaY=6,borderType=cv2.BORDER_REPLICATE)[:,0];return f(1),f(2)
# faixas em que o centro é arredondado, para gola, queixo e barra não formarem bico: (y0, y1, raio)
MACIO=dict(teo=[(178,330,12),(440,480,5)],caio=[(182,470,13)],bento=[(195,330,16),(500,612,44)],lia=[(172,340,11)],nina=[(182,370,14)],dora=[(238,440,18)])
QUEIXO=dict(teo=200,caio=207,bento=232,lia=197,nina=208,dora=268)
# cabelo dos rapazes não é espelhado: (até que y, borda do rosto à esquerda e à direita)
TOPO=dict(teo=(83,187,277),caio=(80,160,251),bento=(87,213,316))
def frente(q,c=None):
    """devolve o corpo de frente (eixo em x=CX) e as costuras dos ombros"""
    c=corpo(q) if c is None else c;h=c.shape[0];m,s=eixo(q,h);yy=np.arange(h);s=s*(1+.07*(1-SS(QUEIXO[q]-25,QUEIXO[q]+12,yy)));raio=np.full(h,.5)
    for a,b,k in MACIO[q]:raio=np.maximum(raio,k*SS(a-12,a+12,yy)*(1-SS(b-10,b+10,yy)))
    d=np.abs(np.arange(2*CX)[None]-CX).astype(np.float32);D=d*(1-np.exp(-d/(.62*raio[:,None])));X=(m[:,None]-D/s[:,None]).astype(np.float32);Y=np.repeat(np.arange(h,dtype=np.float32)[:,None],2*CX,1);p=c.copy();p[...,:3]*=p[...,3:]/255;f=lambda X:cv2.remap(p,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT).clip(0,255);R=f(X)
    if q in TOPO:
        yc,fe,fd=TOPO[q];xs=np.nonzero((c[45:yc,:,3]>128).any(0))[0];x0,x1=xs[0],xs[-1];Z=X.copy();e=np.arange(CX,dtype=float)
        for y in range(yc+30):
            a=(m[y]-fe)*s[y];b=(m[y]-x0)*s[y];Z[y,CX:]=np.interp(e,[0,a,b,b+60],[m[y],fd,x1,x1+60])
        a=(m[yc]-fe)*s[yc];corte=np.interp(d[0],[0,a*.55,a,a+12,a+30],[yc+3,yc+5,yc+15,yc+15,yc+19]);folga=np.interp(d[0],[a*.8,a+8,a+18,a+28],[1.2,6,6,2]);k=np.clip((corte+folga-yy[:,None])/(2*folga),0,1)[...,None].astype(np.float32);R=R*(1-k)+f(Z)*k
    R[...,:3]/=np.maximum(R[...,3:]/255,.004);k=[(CX-(m[int(y)]-x)*s[int(y)],y) for x,y in OMB[q][0]];return R.clip(0,255).astype(np.float32),(tuple(k),tuple((2*CX-x,y) for x,y in k))
if __name__=='__main__':
    import sys
    L=[]
    for q in ARQ:
        R,_=frente(q);R=R[:,420:980];A=R[...,3:]/255;I=(R[...,:3]*A+np.array([160,150,130])*(1-A)).astype(np.uint8);L.append(np.pad(I,((0,1060-len(I)),(0,0),(0,0))))
    cv2.imwrite(sys.argv[1],np.hstack(L));cv2.imwrite(sys.argv[1].replace('.png','-r.png'),np.vstack([np.hstack([cv2.resize(i[0:320,110:450],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC) for i in L[a:a+3]]) for a in (0,3)]))
