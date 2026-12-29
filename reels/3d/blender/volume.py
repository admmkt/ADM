"""Folha de referência -> malha 3D densa: separa as partes, dá volume a cada uma e projeta a cor da arte.
uso: volume.py pasta_dos_recortes saida.npz nome"""
import sys,numpy as np,cv2
from scipy.sparse import coo_matrix;from scipy.sparse.linalg import spsolve
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf
from skimage.segmentation import watershed
OX={'m-magro':0,'m':350,'m-robusto':710,'f-magra':1180,'f':1500,'f-robusta':1850}
# sementes por parte: polilinhas em coordenadas da tira de recortes. (nome, espessura, [pontos]...)
P={
'm-magro':[('cabelo',.55,[(190,45),(270,60)],[(160,85),(185,120)],[(300,80),(290,110)]),('rosto',.62,[(205,165),(270,165)],[(243,85),(240,140)],[(198,103),(208,94),(226,92),(226,108),(205,120)],[(258,96),(274,102),(272,125)]),('orelha',.5,[(155,140),(158,155)]),('orelha',.5,[(284,145),(282,158)]),('pescoco',.4,[(208,205),(210,232)]),('camisa',.45,[(200,265),(215,350),(215,440)]),('manga',.6,[(125,280),(112,345)]),('manga',.6,[(280,290),(286,350)]),('braco',.8,[(98,380),(92,500),(100,570)]),('braco',.8,[(293,390),(305,490)],[(318,560),(316,590)]),('relogio',.5,[(300,517),(322,517)]),('calca',.55,[(170,520),(170,620)],[(230,520),(255,640)]),('perna',.8,[(135,700),(105,850)]),('perna',.8,[(235,700),(222,850)]),('tenis',.7,[(50,965),(95,930)]),('tenis',.7,[(215,930),(290,970)])],
'm':[('cabelo',.55,[(490,70),(610,65)],[(478,115),(490,125)],[(610,105),(622,80)]),('rosto',.62,[(520,165),(590,165)],[(555,85),(558,140)]),('orelha',.5,[(472,135),(475,155)]),('orelha',.5,[(603,145),(601,158)]),('pescoco',.4,[(530,205),(535,235)]),('camisa',.45,[(540,280),(580,300)],[(540,430),(540,480)]),('manga',.6,[(440,270),(432,330)]),('manga',.6,[(620,270),(640,330)]),('braco',.9,[(445,345),(480,385),(600,352)],[(480,305),(505,325)]),('braco',.7,[(560,392),(650,395)],[(650,350),(655,390)]),('calca',.55,[(500,540),(430,900)],[(580,540),(580,930)]),('tenis',.7,[(375,1010),(420,975)]),('tenis',.7,[(570,1005),(670,1005)])],
'm-robusto':[('cabelo',.55,[(920,60),(1030,65)],[(905,95),(915,120)]),('rosto',.7,[(930,200),(1000,205)],[(975,100),(980,150)]),('orelha',.5,[(884,145),(886,160)]),('orelha',.5,[(1035,150),(1034,165)]),('camisa',.55,[(960,290),(980,400),(990,560)]),('manga',.6,[(830,290),(780,390)]),('manga',.6,[(1125,320),(1138,400)]),('braco',.7,[(760,440),(790,500),(835,580)]),('braco',.7,[(1145,440),(1145,540)]),('calca',.55,[(880,620),(880,760)],[(1060,620),(1070,760)]),('perna',.7,[(890,810),(870,890)]),('perna',.7,[(1035,810),(1030,890)]),('tenis',.7,[(840,1010),(890,950)]),('tenis',.7,[(1010,970),(1130,1005)])],
'f-magra':[('cabelo',.5,[(1300,70),(1270,200),(1250,310)],[(1420,60),(1445,200),(1460,300)]),('rosto',.62,[(1335,170),(1400,170)],[(1373,75),(1373,140)],[(1338,96),(1364,88),(1362,105),(1335,120)],[(1392,89),(1409,95),(1407,125)]),('orelha',.5,[(1292,135),(1295,150)]),('pescoco',.4,[(1350,205),(1355,235)]),('camisa',.5,[(1350,280),(1410,340)]),('barriga',.35,[(1370,372),(1410,374)]),('braco',.8,[(1310,265),(1220,350),(1290,420),(1345,412)]),('braco',.8,[(1430,280),(1455,400),(1463,480)],[(1474,540),(1475,580)]),('relogio',.5,[(1460,504),(1478,502)]),('calca',.55,[(1350,470),(1290,700),(1260,850)],[(1420,470),(1410,850)]),('tenis',.7,[(1210,960),(1255,930)]),('tenis',.7,[(1385,935),(1460,960)])],
'f':[('cabelo',.5,[(1640,60),(1590,150),(1610,220)],[(1760,60),(1800,150),(1780,225)]),('rosto',.62,[(1680,185),(1740,185)],[(1718,85),(1717,150)],[(1678,106),(1704,99),(1700,115),(1672,130)],[(1733,101),(1753,106),(1754,132)]),('orelha',.5,[(1630,145),(1634,160)]),('pescoco',.4,[(1690,215),(1695,240)]),('camisa',.5,[(1690,290),(1730,380)]),('manga',.6,[(1625,275),(1600,305)]),('manga',.5,[(1768,290),(1772,325)]),('braco',.8,[(1580,325),(1545,370),(1610,440),(1675,430)]),('braco',.8,[(1780,360),(1790,440),(1812,570)]),('cinto',.35,[(1690,413),(1770,416)]),('calca',.55,[(1660,500),(1610,860)],[(1770,480),(1730,860)]),('barra',.45,[(1560,890),(1620,895)]),('barra',.45,[(1695,888),(1755,890)]),('tenis',.7,[(1550,970),(1590,935)]),('tenis',.7,[(1705,935),(1790,970)])],
'f-robusta':[('coque',.6,[(1960,60),(2020,40),(2070,60)],[(1950,110),(1935,140)]),('cabelo',.5,[(1970,160),(2010,100),(2080,95),(2125,130)]),('rosto',.66,[(2020,225),(2090,230)],[(2065,130),(2070,190)]),('orelha',.5,[(1972,195),(1978,212)]),('pescoco',.4,[(2040,280),(2060,290)]),('camisa',.55,[(2030,340),(2080,430)]),('manga',.6,[(1940,330),(1910,390)]),('braco',.75,[(1900,430),(1920,480),(1960,530)]),('braco',.7,[(2190,420),(2200,520),(2205,600)]),('cinto',.35,[(2010,468),(2160,485)]),('calca',.55,[(2000,580),(1990,900)],[(2150,560),(2100,900)]),('tenis',.7,[(1945,1025),(1995,990)]),('tenis',.7,[(2050,990),(2140,1010)])]}
NARIZ={'m-magro':(241,150),'m':(560,152),'m-robusto':(985,148),'f-magra':(1376,150),'f':(1718,160),'f-robusta':(2072,212)}
def infla(m):
    """altura arredondada: raiz da solução de Poisson dentro da máscara (um tubo vira meio círculo)"""
    id_=-np.ones(m.shape,int);k=np.argwhere(m);id_[m]=np.arange(len(k));n=len(k)
    if n<9:return np.zeros(m.shape)
    I=[np.arange(n)];J=[np.arange(n)];V=[np.full(n,4.)];M=np.pad(id_,1,constant_values=-1)
    for d in((0,1),(0,-1),(1,0),(-1,0)):j=M[k[:,0]+1+d[0],k[:,1]+1+d[1]];o=j>=0;I.append(np.where(o)[0]);J.append(j[o]);V.append(np.full(o.sum(),-1.))
    u=spsolve(coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J)))).tocsc(),np.full(n,2.));h=np.zeros(m.shape);h[m]=np.sqrt(np.maximum(u,0));return h
def monta(pasta,nome,up=2,ajuste=None):
    im=cv2.imread(f'{pasta}/r-{nome}.png',-1);cor=im[...,:3];H,W=im.shape[:2]
    # limpa sobras do fundo (cinza-azulado e liso)
    L=cv2.cvtColor(cor,cv2.COLOR_BGR2LAB).astype(int);g=cv2.cvtColor(cor,cv2.COLOR_BGR2GRAY).astype(np.float32);liso=np.sqrt(np.maximum(cv2.blur(g*g,(5,5))-cv2.blur(g,(5,5))**2,0));fundo=(L[...,2]<123.5)&(L[...,1]<134)&(L[...,0]>58)&(L[...,0]<100)&(liso<4)
    if nome in('m','f'):yy=np.arange(H)[:,None];fundo&=yy<(480 if nome=='m' else 400)
    fundo=cv2.morphologyEx(fundo.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)));fundo=cv2.dilate(fundo,np.ones((3,3)));m=(im[...,3]>127)&(fundo==0);k,lb,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=4);m=lb==1+st[1:,4].argmax()
    mk=np.zeros((H,W),np.int32)
    for i,p in enumerate(P[nome]):
        for l in p[2:]:cv2.polylines(mk,[np.array([(x-OX[nome],y) for x,y in l],np.int32)],False,i+1,5)
    mk[~m]=0;c=cv2.bilateralFilter(cor,9,40,5);lab=cv2.cvtColor(c,cv2.COLOR_BGR2LAB).astype(np.float32);gr=sum(cv2.Sobel(lab[...,j],cv2.CV_32F,1,0)**2+cv2.Sobel(lab[...,j],cv2.CV_32F,0,1)**2 for j in range(3))**.5
    if nome=='m-robusto':m[925:945,:840-710]=False
    mk[~m]=0;lb=watershed(np.minimum(gr,140),mk,mask=m,compactness=0)
    hw=infla(m);z=.62*hw;
    for i,p in enumerate(P[nome]):
        r=lb==i+1;r=cv2.morphologyEx(r.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0;h=infla(r);z+=p[1]*h
    z=gf(z,1.6)*m
    # relevo fino da própria pintura: mechas, dobras, costuras
    g=cv2.cvtColor(cor,cv2.COLOR_BGR2GRAY).astype(float);fino=gf(g,.8)-gf(g,5);nomes=[p[0] for p in P[nome]];amp=np.zeros((H,W))
    for i,n_ in enumerate(nomes):amp[lb==i+1]={'cabelo':.13,'coque':.13,'calca':.06,'camisa':.05,'manga':.05,'tenis':.07,'barra':.05}.get(n_,.0)
    b=np.clip(edt(m)/6,0,1);z+=np.clip(fino,-30,30)*gf(amp,1.5)*b
    nx,ny=NARIZ[nome];nx-=OX[nome];yy,xx=np.mgrid[0:H,0:W];z+=13*np.exp(-((xx-nx)/9.)**2-((yy-ny)/7.)**2)+5*np.exp(-((xx-nx+2)/8.)**2-((yy-ny+18)/16.)**2)
    if ajuste:z=ajuste(z,xx,yy)
    # malha densa: frente + costas costuradas na silhueta
    s=lambda a,i=cv2.INTER_CUBIC:cv2.resize(a.astype(np.float32),(W*up,H*up),interpolation=i)
    cb=np.isin(lb,[i+1 for i,n_ in enumerate(nomes) if n_ in('cabelo','coque','tenis')]);
    me=np.where(gf(cb.astype(float),4)>.3,gf(m.astype(float),1.),gf(m.astype(float),2.6));M=s(me)>.5;Z=np.maximum(s(z),0);d=np.clip(edt(M)/3,0,1);Z=Z*np.sqrt(d*(2-d));Zc=-np.minimum(s(.85*hw),1e9)*np.sqrt(d*(2-d))
    # cor: sangra para dentro da borda para não pegar o fundo
    dm=edt(m);cc=cor.copy()
    for g_,lim_ in((cb,4.),(m&~cb,8.)):                     # a luz de contorno pintada não pode escorrer pela lateral
        for i in range(1,len(nomes)+1):
            r_=(lb==i)&g_;lim=3. if nomes[i-1] in('rosto','orelha') else lim_
            if not r_.any():continue
            bom=r_&(dm>lim)
            if bom.sum()<30:bom=r_&(dm>2)
            if not bom.any():continue
            ix=edt(~bom,return_indices=True)[1];viz=cv2.GaussianBlur(cor[ix[0],ix[1]],(0,0),1.6)if lim>3 else cor[ix[0],ix[1]];p_=np.clip((lim-dm)/(lim*.55),0,1)[...,None];cc=np.where(r_[...,None],cc*(1-p_)+viz*p_,cc)
    ix=edt(~(m&(dm>1)),return_indices=True)[1];cc=cc[ix[0],ix[1]].astype(np.uint8);C=cv2.resize(cc,(W*up,H*up),interpolation=cv2.INTER_CUBIC)[...,::-1]/255.
    ct=cc.copy();rosto=np.isin(lb,[i+1 for i,n_ in enumerate(nomes) if n_ in('rosto','orelha')]);cab=np.isin(lb,[i+1 for i,n_ in enumerate(nomes) if n_=='cabelo'])
    rosto=cv2.dilate(rosto.astype(np.uint8),np.ones((9,9)))>0;med=np.median(cor[cab],0);ct[rosto]=med;Ct=cv2.resize(cv2.GaussianBlur(ct,(0,0),2),(W*up,H*up))[...,::-1]/255.
    M[0]=M[-1]=0;M[:,0]=M[:,-1]=0;idx=-np.ones(M.shape,int);k=np.argwhere(M);n=len(k);idx[M]=np.arange(n);xy=np.c_[k[:,1]/up-W/2,H-k[:,0]/up]
    q=M[:-1,:-1]&M[1:,:-1]&M[:-1,1:]&M[1:,1:];a,b_,c_,e=idx[:-1,:-1][q],idx[1:,:-1][q],idx[1:,1:][q],idx[:-1,1:][q];F=np.c_[a,b_,c_,e];Fb=np.c_[a,e,c_,b_]+n
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]);key=E[:,0]*n+E[:,1];rk=E[:,1]*n+E[:,0];bd=E[~np.isin(key,rk)];lado=np.c_[bd[:,1],bd[:,0],bd[:,0]+n,bd[:,1]+n]
    v=np.concatenate([np.c_[xy,Z[M]],np.c_[xy,Zc[M]-.5]]);return dict(v=v,f=np.concatenate([F,Fb,lado]),c=np.concatenate([C[M],Ct[M]]).clip(0,1),lb=lb,H=H,W=W,frente=cc,costas=cv2.GaussianBlur(ct,(0,0),2),px=np.c_[k[:,1],k[:,0]]/up,nomes=np.array(nomes))
if __name__=='__main__':
    d=monta(sys.argv[1],sys.argv[3]);np.savez(sys.argv[2],**d);print(sys.argv[3],2*len(d['f']),'triângulos')
    r=np.random.default_rng(4).integers(60,255,(30,3));r[0]=255;cv2.imwrite(sys.argv[2].replace('.npz','.png'),r[d['lb']].astype(np.uint8))
