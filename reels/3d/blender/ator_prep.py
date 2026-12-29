"""Prepara o ator: malha com relevo de rosto, textura nítida e marcas do rosto. uso: ator_prep.py pasta nome"""
import sys,numpy as np,cv2;import volume as Vv
# marcas em pixels do recorte: olhos (cx,cy,meia largura,acima,abaixo), sobrancelhas, boca (canto,meio,canto), pescoço y, queixo y
F={'m-magro':dict(o=[(210,121,16,14,13),(260.5,126,13,12,12)],s=[(214,95),(267,100)],b=[(207,158),(235,171),(258,166)],pe=212,q=202,cor='#2a1a14'),
'm':dict(o=[(180.5,122,16,14,13),(231.5,127,14,13,13)],s=[(183,92),(239,99)],b=[(176,161),(205,173),(231,168)],pe=216,q=210,cor='#2a1a14'),
'm-robusto':dict(o=[(246,125,15,13,12),(296,130,13,12,12)],s=[(250,97),(302,104)],b=[(243,159),(273,172),(299,169)],pe=226,q=215,cor='#2a1a14'),
'f-magra':dict(o=[(162,120,17,16,15),(218,124,15,15,14)],s=[(163,89),(216,92)],b=[(162,157),(192,168),(217,162)],pe=205,q=198,cor='#1c100e',f=1),
'f':dict(o=[(184,132,17,17,15),(240,134,15,15,14)],s=[(190,99),(242,103)],b=[(185,168),(210,179),(237,173)],pe=218,q=212,cor='#1c100e',f=1),
'f-robusta':dict(o=[(185,183,18,17,15),(243,188,16,16,15)],s=[(188,149),(244,154)],b=[(186,222),(215,236),(240,229)],pe=276,q=268,cor='#1c100e',f=1)}
def nitido(a,k,n=7):
    """amplia e devolve o corte seco das bordas (filtro de choque), como arte vetorial"""
    a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).astype(np.float32)
    for i in range(n):
        g=cv2.GaussianBlur(cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.1*k/2);gx=cv2.Sobel(g,cv2.CV_32F,1,0);gy=cv2.Sobel(g,cv2.CV_32F,0,1);xx=cv2.Sobel(g,cv2.CV_32F,2,0);yy=cv2.Sobel(g,cv2.CV_32F,0,2);xy=cv2.Sobel(g,cv2.CV_32F,1,1);e=gx*gx*xx+2*gx*gy*xy+gy*gy*yy;m=np.sqrt(gx*gx+gy*gy)
        s=np.tanh(e/(m*m+1e-3)/1.2)*np.clip(m/14,0,1);s=s[...,None];K=np.ones((3,3));a=a-np.maximum(s,0)*(a-cv2.erode(a,K))+np.maximum(-s,0)*(cv2.dilate(a,K)-a)
        if i%3==2:a=cv2.GaussianBlur(a,(0,0),.6)
    return a
if __name__=='__main__':
    pasta,n=sys.argv[1:3];q=F[n];fem='f' in q
    def ajuste(z,X,Y):
        g=lambda x,y,a,b,k:k*np.exp(-((X-x)/a)**2-((Y-y)/b)**2)
        for (x,y,w,u,d) in q['o']:z=z+g(x,y-1,w*.95,u*.95,-8.)
        for x,y in q['s']:z=z+g(x,y+3,21,7,4.5)
        b=q['b'];z=z+g(b[1][0],b[1][1]-1,20,7,2.6)+g(b[1][0],q['q']-9,15,8,4.)+g(b[0][0]-6,b[0][1]-9,13,12,4.)+g(b[2][0]+3,b[2][1]-9,9,11,3.);return z
    d=Vv.monta(pasta,n,1,ajuste);cc=d['frente'].astype(np.float32);lb=d['lb'];nm=list(d['nomes']);H,W=int(d['H']),int(d['W'])
    # sobras do fundo entre os cachos viram cabelo escuro
    cab=np.isin(lb,[i+1 for i,x in enumerate(nm) if x in('cabelo','coque')]);cz=cv2.GaussianBlur((cab&(cc[...,0]>cc[...,2]*.93)&(cc.max(-1)>48)).astype(np.float32),(0,0),1.2)[...,None];cz=np.clip(cz*2.2,0,1);cc=cc*(1-cz)+np.array([26,34,58.])*cz*1.0
    # tecido da camisa: superfície lisa, sem ressaltos do traço
    nv=len(d['px']);ix,iy=d['px'][:,0].astype(int),d['px'][:,1].astype(int);zm=np.zeros((H,W),np.float32);sc_=d['v'][:nv,2];zm[iy,ix]=sc_;mc=np.isin(lb,[i+1 for i,x in enumerate(nm) if x=='camisa']).astype(np.float32);sg=13 if fem else 6;ce=cv2.erode(mc,np.ones((3,3)));zs=cv2.GaussianBlur(zm*mc,(0,0),sg)/(cv2.GaussianBlur(mc,(0,0),sg)+1e-4);wz=np.clip(cv2.GaussianBlur(ce,(0,0),4)*2-1,0,1);d['v'][:nv,2]=(zm*(1-wz)+zs*wz)[iy,ix]
    # queixo e pescoço: junção contínua (o traço do desenho já faz o contorno)
    ro,pc=[np.isin(lb,[i+1 for i,x in enumerate(nm) if x==t]).astype(np.uint8) for t in('rosto','pescoco')];K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(35,35));zm=np.zeros((H,W),np.float32);zm[iy,ix]=d['v'][:nv,2];ba=(cv2.dilate(ro,K)&cv2.dilate(pc,K)&(ro|pc)).astype(np.float32);un=(ro|pc).astype(np.float32);zs=zm
    for _ in range(3):zs=cv2.GaussianBlur(zs*un,(0,0),6)/(cv2.GaussianBlur(un,(0,0),6)+1e-4)
    wz=np.clip(cv2.GaussianBlur(ba,(0,0),4)*1.5,0,1)*un;d['v'][:nv,2]=(zm*(1-wz)+zs*wz)[iy,ix]
    # tira a luz pintada da pele do rosto e do pescoço: quem ilumina agora é a cena
    for t,f in(('rosto',.72),('pescoco',.5),('braco',.35)):
        for i,x in enumerate(nm):
            if x!=t:continue
            r=lb==i+1;ge=cc.max(-1);pele=(r&(ge>125)).astype(np.float32);lp=cv2.GaussianBlur(cc*pele[...,None],(0,0),13)/(cv2.GaussianBlur(pele,(0,0),13)[...,None]+1e-3);alvo=np.median(cc[pele>0],0);k=np.clip(alvo/np.maximum(lp,25),.6,1.9)**f;mk=cv2.GaussianBlur(r.astype(np.float32),(0,0),1.5)[...,None];cc=cc*(1-mk)+cc*k*mk
    cc=np.clip(cc,0,255).astype(np.uint8);x0,y0=max(0,q['o'][0][0]-46),q['s'][0][1]-24;x1,y1=min(W,q['o'][1][0]+36),q['q']+6;x0,y0,x1,y1=map(int,(x0,y0,x1,y1))
    # sem boca: para a fala
    mb=np.zeros((H,W),np.uint8);cv2.polylines(mb,[np.array(q['b'],np.int32)],False,255,9 if not fem else 13);lab=cv2.inpaint(cc,mb,7,cv2.INPAINT_TELEA);sb=cv2.GaussianBlur(lab,(0,0),4);w=cv2.GaussianBlur(cv2.dilate(mb,np.ones((5,5))),(0,0),2.5)[...,None]/255.;sb=(lab*(1-w)+sb*w).astype(np.uint8)
    T=np.clip(nitido(cc,4),0,255).astype(np.uint8);P=np.clip(nitido(cc[y0:y1,x0:x1],8,8),0,255).astype(np.uint8);S=cv2.resize(sb[y0:y1,x0:x1],None,fx=8,fy=8,interpolation=cv2.INTER_CUBIC)
    # onde não há boca, a versão sem boca usa os mesmos pixels nítidos
    wk=cv2.resize(w[y0:y1,x0:x1,0].astype(np.float32),(P.shape[1],P.shape[0]))[...,None];S=(P*(1-wk)+S*wk).astype(np.uint8)
    cam_=np.isin(lb,[i+1 for i,x in enumerate(nm) if x in('camisa','manga')]).astype(np.uint8)*255;cv2.imwrite(f'{pasta}/c-{n}.png',cam_)
    at=np.concatenate([T,cv2.resize(d['costas'],(W*4,H*4))],1);cv2.imwrite(f'{pasta}/t-{n}.png',at)
    nv=len(d['px']);uv=np.concatenate([(d['px']+.5)/[2*W,H],(d['px']+.5)/[2*W,H]+[.5,0]]);uv[:,1]=1-uv[:,1];pele=np.median(cc[y0:y1,x0:x1].reshape(-1,3),0)
    L=np.concatenate([lb[d['px'][:,1].astype(int),d['px'][:,0].astype(int)]]*2)
    np.savez(f'{pasta}/a-{n}.npz',v=d['v'].astype(np.float32),f=d['f'].astype(np.int32),uv=uv.astype(np.float32),lb=L,nomes=d['nomes'],W=W,H=H,P=P[...,::-1],S=S[...,::-1],box=np.array([x0,y0,x1,y1]),o=np.array(q['o'],float),s=np.array(q['s'],float),b=np.array(q['b'],float),pe=q['pe'],fem=fem,cor=np.array([int(q['cor'][i:i+2],16) for i in(1,3,5)]),px=d['px']);print(n,nv,'vértices',P.shape)
