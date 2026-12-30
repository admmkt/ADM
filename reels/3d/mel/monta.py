"""Refaz a personagem do arquivo GLB em alta definição (mesmas formas e cores, juntas fundidas) e prepara os pesos do rig.
uso: monta.py cru.npz saida.npz   (cru.npz sai do cru.py; os dois ficam fora do repositório)"""
import sys,numpy as np;from skimage.measure import marching_cubes
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
d=np.load(sys.argv[1]);v,f=d['v'],d['f'];u,inv=np.unique(v.round(4),axis=0,return_inverse=True);inv=inv.ravel();e=np.r_[f[:,:2],f[:,1:]];n,l=connected_components(coo_matrix((np.ones(len(e)),(inv[e[:,0]],inv[e[:,1]])),shape=(len(u),)*2),directed=False);fl=l[inv[f[:,0]]];J=d['j'];g=d['g'][np.arange(len(v)),d['w'].argmax(1)];COR={a:np.array(b[:3]) for a,b in zip(d['mn'],d['mc'])}
PC=[]
for c in range(n):q=fl==c;i=np.unique(f[q]);a,b=v[i].min(0),v[i].max(0);PC.append((str(d['mn'][d['m'][q][0]]),str(J[g[i[0]]]),(a+b)/2,(b-a)/2))
def pc(m,o,**k):return [(c,r) for a,b,c,r in PC if a==m and b.split('.')[0]==o]
def elip(P,c,r):q=(P-c)/r;k0=np.linalg.norm(q,axis=-1);k1=np.linalg.norm(q/r,axis=-1);return k0*(k0-1)/np.maximum(k1,1e-6)
def caps(P,a,b,ra,rb):a,b=np.array(a,float),np.array(b,float);ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def malha(sdf,lo,hi,h):
    ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)];P=np.stack(np.meshgrid(*ax,indexing='ij'),-1);x=np.concatenate([sdf(p[None]) for p in P]);a,b,_,_=marching_cubes(x,0,spacing=(h,)*3);return (a+np.array(lo)).astype('f4'),b[:,::-1].astype('i4')
OSSOS=['quadril','coluna','peito','pescoco','cabeca']+[a+s for s in'ED' for a in('braco','ante','mao','d0','d1','d2','d3','pol','coxa','canela','pe')];IO={o:i for i,o in enumerate(OSSOS)}
PARTES={}
def poe(nome,vf,w,cor):PARTES[nome]=(vf[0],vf[1],w.astype('f4'),np.broadcast_to(cor,(len(vf[0]),3)).astype('f4'))
def peso(n,**k):w=np.zeros((n,len(OSSOS)));[w.__setitem__((slice(None),IO[a]),b) for a,b in k.items()];return w
# ---- pele do corpo (D = x positivo)
DED=[((1.40,-.075),(1.57,-.108)),((1.42,-.026),(1.61,-.036)),((1.42,.024),(1.595,.036)),((1.40,.072),(1.55,.103))]
def corpo(P):
    X=P.copy();X[...,0]=np.abs(X[...,0]);x=smin(elip(P,(0,0,2.12),np.array([.33,.21,.42])),elip(P,(0,0,1.74),np.array([.30,.2,.22])),.10);x=smin(x,elip(P,(0,0,2.55),np.array([.135,.14,.26])),.07)
    x=smin(x,caps(X,(.18,0,2.37),(.87,0,2.36),.122,.104),.05);x=smin(x,caps(X,(.87,0,2.36),(1.24,0,2.36),.104,.080),.02);m=smin(elip(X,(1.35,-.004,2.36),np.array([.135,.106,.066])),caps(X,(1.22,0,2.36),(1.3,0,2.36),.078,.066),.04)
    for (a,b),(c,e_) in DED:m=smin(m,caps(X,(a,b,2.36),(c,e_,2.352),.0265,.0245),.005)
    m=smin(m,caps(X,(1.30,-.07,2.35),(1.40,-.185,2.338),.035,.029),.03);x=smin(x,m,.02);x=smin(x,elip(P,(0,0,1.56),np.array([.35,.215,.24])),.08);x=smin(x,caps(X,(.2,0,1.46),(.2,0,.78),.152,.128),.05);return smin(x,caps(X,(.2,0,.78),(.2,0,.12),.128,.100),.03)
def pesos(V):
    x,y,z=np.abs(V[:,0]),V[:,1],V[:,2];s=np.where(V[:,0]<0,0,1);W=np.zeros((len(V),len(OSSOS)))
    br=SS(.19,.40,x)*SS(2.06,2.25,z+.35*np.clip(x-.25,0,1));el=SS(.77,.97,x);pu=SS(1.18,1.29,x);de=SS(1.395,1.445,x);X=np.c_[x,V[:,1:]]
    DF=np.stack([caps(X,(p[0],p[1],2.36),(q[0],q[1],2.352),.0265,.0245) for p,q in DED],1);dp=caps(X,(1.30,-.07,2.35),(1.40,-.185,2.338),.035,.029);tp=((X-np.array([1.30,-.07,2.35]))@np.array([.10,-.115,-.012]))/.0234;po=(dp<DF.min(1))*SS(.25,.65,tp)*(x>1.2);de=de*(1-(dp<DF.min(1)))
    pe=1-SS(1.36,1.62,z);jo=1-SS(.67,.89,z);to=1-SS(.17,.25,z);tr=1-np.maximum(br,pe*(x<.6)*(z<1.7));pe=pe*(x<.6)*(z<1.7)
    c1=SS(1.70,1.98,z);c2=SS(2.02,2.26,z);c3=SS(2.44,2.56,z);c4=SS(2.60,2.72,z);W[:,0]=tr*(1-c1);W[:,1]=tr*c1*(1-c2);W[:,2]=tr*c2*(1-c3);W[:,3]=tr*c3*(1-c4);W[:,4]=tr*c4
    for k,l in enumerate('ED'):
        q=s==k;m=br*pu*(1-po);qual=DF.argmin(1)
        for o,w in dict(braco=br*(1-el),ante=br*el*(1-pu),mao=m*(1-de),pol=br*pu*po,coxa=pe*(1-jo),canela=pe*jo*(1-to),pe=pe*jo*to,**{f'd{i}':m*de*(qual==i) for i in range(4)}).items():W[q,IO[o+l]]=w[q]
    return W/np.maximum(W.sum(1,keepdims=True),1e-6)
PELE=COR['Skin'];b=malha(corpo,(-1.7,-.3,-.05),(1.7,.3,2.72),.0085);poe('corpo',b,pesos(b[0]),PELE)
# ---- cabeça, orelhas e nariz; cabelo
def cabeca(P):
    x=elip(P,(0,0,3.05),np.array([.47,.39,.52]))
    for c,r in pc('Skin','head'):
        if abs(c[0])>.3:x=smin(x,elip(P,c,r),.03)
        elif r[0]<.1:x=smin(x,elip(P,c,r),.035)
    return x
b=malha(cabeca,(-.62,-.52,2.48),(.62,.45,3.62),.0115);poe('cabeca',b,peso(len(b[0]),cabeca=1),PELE)
HA=[(c,r,0) for c,r in pc('Hair','head')]+[(c,r,1) for c,r in pc('HairLight','head')]
def cabelo(P):
    x=None
    for c,r,k in HA:q=elip(P,c,r);x=q if x is None else smin(x,q,.022 if r[0]<.2 else .05)
    # franja e pontas com sulcos suaves de mecha
    a=np.arctan2(P[...,0],-(P[...,1]-.05));return x+.007*np.sin(a*26+3*np.sin(P[...,2]*4))*SS(3.62,3.3,P[...,2])
b=malha(cabelo,(-.66,-.46,2.52),(.66,.56,3.78),.0115);D=np.stack([elip(b[0],c,r) for c,r,k in HA],1);cl=np.exp(-np.maximum(D,0)/.02);k=np.array([q[2] for q in HA]);mx=(cl*k).max(1)/(cl.max(1)+1e-6);t=SS(.55,1.0,mx)[:,None]*(np.abs(b[0][:,1:2]+.2)<.2)
poe('cabelo',b,peso(len(b[0]),cabeca=1),COR['Hair']*(1-t)+COR['HairLight']*t)
# ---- roupa
def top(P):return np.maximum(elip(P,(0,-.008,2.16),np.array([.362,.236,.345])),1.872-P[...,2])
b=malha(top,(-.42,-.3,1.84),(.42,.3,2.54),.0115);poe('top',b,pesos(np.c_[np.clip(b[0][:,0],-.19,.19),b[0][:,1:]]),COR['Top'])
def shorts(P):
    X=P.copy();X[...,0]=np.abs(X[...,0]);x=smin(elip(P,(0,0,1.58),np.array([.385,.248,.29])),caps(X,(.205,0,1.45),(.215,0,1.0),.182,.192),.06);x=np.maximum(x,P[...,2]-1.79);x=np.maximum(x,1.13-P[...,2]);return np.maximum(x,-(caps(X,(.205,0,1.3),(.215,0,.9),.158,.166)) if 0 else x)
b=malha(shorts,(-.5,-.34,1.1),(.5,.34,1.84),.0115);z=b[0][:,2];x=np.abs(b[0][:,0]);cs=np.exp(-((z-1.165)/.011)**2)+.8*np.exp(-((np.abs(np.arctan2(b[0][:,1],x-.2)))/.045)**2)*(z<1.6)*(x>.2);cs=np.clip(cs,0,1)[:,None]
poe('shorts',b,pesos(b[0]),COR['Denim']*(1-cs)+COR['DenimSeam']*cs)
def tubo(c,a,b_,r,n=72,m=12,eixo='z'):
    th=np.linspace(0,2*np.pi,n,endpoint=False);ph=np.linspace(0,2*np.pi,m,endpoint=False);T,F_=np.meshgrid(th,ph,indexing='ij');q=np.stack([np.cos(T)*(a+r*.45*np.cos(F_)),np.sin(T)*(b_+r*.45*np.cos(F_)),r*np.sin(F_)],-1).reshape(-1,3)
    if eixo=='x':q=q[:,[2,1,0]]
    i=np.arange(n*m).reshape(n,m);A=i;B=np.roll(i,-1,0);C=np.roll(B,-1,1);D_=np.roll(i,-1,1);f=np.r_[np.stack([A,B,C],-1).reshape(-1,3),np.stack([A,C,D_],-1).reshape(-1,3)];return (q+np.array(c)).astype('f4'),(f if eixo=='z' else f[:,::-1]).astype('i4')
def bola(c,r,h=.012):
    r=np.array(r,float);h=min(h,r.min()/4);return malha(lambda P:elip(P,np.array(c),r),np.array(c)-r-2*h,np.array(c)+r+2*h,h)
b=tubo((0,0,1.765),.352,.232,.04);poe('cinto',b,pesos(b[0]),COR['Dark']);b=bola((0,-.268,1.765),(.066,.022,.045),.006);poe('fivela',b,peso(len(b[0]),quadril=1),COR['Metal'])
b=tubo((1.2,0,2.36),.089,.089,.03,eixo='x');poe('pulseira',b,peso(len(b[0]),anteD=1),COR['Dark']);b=bola((1.2,-.02,2.448),(.062,.062,.02),.005);poe('relogio',b,peso(len(b[0]),anteD=1),COR['Metal'])
for k,l in((-1,'E'),(1,'D')):
    te=lambda P:np.maximum(smin(elip(P,np.array([.2*k,-.13,.10]),np.array([.172,.285,.115])),elip(P,np.array([.2*k,.03,.13]),np.array([.15,.16,.13])),.05),.004-P[...,2])
    b=malha(te,(.2*k-.22,-.46,-.02),(.2*k+.22,.24,.3),.010);z,y=b[0][:,2],b[0][:,1];t=(SS(.128,.140,z)*(1-SS(.205,.22,z+0*y))*(y>-.33)*(y<-.09))[:,None];s_=(1-SS(.030,.036,z))[:,None];c=COR['Sneaker']*(1-t)+COR['ShoeGreen']*t;c=c*(1-s_)+COR['EyeWhite']*.92*s_;poe('tenis'+l,b,peso(len(b[0]),**{'pe'+l:1}),c)
    b=malha(lambda P:np.maximum(caps(P,(.2*k,0,.12),(.2*k,0,.4),.118,.114),np.maximum(P[...,2]-.31,.1-P[...,2])),(.2*k-.16,-.16,.08),(.2*k+.16,.16,.34),.010);poe('meia'+l,b,peso(len(b[0]),**{'pe'+l:.6,'canela'+l:.4}),COR['EyeWhite']);
    for n_,m_,h_ in(('branco','EyeWhite',.008),('iris','Iris',.006),('pupila','Pupil',.005)):
        c,r=[q for q in pc(m_,'eye') if q[0][0]*k>0 and (m_!='EyeWhite' or q[1][0]>.1)][0];b=bola(c,r,h_);poe(n_+l,b,peso(len(b[0]),cabeca=1),COR[m_])
    c,r=[q for q in pc('EyeWhite','eye') if q[0][0]*k>0 and q[1][0]<.1][0];b=bola(c,r,.003);poe('brilho'+l,b,peso(len(b[0]),cabeca=1),(1,1,1))
    c,r=[q for q in pc('Hair','brow') if q[0][0]*k>0][0];b=malha(lambda P:caps(P,(c[0]-.105,c[1]-.012,c[2]),(c[0]+.105,c[1]-.012,c[2]),.029,.029),c-np.array([.16,.06,.05]),c+np.array([.16,.06,.05]),.007);poe('sobr'+l,b,peso(len(b[0]),cabeca=1),COR['Hair']*.68)
out={'partes':list(PARTES),'ossos':OSSOS,'boca':COR['Mouth'],'pele':PELE}
for k,(a,b,w,c) in PARTES.items():
    i=np.argsort(-w,1)[:,:4];q=np.take_along_axis(w,i,1);q/=q.sum(1,keepdims=True);out.update({k+'_v':a,k+'_f':b,k+'_i':i.astype('i2'),k+'_w':q,k+'_c':c});print(k,len(a),a.min(0).round(2),a.max(0).round(2))
np.savez(sys.argv[2],**out)
