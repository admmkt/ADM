"""Montagem das aulas: junta placas e atores com câmera em camadas, foco, feixes de luz, poeira, brilho, desfoque de movimento e textos.
uso: comp.py reel pasta_dos_quadros saida.mp4|pasta [t1,t2,... para amostras PNG]"""
import sys,os,json,math,subprocess,functools,numpy as np,cv2
from filmes import filme;from textos import *;import efeitos
if sys.argv[1].startswith('rota-'):AMB=(110,245,42)   # verde do Rota Segura nos destaques
reel,dq,sai=sys.argv[1:4];AM=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 and sys.argv[4][0]!='@' else None
planos,m=filme(reel);meta=json.load(open(dq+'/meta-atores.json'));MG=meta['marg'];W,H,FPS=1080,1920,30;cv2.setNumThreads(1);LINHA_=[p for p in planos if not p.get('banco')];BANCO={p['nome']:p for p in planos if p.get('nome')};DUR=LINHA_[-1]['t1']
ease=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)));sai3=lambda x:1-(1-min(1,max(0,x)))**3
def premult(f):
    a=cv2.imread(f,-1)
    if a is None:raise FileNotFoundError(f)
    a=a.astype(np.float32);
    if a.shape[2]==3:a=np.dstack([a,np.full(a.shape[:2],255,np.float32)])
    a[...,:3]=a[...,2::-1]*(a[...,3:]/255);return a
@functools.lru_cache(6)
def placa(i,b=0.,k=''):
    f=f'{dq}/p{i:02d}'
    if os.path.exists(f+'.igual'):f=f'{dq}/p{json.load(open(f+".igual")):02d}'
    if k and not os.path.exists(f+k+'.png'):return None
    a=premult(f+k+'.png');lg=planos[i].get('largo',1) if k[:1]=='-' else 1;W_=int(W*MG*lg)
    if a.shape[1]!=W_:a=cv2.resize(a,(W_,int(H*MG)),interpolation=cv2.INTER_CUBIC);a=np.clip(a,0,255)
    return borra(a,b)
def borra(a,b):
    if b<=.3:return a
    if b<3:return cv2.GaussianBlur(a,(0,0),b)
    # desfoque de lente: disco, com as luzes estourando
    r=int(round(b*1.7));k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)).astype(np.float32);x=(a/255.)**2.6;q=2 if r>9 else 1
    if q==2:k=cv2.resize(k,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);x=cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    y=cv2.filter2D(x,-1,k/k.sum(),borderType=cv2.BORDER_REPLICATE);y=cv2.resize(y,(a.shape[1],a.shape[0])) if q==2 else y;y=np.clip(y,0,1)**(1/2.6)*255;y[...,3]=cv2.blur(a[...,3],(2*r+1,2*r+1));return y
@functools.lru_cache(None)
def tomados(i,j):
    import glob;return sorted(int(g[-9:-4]) for g in glob.glob(f'{dq}/a{i:02d}-{j}-?????.png'))
def quadro_entre(i,j,kf):
    ks=tomados(i,j);import bisect;n=bisect.bisect_right(ks,kf);a=ks[max(0,n-1)];b=ks[min(len(ks)-1,n)]
    if a==b:return quadro_ator(i,j,a)
    u=(kf-a)/(b-a);u=0 if u<.12 else 1 if u>.88 else u
    if u in(0,1):return quadro_ator(i,j,b if u else a)
    A_,B_=quadro_ator(i,j,a),quadro_ator(i,j,b);fl=fluxo(i,j,a,b)
    if fl is None:return A_*(1-u)+B_*u
    return anda(A_,fl[0],u)*(1-u)+anda(B_,fl[1],1-u)*u
@functools.lru_cache(8)
def fluxo(i,j,a,b):
    """movimento do ator entre dois quadros desenhados: sem isto, quem corre aparece duplicado"""
    g=[]
    for k in(a,b):x=quadro_ator(i,j,k);x=x[...,:3].mean(-1)+(255-x[...,3])*.5;g.append(np.clip(cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),0,255).astype(np.uint8))
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);r=[d.calc(g[0],g[1],None),d.calc(g[1],g[0],None)];h,w=quadro_ator(i,j,a).shape[:2]
    if np.percentile(np.hypot(*np.moveaxis(r[0],-1,0)),90)<1.:return None
    return [cv2.resize(cv2.GaussianBlur(f,(0,0),4),(w,h))*2 for f in r]
def anda(x,f,u):
    h,w=x.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(np.float32);return cv2.remap(x,X-f[...,0]*u,Y-f[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
@functools.lru_cache(16)
def quadro_ator(i,j,k):
    f=f'{dq}/a{i:02d}-{j}-{k:05d}.png'
    a=premult(f);b=cv2.GaussianBlur(a,(0,0),1.5);k=cv2.GaussianBlur(a[...,3],(0,0),2.2)/255;e=np.clip(1-np.abs(k*2-1)*1.25,0,1)[...,None]**.5;return a*(1-e)+b*e   # borda da silhueta sem serrilhado
def proj(c,p):
    """ponto 3D -> pixel na placa (com sobra)"""
    a=math.atan2(c['z']-c['alt'],c['D']);R=math.hypot(c['D'],c['z']-c['alt']);x,y,z=p[0]-c['x'],p[1]+c['D'],p[2]-c['alt'];d=y*math.cos(a)+z*math.sin(a);v=-y*math.sin(a)+z*math.cos(a);f=W*R/c['W'];return W*MG/2+x*f/d,H*MG/2-v*f/d,d,f/d
def camada(c,q,d):
    """matriz da câmera de montagem q=(dx,dy,dz,m) para algo a distância d"""
    dx,dy,dz,z=q;R=math.hypot(c['D'],c['z']-c['alt']);f=W*R/c['W'];dd=max(1.,d-dz);s=z*d/dd;return np.float32([[s,0,W/2-s*W*MG/2-dx*f*z/dd],[0,s,H/2-s*H*MG/2+dy*f*z/dd]])
def mov(p,t):
    if callable(p.get('camf')):q=list(p['camf'](t,p))
    else:u=(t-p['t0'])/(p['t1']-p['t0']);u=ease(u)*.6+u*.4;q=[a+(b-a)*u for a,b in zip(*p['mov'])]
    u=t-p['t0'];q[3]*=1+.05*(1-sai3(u/.3)) if p['t0']>0 else 1;q[0]+=.035*math.sin(t*1.1)+.02*math.sin(t*2.3+1);q[1]+=.03*math.sin(t*.9+2);return q
def junta(I,a,M,o=1.):
    b=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if a.shape[1]==int(W*MG) else cv2.BORDER_CONSTANT);k=b[...,3:]*(o/255.);I*=1-k;I+=b[...,:3]*o
def gris(a,p):
    if not p.get('gris'):return a
    a=a.copy();a[...,:3]=a[...,:3].mean(-1,keepdims=True)*.95;return a
def cena3d(p,t):
    c=p['cam'];i=p['i'];per=c['W']<7;fo=p['foco'](t,p) if callable(p.get('foco')) else p.get('foco') or ((3.2 if per else 1.3),(2. if per else .5),0)
    qs=[mov(p,t)];q2=mov(p,t+.45/FPS);v=max(abs(camada(c,qs[0],36)[:,2]-camada(c,q2,36)[:,2]).max(),abs(camada(c,qs[0],36)[0,0]-camada(c,q2,36)[0,0])*700)
    if v>1.6:n=min(7,3+int(v/5));qs=[mov(p,min(p['t1']-1e-4,t+.5*(k/(n-1)-.5)/FPS*1.0)) for k in range(n)]
    S=np.zeros((H,W,3),np.float32)
    for q in qs:
        I=np.zeros((H,W,3),np.float32);junta(I,gris(placa(i,round(fo[0],1)),p),camada(c,q,p.get('dfundo') or c['D']+12.5))
        if p.get('fundo'):p['fundo'](sys.modules[__name__],I,p,t,q)
        mm=placa(i,round(fo[1],1),'m')
        if mm is not None:junta(I,gris(mm,p),camada(c,q,c['D']+p.get('dmeio',3)))
        cs=sorted((p.get('camadas') or {}).items(),key=lambda x:-x[1][0])
        for nc,(y,b) in cs:
            if y>=0:solta(I,p,t,q,nc,y,b)
            if p.get('entre'):p['entre'](sys.modules[__name__],I,p,t,q,nc)
        if p.get('sobre'):p['sobre'](sys.modules[__name__],I,p,t,q)
        efeitos.feixes(sys.modules[__name__],I,p,t,q,.7)
        if not p.get('semator'):atores(I,p,t,q,fo[2])
        for nc,(y,b) in cs:
            if y<0:solta(I,p,t,q,nc,y,b)
        efeitos.feixes(sys.modules[__name__],I,p,t,q,.3);S+=I
    I=S/len(qs)
    if p.get('frente'):p['frente'](sys.modules[__name__],I,p,t,qs[0])
    efeitos.poeira(sys.modules[__name__],I,p,t,qs[0]);return I
def solta(I,p,t,q,nc,y,b):
    """camada solta do cenário, com movimento próprio: anima(nome,t) -> dict(x,z,rot,esc,op,cx,cz)"""
    an=p['anima'](nc,t,p) if p.get('anima') else {}
    if an.get('op',1.)<.01:return
    a=placa(p['i'],round(b,1),'-'+nc);c=p['cam'];M=camada(c,q,c['D']+y);f=an.get('esc',1.);r=math.radians(an.get('rot',0));X,Y,_,k=proj(c,(an.get('cx',c['x']),y,an.get('cz',c['z'])));R=np.array([[f*math.cos(r),f*math.sin(r)],[-f*math.sin(r),f*math.cos(r)]]);T=np.eye(3);T[:2,:2]=R;T[:2,2]=np.array([X+an.get('x',0)*k,Y-an.get('z',0)*k])-R@np.array([X,Y]);v=an.get('borrao',0);a=cv2.blur(a,(int(v)|1,1)) if v>1 else a;T=T@np.array([[1,0,-(a.shape[1]-int(W*MG))/2],[0,1,0],[0,0,1.]]);Mt=np.float32((np.vstack([M,[0,0,1]])@T)[:2]);bb=cv2.warpAffine(a,Mt,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);o=an.get('op',1.);kk=bb[...,3:]*(o/255.);I*=1-kk;I+=bb[...,:3]*(o*an.get('luz',1.))
def atores(I,p,t,q,b=0,so=None):
    c=p.get('cama') or p['cam'];q=p['qa'](t,p) if p.get('qa') else q;i=p['i'];kf=t*meta['fps']-.5
    for j,a in sorted(enumerate(p['at']),key=lambda x:-x[1]['y']):
        if callable(a.get('op')) and a['op'](t)<.01:continue
        if so is not None and j!=so:continue
        G=quadro_entre(i,j,kf)
        if a.get('cinza'):G=G.copy();G[...,:3]=np.clip(G[...,:3].max(-1,keepdims=True)*.35+G[...,3:]*.32,0,255)
        x,y,_,_=json.load(open(f'{dq}/a{i:02d}-{j}.json'));s=1/meta['esc'];M=camada(c,q,c['D']+a['y']);T=np.float32([[s*M[0,0],0,M[0,0]*x*s+M[0,2]],[0,s*M[1,1],M[1,1]*y*s+M[1,2]]]);bb=b[j] if isinstance(b,(list,tuple)) else b;G=borra(G,bb*meta['esc']) if bb>.4 else G;junta(I,G,T,a['op'](t) if callable(a.get('op')) else a.get('op',1.))
def acaba(I,p,t):
    """brilho HDR, contraste, vinheta e grão"""
    x=np.clip(I,0,255)/255.;q=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA);l=q.max(-1,keepdims=True);b=q*np.clip((l-.80)/.2,0,1)**1.5;g=sum(k*cv2.GaussianBlur(b,(0,0),s) for k,s in((.42,3),(.34,10),(.30,30)));x=1-(1-x)*(1-np.clip(cv2.resize(g,(W,H))*p.get('brilho',.85),0,.97));x=x*(1.04+.10*(x-.5))*VIN;x=efeitos.cores(x,p,t) if p.get('cor') else x;return x*255+GR[(int(t*15)*37)%64:][:H,:W]
Y_,X_=np.mgrid[0:H,0:W].astype(np.float32);VIN=(1-.34*np.clip((((X_-W/2)/(W*.75))**2+((Y_-H/2)/(H*.62))**2)-.25,0,1))[...,None];TOPO=(1-.50*np.clip(1-Y_/560,0,1)**.8-.45*np.clip((Y_-1330)/500,0,1))[...,None];GR=(np.random.default_rng(2).normal(size=(H+64,W,1))*1.7).astype(np.float32);cv2.GaussianBlur(GR,(0,0),.6,GR)
def titulo(I,ls,t,t0,y=190,mx=112):
    tam=mx
    while max(larg(s,'h',tam) for s,_ in ls)>960:tam-=4
    for i,(s,c) in enumerate(ls):
        u=(t-t0-.06-.13*i)/.32
        if u<=0:continue
        a=linha(s,'h',tam,AMB if c else PAPEL);k=sai3(u);cola(I,a,30,y+i*tam*1.06+(1-k)*46,min(1,u*2.2))
CORES={'teo':(120,196,255),'caio':(255,176,0),'bento':(111,214,192),'lia':(255,150,170),'nina':(178,160,255),'dora':(255,154,90)};FUNC={'teo':'câmera','caio':'direção','bento':'som','lia':'luz','nina':'edição','dora':'produção'};NOME={'teo':'TÉO','nina':'CLARA'}
def legenda(I,t):
    for f in m['falas']:
        if f['a']-.05<=t<f['a']+f['d']+.12:
            ps=quebra(f['s'],23);n=sum(len(x)+3 for x in ps);a=f['a']
            for x in ps:
                b=a+f['d']*(len(x)+3)/n
                if t<b or x is ps[-1]:
                    tm=62
                    while larg(x,'h',tm)>860:tm-=2
                    A_=linha(x,'h',tm,(255,255,255),4);k=sai3((t-a)/.12);cola(I,A_,(W-A_.shape[1])/2,1500+(1-k)*14,min(1,.3+k));
                    q=f['q'];s=NOME.get(q,q.upper())+('' if reel.startswith('rota-') else f' · {FUNC[q]}');B=linha(s,'mb',32,CORES[q]);cola(I,B,(W-B.shape[1])/2,1450,min(1,(t-f['a']+.05)/.15));return
                a=b
def desenha(t):
    p=next(p for p in LINHA_ if t<p['t1']-1e-6 or p is LINHA_[-1]);I=p['tela'](sys.modules[__name__],p,t) if p.get('tela') else cena3d(p,t);I=acaba(I,p,t);I*=TOPO
    pv=next((q for q in LINHA_ if q['tit']==p['tit'] and q['t1']==p['t0']),None);t0=p['t0']
    while pv:t0=pv['t0'];pv=next((q for q in LINHA_ if q['tit']==p['tit'] and q['t1']==t0),None)
    for o in p.get('ov',[]):getattr(efeitos,o[0])(sys.modules[__name__],I,p,t,t0,*o[1:])
    if p['tit']:titulo(I,p['tit'],t if t0>0 else t+.5,t0,p.get('tit_y',190))
    if p.get('fim'):efeitos.fim(sys.modules[__name__],I,p,t,t0,p['fim'])
    legenda(I,t)
    if t>DUR-.2:I*=max(0,(DUR-t)/.2)
    return np.clip(I,0,255).astype(np.uint8)
if __name__=='__main__':
    if AM:
        os.makedirs(sai,exist_ok=True)
        for t in AM:cv2.imwrite(f'{sai}/{reel}-{t:05.2f}.png',desenha(t)[...,::-1])
    else:
        n=round(DUR*FPS);w,nw=[int(x) for x in sys.argv[4][1:].split('/')];a,b=n*w//nw,n*(w+1)//nw;ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','1','-preset','veryfast','-crf','10','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{sai}.{w}.mp4'],stdin=subprocess.PIPE)
        for k in range(a,b):ff.stdin.write(desenha((k+.5)/FPS).tobytes())
        ff.stdin.close();sys.exit(ff.wait())
