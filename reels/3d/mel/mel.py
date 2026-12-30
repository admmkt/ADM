"""Rig da Mel: esqueleto, cinemática inversa, rosto e cabelo. Só numpy; quem desenha é o Blender (classe Boneca).
Lados: E = x negativo, D = x positivo, de quem olha. Direções dos braços em (fora, frente, cima)."""
import numpy as np,math
R3=lambda e,g:(lambda c,s:np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[e]))(math.cos(math.radians(g)),math.sin(math.radians(g)))
un=lambda v:v/max(1e-9,np.linalg.norm(v))
def eixo(a,g):a=un(a);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);t=math.radians(g);return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def T(R,p,q):M=np.eye(4);M[:3,:3]=R;M[:3,3]=np.asarray(q)-R@np.asarray(p);return M   # leva a junta p (repouso) para q com rotação R
ap=lambda M,p:M[:3,:3]@np.asarray(p,float)+M[:3,3]
OMB=np.array([.2,0,2.37]);LB,LA=.67,.37;QU=np.array([.2,0,1.46]);LC,LK=.68,.62;DY=(-.076,-.026,.024,.072)
BR=dict(alvo=(.42,.10,-.80),cot=(.5,-1,0),dir=None,palma=None,garra=.25,aponta=0.)
def dois(a,b,l1,l2,polo):
    d=b-a;L=np.linalg.norm(d);m=(l1+l2)*.9985
    if L>m:b=a+d*m/L;d=b-a;L=m
    L=max(L,abs(l1-l2)+.05);u=un(d);k=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-k*k));p=polo-u*(polo@u);return a+u*k+un(p)*h,a+u*L
def ossos(P):
    """matrizes 4x4 de cada osso, no espaço da personagem"""
    M={};qz=-P.get('baixa',0.);qx=P.get('qx',0.);qy=P.get('qy',0.);qr=P.get('quad',(0,0,0));Rq=R3('z',qr[2])@R3('x',qr[0])@R3('y',qr[1]);M['quadril']=T(Rq,(0,0,1.5),(qx,qy,1.5+qz))
    c=P.get('col',(0,0,0));m=M['quadril'];meia=lambda k:R3('z',c[2]*k)@R3('x',c[0]*k)@R3('y',c[1]*k)
    for o,z,k in(('coluna',1.76,.45),('peito',2.08,.55)):R=m[:3,:3]@meia(k);m=M[o]=T(R,(0,0,z),ap(m,(0,0,z)))
    h=P.get('cab',(0,0,0));q=lambda k:R3('z',h[1]*k)@R3('x',h[0]*k)@R3('y',h[2]*k)
    for o,z,k in(('pescoco',2.50,.35),('cabeca',2.66,.65)):R=m[:3,:3]@q(k);m=M[o]=T(R,(0,0,z),ap(m,(0,0,z)))
    for l,s in(('E',-1),('D',1)):
        b={**BR,**P.get('br'+l,{})};X=M['peito'];lo=lambda v:X[:3,:3]@np.array([s*v[0],-v[1],v[2]],float);O=ap(X,OMB*(s,1,1))+lo((0,0,b.get('ombro',0.)));al=O+lo(b['alvo']);co,pu=dois(O,al,LB,LA,lo(b['cot']))
        u=un(co-O);f=un(pu-co);k=lo(b['cot']);k=un(k-u*(k@u));N=np.cross(u,k);kf=np.cross(N,f);a0=np.array([s,0,0.]);k0=np.array([0,1.,0]);B0=np.stack([a0,k0,np.cross(a0,k0)],1);Ru=np.stack([u,k,np.cross(u,k)],1)@B0.T;Rf=np.stack([f,kf,np.cross(f,kf)],1)@B0.T
        fd=f if b['dir'] is None else un(lo(b['dir']));n0=np.array([0,0,-1.]);n=Rf@n0 if b['palma'] is None else lo(b['palma']);n=un(n-fd*(n@fd));Rm=np.stack([fd,n,np.cross(fd,n)],1)@np.stack([a0,n0,np.cross(a0,n0)],1).T
        a=Rf@n0;p=n-f*(n@f)
        if np.linalg.norm(p)>.2:p=un(p);g=math.degrees(math.atan2(np.cross(a,p)@f,a@p));Rf=eixo(f,g*.6)@Rf;Ru=eixo(u,max(-70,min(70,g*.25)))@Ru
        M['braco'+l]=T(Ru,OMB*(s,1,1),O);M['ante'+l]=T(Rf,(.87*s,0,2.36),co);m=M['mao'+l]=T(Rm,(1.24*s,0,2.36),pu);cu=np.cross(a0,n0)
        for i in range(4):g=b['garra']*82;g=g*(1-b['aponta']) if i==0 else max(g,b['aponta']*80);r=T(eixo(cu,g)@eixo((0,0,1),s*(-1)*(i-1.5)*-3*b.get('leque',0.)),(1.405*s,DY[i],2.355),(1.405*s,DY[i],2.355));M[f'd{i}{l}']=m@r
        M['pol'+l]=m@T(eixo((s,0,0),0)@eixo((0,0,1),s*((b['polegar'] if b.get('polegar') is not None else 30*max(b['garra'],b['aponta']))-14*b.get('leque',0.))),(1.31*s,-.08,2.35),(1.31*s,-.08,2.35))
        a=P.get('pe'+l,(0,0,0,0));O=ap(M['quadril'],QU*(s,1,1));t=np.array([.2*s+s*a[0],-a[1],.16+a[2]]);jo,to=dois(O,t,LC,LK,np.array([s*P.get('joelho',.28),-1,0]))
        def seg(A,B):z=un(A-B);y=np.array([0,1.,0]);y=un(y-z*(y@z));return np.stack([np.cross(y,z),y,z],1)
        M['coxa'+l]=T(seg(O,jo),QU*(s,1,1),O);M['canela'+l]=T(seg(jo,to),(.2*s,0,.78),jo);M['pe'+l]=T(R3('z',-s*a[4] if len(a)>4 else 0)@R3('x',a[3]),(.2*s,0,.16),to)
    return M
SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
face_y=lambda x,z:-.39*np.sqrt(np.clip(1-(x/.47)**2-((z-3.05)/.52)**2,.02,1))
OC=np.array([.185,-.355,3.12]);OR=np.array([.14,.075,.17])
NB=33
def boca(P):
    """malhas da boca sobre o rosto: (dentro, dentes, língua, lábio)"""
    o=float(np.clip(P.get('boca',0),0,1));w=.122*(.80+.42*P.get('larga',.5))*(1-.12*o)+.012*P.get('sorri',.5);s=P.get('sorri',.5);u=np.linspace(-1,1,NB);zu=2.838+.045*s*np.abs(u)**1.7+.012*o;al=.004+.205*o**.85*(1-np.abs(u)**2.6)**.7;zl=zu-al*(np.abs(u)<1);x=w*u
    def faixa(a,b,d,n=9):t=np.linspace(0,1,n)[:,None];z=a+(b-a)*t;X=np.broadcast_to(x,z.shape);return np.stack([X,face_y(X,z)-d,z],-1).reshape(-1,3)
    D=faixa(zu,zl,.006);te=faixa(zu,zu-np.minimum(al*.9,.038*SS(.18,.5,o)*(1-np.abs(u)**4)+.0005),.009);k=(1-np.abs(u)**2)**.5*.62*al*SS(.12,.4,o);li=faixa(zl+.0005,zl+k*.8+.0008,.0085)
    li[:,0]*=.86;X=np.r_[x,x[::-1][1:-1]];Z=np.r_[zu,zl[::-1][1:-1]];c=np.stack([X,face_y(X,Z)-.008,Z],-1);t=np.roll(c,-1,0)-np.roll(c,1,0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9;nn=np.array([0,-1.,0]);bb=np.cross(t,nn);r=.0125;ph=np.linspace(0,2*np.pi,8,endpoint=False);L=(c[:,None]+r*(np.cos(ph)[None,:,None]*bb[:,None]+np.sin(ph)[None,:,None]*nn)).reshape(-1,3);return D,te,li,L
def _gr(n,m,volta=False):i=np.arange(n*m).reshape(n,m);A,B=(i[:-1],i[1:]) if not volta else (i,np.roll(i,-1,0));A2,B2=(np.roll(A,-1,1),np.roll(B,-1,1)) if volta else (A[:,1:],B[:,1:]);A,B=(A,B) if volta else (A[:,:-1],B[:,:-1]);return np.r_[np.stack([A,B,B2],-1).reshape(-1,3),np.stack([A,B2,A2],-1).reshape(-1,3)]
F_FAIXA=_gr(9,NB);F_LAB=_gr(2*NB-2,8,True);NP=25;F_PAL=_gr(NP,NP)
def palpebra(s,a,b):
    """casca do olho entre os ângulos a e b (graus; 90 = topo)"""
    th=np.linspace(.02,np.pi-.02,NP)[None];ps=np.radians(np.linspace(a,b,NP))[:,None];r=OR+(.011,.058,.011);return np.stack([OC[0]*s+r[0]*np.cos(th)*np.ones_like(ps),OC[1]-r[1]*np.sin(th)*np.cos(ps),OC[2]+r[2]*np.sin(th)*np.sin(ps)],-1).reshape(-1,3)
class Rig:
    def __init__(s,arq):
        d=np.load(arq);s.n=[str(x) for x in d['partes']];s.os=[str(x) for x in d['ossos']];s.v={k:d[k+'_v'].astype('f8') for k in s.n};s.f={k:d[k+'_f'] for k in s.n};s.i={k:d[k+'_i'] for k in s.n};s.w={k:d[k+'_w'] for k in s.n};s.c={k:d[k+'_c'] for k in s.n};s.pele=d['pele'];s.cb=d['boca']
        s.f.update(dentro=F_FAIXA,dentes=F_FAIXA,lingua=F_FAIXA,labio=F_LAB);n=NP*NP
        for l in'ED':s.f['pcima'+l]=F_PAL;s.f['pbaixo'+l]=F_PAL
        s.cor={**s.c,'dentro':np.tile([.09,.018,.016],(9*NB,1)),'dentes':np.tile([.95,.93,.88],(9*NB,1)),'lingua':np.tile([.72,.22,.19],(9*NB,1)),'labio':np.tile(s.cb,((2*NB-2)*8,1)),**{a+l:np.tile(s.pele*.97,(n,1)) for a in('pcima','pbaixo') for l in'ED'}}
        z=s.v['cabelo'][:,2];s.hw=SS(3.35,2.62,z)
    def pose(s,P):
        """devolve {parte: vértices} já no lugar"""
        M=ossos(P);A=np.stack([M[o] for o in s.os]);H=M['cabeca'];out={};ol=P.get('olhar',(0,0));pc=float(np.clip(P.get('pisca',0),0,1));fe=P.get('feliz',0.);so=P.get('sobr',0.);br=P.get('brava',0.)
        for k in s.n:
            v=s.v[k];b=k[:-1]
            if b in('iris','pupila','brilho'):
                e=-1 if k[-1]=='E' else 1;c=v.mean(0);dx,dz=.050*ol[0],.055*ol[1];q=lambda x,z:-OR[1]*math.sqrt(max(.05,1-((x-OC[0]*e)/OR[0])**2-((z-OC[2])/OR[2])**2));v=v+np.array([dx,q(c[0]*.6+OC[0]*e*.4+dx,c[2]*.6+OC[2]*.4+dz)-q(c[0]*.6+OC[0]*e*.4,c[2]*.6+OC[2]*.4),dz])
            elif b=='sobr':e=-1 if k[-1]=='E' else 1;c=np.array([.185*e,-.4,3.345]);v=(v-c)@R3('y',e*(-14*br+5*max(0,so))).T+c+np.array([0,-.004*so,.055*so-.05*max(0,br)-.02*pc])
            elif k=='cabelo':h=P.get('cabelo',(0,0,0,0));w=s.hw[:,None];d=v*0;d[:,0]=h[0]+h[3]*np.sign(v[:,0])*np.minimum(1,np.abs(v[:,0])/.35);d[:,1]=h[1]+h[3]*np.clip((v[:,1]-.05)/.4,-.2,1);d[:,2]=h[2];v=v+d*w
            I,W=s.i[k],s.w[k];G=np.einsum('ni,nijk->njk',W,A[I]);out[k]=np.einsum('nij,nj->ni',G[:,:3,:3],v)+G[:,:3,3]
        hd=lambda v:v@H[:3,:3].T+H[:3,3]
        for k,v in zip(('dentro','dentes','lingua','labio'),boca(P)):out[k]=hd(v)
        for l,e in(('E',-1),('D',1)):
            a=116;b_=-116
            if pc>.03:a=86-(86+41)*pc
            if max(pc,fe)>.03:b_=max(b_,-88+46*max(pc,.75*fe))
            out['pcima'+l]=hd(palpebra(e,125,a));out['pbaixo'+l]=hd(palpebra(e,-125,b_))
        q=P.get('estica',1.);piv=P.get('piv',0.);R=R3('z',P.get('giro',0))@R3('x',P.get('incl',0))@R3('y',P.get('rola',0));E=np.array([q**-.5,q**-.5,q]);c0=np.array([0,0,P.get('cz',0.)]);p0=np.array([P.get('x',0),P.get('y',0),P.get('z',0)])
        for k in out:v=out[k]*E;out[k]=(v-c0)@R.T+c0+p0
        return out
MATS={'corpo':'pele','cabeca':'pele','cabelo':'cabelo','top':'pano','shorts':'jeans','cinto':'liso','fivela':'metal','relogio':'metal','pulseira':'liso','dentro':'fosco','labio':'liso','dentes':'liso','lingua':'liso'}
class Boneca:
    """a Mel dentro do Blender"""
    def __init__(s,arq,escala=2.75):
        import bpy;s.b=bpy;s.r=Rig(arq);s.e=escala;s.o={};s.m={}
        for k,f in s.r.f.items():
            me=bpy.data.meshes.new(k);n=len(s.r.cor[k]);me.vertices.add(n);me.loops.add(f.size);me.polygons.add(len(f));me.loops.foreach_set('vertex_index',f.ravel().astype('i4'));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i4'));me.polygons.foreach_set('use_smooth',[True]*len(f));me.update(calc_edges=True);a=me.color_attributes.new('cor','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[s.r.cor[k],np.ones(n)].astype('f4').ravel());me.materials.append(s.mat(MATS.get(k) or MATS.get(k[:-1]) or {'tenis':'liso','meia':'pano','sobr':'cabelo','pcima':'pele','pbaixo':'pele'}.get(k[:-1],'olho')));o=bpy.data.objects.new(k,me);bpy.context.scene.collection.objects.link(o);o.scale=(escala,)*3;o['mel']=1;s.o[k]=o
    def mat(s,q):
        if q in s.m:return s.m[q]
        m=s.b.data.materials.new(q);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];n=t.nodes.new;L=t.links.new;c=n('ShaderNodeVertexColor');c.layer_name='cor';L(c.outputs[0],b.inputs['Base Color']);I=b.inputs;I['Roughness'].default_value=dict(pele=.52,cabelo=.42,pano=.85,jeans=.88,liso=.38,metal=.28,olho=.10,fosco=.9)[q]
        if q=='metal':I['Metallic'].default_value=.9
        if q=='olho':I['Coat Weight'].default_value=1.
        if q=='pele':I['Subsurface Weight'].default_value=.18;I['Subsurface Radius'].default_value=(1.,.35,.2);I['Subsurface Scale'].default_value=.18
        if q=='cabelo':I['Sheen Weight'].default_value=.25;I['Coat Weight'].default_value=.18;I['Coat Roughness'].default_value=.3
        if q in('pano','jeans'):
            no=n('ShaderNodeTexNoise');no.inputs['Scale'].default_value=95 if q=='pano' else 70;no.inputs['Detail'].default_value=2;bp=n('ShaderNodeBump');bp.inputs['Strength'].default_value=.16;bp.inputs['Distance'].default_value=.02;uv=n('ShaderNodeTexCoord');L(uv.outputs['Generated'],no.inputs['Vector']);L(no.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal']);I['Sheen Weight'].default_value=.3
        s.m[q]=m;return m
    def pose(s,P):
        for k,v in s.r.pose(P).items():me=s.o[k].data;me.vertices.foreach_set('co',v.astype('f4').ravel());me.update()
