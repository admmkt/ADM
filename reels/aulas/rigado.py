"""Filma os atores com o rig (a arte de frente, com ossos) na mesma câmera e nas mesmas luzes do cenário 3D.
uso: rigado.py reel pasta_dos_quadros [planos, ex. 0,3] [quadros do plano, ex. 0,20]. Precisa das placas já filmadas por aula.py."""
import sys,os,json,math;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_,H_+'/../3d/rig']
import numpy as np,cv2;cv2.setNumThreads(1);from multiprocessing import get_context;from filmes import filme;from atuacao import pista,liga;import rig;from rig import boneco,carrega,SS
import types,re
# cenarios.py importa o Blender; aqui só interessam a lista de luzes e o ambiente
_s=open(H_+'/cenarios.py').read();_n=dict(math=math,np=np);exec(_s[_s.index('AMBIENTE='):].split('\n')[0],_n);exec(re.search(r'^TINTA=.*?(?=^\S)',_s[_s.index('TINTA='):]+'\nx',re.S|re.M)[0],_n);exec(re.search(r'^def rig\(.*?(?=^# -)',_s,re.S|re.M)[0],_n)
W0,H0,MARG,ESC,FPS=1080,1920,1.22,.8,30
lin=lambda c:np.where(c<=.04045,c/12.92,((np.maximum(c,.04045)+.055)/1.055)**2.4)
srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,.0031308)**(1/2.4)-.055)
hexa=lambda c:lin(np.array([int(c[i:i+2],16)/255 for i in(5,3,1)])) if isinstance(c,str) else lin(np.array(c[:3][::-1],float))
GANHO=1.;AMBI=np.array([.12,.115,.12])
def projeta(c):
    a=math.atan2(c['z']-c['alt'],c['D']);R=math.hypot(c['D'],c['z']-c['alt']);f=W0*R/c['W']
    def g(x,y,z):d=(y+c['D'])*math.cos(a)+(z-c['alt'])*math.sin(a);v=-(y+c['D'])*math.sin(a)+(z-c['alt'])*math.cos(a);return (W0*MARG/2+(x-c['x'])*f/d)*ESC,(H0*MARG/2-v*f/d)*ESC,f/d*ESC
    return g
def nariz(C,n,E,raioq,b):
    """rosto muito perto da lente: o centro cresce e as bordas somem (o mesmo desenho do relevo 3D antigo)"""
    h,w=C.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(np.float32);u=100*E;dx,dy=(X-n[0])/u,(Y-n[1])/u;peso=1-rig.SS(raioq,raioq+.55,dy);F=lambda r:1+b*peso*(.85*np.exp(-(r/.50)**2)+.12*np.exp(-(r/1.3)**2)-.17*(1-np.exp(-(r/1.35)**4)));r=np.hypot(dx,dy*.9);q=r.copy()
    for _ in range(14):q=.5*q+.5*r/F(q)
    f=F(q);return cv2.remap(C,(n[0]+dx/f*u).astype(np.float32),(n[1]+dy/f*u).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def volume(A,E,raio,L,rosto=None):
    """normais de uma camada: contorno arredondado, volume largo e o relevo fino da própria pintura"""
    h,w=A.shape;a=cv2.resize(A,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);l=cv2.resize(L,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);e=E/2;d=cv2.distanceTransform(np.pad((a>.5).astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1];r=raio*e;z=np.sqrt(np.clip(1-(1-np.clip(d/r,0,1))**2,0,1))*r*.8;z=cv2.GaussianBlur(z,(0,0),max(.8,2.2*e));z+=cv2.GaussianBlur(a,(0,0),26*e)*30*e;f=cv2.GaussianBlur(l,(0,0),max(.6,1.1*e))-cv2.GaussianBlur(l,(0,0),7*e);z+=f*5*e*cv2.erode((a>.95).astype(np.float32),np.ones((5,5)))
    if rosto: # relevo do rosto para as luzes dramáticas: nariz, órbitas, sobrancelha, maçãs e queixo
        (nx,ny),(ex,ey),qy=rosto;Y,X=np.mgrid[0:z.shape[0],0:z.shape[1]].astype(np.float32);X=(X/e*1.-nx/e)/1.;Y=(Y/e-ny/e)/1.;G=lambda x,y,a,b,p=2:np.exp(-(np.abs(X-x)/a)**p-(np.abs(Y-y)/b)**p)
        z+=e*(9*G(0,2,10,10)+5*G(0,-13,7,18)-8*(G(-ex,ey,15,12)+G(ex,ey,15,12))+5*(G(-ex,ey-21,20,8)+G(ex,ey-21,20,8))+4*(G(-32,10,20,18)+G(32,10,20,18))+5*G(0,qy-10,22,14))
    gx,gy=cv2.Sobel(z,cv2.CV_32F,1,0,scale=.125),cv2.Sobel(z,cv2.CV_32F,0,1,scale=.125);n=np.dstack([-gx,-np.ones_like(z),gy]);n/=np.linalg.norm(n,axis=-1,keepdims=True);return cv2.resize(n,(w,h),interpolation=cv2.INTER_LINEAR)
def ilumina(C,E,raio,base,esc,luzes,amb,emi=.035,viz=0.,rosto=None):
    """viz: camada vizinha perto do ombro, para a manga emendar no corpo sem degrau. C: camada BGRA pré-multiplicada; base: função pixel -> ponto do mundo"""
    A=C[...,3]/255
    if A.max()<.02:return C
    ys,xs=np.nonzero(A>.004);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;K=C[y0:y1,x0:x1];a=A[y0:y1,x0:x1];cor=K[...,:3]/255/np.maximum(a,.004)[...,None];vz=np.zeros_like(A)+viz;topo=lambda p,al:float(np.clip(((p[2]-al[2])/math.dist(p,al)-.7)/.25,0,1));km=max([topo(l[0],l[1]) for l in luzes]) if rosto else 0;vol=lambda ro:volume(np.maximum(a,vz[y0:y1,x0:x1]),E,raio,cor.mean(-1)*a,ro and ((( rosto[0][0]-x0)/2,(rosto[0][1]-y0)/2),*rosto[1:]));N=vol(rosto) if km<1 else 0;N=N+(vol(None)-N)*km if km else N;X,Z,y=base(np.arange(x0,x1)[None]+.5,np.arange(y0,y1)[:,None]+.5);S=np.zeros((*a.shape,3),np.float32)+amb*AMBI*(.85+.3*N[...,2:]+.0)*3
    if rosto: # luz de cima: a sobrancelha tapa os olhos
        (nx,ny),(ex,ey),qy=rosto;Yo,Xo=np.mgrid[y0:y1,x0:x1].astype(np.float32);Xo=(Xo-nx)/E;Yo=(Yo-ny)/E;oc=1-.93*np.clip(sum(np.exp(-(np.abs(Xo-k*ex)/33)**3-(np.abs(Yo-ey-3)/27)**3) for k in(-1,1)),0,1);cara=np.exp(-(Xo/74)**6-(np.abs(Yo+4)/(qy+10))**6)*(.62-.30*np.clip((Yo+20)/(qy+20),0,1))
    for p,al,e,s,c in luzes:
        kt=topo(p,al) if rosto else 0;p=np.array(p,float);v=np.array(al,float)-p;v/=np.linalg.norm(v);lx,ly,lz=p[0]-X,p[1]-y-.0,p[2]-Z;d=np.sqrt(lx*lx+ly*ly+lz*lz);w=min(.5,max(.34+.16*kt if rosto else 0,s/2/float(d.mean())));cs=(N[...,0]*lx+N[...,1]*ly+N[...,2]*lz)/d;cs=np.clip((cs+w)/(1+w),0,1)**(1+w);cs=cs+((cs*(1-np.minimum(1,cara*4))+cara*np.minimum(1,cara*4))*oc-cs)*kt if kt else cs;cl=np.clip(-(lx*v[0]+ly*v[1]+lz*v[2])/d,0,1);S+=(e*GANHO/(np.pi**2)*cs*cl/(d*d))[...,None]*hexa(c)
    if km:oc=1-(1-oc)*km;S=S*(.38+.62*oc)[...,None];emi=emi*oc[...,None]
    o=lin(np.clip(cor,0,1))*(S+emi);R=np.zeros_like(C);R[y0:y1,x0:x1,:3]=srgb(np.clip(o,0,1))*255*a[...,None];R[...,3]=C[...,3];return R
def quadro(p,j,a,pose,t,ret,m):
    c=p.get('cama') or p['cam'];c=p['camt'](t,p) if p.get('camt') else c;q=a['q'];g=projeta(c);esc=a['escala'];e=rig.EIXO_X[q]*esc+pose.get('dx',0);fx,fy,k=g(a['x']+e,a['y'],0);_,ty,_=g(a['x']+e,a['y'],8.);ky=(fy-ty)/8;E=k/100*esc;x0,y0,w,h=ret;pz=pose.get('z',0)*k
    H=None;w_,h_=w,h;roda=lambda **z:boneco(q,pose,E=E,roupa=a.get('roupa'),sumir=bool(a.get('sumir')),**z)
    if abs(c['z']-c['alt'])>.1: # câmera inclinada: desenha de frente e projeta o plano do ator na lente
        k=max(g(a['x']+e,a['y'],0)[2],g(a['x']+e,a['y'],10.)[2]);E=k/100*esc;w,h=int(9.4*k*esc),int(11.8*k*esc);ox,oy=w/2,h-.35*k*esc;L,om,nz=roda(tam=(w,h),orig=(ox,oy));base=lambda X,Y:((X-ox)/k+a['x']+e,(oy-Y)/k,a['y']);cs=[(0,0),(w,0),(w,h),(0,h)];H=cv2.getPerspectiveTransform(np.float32(cs),np.float32([[v-s for v,s in zip(g(a['x']+e+(X-ox)/k,a['y'],(oy-Y)/k)[:2],(x0,y0))] for X,Y in cs]))
    else:L,om,nz=roda(tam=(w,h),orig=(fx-x0,fy-y0-pz));base=lambda X,Y:((X+x0-fx)/k+a['x']+e,(fy-y0-Y)/k,a['y'])
    z=dict(cab=(0,0,0),incl=0);a['fn'](a,z,t,p) if a.get('fn') and not a.get('anda') else 0;bo=z.get('bojo',0)
    if bo>.01:L[0]=nariz(L[0],nz,E,(rig.ROSTO[q][2]-(rig.ROSTO[q][0][1]*.42+rig.ROSTO[q][1][2]*.58))/100,bo)
    nl=a['rig'];lz=_n['rig'](nl,a,t,p,sum(f['a']<=t for f in m['falas']));am=_n['AMBIENTE'].get(nl,.42) if isinstance(nl,str) else a.get('amb',.42);emi=a.get('emi',.035 if nl=='aula' else .006)
    ro=rig.ROSTO[q];ny_=ro[0][1]*.42+ro[1][2]*.58;drama=(nz,(ro[0][0],ro[0][1]-ny_),ro[2]-ny_) if nl in('frente','lado','baixo','cima','orbita','lanterna','lanterna_baixo') else None
    D=None;Y_,X_=np.mgrid[0:h,0:w].astype(np.float32);dis=[np.clip((78*E-np.hypot(X_-u,Y_-v))/(34*E),0,1) for u,v in om];dis=[d*d*(3-2*d) for d in dis];al=[C[...,3]/255 for C in L];viz=[np.maximum(al[1]*dis[0],al[2]*dis[1]),al[0]*dis[0],al[0]*dis[1]]
    for i,C in enumerate(L):
        R=ilumina(C,E,34 if i else 58,base,esc,lz,am,emi,viz[i],drama if not i else None)
        if D is None:D=R;continue
        s=cv2.GaussianBlur(C[...,3],(0,0),9*E);s=cv2.warpAffine(s,np.float32([[1,0,3*E],[0,1,9*E]]),(w,h))/255;D[...,:3]*=1-.42*(s*(1-dis[i-1]))[...,None];D=R+D*(1-R[...,3:]/255)   # o braço faz sombra no corpo
    if a.get('solta'): # sem ator na placa: a sombra do contato é desenhada aqui e abre quando ela sai do chão
        Y_,X_=np.mgrid[0:h,0:w].astype(np.float32);zz=pose.get('z',0);r=(1.55+.22*zz)*k;s=.62*max(.25,1-zz*.3)*np.exp(-(((X_-fx+x0)/r)**2+((Y_-fy+y0-.05*k)/(r*.13))**2)**1.2);D=np.dstack([D[...,:3],D[...,3]+s*255*(1-D[...,3]/255)])
    if H is not None:D=cv2.warpPerspective(D,H,(w_,h_),flags=cv2.INTER_AREA)
    b=np.dstack([D[...,:3]/np.maximum(D[...,3:]/255,.004),D[...,3]]);return b.clip(0,255).round().astype(np.uint8)
def caixa(p,a):
    if a.get('livre') or p.get('camt') or abs(p['cam']['z']-p['cam']['alt'])>.1:return 0,0,int(W0*MARG*ESC),int(H0*MARG*ESC)
    fx,fy,k=projeta(p.get('cama') or p['cam'])(a['x']+rig.EIXO_X[a['q']]*a['escala'],a['y'],0);k*=a['escala'];r=(4.6 if a['q'] in('bento','dora') else 3.9)*k;W,H=int(W0*MARG*ESC),int(H0*MARG*ESC);r=max(r,a.get('largo',0)*k);x0,x1=int(max(0,fx-r)),int(min(W,fx+r));y0,y1=int(max(0,fy-a.get('alto',11.4)*k)),int(min(H,fy+.35*k));return x0,y0,x1-x0,y1-y0
def lote(z):
    reel,sai,i,j,ks=z;cv2.setNumThreads(1);pl,m=filme(reel);liga(pl);p=pl[i];a=p['at'][j];P=pista(a,p,m,FPS) if not a.get('pose') else [a['pose']((round(p['t0']*FPS)+k+.5)/FPS) for k in range(round(p['t1']*FPS)-round(p['t0']*FPS))];k0=round(p['t0']*FPS);ret=caixa(p,a)
    for k in ks:
        f=f'{sai}/a{i:02d}-{j}-{k0+k:05d}.png'
        if not os.path.exists(f):cv2.imwrite(f+'.tmp.png',quadro(p,j,a,P[k],(k0+k+.5)/FPS,ret,m),[cv2.IMWRITE_PNG_COMPRESSION,2]);os.replace(f+'.tmp.png',f)
if __name__=='__main__':
    reel,sai=sys.argv[1:3];SO=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 and sys.argv[3] else None;UM=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None;pl,m=filme(reel);liga(pl);J=[]
    json.dump(dict(marg=MARG,esc=ESC,fps=FPS),open(sai+'/meta-atores.json','w'))
    for p in pl:
        if (SO and p['i'] not in SO) or p.get('tela'):continue
        n=round(p['t1']*FPS)-round(p['t0']*FPS)
        for j,a in enumerate(p['at']):
            json.dump(caixa(p,a),open(f'{sai}/a{p["i"]:02d}-{j}.json','w'));ks=[k for k in (UM or range(n)) if k<n];J+=[(reel,sai,p['i'],j,ks[c:c+15]) for c in range(0,len(ks),15)]
    with get_context("spawn").Pool(4) as o:
        for x in o.imap_unordered(lote,J):pass
