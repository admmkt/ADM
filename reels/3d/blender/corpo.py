"""Corpo e roupa: perfis (y, largura, profundidade) por tipo físico; braços, mãos, calça e tênis."""
import numpy as np, bpy
from escultura import *
import cabeca as C
from cabeca import lin,S
CHAO=-10.05
def tab(y,T,c):T=np.array(T);o=np.argsort(T[:,0]);return np.interp(y,T[o,0],T[o,c])
def loft(P,T,pot=2.35):
    """seção oval que muda com a altura. linhas: y, rx, rz, cz[, cx]"""
    T=[tuple(l)+(0,)*(5-len(l)) for l in T];y=P[...,1];s=lambda c:sum(tab(y+d,T,c) for d in(-.12,-.06,0,.06,.12))/5
    rx,rz,cz,cx=s(1),s(2),s(3),s(4);X=np.abs(P[...,0]-cx)/rx;Z=np.abs(P[...,2]-cz)/rz;return((X**pot+Z**pot+1e-9)**(1/pot)-1)*np.minimum(rx,rz)*.9
def fatia(P,y0,y1):return np.maximum(P[...,1]-y1,y0-P[...,1])
def ond(P,*W):return sum(a*np.sin(P@V(*k)+f) for a,k,f in W)
# tipo: torso (camiseta), quadril/calça, pernas, braço, medidas
JM='#2a3750'
TP={
 'm':dict(torso=[(-1.2,.36,.32,-.25),(-1.42,.56,.38,-.26),(-1.62,.86,.46,-.25),(-1.95,1.0,.53,-.23),(-2.6,.96,.57,-.18),(-3.2,.87,.53,-.18),(-3.9,.85,.52,-.18),(-4.5,.89,.55,-.18)],barra=-4.22,omb=(.88,-1.98),rb=(.24,.215,.205,.135),manga=.40,larg_m=.325,
   quad=[(-3.4,.80,.46,-.2),(-4.2,.84,.50,-.2),(-4.9,.88,.52,-.2),(-5.4,.88,.50,-.2)],perna=[(-4.2,.30,.36,-.2,.40),(-5.0,.45,.49,-.2,.45),(-6.,.42,.46,-.18,.57),(-7.2,.37,.41,-.16,.72),(-8.4,.41,.45,-.2,.86),(-9.75,.52,.60,-.14,.99)],virilha=-5.0,barra_c=-9.80,pe=(1.02,.36),calca=JM,camisa='#2b2628',tenis='#4b413c'),
 'm-magro':dict(torso=[(-1.2,.32,.28,-.25),(-1.42,.46,.33,-.26),(-1.62,.66,.38,-.25),(-1.95,.76,.42,-.23),(-2.6,.72,.44,-.18),(-3.4,.70,.42,-.18),(-4.5,.76,.45,-.18)],barra=-4.05,omb=(.68,-1.94),rb=(.19,.17,.165,.115),manga=.38,larg_m=.27,
   quad=[(-3.4,.66,.40,-.2),(-4.2,.70,.43,-.2),(-4.9,.74,.44,-.2),(-5.4,.74,.42,-.2)],perna=[(-4.2,.26,.3,-.2,.34),(-5.0,.38,.42,-.2,.38),(-6.9,.43,.46,-.18,.55)],virilha=-4.95,barra_c=-6.75,canelas=[(-6.0,.25,.27,-.2,.52),(-7.1,.215,.235,-.16,.60),(-8.0,.23,.255,-.24,.67),(-9.2,.145,.16,-.24,.77),(-9.8,.15,.17,-.24,.80)],bolso=(-5.95,.24,.30),pe=(.82,.35),calca='#4a4632',camisa='#cdb99a',tenis='#6a5f52'),
 'm-robusto':dict(torso=[(-1.0,.46,.42,-.22),(-1.25,.74,.52,-.22),(-1.5,1.20,.66,-.20),(-1.95,1.52,.84,-.14),(-2.7,1.60,1.02,-.04),(-3.5,1.62,1.16,.04),(-4.2,1.58,1.12,.02),(-5.0,1.50,1.0,-.04)],barra=-4.68,omb=(1.46,-2.05),rb=(.46,.41,.37,.21),manga=.46,larg_m=.56,cot=.30,
   quad=[(-3.8,1.40,.90,-.1),(-4.6,1.46,.96,-.1),(-5.2,1.50,.94,-.1),(-5.8,1.48,.9,-.1)],perna=[(-4.4,.5,.6,-.12,.70),(-5.4,.72,.78,-.12,.76),(-7.1,.75,.80,-.12,.84)],virilha=-5.5,barra_c=-7.0,canelas=[(-6.4,.50,.52,-.14,.84),(-7.3,.45,.48,-.12,.86),(-8.3,.47,.50,-.2,.90),(-9.3,.32,.34,-.2,.94),(-9.8,.31,.34,-.2,.95)],bolso=(-6.05,.36,.42),pe=(1.06,.44),calca='#43302a',camisa='#414c39',tenis='#5a5048',gordo=1.,pescoco=.10),
 'f':dict(torso=[(-1.2,.27,.27,-.25),(-1.42,.42,.31,-.26),(-1.62,.62,.36,-.25),(-1.9,.74,.41,-.23),(-2.3,.72,.44,-.20),(-2.8,.59,.39,-.20),(-3.2,.55,.38,-.2),(-3.6,.60,.4,-.2)],barra=-3.32,busto=(.27,-2.26,.08,.27),omb=(.64,-1.90),rb=(.19,.17,.165,.112),manga=.33,larg_m=.245,
   quad=[(-3.0,.56,.39,-.2),(-3.4,.62,.44,-.2),(-3.9,.80,.53,-.22),(-4.4,.90,.57,-.24),(-4.9,.90,.54,-.22),(-5.4,.88,.5,-.2)],perna=[(-4.1,.30,.36,-.22,.40),(-4.9,.46,.52,-.22,.44),(-5.6,.43,.48,-.2,.50),(-7.0,.36,.40,-.18,.59),(-8.2,.36,.40,-.2,.67),(-9.4,.39,.44,-.2,.75)],virilha=-4.85,barra_c=-9.12,dobra=.34,cinto=-3.30,pe=(.76,.31),calca='#33445f',camisa='#c9bbaa',tenis='#e4dcd0'),
 'f-magra':dict(torso=[(-1.2,.25,.25,-.25),(-1.42,.36,.28,-.26),(-1.62,.54,.33,-.25),(-1.9,.62,.37,-.23),(-2.3,.60,.39,-.20),(-2.8,.49,.34,-.20),(-3.2,.47,.33,-.2),(-3.6,.52,.36,-.2)],barra=-2.92,busto=(.22,-2.24,.05,.22),omb=(.58,-1.86),rb=(.160,.145,.14,.098),manga=0,larg_m=.2,regata=1,
   quad=[(-3.0,.48,.34,-.2),(-3.4,.54,.39,-.2),(-3.9,.68,.47,-.22),(-4.4,.77,.50,-.24),(-4.9,.79,.48,-.22),(-5.4,.78,.46,-.2)],perna=[(-4.1,.27,.32,-.22,.35),(-4.9,.41,.46,-.22,.39),(-5.8,.43,.47,-.2,.49),(-7.0,.43,.46,-.18,.58),(-8.2,.46,.50,-.2,.68),(-8.9,.45,.50,-.2,.73),(-9.4,.28,.32,-.2,.76)],virilha=-4.85,barra_c=-9.38,bolso=(-5.9,.24,.30),pe=(.76,.30),calca='#4b4a35',camisa='#4c3d5e',tenis='#e4dcd0'),
 'f-robusta':dict(torso=[(-1.1,.34,.33,-.25),(-1.35,.56,.41,-.25),(-1.58,.88,.50,-.23),(-1.95,1.06,.60,-.19),(-2.4,1.08,.66,-.14),(-2.9,1.02,.66,-.12),(-3.3,1.02,.68,-.12),(-3.7,1.1,.7,-.12)],barra=-3.42,busto=(.44,-2.36,.24,.42),omb=(1.0,-1.98),rb=(.34,.30,.27,.15),manga=.42,larg_m=.43,
   quad=[(-3.0,1.02,.70,-.12),(-3.4,1.08,.74,-.13),(-3.9,1.30,.84,-.17),(-4.5,1.44,.92,-.22),(-5.0,1.42,.88,-.2),(-5.6,1.36,.8,-.2)],perna=[(-4.3,.5,.6,-.2,.60),(-5.2,.72,.78,-.2,.70),(-6.0,.67,.74,-.18,.72),(-7.2,.59,.65,-.16,.80),(-8.4,.57,.63,-.2,.87),(-9.5,.54,.62,-.18,.92)],virilha=-5.25,barra_c=-9.45,cinto=-3.38,bolso=(-6.1,.32,.38),pe=(.92,.35),calca='#8d7048',camisa='#242126',tenis='#8b8078',gordo=.55,pescoco=.03)}
def mao(P,R,o,e=1.,curva=.5):
    """mão relaxada. eixos locais: -y dedos, x polegar, z costas"""
    Q=((P-o)@R)/e;d=elip(Q,(0,-.17,0),(.125,.17,.070));d=un(d,caps(Q,(0,.05,0),(0,-.1,0),.085,.10),.08)
    for i,(x,l) in enumerate([(.088,.185),(.030,.205),(-.030,.195),(-.086,.155)]):
        a=(x,-.29,.0);b=(x*1.10,-.29-l*.55,-.05*curva-.01);c=(x*1.08,-.29-l*(1.05-.25*curva),-.05*curva-.16*curva*l/.2);f=np.minimum(caps(Q,a,b,.040,.037),caps(Q,b,c,.037,.030));d=un(d,f,.022)
    t=np.minimum(caps(Q,(.08,-.08,-.01),(.165,-.20,-.055),.050,.043),caps(Q,(.165,-.20,-.055),(.165,-.33,-.09),.042,.032));return un(d,t,.05)*e
def base(a,b,frente=(0,0,1)):
    """matriz cujas colunas são eixos locais: -y aponta de a para b"""
    y=V(*a)-V(*b);y/=np.linalg.norm(y);z=V(*frente)-y*(V(*frente)@y);z/=np.linalg.norm(z);return np.stack([np.cross(y,z),y,z],-1)
def tecido(nome,rug,esc,forca,sheen):
    m=C.mat(nome,attr=True,Roughness=rug,**{'Specular IOR Level':.18,'Sheen Weight':sheen,'Sheen Roughness':.45});t=m.node_tree
    if 'bp' not in t.nodes:
        n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=esc;n.inputs['Detail'].default_value=3;o=t.nodes.new('ShaderNodeTexCoord');b=t.nodes.new('ShaderNodeBump');b.name='bp';b.inputs['Strength'].default_value=forca;b.inputs['Distance'].default_value=.012;t.links.new(o.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    return m
def ruido(v,e,s=0):
    r=np.random.default_rng(s);return sum(np.sin(v@(r.normal(0,e,3))+r.uniform(0,6)) for _ in range(9))/9
def montar(tipo='m',est='ondulado',pos=(0,0,0),giro=0,h=.022,pose=None,roupa={},**k):
    T={'cinto':None,**TP[tipo],**roupa};sexo=tipo[0];k.setdefault('gordo',T.get('gordo',0));k.setdefault('pesc',C.TIPO[sexo]['pesc']+T.get('pescoco',0)-(.03 if 'mag' in tipo else 0));cab,q,frosto=C.montar(sexo,est,giro=k.pop('giro_cab',0),**k);pai=bpy.data.objects.new('corpo',None);bpy.context.scene.collection.objects.link(pai);cab.parent=pai
    ox,oy=T['omb'];ra=T['rb'];pose=pose or {};ab=T.get('cot',.0)
    # braços: ombro, cotovelo, punho, normal das costas da mão
    padr={1:((ox+.10,oy,-.26),(ox+.40+ab,oy-1.25,-.36),(ox+.44+ab,oy-2.36,-.04),(1,0,.15)),-1:((-ox-.10,oy,-.26),(-ox-.40-ab,oy-1.25,-.36),(-ox-.44-ab,oy-2.36,-.04),(-1,0,.15))};br={**padr,**pose.get('br',{})};em=T['rb'][3]/.125
    def bracos(P,extra=0):
        d=np.full(P.shape[:-1],9.)
        for s,(a,b,c,nm) in br.items():d=np.minimum(d,un(caps(P,a,b,ra[0]*.80+extra,ra[1]+extra),caps(P,b,c,ra[2]+extra,ra[3]+extra),.10))
        return d
    def fpele(P):
        d=bracos(P)
        for s,(a,b,c,nm) in br.items():
            if s in pose.get('bolso',()):continue
            R=base(b,c,nm) if s not in pose.get('mao',{}) else base(V(0,0,0),pose['mao'][s],nm)
            if s*(R[:,0]@V(0,0,1))<0 and 0:R=R
            R=R.copy();
            if R[:,0]@V(*pose.get('polegar',{}).get(s,(0,0,1)))<0:R[:,0]*=-1                                              # polegar para a frente
            d=un(d,mao(P,R,V(*c),em**.6*1.62,pose.get('curva',.55)),.05)
        if T.get('regata'):t=np.maximum(np.maximum(loft(P,T['torso'])+.02,P[...,1]+1.35),-3.6-P[...,1]);d=un(d,t,.12)
        return d
    lo=(-3.0,-6.4,-1.3);hi=(3.0,-1.2,1.5);v,F=malha(fpele,lo,hi,h*.62);cc=np.tile(lin(q['pele']),(len(v),1));m=(.30*np.max([np.exp(-(norm(v-V(*c)-V(0,-.35,0))/.28)**2) for _,_,c,_ in br.values()]+[np.exp(-(norm(v-V(*b))/.22)**2) for _,b,_,_ in br.values()],0))[:,None];objeto('bracos',v,F,C.pele(),cc*(1-m)+lin(q['rubor'])*m,2,pai)
    # relógio
    if pose.get('relogio'):
        a,b,c,nm=br[pose['relogio']];A,Cc=V(*b),V(*c);u=(Cc-A)/np.linalg.norm(Cc-A);w=Cc-u*.16;rr=ra[3]+.028;f=lambda P:np.maximum(caps(P,A,Cc,rr,rr),np.abs((P-w)@u)-.075)-.012;v,F=malha(f,w-.5,w+.5,.014);objeto('relogio',v,F,C.mat('relogio',cor='#2c2320',Roughness=.5),None,1,pai);n_=V(*nm)/np.linalg.norm(nm);R=base(b,c,nm);f=lambda P:(lambda Q:np.maximum(np.maximum(np.abs(Q[...,0])-.10,np.abs(Q[...,1])-.115),np.abs(Q[...,2]-rr-.03)-.03)-.02)((P-w)@R);v,F=malha(f,w-.5,w+.5,.012);objeto('visor',v,F,C.mat('visor',cor='#15110f',Roughness=.15),None,1,pai)
    if pose.get('argola'):
        for s in(1,-1):t=np.linspace(0,2*np.pi,40);tubo('argola',np.c_[np.full(40,s*(.84+.0)),-.50+.155*np.cos(t),-.02+.13*np.sin(t)],np.full(40,.016),C.mat('ouro',cor='#d9a441',Metallic=1.,Roughness=.2),10,None,cab)
    # camiseta
    bx=T.get('busto')
    def torso(P):
        d=loft(P,T['torso'])
        if bx:A=P.copy();A[...,0]=np.abs(A[...,0]);d=un(d,elip(A,bx[:3],(bx[3],bx[3]*.95,bx[3]*1.05)),.26)
        return d
    lm=T['larg_m']
    def fcam(P):
        d=torso(P);dob=0
        for s,(a,b,c,nm) in br.items():
            if T.get('regata'):break
            A,Bb=V(*a),V(*b);u=(Bb-A)/np.linalg.norm(Bb-A);t=(P-A)@u;fim=T['manga']*3.05;m=caps(P,A,A+u*(fim+.4),max(lm*.70,ra[0]*.80+.03),lm*1.06)+.010*np.sin(t*9+P[...,2]*4)*S(.15,.7,t);m=np.maximum(m,t-fim);oco=np.maximum(caps(P,A,A+u*(fim+.6),lm-.055),fim*.86-t);m=sub(m,oco,.02);m=m+.007*np.exp(-((t-fim+.13)/.014)**2);d=un(d,m,.30)
        y=P[...,1];an=P[...,0];rug=S(-3.0,T['barra'],y);d=d+ond(P,(.012,(3,5,2),0),(.010,(-4,6.5,1),2),(.007,(7,3,-3),1))*(.35+rug)
        for s in(1,-1):                                                                      # dobras da axila
            for i in range(3):d=d+.010*np.exp(-(((P[...,0]*s-ox+.05)*(.5+.25*i)+(y-oy+.42+.12*i))/.05)**2)*np.exp(-((P[...,0]*s-ox+.05)/.32)**2)*(P[...,2]>-.3)
        d=np.maximum(d,T['barra']-y);d=sub(d,np.maximum(torso(P)+.06,y-T['barra']-.35),.02);d=d+.008*np.exp(-((y-T['barra']-.13)/.014)**2)
        gola=(q['pesc']+.17)*(1.16 if sexo=='f' else 1);yy=y+1.42-.20*(P[...,2]+.24)*-1.35*1;c=np.maximum(norm(np.stack([P[...,0],(P[...,2]+.26)*.95],-1))-gola,-(y+1.95));c2=norm(np.stack([P[...,0],(P[...,2]+.26)*.95,(y+1.18)*(.80 if sexo=='m' else .62)],-1))-gola*1.12
        if T.get('regata'):d=np.maximum(d,(np.abs(P[...,0])-.40-np.maximum(0,-2.0-y)*1.5)*.75*S(-2.5,-2.2,y)-1.*(y<-2.5));c2=c2+(-.10)*S(-.2,.1,P[...,2])
        d=sub(d,c2,.015);d=d-.011*S(.085,.06,c2)*S(-.01,.01,c2)+.010*np.exp(-((c2-.088)/.010)**2);return d
    v,F=malha(fcam,(-2.6,T['barra']-.1,-1.6),(2.6,-1.0,1.7),h*.75);b=lin(T['camisa']);cc=b*(1+.05*ruido(v,7))[:,None];objeto('camiseta',v,F,tecido('malha',.85,95,.35,.35),cc,2,pai)
    # calça
    db=T.get('dobra')
    def pern(P):A=P.copy();A[...,0]=np.abs(A[...,0]);return loft(A,T['perna'],2.1)
    def fcal(P):
        y=P[...,1];A=P.copy();A[...,0]=np.abs(A[...,0]);topo=T['quad'][0][0]-.06 if not T['cinto'] else T['cinto']+.10;vi=T['virilha'];d=inter(loft(P,T['quad'],2.2),vi-y,.35);p=inter(pern(P),y-T['perna'][0][0]-.1,.1);d=un(d,p,.10)
        bc=T['barra_c'];ank=S(bc+1.9,bc+.1,y)*(0 if db or T.get('canelas') else 1);jo=np.exp(-((y+6.95)/.55)**2)*(0 if T.get('canelas') else 1);vir=np.exp(-((y-vi-.05)/.35)**2)
        d=d+.026*ank*np.sin(y*9+np.sin(P[...,0]*4+P[...,2]*5)*2.2+2.6*A[...,0]+np.sin(y*3.1)*1.5)+.013*jo*np.sin(y*15+P[...,2]*5+P[...,0]*4)*S(-.5,.1,-P[...,2]-.1)+.012*np.sin((A[...,0]*7-y*4.5)+P[...,2]*2)*vir
        d=np.maximum(d,bc-y);d=np.maximum(d,y-topo);oco=np.maximum(pern(P)+.07,y-bc-.5);d=sub(d,oco,.02)
        if db:r=np.maximum(pern(P)-.055,np.abs(y-bc-db/2)-db/2);d=np.minimum(d,sub(r,np.maximum(pern(P)+.02,y-bc-.1),.01)-.012)
        if T.get('bolso'):
            by,bw,bh=T['bolso'];xc=tab(by,T['perna'],4)+tab(by,T['perna'],1);q_=np.stack([np.abs(A[...,2]-.10)-bw,np.abs(y-by)-bh],-1);w_=norm(np.maximum(q_,0))+np.minimum(q_.max(-1),0)-.03;cas=pern(P)-.055;d=np.where(A[...,0]>xc-.35,un(d,inter(cas,w_,.04),.015),d);q2=np.stack([np.abs(A[...,2]-.10)-bw-.02,np.abs(y-by-bh+.09)-.10],-1);w2=norm(np.maximum(q2,0))+np.minimum(q2.max(-1),0)-.02;d=np.where(A[...,0]>xc-.35,np.minimum(d,inter(pern(P)-.085,w2,.03)),d)
        d=d+.010*np.exp(-((y-bc-.13)/.012)**2)*(0 if db else 1)
        # bolsos, costura lateral e braguilha
        fr=P[...,2]>-.2;yb=topo-.12;bol=np.abs(norm(np.stack([(A[...,0]-(tab(yb,T['quad'],1)+.02))/.95,(y-yb-.03)/.72],-1))-.52);d=d+np.where(fr&(y<yb+.05)&(y>yb-.9),.016*np.exp(-(bol/.012)**2),0)
        br_=np.where((y>vi+.25)&fr,np.exp(-(P[...,0]/.010)**2)+np.exp(-((P[...,0]-.16-.10*S(vi+.55,vi+.3,y)*-1.4)/.008)**2)*.7,0);return d+.011*br_
    v,F=malha(fcal,(-1.85,T['barra_c']-.15,-1.5),(1.85,-2.9,1.2),h);b=lin(T['calca']);r=ruido(v,38,2)*.10+ruido(v,4,3)*.06;des=.42*np.exp(-((v[:,1]+6.0)/1.2)**2)*('55' if 0 else (sexo+tipo[1:] in('m','f')))*S(-.1,.35,v[:,2])*np.exp(-((np.abs(v[:,0])-.5)/.3)**2);cc=b*(1+r+des)[:,None]
    if db:m=(S(-.02,.02,T['barra_c']+db-v[:,1])*(pern(v)>.03))[:,None];cc=cc*(1-m)+(b*1.9+.03)*m
    objeto('calca',v,F,tecido('jeans',.9,130,.6,.25),cc,1,pai)
    if T['cinto']:
        yc=T['cinto'];f=lambda P:np.maximum(np.maximum(loft(P,T['quad'],2.2)-.045,-loft(P,T['quad'],2.2)-.02),np.abs(P[...,1]-yc)-.085)-.012;v,F=malha(f,(-1.3,yc-.2,-1.1),(1.3,yc+.2,.8),.014);objeto('cinto',v,F,C.mat('couro',cor='#4a2a1a',Roughness=.42),None,1,pai)
        zf=tab(yc,T['quad'],2)+tab(yc,T['quad'],3)+.075;a=[(.12,.10),(.12,-.10),(-.12,-.10),(-.12,.10)];pp=np.concatenate([np.linspace(a[i],a[(i+1)%4],8)[:-1] for i in range(4)]+[[a[0]]]);tubo('fivela',np.c_[pp[:,0],pp[:,1]+yc,np.full(len(pp),zf)],np.full(len(pp),.017),C.mat('latao',cor='#c79a4a',Metallic=1.,Roughness=.28),10,None,pai);tubo('fivela2',[(0,yc+.0,zf),(.06,yc,zf+.012),(.12,yc,zf)],[.012]*3,C.mat('latao'),8,None,pai)
        for x in(-.42,.42):
            z=np.sqrt(max(0,1-(abs(x)/(tab(yc,T['quad'],1)))**2.2))*tab(yc,T['quad'],2)+tab(yc,T['quad'],3);tubo('passante',[(x,yc-.13,z+.03),(x,yc,z+.085),(x,yc+.12,z+.03)],[.034,.034,.034],[m for m in bpy.data.materials if m.name=='jeans'][0] if 0 else C.mat('passante',cor=T['calca'],Roughness=.9),8,None,pai)
    # tênis
    px,pl=T['pe'];comp=pl*2.85
    for s in(1,-1):
        R=rot(y=s*.26);o=V(s*px,CHAO,-.18);loc=lambda P:(P-o)@R
        def planta(Q):z=np.clip(Q[...,2],-.32*comp,.72*comp);w=pl*(.80+.22*S(-.2*comp,.5*comp,z)-.10*S(.55*comp,.75*comp,z));c0=np.sqrt(Q[...,0]**2+np.maximum(np.abs(Q[...,2]-.20*comp)-.42*comp,0)**2*1.15);return c0-w
        fs=lambda P:(lambda Q:inter(planta(Q)-.035,np.abs(Q[...,1]-.105)-.105,.03))(loc(P))
        def fu(P):
            Q=loc(P);z=Q[...,2]/comp;alt=np.interp(z,[-.45,-.25,.0,.22,.42,.62,.85],[.62,.66,.62,.48,.34,.27,.12])*pl/.30;w=pl*(.80+.22*S(-.2,.5,z)-.10*S(.55,.75,z));x=Q[...,0]/w*.98;zz=np.maximum(np.abs(Q[...,2]-.20*comp)-.42*comp,0)*1.07/w;r=np.sqrt(x**2+zz**2);yy=np.maximum(Q[...,1]-.12,0)/(alt-.02);d=((r**2.6+yy**2.4+1e-9)**(1/2.5)-1)*np.minimum(w,alt)*.75;d=np.maximum(d,.10-Q[...,1]);d=sub(d,elip(Q,(0,.78*pl/.3,-.10*comp),(pl*.60,.42,pl*.80)),.03)
            d=d+.012*np.exp(-((z-.63+.25*x*x)/.012)**2)+.010*np.exp(-((np.abs(Q[...,0])-pl*.36)/.010)**2)*(z>.05)*(z<.58);return d
        b0=(o-1.1).tolist();b1=(o+1.4).tolist();v,F=malha(fs,b0,b1,.016);Q=loc(v);cc=np.tile(lin('#e2d8cb'),(len(v),1));k=np.exp(-((Q[:,1]-.155)/.010)**2)[:,None];objeto('sola',v,F,C.mat('borracha',attr=True,Roughness=.6),cc*(1-.45*k),1,pai)
        v,F=malha(fu,b0,b1,.014);Q=loc(v);z=Q[:,2]/comp;c1=lin(T['tenis']);bico=S(.625,.635,z+.25*(Q[:,0]/pl)**2*-1*-1);cc=np.tile(c1,(len(v),1));cc=cc*(1-bico[:,None])+lin('#ddd2c4')*bico[:,None];fx=(S(.02,0,np.abs((z-.16)+(Q[:,1]-.3)*.45)-.045)*S(.55,.7,np.abs(Q[:,0])/pl)*S(.47,.44,Q[:,1]))[:,None];cc=cc*(1-fx)+lin('#cfc4b6' if sexo=='m' else '#8b8078')*fx;lg=(S(pl*.36,pl*.33,np.abs(Q[:,0]))*(z>.02)*(z<.58))[:,None];cc=cc*(1-lg*.35)+lin('#cfc4b6')*lg*.35;objeto('tenis',v,F,tecido('lona',.8,80,.3,.15),cc,1,pai)
        cad=C.mat('cadarco',cor='#efe7da',Roughness=.8)
        for i in range(5):
            z=(.12+.095*i)*comp;X=np.linspace(-pl*.40,pl*.40,13);L=np.stack([X,0*X,z+.05*np.sin(X/pl*2.4)*(1 if i%2 else -1)],-1)@R.T+o;P=pousa(fu,L+V(0,.2,0),(0,1,0),1.2);tubo('cadarco',P+V(0,.012,0),np.full(13,.020),cad,8,None,pai)
        # meia e canela
        if T.get('canelas'):
            if s==1:
                def fp(P):A=P.copy();A[...,0]=np.abs(A[...,0]);j=np.exp(-((A[...,1]+7.15)/.28)**2);return np.maximum(loft(A,T['canelas'],2.)-.03*j*S(-.1,.2,P[...,2]),np.maximum(P[...,1]-T['canelas'][0][0],-9.75-P[...,1]))
                v,F=malha(fp,(-1.7,-9.85,-1.),(1.7,-5.9,.8),h);cp=np.tile(lin(q['pele']),(len(v),1));m=(.22*np.exp(-((v[:,1]+7.15)/.25)**2)*S(-.1,.2,v[:,2]))[:,None];objeto('pernas',v,F,C.pele(),cp*(1-m)+lin(q['rubor'])*m,2,pai)
                f=lambda P:np.maximum(fp(P)-.035,np.abs(P[...,1]+9.35)-.22);v,F=malha(f,(-1.7,-9.85,-1.),(1.7,-9.0,.8),h);objeto('meias',v,F,C.mat('meia',cor='#e9e2d6',Roughness=.9),None,2,pai)
            continue
        cx=tab(T['barra_c'],T['perna'],4) if 1 else px;tubo('canela',[(s*cx,T['barra_c']+.5,-.2),(s*(cx+px)/2,(T['barra_c']+CHAO)/2+.2,-.24),(s*px,CHAO+.35,-.28)],[ra[3]*1.35+.03]*3,C.mat('meia',cor='#e9e2d6',Roughness=.9) if sexo=='m' else C.mat('canela',cor=q['pele'],Roughness=.5,**{'Subsurface Weight':.3,'Subsurface Radius':(1,.3,.15),'Subsurface Scale':.1}),20,None,pai)
    pai.location=B(V(*pos));pai.rotation_euler=(0,0,giro);return pai

# poses da folha de referência (x negativo = direita do personagem, à esquerda de quem olha)
def pose(t):
    ox,oy=TP[t]['omb'];ci=TP[t].get('cinto') or -3.28
    if t=='m-magro':return dict(relogio=1,curva=.55,br={-1:((-ox-.08,oy,-.26),(-ox-.38,oy-1.35,-.38),(-ox-.36,oy-2.42,-.02),(-1,0,.35)),1:((ox+.08,oy,-.26),(ox+.36,oy-1.35,-.38),(ox+.50,oy-2.42,-.02),(1,0,.2))})
    if t=='m':return dict(bolso=(-1,),curva=.35,mao={1:(-1.,.34,-.28)},polegar={1:(0,1,.2)},br={1:((ox+.10,oy,-.24),(ox+.32,-3.02,.34),(-.52,-2.66,.80),(-.2,.1,1)),-1:((-ox-.10,oy,-.24),(-ox-.30,-3.02,.30),(.62,-2.98,.60),(0,0,1))})
    if t=='m-robusto':return dict(bolso=(1,-1),br={s:((s*(ox+.10),oy,-.22),(s*(ox+.72),-3.55,-.34),(s*1.42,-4.92,.30),(s,0,.2)) for s in(1,-1)})
    if t=='f-robusta':return dict(bolso=(-1,),argola=1,curva=.5,br={-1:((-ox-.08,oy,-.22),(-ox-.66,-3.12,-.42),(-1.24,-4.10,.34),(-1,0,.2)),1:((ox+.08,oy,-.22),(ox+.42,-3.35,-.34),(ox+.56,-4.55,-.10),(1,0,.2))})
    d=.04 if t=='f' else 0
    return dict(curva=.35,relogio=1 if t=='f-magra' else None,polegar={-1:(0,1,-.6)},mao={-1:(1.,-.35,.45)},br={-1:((-ox-.08,oy,-.26),(-ox-.98,oy-1.12,-.50),(-ox-.22-d,ci-.02,.16),(-.45,.3,.9)),1:((ox+.08,oy,-.26),(ox+.36,oy-1.30,-.36),(ox+.50,oy-2.45,-.06),(1,0,.2))})
