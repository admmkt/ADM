"""Cabeça do personagem: rosto, olhos, sobrancelhas e cabelo em mechas. y cima, z frente, x = esquerda do personagem."""
import numpy as np, bpy
from escultura import *
M_={}
def mat(nome,cor=None,attr=False,**k):
    if nome in M_:return M_[nome]
    m=bpy.data.materials.new(nome);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF']
    if cor is not None:b.inputs['Base Color'].default_value=(*lin(cor),1)
    if attr:a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='cor';t.links.new(a.outputs[0],b.inputs['Base Color'])
    for q,v in k.items():b.inputs[q].default_value=v
    M_[nome]=m;return m
def lin(c):
    c=np.array([int(c[i:i+2],16)/255 for i in(1,3,5)]) if isinstance(c,str) else np.array(c);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def pele():return mat('pele',attr=True,Roughness=.46,**{'Subsurface Weight':.35,'Subsurface Radius':(1,.32,.16),'Subsurface Scale':.10,'Specular IOR Level':.42,'Sheen Weight':.12,'Sheen Roughness':.4})
def mat_cabelo(nome,cor):
    if nome in M_:return M_[nome]
    m=bpy.data.materials.new(nome);m.use_nodes=True;t=m.node_tree;h=t.nodes.new('ShaderNodeBsdfHairPrincipled');h.parametrization='COLOR';h.inputs['Color'].default_value=(*lin(cor),1);h.inputs['Roughness'].default_value=.34;h.inputs['Radial Roughness'].default_value=.45;h.inputs['Coat'].default_value=.12
    i=t.nodes.new('ShaderNodeHairInfo');x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';c=lin(cor);x.inputs[6].default_value=(*(c*.62),1);x.inputs[7].default_value=(*(c*1.6),1);t.links.new(i.outputs['Random'],x.inputs[0]);t.links.new(x.outputs[2],h.inputs['Color']);t.links.new(h.outputs[0],t.nodes['Material Output'].inputs[0]);M_[nome]=m;return m
P0=dict(sexo='m',gordo=0,olho=.30,ow=.225,hu=.175,hl=.135,ox=.345,oy=.02,queixo=0,mand=1,orelha=1,pesc=.29,pele='#d6885b',rubor='#c2432a',labio='#b9543f',iris='#5a2c12',cab='#2a170d',riso=1)
TIPO={'m':P0,'f':{**P0,'sexo':'f','olho':.325,'ow':.25,'hu':.20,'hl':.15,'ox':.355,'oy':-.01,'queixo':.07,'mand':.92,'orelha':.8,'pesc':.215,'labio':'#c2503f'}}
CRANIO=((0,.30,-.10),(.835,.86,.90))
def rosto(q):
    g=q['gordo'];ox,oy,ro=q['ox'],q['oy'],q['olho'];dirz=.16           # olhos abrem levemente para fora
    zc=.525;Ro=rot(y=dirz);ce=V(ox,oy,zc)
    base=lambda P:un(un(elip(P,*CRANIO),elip(P,(0,-.26+g*-.04,.13),(.745*q['mand']+.15*g,.64+.05*g,.71+.05*g)),.30),elip(P,(0,-.80+q['queixo'],.40),(.26*q['mand']+.20*g,.17+.03*g,.20)),.42)
    def f0(P):
        A=P.copy();A[...,0]=np.abs(A[...,0]);d=base(P)
        d=un(d,elip(A,(.43+.07*g,-.32,.57),(.27+.08*g,.24+.05*g,.20+.04*g)),.40)                       # bochecha
        if g:d=un(d,elip(P,(0,-.88,.06),(.56+.1*g,.24,.50)),.42)
        d=sub(d,elip(A,(ox,oy,.93),(.25,.17,.13)),.20)                                  # órbita
        d=un(d,norm(A-ce)-(ro+.026),.13)                                                   # volume das pálpebras
        k=1 if q['sexo']=='m' else .84
        d=un(d,caps(P,(0,-.02,.80),(0,-.20,.945),.040*k,.070*k),.17);d=un(d,elip(P,(0,-.235,.985),(.112*k,.092*k,.112*k)),.07);d=un(d,elip(A,(.095*k,-.262,.91),(.056*k,.048*k,.070*k)),.06)
        d=sub(d,elip(A,(.052*k,-.318,.955),(.030*k,.020*k,.035*k)),.025)
        return d
    # boca: curva do sorriso pousada no rosto
    w=(.315 if q['sexo']=='m' else .265)*(1+.12*g);X=np.linspace(-w,w,25);Y=-.575+q['queixo']*.45+q['riso']*.105*(np.abs(X)/w)**1.9;L=pousa(f0,np.c_[X,Y,np.zeros(25)],(0,0,1));u=np.abs(X)/w
    Lb=[tuple(p) for p in L];cheio=.72 if q['sexo']=='f' else .34
    def orelha(P):
        A=P.copy();A[...,0]=np.abs(A[...,0]);e=q['orelha'];R=rot(y=-.50,z=-.16);c=V(.80+.11*e,-.07,-.12);Q=(A-c)@R
        d=norm(Q/V(.075*e,.245*e,.165*e))-1;d=d*.075*e;h=norm(np.stack([Q[...,0]/(.09*e),(Q[...,1]-.02)/(.165*e),(Q[...,2]-.02*e)/(.095*e)],-1))-1
        cav=np.maximum(h*.07*e,.0-Q[...,0]+.005);d=sub(d,cav,.05);return un(d,elip(A,(.80,-.10,-.08),(.12,.15,.09)),.07)
    def f(P):
        A=P.copy();A[...,0]=np.abs(A[...,0]);d=f0(P);near=(np.abs(P[...,1]+.55)<.25)&(P[...,2]>.4)
        if near.any():
            p=P[near];x=d[near];a=p.copy();a[...,0]=np.abs(a[...,0]);x=sub(x,fio(p,Lb,[.010*(1-.35*t**3) for t in u]),.030)
            if cheio>.5:x=un(x,elip(p,(0,Lb[12][1]-.050,Lb[12][2]-.045),(.15,.040,.062)),.05)
            x=sub(x,norm(a-V(*Lb[-1]))-.004,.05);d=d.copy();d[near]=x
        d=un(d,orelha(P),.05)
        # abertura das pálpebras
        Q=(A-ce)@Ro;U=Q[...,0]/q['ow'];ar=np.clip(1-np.abs(U)**2.3,0,1);incl=.018*U;up=q['hu']*ar**.72+incl;lo=-q['hl']*ar**.85+incl
        corte=np.maximum(np.maximum((Q[...,1]-up)*.8,(lo-Q[...,1])*.8),np.maximum((np.abs(U)-1)*q['ow']*.8,-Q[...,2]));d=sub(d,corte,.012)
        r=q['pesc']+.16*g;pe=un(caps(P,(0,-.45,-.20),(0,-1.60,-.26),r*1.03,r),elip(P,(0,-1.72,-.30),(.62+.3*g,.20,.30+.1*g)),.45);return un(d,pe,.13)
    f.base=base;f.f0=f0;f.olho=(ce,Ro);f.boca=(L,u,w);return f
def cor_pele(v,q,f,couro=None):
    c=np.tile(lin(q['pele']),(len(v),1));A=v.copy();A[:,0]=np.abs(A[:,0]);R=lin(q['rubor'])
    g=lambda p,s,k:k*np.exp(-(((A-V(*p))/V(*s))**2).sum(1))
    m=np.clip(g((.47,-.30,.62),(.20,.15,.4),.50)+g((0,-.24,1.0),(.13,.12,.14),.42)+g((.92,-.05,-.1),(.13,.26,.3),.60)+g((q['ox'],q['oy'],.85),(.28,.22,.3),.16)+g((0,-.86,.6),(.2,.12,.3),.14),0,.75)[:,None];c=c*(1-m)+R*m
    L,u,w=f.boca;d2=np.min(norm(v[:,None]-L[None]),1);d=np.min(norm(v[:,None]-(L-V(0,.012,0))[None]),1);s=(.050 if q['sexo']=='f' else .030);m=(np.clip(1.35-d/s,0,1)*np.clip((1-np.abs(v[:,0])/w)*5,0,1)*(.72 if q['sexo']=='f' else .42))[:,None];c=c*(1-m)+lin(q['labio'])*m
    m=(np.clip(1.25-d2/.0135,0,1)*.80)[:,None];c=c*(1-m)+lin('#4a1610')*m
    if couro is not None:m=np.clip(couro(v),0,1)[:,None];c=c*(1-m)+lin(q['cab'])*.35*m
    return c
def olhos(q,f,pai,olhar=(0,0)):
    olhar=(olhar[0],-olhar[1])
    ce,Ro=f.olho;r=q['olho'];n=96;th=np.linspace(0,np.pi,n);ph=np.linspace(0,2*np.pi,n,endpoint=False);T,Pp=np.meshgrid(th,ph,indexing='ij');v=np.stack([np.sin(T)*np.cos(Pp),np.sin(T)*np.sin(Pp),np.cos(T)],-1).reshape(-1,3);F=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(n-1) for j in range(n)]
    ai=.535 if q['sexo']=='m' else .55;a=T.reshape(-1);y=np.sin(Pp).reshape(-1);bra=lin('#f3ebe4');ir=lin(q['iris']);cl=lambda x:np.clip(x,0,1)[:,None]
    ray=1+.18*np.sin(Pp.reshape(-1)*23)*np.sin(Pp.reshape(-1)*9);cc=ir*(.30+.62*np.clip(a/ai,0,1)**2*(1-.6*y))[:,None]*ray[:,None]+lin('#a85a22')*(np.clip(-y,0,1)*np.exp(-((a/ai-.68)/.2)**2)*.30)[:,None]
    c=bra*(1-cl((ai+.025-a)/.05))+cc*cl((ai+.025-a)/.05);k=cl(1-np.abs(a-ai)/.055)*.85;c=c*(1-k)+lin('#1c0c06')*k;k=cl((.30-a)/.035);c=c*(1-k)+.001*k
    m=mat('olho',attr=True,Roughness=.5,**{'Specular IOR Level':.08});br=mat('brilho',cor='#ffffff',**{'Emission Color':(1,1,1,1),'Emission Strength':1.4});ci=mat('cilio',cor='#160b08',Roughness=.5)
    for s in(1,-1):
        R=rot(y=s*.05+olhar[0],x=-olhar[1]);cs=ce*V(s,1,1);objeto('olho',v@R.T*r+cs,F,m,c,0,pai)
        d=rot(y=s*.05+olhar[0]-.20,x=-olhar[1]-.24)@V(0,0,1);p=cs+d*r*1.004;w=v*V(.034,.040,.010);objeto('brilho',w@rot(y=-.2,x=-.24).T+p,F,br,None,0,pai)
        # linha dos cílios na borda de cima
        U=np.linspace(-1.0,1.0,40);ar=np.clip(1-np.abs(U)**2.3,0,1);X=U*q['ow'];Yy=q['hu']*ar**.72+.018*U;fem=q['sexo']=='f'
        if fem:U=np.r_[U,1.10,1.20,1.30];X=np.r_[X,q['ow']*1.08,q['ow']*1.17,q['ow']*1.27];Yy=np.r_[Yy,.045,.075,.108]
        rr=r+.030;Z=np.sqrt(np.maximum(rr**2-X**2-Yy**2,.0));Q=np.stack([X,Yy,Z],-1)@Ro.T;Q=Q*V(s,1,1)+cs;esp=(.0215 if fem else .0145)*np.clip(1.25-np.abs(U-.25)**2*.75,.12,1)
        if fem:esp[-3:]=[.014,.009,.002]
        tubo('cilios',Q,esp,ci,10,None,pai)
        U=np.linspace(-.1,.97,20);ar=np.clip(1-np.abs(U)**2.3,0,1);X=U*q['ow'];Yy=-q['hl']*ar**.85+.018*U;Z=np.sqrt(np.maximum(rr**2-X**2-Yy**2,0));Q=np.stack([X,Yy,Z],-1)@Ro.T*V(s,1,1)+cs;tubo('cilios2',Q,np.linspace(.001,.0065,20),ci,8,None,pai)
def sobrancelhas(q,f,pai,alto=0,rng=None):
    rng=rng or np.random.default_rng(5);fem=q['sexo']=='f';m=mat_cabelo('sobr',q['cab'])
    for s in(1,-1):
        n=1500;t=rng.uniform(0,1,n)**.92;esp=(.050 if fem else .066)*np.clip(np.minimum(1,.72+t*1.2)*(1-np.clip(t-.45,0,1)**1.6*1.9),.08,1);v=rng.uniform(-1,1,n)
        cx=lambda t:.135+.46*t;cy=lambda t:.425+alto+.045*np.sin(np.clip(t,0,1.2)*2.4)-.15*np.clip(t-.55,0,1)**1.4*1.6-(0 if fem else .012);P=np.stack([cx(t),cy(t)+v*esp,0*t],-1)
        k=8;fs=[];e=np.linspace(0,1,k);dt=rng.uniform(.10,.2,n)
        pts=np.stack([np.stack([cx(t+dt*a),cy(t+dt*a)+v*esp*(1-.35*a)+.035*a*(1-t)*(1-a*.6),0*t],-1) for a in e],1);flat=pousa(f.f0,pts.reshape(-1,3)*V(s,1,1),(0,0,1));N=grad(f.f0,flat);N/=norm(N)[:,None]
        alt=(rng.uniform(.004,.040,n)[:,None]*np.sin(np.clip(e*1.2+.35,0,np.pi))*(1-.5*np.abs(v))[:,None]).reshape(-1);G=(flat+N*alt[:,None]).reshape(n,k,3);cachos('sobrancelha',list(G),[np.interp(e,[0,.6,1],[.0058,.0052,.0015])]*n,m,pai)
# ---------- cabelo ----------
def raizes(n,rng,regiao):
    c,r=V(*CRANIO[0]),V(*CRANIO[1]);o=[]
    i=0;N=6000;k=np.arange(N)+.5;ph=np.arccos(1-2*k/N);th=np.pi*(1+5**.5)*k;d=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],-1);p=c+d*r;p=p[regiao(p)];ord=[int(rng.integers(len(p)))];D=norm(p-p[ord[0]])
    for _ in range(min(n,len(p))-1):j=int(D.argmax());ord.append(j);D=np.minimum(D,norm(p-p[j]))
    p=p[ord];nn=(p-c)/r**2;return p,nn/norm(nn)[:,None]
def mecha(p,n,est,rng,f,passos=22):
    """caminho de uma mecha: sai da raiz, segue o campo do penteado e não entra na cabeça"""
    L=est['comp'];h=L/passos;d=est['ini']/np.linalg.norm(est['ini']);x=p-n*.03;cam=est['camada'];o=[x.copy()]
    for i in range(passos):
        t=i/passos;d=d+est['campo'](x,t)*h*est.get('forca',5.)+V(0,-est['grav']*h,0);d/=np.linalg.norm(d);x=x+d*h
        s=float(f(x[None])[0]);alvo=cam*min(1,t*3.5+.15)
        if s<alvo:
            g=grad(f,x[None])[0];g/=np.linalg.norm(g);x=x+g*(alvo-s);k=d@g
            if k<0:d=d-g*k*1.0;d/=np.linalg.norm(d)
        o.append(x.copy())
    o=np.array(o)
    if est.get('cacho'):
        a,vz,fase=est['cacho'];T=np.gradient(o,axis=0);T/=norm(T)[:,None];up=np.cross(T,V(.3,1,.2));up/=norm(up)[:,None]+1e-9;w=np.cross(T,up);t=np.linspace(0,1,len(o));am=a*np.clip(t*2.2,0,1);A=fase+t*vz*2*np.pi;o=o+(up*np.cos(A)[:,None]+w*np.sin(A)[:,None])*am[:,None]
    return o
def fios_da_mecha(o,R,nf,rng,esp=.0042,m=26,ponta=.10,solto=.10,chato=.62):
    from scipy.interpolate import CubicSpline
    s=np.r_[0,np.cumsum(norm(np.diff(o,axis=0)))];t=np.linspace(0,1,m);C=CubicSpline(s/s[-1],o)(t);T=np.gradient(C,axis=0);T/=norm(T)[:,None];u=np.cross(T[0],V(.21,.4,.9));u/=np.linalg.norm(u);U=[]
    for i in range(m):u=u-T[i]*(u@T[i]);u/=np.linalg.norm(u);U.append(u)
    U=np.array(U);W=np.cross(T,U);perf=np.interp(t,[0,.18,.55,.85,1],[.75,1,.92,.50,ponta]);a=rng.uniform(0,2*np.pi,nf);r=np.sqrt(rng.uniform(.02,1,nf));des=1+rng.normal(0,solto,(nf,1))*t**1.5;fim=rng.uniform(.86,1,nf)
    X=(np.cos(a)*r)[:,None]*perf*R*des;Y=(np.sin(a)*r)[:,None]*perf*R*chato*des;G=C[None]+X[...,None]*U[None]+Y[...,None]*W[None];out=[];
    for i in range(nf):k=max(6,int(m*fim[i]));out.append(G[i,:k])
    return out,[np.interp(np.linspace(0,1,len(g)),[0,.6,1],[esp,esp*.9,esp*.25]) for g in out]
def linha_cabelo(P,q):
    """altura da linha do cabelo conforme o ângulo em volta da cabeça (0 = frente)"""
    a=np.abs(np.arctan2(P[...,0],P[...,2]+.10));return np.interp(a,[0,.45,.80,1.05,1.30,1.62,2.0,2.5,3.2],[.80,.76,.62,.34,.02,.10,-.25,-.42,-.48])
def cabelo(q,f,estilo,pai,seed=3,dens=1.):
    rng=np.random.default_rng(seed);reg=lambda p:p[...,1]>linha_cabelo(p,q)+.015;P,N=raizes(ESTILO[estilo].n,rng,reg);fs=[];rs=[];corpo=lambda x:f.base(x)
    for p,n in zip(P,N):
        for e in ESTILO[estilo](p,n,rng):
            o=mecha(e.get('raiz',p),n,e,rng,corpo);a,b=fios_da_mecha(o,e['R'],int(e.get('nf',120)*dens),rng,esp=.0034/dens**.5,ponta=e.get('ponta',.1),solto=e.get('solto',.1));fs+=a;rs+=b
    cachos('cabelo',fs,rs,mat_cabelo('cabelo-'+q['cab'],q['cab']),pai);print(estilo,len(P),'mechas',len(fs),'fios',flush=True)
ESTILO={}
def estilo(n):
    def d(f):f.n=n;ESTILO[f.__name__]=f;return f
    return d
S=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
@estilo(290)
def ondulado(p,n,rng):                      # curto e bagunçado, jogado para o lado
    topo=S(.55,.95,p[1]);fr=S(-.1,.6,p[2])*topo;j=rng.normal(0,.22,3);at=1-S(-.55,.1,p[2]);lado=(V(.80,-.05,.42)*(1-at)+V(.30*np.sign(p[0]),-.45,-.6)*at)*topo+V(.05*np.sign(p[0]),-1.,-.30)*(1-topo)
    return[dict(comp=.24+.62*topo+rng.uniform(-.06,.14),ini=n*(.25+.45*topo)+lado*.9+j*.9*topo,campo=lambda x,t:lado+n*.35*(1-t)*topo+V(0,.55,0)*S(.7,1,t)*topo,forca=3.4,grav=1.1*topo+.5,camada=.028+.17*topo*rng.uniform(.4,1.2),cacho=(.085*topo,rng.uniform(.55,.95),rng.uniform(0,6.3)),R=(.046+.082*topo)*rng.uniform(.7,1.2),nf=230,ponta=.03,solto=.09)]
@estilo(460)
def topete(p,n,rng):                        # penteado para cima e para trás, laterais curtas
    topo=S(.60,.92,p[1]);fr=S(-.2,.65,p[2])*topo;j=rng.normal(0,.13,3);v=V(.62,.42,-.30)*fr+V(.40,.0,-.75)*(1-fr)*topo+V(0,-.9,-.55)*(1-topo)
    return[dict(comp=.15+.44*topo+.18*fr+rng.uniform(-.03,.07),ini=n*(.15+.25*topo)+V(-.1,.75,.55)*fr+v*.6+j*(.3+.7*topo),campo=lambda x,t:v+V(.25,-.55,.0)*t*fr,forca=3.6,grav=.4,camada=.025+.10*topo*rng.uniform(.4,1.1),cacho=(.018*topo,.7,rng.uniform(0,6.3)),R=.036+.052*topo,nf=150,ponta=.04,solto=.15)]
@estilo(300)
def crespo(p,n,rng):                        # cachos curtos e volumosos
    topo=S(.45,.85,p[1]);j=rng.normal(0,.35,3)
    return[dict(comp=.16+.42*topo+rng.uniform(-.03,.08),ini=n+j,campo=lambda x,t:n*.3+V(j[0],-.4,.5*np.sign(p[2])*.5),forca=2.,grav=1.6*topo,camada=.03+.10*topo,cacho=(.085*(.10+.9*topo),.8+.4*topo,rng.uniform(0,6.3)),R=.048+.054*topo,nf=200,ponta=.05,solto=.08)]
def _longo(comp,onda,voltas,R,vol,grav=5.):
    def g(p,n,rng):
        s=np.sign(p[0]-.16) or 1;topo=S(.5,.95,p[1]);fr=S(.0,.55,p[2]);j=rng.normal(0,.05,3);y0=p[1]
        campo=lambda x,t:V(s*(1.15*S(.25,.9,x[1])+.10),-.35-.9*S(.9,.2,x[1]),-.95*fr*S(.0,.75,x[1])-(.75*S(-.5,-1.2,x[1]) if comp>2 else 0))
        c=comp+(p[1]+.5)*.92+rng.uniform(-.12,.06)
        return[dict(comp=c,ini=V(s*.85,.35*topo,.12*fr)+n*.45+j,campo=campo,forca=4.2,grav=grav,camada=.05+vol*rng.uniform(.35,1.)+.05*topo,cacho=(onda*rng.uniform(.7,1.2),voltas*c/1.6*rng.uniform(.85,1.15),rng.uniform(0,6.3)),R=R*rng.uniform(.85,1.2),nf=200,ponta=.05,solto=.12)]
    return g
for nome,a in dict(chanel=(.66,.090,1.45,.130,.28),liso=(2.55,.022,1.0,.095,.12),cacheado=(1.15,.090,4.6,.066,.26)).items():
    g=_longo(*a);g.__name__=nome;g.n=330;ESTILO[nome]=g
@estilo(420)
def coque(p,n,rng):                         # cachos presos no alto
    alvo=V(0,1.22,-.42);d=alvo-p;L=np.linalg.norm(d);o=[dict(comp=L*1.12,ini=d/L+n*.5,campo=lambda x,t:(alvo-x)/max(.12,np.linalg.norm(alvo-x)),forca=6.,grav=0,camada=.035,R=.062,nf=110,ponta=.5,solto=.03)]
    if rng.uniform()<.5:
        a=rng.uniform(0,6.28);e=rng.uniform(-.1,1);k=V(np.cos(a),e*.9,np.sin(a));o.append(dict(raiz=alvo+k*.06,comp=rng.uniform(.75,1.15),ini=k,campo=lambda x,t:V(-k[2],-.9*t-.1,k[0])*.5+k*(.75-t),forca=3.,grav=1.6,camada=.12,cacho=(.085,1.7,a),R=.098,nf=190,ponta=.05))
    fr=abs(np.arctan2(p[0],p[2]))
    if .55<fr<1.35 and p[1]<.62 and rng.uniform()<.8:s=np.sign(p[0]);o=[dict(comp=rng.uniform(.6,1.05),ini=n*.8+V(s*.3,0,.1),campo=lambda x,t:V(s*.10,-1,0),forca=2.,grav=3.,camada=.10,cacho=(.055,3.2,rng.uniform(0,6)),R=.034,nf=70,ponta=.15)]
    return o
def montar(tipo="m",est="ondulado",pos=(0,0,0),giro=0,h=.013,dens=1.,seed=3,**k):
    q={**TIPO[tipo],**k};f=rosto(q);pai=bpy.data.objects.new('cabeca',None);bpy.context.scene.collection.objects.link(pai);v,F=malha(f,(-1.2,-2.0,-1.15),(1.2,1.25,1.2),h)
    couro=lambda p:S(-.06,.03,p[:,1]-linha_cabelo(p,q))*(np.abs(p[:,0])<.86)*(norm(p-V(*CRANIO[0]))>.6)
    objeto('rosto',v,F,pele(),cor_pele(v,q,f,couro if est else None),3,pai);olhos(q,f,pai,k.get('olhar',(0,0)));Lm=pousa(f,f.boca[0],(0,0,1));tubo('boca',Lm+V(0,0,.001),.0100*(1-.55*f.boca[1]**4),mat('boca',cor='#5a2018',Roughness=.6),8,None,pai);sobrancelhas(q,f,pai)
    if est:cabelo(q,f,est,pai,seed,dens)
    pai.location=B(V(*pos));pai.rotation_euler=(0,0,giro);pai['f']=0;return pai,q,f
