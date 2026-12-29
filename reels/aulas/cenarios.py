"""Cenários 3D das aulas com os itens de acabamento: PBR, relevo, recorte alfa, sombras, luz do ambiente (IBL), emissivos, chão espelhado e verniz."""
import math,numpy as np,bpy
from palco import *
from palco import _o
def _no(m):t=m.node_tree;return t,t.nodes['Principled BSDF']
_rel={}
def relevo(c,r,forca,esc,tipo='ruido',verniz=0,me=0,mancha=.12):
    """material físico com relevo (bump), variação de rugosidade e verniz"""
    k=(c,r,forca,esc,tipo,verniz,me)
    if k in _rel:return _rel[k]
    m=bpy.data.materials.new('r');m.use_nodes=True;t,b=_no(m);n=t.nodes.new;q=(*lin(c),1);tc=n('ShaderNodeTexCoord');mp=n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(esc,)*3;t.links.new(tc.outputs['Object'],mp.inputs[0]);no=n('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.6;no.inputs['Detail'].default_value=8;t.links.new(mp.outputs[0],no.inputs['Vector']);bp=n('ShaderNodeBump');bp.inputs['Strength'].default_value=forca;bp.inputs['Distance'].default_value=.12;h=no.outputs[0]
    if tipo=='tijolo':
        mp.inputs['Rotation'].default_value=(math.pi/2,0,0);br=n('ShaderNodeTexBrick');br.inputs['Scale'].default_value=1;br.inputs['Color1'].default_value=(*lin(c),1);br.inputs['Color2'].default_value=(*(lin(c)*.62),1);br.inputs['Mortar'].default_value=(*(lin(c)*.3),1);br.inputs['Mortar Size'].default_value=.018;br.inputs['Mortar Smooth'].default_value=.3;t.links.new(mp.outputs[0],br.inputs['Vector']);mt=n('ShaderNodeMath');mt.operation='MULTIPLY_ADD';mt.inputs[1].default_value=-1.4;t.links.new(br.outputs['Fac'],mt.inputs[0]);t.links.new(no.outputs[0],mt.inputs[2]);h=mt.outputs[0];t.links.new(br.outputs[0],b.inputs['Base Color'])
    else:
        rp=n('ShaderNodeMix');rp.data_type='RGBA';rp.inputs[6].default_value=q;rp.inputs[7].default_value=(*(lin(c)*(1-mancha*3)),1);t.links.new(no.outputs[0],rp.inputs[0]);t.links.new(rp.outputs[2],b.inputs['Base Color'])
    t.links.new(h,bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal']);mr=n('ShaderNodeMapRange');mr.inputs['To Min'].default_value=max(.02,r-.09);mr.inputs['To Max'].default_value=r+.12;t.links.new(no.outputs[0],mr.inputs[0]);t.links.new(mr.outputs[0],b.inputs['Roughness']);b.inputs['Metallic'].default_value=me;b.inputs['Coat Weight'].default_value=verniz;b.inputs['Coat Roughness'].default_value=.04;_rel[k]=m;return m
def grade(c,esc=5.,furo=.36):
    """chapa perfurada: os furos são recorte alfa (deixam passar luz e fundo)"""
    m=bpy.data.materials.new('g');m.use_nodes=True;t,b=_no(m);n=t.nodes.new;b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Metallic'].default_value=.8;b.inputs['Roughness'].default_value=.4;tc=n('ShaderNodeTexCoord');mp=n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(esc,)*3;t.links.new(tc.outputs['Object'],mp.inputs[0]);fr=n('ShaderNodeVectorMath');fr.operation='FRACTION';t.links.new(mp.outputs[0],fr.inputs[0]);sb=n('ShaderNodeVectorMath');sb.operation='SUBTRACT';sb.inputs[1].default_value=(.5,.5,.5);t.links.new(fr.outputs[0],sb.inputs[0]);ml=n('ShaderNodeVectorMath');ml.operation='MULTIPLY';ml.inputs[1].default_value=(1,0,1);t.links.new(sb.outputs[0],ml.inputs[0]);le=n('ShaderNodeVectorMath');le.operation='LENGTH';t.links.new(ml.outputs[0],le.inputs[0]);g=n('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=furo;t.links.new(le.outputs['Value'],g.inputs[0]);t.links.new(g.outputs[0],b.inputs['Alpha']);return m
_ibl=[None]
def mundo(f=1.):
    """luz do ambiente por imagem (IBL): céu de estúdio com janelas de luz quentes e frias"""
    if _ibl[0] is None:
        h,w=256,512;Y,X=np.mgrid[0:h,0:w];el=(.5-Y/h)*np.pi;az=(X/w-.5)*2*np.pi;a=np.zeros((h,w,4),np.float32);g=np.clip(el/1.5,-1,1)[...,None];a[...,:3]=np.array([.055,.055,.085])*(1+.8*g)+np.array([.05,.03,.012])*np.exp(-(el[...,None]/.25)**2)
        for A,E,la,le,c in((-1.9,.7,.32,.30,(5,4,2.7)),(1.7,.55,.22,.4,(1.2,1.6,2.8)),(.3,1.1,.5,.12,(4,2.7,.9)),(2.8,.4,.35,.2,(3,2.,.7))):a[...,:3]+=(np.clip((la-abs(az-A))/.05,0,1)*np.clip((le-abs(el-E))/.05,0,1))[...,None]*np.array(c)
        a[...,3]=1;im=bpy.data.images.new('ibl',w,h,float_buffer=True);im.pixels.foreach_set(a[::-1].ravel());im.pack();_ibl[0]=im
    wd=bpy.data.worlds.get('ibl') or bpy.data.worlds.new('ibl');sc.world=wd;wd.use_nodes=True;t=wd.node_tree;b=t.nodes['Background']
    if 'E' not in t.nodes:e=t.nodes.new('ShaderNodeTexEnvironment');e.name='E';e.image=_ibl[0];t.links.new(e.outputs[0],b.inputs[0])
    b.inputs[1].default_value=f
TINTA={'escritorio':('#5a4a3a','#ffc27a'),'luz':('#3a3f55','#ffd9a0'),'direcao':('#4a392a','#ffb84a'),'camera':('#46403a','#ffc066'),'som':('#2c4543','#6fd6c0'),'ilha':('#39305a','#9a86ff'),'producao':('#4f3a2c','#ff9a5a'),'neutro':('#3a3742','#ffb84a')}
def meio(k0):
    for o in list(sc.collection.objects)[k0:]:o['meio']=1
def sala(nome,esc=1.,parede='tijolo',neon=True):
    c,T=TINTA[nome];cx((0,0,-.1),(90,60,.2),relevo('#1b191f',.16,.06,.5,verniz=1.));cx((0,13,14),(90,.4,34),relevo(c,.8,.55,.62,parede));cx((0,12.7,.5),(90,.14,1.),PR)
    for x in(-9.6,9.6):cx((x,12.3,14),(1.1,1,34),relevo('#201d25',.6,.3,.8))
    # painel perfurado (recorte alfa) com luz por trás e sombra recortada
    for x in(-6.9,6.9):cx((x,12.1,8.2),(3.,.08,9.),grade('#4a4650',2.4),ch=.001);cx((x,12.55,8.2),(2.8,.02,8.8),LZ(.55*esc,T),ch=.001)
    if neon:txt('PIRES',(-.2,12.35,13.9),1.9,LZ(1.02),al='RIGHT',ex=.10);txt('film_',(.25,12.35,13.9),1.9,LZ(1.,'#fff0d8'),al='LEFT',ex=.10)
    cil((-30,8,19.8),(30,8,19.8),.12,ME)
def luz_sala(nome,e=1.):
    T=TINTA[nome][1];area((-12,-13,15),(0,3,5),3400*e,4.5,'#fff0dc');area((12,-10,9),(0,2,5),900*e,7,'#c4d0ff');area((7,6,16),(0,4,4),3600*e,2.5,T);area((-7,6,16),(0,4,4),2600*e,2.5,T);area((0,7,2.),(0,13,10),900*e,6,T)
    # recorte de persiana: a sombra vazada na parede
    n=[cx((-9+.0*i,1.2,9.+.62*i),(5.4,.02,.3),PR,ch=.001,rx=.4) for i in range(13)]
    for o in n:o.visible_camera=False;o.visible_glossy=False
    l=bpy.data.lights.new('sol','SPOT');l.energy=9000*e;l.spot_size=.75;l.spot_blend=.4;l.shadow_soft_size=.12;l.color=tuple(lin(T));o=bpy.data.objects.new('sol',l);sc.collection.objects.link(o);o.location=(-13,-9,15);o.rotation_euler=(V((3.5,13,10))-V(o.location)).to_track_quat('-Z','Y').to_euler()
AMBIENTE=dict(frente=.25,lado=.045,baixo=.05,cima=.05,orbita=.07,lanterna=.035,lanterna_baixo=.035)
def monta(nome,p,neon=False):
    e=1-p.get('escuro',0) if 'escuro' in p else 1.;e=.06 if p.get('escuro') else 1.;mundo(.42 if not p.get('escuro') else .05);cam=p['cam'];perto=cam['W']<7
    if 'x_'+nome in globals():return globals()['x_'+nome](p)
    if p.get('passo') is not None:return passo(p['passo'],p)
    sala(nome,.3 if p.get('escuro') else 1.,neon=neon);luz_sala(nome,e*(.40 if p.get('lampada') else 1.));k0=len(sc.collection.objects);pr=p.get('props')
    globals()['s_'+nome](p,k0,perto)
def s_luz(p,k0,perto):
    softbox(-6.2,3.2,10.2,1,2.8,e=.9);refletor((5.6,4,14.2),(1,0,8),AMB,6);tripe(5.6,4.1,13.6);camera_cine(5.4,3.0,5.4,-.7);caixas(-5.6,5.5,.2)
    if not perto:fio([(6,2,.1),(3.4,1.4,.1),(1.2,3.2,.1),(-2,2.4,.1),(-5,4,.1)],.06,AM)
    meio(k0)
# ---------- luz do ator (cada ator é iluminado à parte, como em estúdio)
def rig(n,a,t,p,k=0):
    x,y=a['x'],a['y'];T=TINTA.get(p['set'],TINTA['neutro'])[1];al=(x,y,8.2);rec=lambda e=1.,c=T:[((x+6.5,y+6.5,14.5),(x,y,8),1150*e,2.2,c),((x-6.5,y+6.5,13.5),(x,y,8),950*e,2.2,c)];o=lambda dx,dy,dz,e,s=1.6,c='#ffe2b4',z=8.5:((x+dx,y+dy,z+dz),(x,y,z),e,s,c)
    if n=='aula':return [((x-7,y-12,15.5),al,2500,3.6,'#ffeeda'),((x+9,y-9,9),al,620,7,'#c4d0ff')]+rec()
    if n=='cru':return [((x-2,y-22,12),al,3000,16,'#ffffff')]
    if n=='chapado':return [((x-2,y-22,12),al,4200,16,'#fff6ea')]
    if n=='frio':return [((x-7,y-12,15.5),al,2300,3.6,'#dbe6ff'),((x+9,y-9,9),al,520,7,'#9fc0ff')]+rec(1.,'#6fa8ff')
    ch=[((x+9,y-9,9),al,24,7,'#8fa4ff')]
    if n=='frente':return [o(0,-11,1.2,980,4.5,'#fff0dc'),((x+5,y-10,9),al,260,6,'#ffe8d0')]+rec(.5)
    if n=='lado':return [o(-10,-.8,1.2,1500,1.6)]+ch+rec(.10)
    if n=='baixo':return [o(0,-4.6,-4.6,520,1.0,'#ffc890')]+ch+rec(.16,'#ff5a30')
    if n=='cima':return [o(0,-1.0,8.5,1150,1.2)]+ch+rec(.12)
    if n=='orbita':
        w=(t-p['t0'])*2.05-1.2;return [o(math.sin(w)*8.5,-3.6-1.2*abs(math.cos(w)),math.cos(w)*8.,1150,1.4)]+ch+rec(.35)
    if n=='lanterna_baixo':return [o(1.0,-3.6,-3.4,300,.4,'#dfe8ff')]+ch+rec(.08)
    if n=='lanterna':
        w=-1.2+(t-p['t0'])*1.75;return [o(math.sin(w)*6.,-3.8,math.cos(w)*5.4,470,.4,'#dfe8ff')]+ch+rec(.06)
    if callable(n):return n(a,t,p)
    raise KeyError(n)
# ---------- cenários de cada área
def s_direcao(p,k0,perto):
    if p.get('props')!='limpo':cadeira(5.6,3.6,-.35);claquete(-5.3,3.0,.95,.3,1.25);monitor(-6.0,5.,5.2,4.4,2.6,'quadro',.35);mesa(-6.0,5.,3.4,1.8,4.3,PR)
    refletor((6,8,14.5),(0,0,6));meio(k0)
def s_camera(p,k0,perto):
    if p.get('props')!='limpo':camera_cine(5.5,2.6,6.0,-.7);caixas(-5.6,3.6,.25);claquete(-5.5,3.5,3.4,.3,1.05)
    refletor((6.4,5,15.5),(0,0,6))
    if not perto:fio([(5,2,.1),(3,0,.1),(1,3,.1),(-2,2.2,.1),(-4,4,.1)],.06,AM)
    meio(k0)
def s_som(p,k0,perto):
    if p.get('props')!='limpo':vara(6.4,3.8,10.2);mesa(-6.2,3.6,4,2.2,4);mesa_som(-6.2,3.5,4.1);monitor(-6.2,6.5,6.4,4.4,2.4,'onda');cx((5.4,1.8,1.1),(2.,1.4,2.2),PR);cx((5.4,1.08,1.4),(1.4,.05,.08),AM);fones(5.4,1.7,2.25)
    refletor((-6.4,5,16),(0,0,6),'#6fd6c0',6);meio(k0)
def s_ilha(p,k0,perto):
    if p.get('props')!='limpo':mesa(0,5.4,13.5,2.6,4.3);monitor(-4.7,5.2,5.15,4.6,2.8,'linha',.22);monitor(4.7,5.2,5.15,4.6,2.8,'quadro',-.22);fones(-1.9,4.6,4.4)
    refletor((6.4,6,16),(0,0,6),'#9a86ff',6);meio(k0)
def s_producao(p,k0,perto):
    if p.get('props')!='limpo':mesa(5.6,3.4,3.6,2,4.2);cx((5.2,3.2,4.36),(1.3,1.7,.08),MD,.2);cx((5.2,3.2,4.41),(1.1,1.4,.03),PA,.2,ch=.004);cil((6.2,3.9,4.3),(6.2,3.9,5.),.27,AM,.33);caixas(-5.8,3.4,.15)
    refletor((-6.4,6,16),(0,0,6),'#ff9a5a',6);meio(k0)
def s_neutro(p,k0,perto):meio(k0)
# cena que será filmada na aula de cor: escritório à noite com janela e luminária
def s_escritorio(p,k0,perto):
    mesa(0,4.4,9.5,2.4,3.9);cx((0,12.3,10.5),(7.4,.1,7.2),LZ(.36,'#ffc98a'),ch=.001)
    for x in(-3.7,-1.25,1.25,3.7):cx((x,12.2,10.5),(.2,.2,7.4),PR)
    for z in(6.9,10.5,14.1):cx((0,12.2,z),(7.6,.2,.2),PR)
    for x,h in((-5.6,1),(6.2,-1)):
        cil((x,5.6,0),(x,5.6,1.7),.75,relevo('#8a4a2c',.6,.3,1.5),.95);r=np.random.default_rng(int(x*9)%97)
        for i in range(16):a=r.uniform(0,6.3);l=r.uniform(1.6,3.);fio([(x,5.6,1.6),(x+.5*l*math.cos(a),5.6+.5*l*math.sin(a),1.6+l*1.1),(x+l*math.cos(a),5.6+l*math.sin(a),1.6+l*.9)],.11,relevo('#3d6a45',.5,.2,2))
    cil((3.2,4.4,4.),(3.2,4.4,6.),.07,ME);cil((3.2,4.4,5.8),(3.2,4.4,6.9),.85,LZ(1.1,'#ffd08a'),.5);cx((-2.8,4.2,4.2),(1.9,1.3,.28),relevo('#7a2f2a',.6,.2,2),.2);cx((-2.7,4.2,4.45),(1.7,1.2,.2),AM,-.1);meio(k0)
# ---------- cenários especiais (não usam a sala padrão)
def marca(nome,k0):
    for o in list(sc.collection.objects)[k0:]:
        if o.type!='LIGHT':o['camada']=nome
def _n():return len(sc.collection.objects)
def ceu(a,b,c=None,y=120,l=400,estrelas=0):
    """céu em degradê: a embaixo, b em cima"""
    m=bpy.data.materials.new('ceu');m.use_nodes=True;t,bb=_no(m);n=t.nodes.new;bb.inputs['Base Color'].default_value=(0,0,0,1);bb.inputs['Specular IOR Level'].default_value=0;tc=n('ShaderNodeTexCoord');sx=n('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sx.inputs[0]);r=n('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.40;e[0].color=(*lin(a),1);e[1].position=.62;e[1].color=(*lin(b),1)
    if c:q=e.new(.5);q.color=(*lin(c),1)
    t.links.new(sx.outputs['Z'],r.inputs[0]);t.links.new(r.outputs[0],bb.inputs['Emission Color']);bb.inputs['Emission Strength'].default_value=1;cx((0,y,0),(l,.1,l),m,ch=.001);rr=np.random.default_rng(6)
    for i in range(estrelas):esf((rr.uniform(-60,60),y-2,rr.uniform(-60,75)),rr.uniform(.05,.24),LZ(1.,'#fff6e0'))
def sol(e=4.,d=(-.5,.7,-.6),c='#ffd9a0',ang=.03):
    l=bpy.data.lights.new('sol','SUN');l.energy=e;l.angle=ang;l.color=tuple(lin(c));o=bpy.data.objects.new('sol',l);sc.collection.objects.link(o);o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler()
def morro(y,z,amp,c,seed,l=90,p=6,suave=1.,per=None):
    r=np.random.default_rng(seed);x=np.linspace(-l/2,l/2,160);h=np.zeros(160);f=[1,2,3,5,8,13]
    for i,q in enumerate(f):h+=np.sin(x*2*np.pi*q/(per or l*.7)+r.uniform(0,6))*amp/(q**suave)
    ys=np.linspace(0,1,14);v=[];fc=[]
    for j,u in enumerate(ys):
        for i in range(160):v.append((x[i]+r.normal()*.05*amp,y-p*(1-u)+r.normal()*.12*amp,(z+h[i])*u-.6*(1-u)+r.normal()*.05*amp))
    for j in range(13):
        for i in range(159):a=j*160+i;fc.append((a,a+1,a+161,a+160))
    m=bpy.data.meshes.new('m');m.from_pydata(v,[],fc);return _o(m,relevo(c,.9,.7,.5),suave=True)
def arvore(x,y,h,c,seed=1):
    r=np.random.default_rng(seed);cil((x,y,-.5),(x+.1*h*r.uniform(-.4,.4),y,h*.55),.045*h,relevo('#5a3a26',.8,.5,3),.03*h)
    for i in range(7):esf((x+r.uniform(-.2,.2)*h,y+r.uniform(-.1,.1)*h,h*(.55+r.uniform(0,.4))),h*r.uniform(.13,.22),relevo(c,.8,.9,2.2),(1,1,.85))
def x_paisagem(p):
    mundo(.9);ceu('#ffd59a','#5f86b8','#f6b884');sol(5.,(.6,.75,-.42));area((-10,-14,16),(0,0,6),2500,6,'#ffe8cc');k=_n();morro(70,13,5,'#7384a6',3,l=190,suave=.9);marca('montanha',k);k=_n();morro(34,7.0,1.6,'#6f8f5c',8,l=110);morro(26,5.,1.3,'#5b7e49',11,l=100);marca('colina',k);k=_n()
    for i in range(-5,6):arvore(i*4.2,11,6.6 if i%2 else 7.6,'#4c7038' if i%2 else '#6d7f35',40+i%2)
    marca('arvore',k);k=_n()
    for i in range(-3,4):cil((i*7.,4,-3),(i*7.,4,13.5),.16,relevo('#4a3526',.8,.4,3));cx((i*7.,4,12.4),(2.6,.16,.2),relevo('#4a3526',.8,.4,3));[cil((i*7.+q,4,12.5),(i*7.+q,4,12.9),.08,PA) for q in(-1.1,1.1)]
    for q in(-1.1,1.1):cil((-40,4,12.85),(40,4,12.85),.03,PR)
    marca('poste',k);cx((0,10,-.2),(200,60,.2),relevo('#7c7a42',.95,.9,1.2))
def roda(x,y,z,r,p=.5):
    """roda de liga leve, eixo em y"""
    B=relevo('#17171b',.7,.5,3);cil((x,y-p/2,z),(x,y+p/2,z),r,B,n=96);cil((x,y-p/2-.02,z),(x,y-p/2+.02,z),r*.76,mat('#0d0d10',.5),n=96);al=relevo('#c9c6c0',.24,.05,3,verniz=.6,me=.9)
    for i in range(48):a=i*np.pi/24;cx((x+r*.98*np.cos(a),y,z+r*.98*np.sin(a)),(.07*r,p*.98,.10*r),B,ry=-a,ch=.01)
    n=bpy.data.meshes.new('t');M_=72;N_=10;v=[(x+(r*.76+r*.035*np.cos(b))*np.cos(a),y-p/2+r*.035*np.sin(b),z+(r*.76+r*.035*np.cos(b))*np.sin(a)) for a in np.linspace(0,2*np.pi,M_,False) for b in np.linspace(0,2*np.pi,N_,False)];n.from_pydata(v,[],[(i*N_+j,((i+1)%M_)*N_+j,((i+1)%M_)*N_+(j+1)%N_,i*N_+(j+1)%N_) for i in range(M_) for j in range(N_)]);_o(n,al,suave=True)
    for i in range(5):
        a=i*2*np.pi/5+np.pi/2;c,s=np.cos(a),np.sin(a);m2=AM if i==0 else al;cil((x+r*.12*c,y-p/2-.06*r,z+r*.12*s),(x+r*.75*c,y-p/2,z+r*.75*s),r*.085,m2,r*.065)
    cil((x,y-p/2-.12*r,z),(x,y,z),r*.17,al);cil((x,y-p/2-.13*r,z),(x,y-p/2-.11*r,z),r*.10,AM)
def x_roda(p):
    mundo(1.);ceu('#e8a766','#3b4a70','#d98a5c');sol(4.,(.5,.75,-.5));area((-8,-14,16),(0,0,6),3200,5,'#fff0dc');cx((0,20,-.1),(300,70,.2),relevo('#33322f',.85,.6,.8));k=_n();morro(40,6.5,1.6,'#7a6a52',5,l=140);marca('colina',k);k=_n();roda(0,1.2,4.75,4.6,1.5);marca('roda',k);k=_n()
    for i in range(-8,9):cx((i*6.,6.5,.02),(3.,.5,.03),PA)
    marca('faixa',k)
from cenarios_dados import CARRO
def x_carro(p):
    mundo(1.);ceu('#ffcf94','#4d6ba0','#ee9f72');sol(5.,(.5,.75,-.5));area((-8,-14,16),(0,0,3),3200,5,'#fff0dc');cx((0,0,-.1),(300,110,.2),relevo('#33322f',.6,.5,.8,verniz=.4));k=_n();morro(46,8.5,2.2,'#7f7c8c',5,l=150);marca('colina',k);k=_n()
    for i in range(-7,8):arvore(i*4.2,9,5.6,'#6d7f35',41)
    marca('arvore',k);k=_n();pf=[(-5.,1.0),(-5.15,2.1),(-4.7,2.75),(-2.6,3.0),(-1.4,4.35),(1.5,4.45),(3.1,3.15),(4.9,2.85),(5.25,2.2),(5.2,1.0),(4.35,1.0)]
    for cx_,s in((3.0,1),(-3.05,1)):
        arc=[(cx_+1.32*np.cos(a),1.18+1.32*np.sin(a)) for a in np.linspace(0,np.pi,14)];pf+=arc if cx_>0 else arc
    n=len(pf);v=[(x,-1.6,z) for x,z in pf]+[(x,1.6,z) for x,z in pf];m=bpy.data.meshes.new('c');m.from_pydata(v,[],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]);o=_o(m,relevo('#d98a10',.28,.0,1,verniz=1.,mancha=0));b=o.modifiers.new('b','BEVEL');b.width=.12;b.segments=4;b.limit_method='ANGLE';b.angle_limit=.6
    vd=mat('#0d1420',.06,.3)
    for q in([(-2.35,3.08),(-1.3,4.12),(-.1,4.17),(-.1,3.12)],[(.12,3.12),(.12,4.17),(1.38,4.2),(2.6,3.2)]):m=bpy.data.meshes.new('v');m.from_pydata([(x,-1.64,z) for x,z in q],[],[(0,1,2,3)]);_o(m,vd)
    cx((0,-1.63,1.1),(3.4,.05,.18),PR);cx((-4.95,-1.2,2.3),(.35,.7,.3),LZ(1.6,'#ff4a30'));cx((5.12,-1.1,2.3),(.3,.8,.34),LZ(2.2,'#fff2d0'));cx((.55,-1.66,2.85),(.5,.05,.08),ME);cx((0,0,.95),(10.,3.,.5),PR);txt('PIRES film_',(-.1,-1.66,2.0),.62,PR,ex=.01);marca('carro',k)
    for q in('r1','r2'):k=_n();roda(CARRO[q][0],-1.2,CARRO[q][1],CARRO['r'],.7);marca(q,k)
def x_estacao(p):
    mundo(.35);ceu('#26324a','#0c1220','#34405c',y=60);area((-9,-13,15),(0,3,5),2600,5,'#ffe2b8');area((8,3,15),(0,8,6),3000,4,'#9fc0ff');cx((0,-6,-.1),(90,18,.2),relevo('#2a2b30',.25,.2,.6,verniz=.8));cx((0,2.6,-.05),(90,.5,.25),relevo('#d9a520',.6,.3,2));cx((0,16,11),(90,.4,26),relevo('#3b4557',.8,.5,.5,'tijolo'))
    for i in range(-3,4):cx((i*8,15,8),(.9,.9,20),relevo('#252b38',.6,.3,.8));cx((i*8+4,15.6,9.),(3.4,.1,2.2),LZ(.7,'#ffdfa8'))
    cx((0,14.,15.6),(90,4,.5),PR);k=_n();T_=relevo('#b8b4ac',.3,.05,1.,verniz=1.,mancha=.03)
    cx((0,8,6.2),(90,5,9.4),T_,ch=.6);cx((0,5.45,4.0),(90,.1,.8),AM);cx((0,5.45,1.9),(90,.1,1.),PR)
    for i in range(-12,13):cx((i*3.2,5.44,7.6),(2.3,.12,2.7),LZ(.92,'#ffdf9a'),ch=.2);cx((i*3.2+1.6,5.42,6.),(.05,.06,8.6),PR,ch=.005);cil((i*3.2,5.3,1.3),(i*3.2,5.6,1.3),.42,ME)
    marca('trem',k)
def x_objeto(p):
    q=p['obj'];mundo(.6 if q!='nave' else .2);k=0
    if q in('osso',):ceu('#f3b27a','#4b6ea6','#f0c79a');sol(2.6,(.5,.8,-.4))
    elif q in('nave','lua'):ceu('#05060c','#070a16',estrelas=170);sol(3.,(.7,.55,-.35),'#fff4e0')
    elif q=='prato':cx((0,3,8),(60,.3,60),relevo('#6b4426',.45,.4,.5,verniz=.5));area((-9,-9,18),(0,0,8),2600,3,'#ffe2b8')
    elif q=='ralo':cx((0,3,8),(60,.3,60),relevo('#d8dad6',.2,.15,.6,'tijolo',verniz=1.));area((-9,-9,18),(0,0,8),3600,4,'#dfeaff')
    elif q=='olho':cx((0,3,8),(60,.3,60),relevo('#d98a62',.5,.25,1.2));area((-9,-9,18),(0,0,8),3400,4,'#fff0dc')
    elif q=='claquete':cx((0,3,8),(60,.3,60),relevo('#3a3742',.8,.5,.6,'tijolo'));area((-9,-9,18),(0,0,8),3600,4,'#fff0dc')
    area((8,-12,3),(0,0,8),900,5,'#c4d0ff');k=_n();O=(0,0,8)
    if q=='osso':
        b=relevo('#efe2c4',.6,.6,1.6);cil((0,0,5.),(0,0,11.),.42,b,.48)
        for z,s in((4.7,-1),(11.3,1)):
            for d in(-1,1):esf((d*.48,0,z+s*.15),.66,b,(1,.85,1.1))
    if q=='nave':
        w=relevo('#d9dadd',.35,.12,2.5,verniz=.5,mancha=.05);cil((0,0,5.),(0,0,11.),.52,w,.42);cil((0,0,11),(0,0,11.9),.42,w,.08);cil((0,0,4.2),(0,0,5.),.8,PR,.55);cil((0,0,4.1),(0,0,4.2),.6,LZ(2.4,'#ffb84a'))
        for z in(6.2,7.6,9.):cil((0,0,z),(0,0,z+.18),.60,AM)
        for s in(-1,1):cx((s*1.35,0,7.4),(1.9,.08,1.5),mat('#1a2a55',.2,.5));cil((0,0,7.4),(s*2.,0,7.4),.08,ME)
        for z in(8.2,9.6,10.2):esf((0,-.48,z),.11,LZ(1.6,'#ffe2a8'))
    if q in('prato',):
        c=relevo('#f2efe8',.12,.0,1,verniz=1.,mancha=0);cil((0,2.2,8),(0,1.7,8),2.6,c,3.4,n=96);cil((0,1.69,8),(0,1.72,8),2.3,relevo('#e4dfd4',.12,0,1,verniz=1.,mancha=0),n=96)
    if q=='lua':esf((0,2,8),3.4,relevo('#cfcac0',.95,1.6,.7,mancha=.2))
    if q=='ralo':
        cil((0,2.6,8),(0,2.3,8),3.4,ME,3.2,n=96);cil((0,2.29,8),(0,2.32,8),2.9,mat('#8f9196',.25,1),n=96)
        for r_,n_ in((0,1),(.9,6),(1.75,12),(2.5,18)):
            for i in range(n_):a=i*2*np.pi/n_;cil((r_*np.cos(a),2.27,8+r_*np.sin(a)),(r_*np.cos(a),2.28,8+r_*np.sin(a)),.26,mat('#020203',.9))
    if q=='olho':
        esf((0,2.6,8),3.4,relevo('#f3ece2',.08,0,1,verniz=1.,mancha=0),(1,.5,1));cil((0,.98,8),(0,.86,8),1.75,mat('#2b150c',.3),n=96)
        for i in range(60):a=i*np.pi/30;cil((.75*np.cos(a),.85,8+.75*np.sin(a)),(1.62*np.cos(a),.86,8+1.62*np.sin(a)),.05,mat('#8a4d22' if i%2 else '#b06a30',.3))
        cil((0,.84,8),(0,.82,8),.82,mat('#020202',.05),n=64);esf((.75,.6,8.85),.26,LZ(2.,'#ffffff'))
        for s,h in((1,1.9),(-1,2.4)):
            m=relevo('#c9764e' if s>0 else '#d98a62',.5,.2,1.2);n=60;xs=np.linspace(-4.4,4.4,n);v=[];f=[]
            for x in [-18,*xs,18]:z=h*np.sqrt(max(0,1-(x/4.4)**2));v+=[(x,.3,8+s*z),(x,.4,8+s*20)]
            for i in range(n+1):f.append((2*i,2*i+1,2*i+3,2*i+2))
            me=bpy.data.meshes.new('p');me.from_pydata(v,[],f);_o(me,m);fio([(x,.25,8+s*h*np.sqrt(max(0,1-(x/4.4)**2))) for x in xs[::3]],.13 if s>0 else .05,PR)
    if q=='claquete':claquete(1.8,1.,9.3,0,2.3)
    marca('obj',k)
def x_corredor(p):
    v=p.get('tomada','a');T=('#ffc27a','#ffe2b8') if v=='a' else ('#6fa8ff','#cfe0ff');mundo(.5);area((-10,-13,15),(0,3,6),3000,5,T[1]);area((7,2,16),(0,9,6),3200,5,T[0]);area((-7,2,16),(0,9,6),2600,5,T[0]);cx((0,0,-.1),(120,60,.2),relevo('#1f1d23',.16,.05,.5,verniz=1.));k=_n();cx((0,13,14),(120,.4,34),relevo('#4b4552',.7,0,.6,mancha=0))
    for i in range(-20,21):cx((i*2.,12.5,14),(.55,.7,34),relevo('#38333f',.6,.0,.6,mancha=0));cx((i*2.+1,12.72,9.),(.10,.1,16.),LZ(.75,T[0]),ch=.01)
    cx((0,12.4,1.),(120,.5,2.),PR);marca('parede',k);k=_n()
    if v=='a':cx((0,12,10.4),(5.6,.3,2.),PR);txt('CENA 1',(0,11.8,10.4),1.35,LZ(1.05))
    else:cx((0,12,10.4),(5.6,.3,2.),PR);txt('CENA 2',(0,11.8,10.4),1.35,LZ(1.05,'#8fd0ff'))
    marca('letreiro',k)
    for o in list(sc.collection.objects)[k:]:o.visible_shadow=False;o.visible_diffuse=False
    k=_n();cx((0,-9,8),(5.4,2,30),relevo('#2b2730',.7,.6,.8));sc.collection.objects[-1].visible_shadow=False;sc.collection.objects[-1].visible_diffuse=False;marca('coluna',k)
def x_rua(p):
    """rua estreita à noite, molhada, com postes e janelas acesas (o vulto entra na montagem, em rota.py)"""
    mundo(.16);ceu('#1b2540','#070a14','#121a30',y=170,estrelas=40);cx((0,60,-.1),(60,240,.2),relevo('#23262d',.22,.35,.5,verniz=.9))
    for s in(-1,1):
        cx((s*8.6,60,.12),(4.,240,.34),relevo('#4a4a50',.7,.4,.7));P_=[('#5a3f3a',18),('#3f4657',24),('#54483a',16),('#3b3f4c',27),('#5b4540',20),('#404759',25)]
        for i,(c,h) in enumerate(P_ if s<0 else P_[::-1]):
            y=5+i*15;w=s*(10.6+3);cx((w,y,h/2),(6,14.6,h),relevo(c,.8,.6,.5));cx((s*10.55,y,h),(.6,14.9,.6),PR);f=s*10.56
            for j in range(3):
                for z in np.arange(8.5,h-2,5.6):
                    on=(i*7+j*3+int(z))%5<2;yj=y-4.6+j*4.6;cx((f,yj,z),(.14,2.3,3.1),relevo('#1c1a1f',.6,.2,1));cx((f-s*.05,yj,z),(.14,1.9,2.7),LZ(.85,'#ffc98a') if on else mat('#101725',.12));cx((f-s*.09,yj,z),(.1,.12,2.7),PR);cx((f-s*.2,yj,z-1.7),(.6,2.7,.18),PA)
            cx((f,y-3,3.),(.2,3.,6.),relevo('#3a2a22',.6,.4,1));cx((f,y+3,3.2),(.2,5.,4.6),relevo('#2b2e35',.45,.6,3.));cx((f-s*.6,y+3,5.9),(1.6,5.4,.16),relevo('#7a3a30' if i%2 else '#2f5a4c',.7,.3,1),ry=s*.3)
    for i,y in enumerate((13,34,58,84)):
        s=1 if i%2 else -1;x=s*7.3;cil((x,y,0),(x,y,17),.14,PR,.09);cil((x,y,0),(x,y,1.2),.3,PR,.2);cil((x,y,17),(x-s*2.4,y,17.5),.09,PR);cx((x-s*2.7,y,17.4),(1.5,.6,.22),PR);cx((x-s*2.7,y,17.25),(1.2,.46,.1),LZ(3.2,'#ffc070'));area((x-s*2.7,y,17.),(x-s*3.2,y,0),2600 if i<2 else 3800,1.4,'#ffb765')
    area((-8,-13,15),(0,4,4),1100,5,'#ffe0b4');area((9,-6,12),(0,14,5),700,6,'#7f9cff')
    cx((0,150,14),(70,3,28),relevo('#10141f',.9,.2,.5))
def x_carro_dentro(p):
    """dentro do carro à noite, visto pelo para-brisa: rua desfocada, traseira ('casco'), bancos ('bancos') e painel ('painel', na frente do motorista)"""
    mundo(.22);ceu('#1c2744','#070a14','#16203a',y=170);r=np.random.default_rng(5)
    for i in range(130):
        s=-1 if i%2 else 1;y=r.uniform(40,150);esf((s*r.uniform(3,60),y,r.uniform(3,34)),r.uniform(.5,1.3),LZ(r.uniform(1.2,2.6),['#ffb765','#ffd9a0','#ff6a4a','#8fb4ff','#ffc070'][i%5]))
    cx((0,60,-1),(200,240,.2),relevo('#1b1e26',.25,.3,.6,verniz=.8));area((-7,-13,14),(0,2,6),1500,4,'#ffe0b4');area((9,-9,12),(0,4,6),900,6,'#7f9cff');area((0,3,14.4),(0,4,5),260,3,'#ffd9a0')
    P1=relevo('#1f2027',.6,.35,2.);P2=relevo('#454653',.7,.5,3.);k=_n()
    cx((0,9,1.6),(16,1.4,10.4),P2,ch=.5);cx((0,9.6,14.6),(18,6,1.4),P1,ch=.5)
    for s in(-1,1):cx((s*8.6,9,9),(2.2,1.6,12),P1,ry=s*.22,ch=.4);cx((s*8.4,5,3.5),(1.6,12,7.5),P1,ch=.4);cx((s*3.6,8.6,7.6),(2.6,.9,1.9),P2,ch=.45)
    marca('casco',k);k=_n()
    for s in(-1,1):
        cx((s*2.9,1.7,3.2),(4.,1.3,7.6),P2,ch=.6);cx((s*2.9,1.6,8.0),(2.1,.9,1.6),P2,ch=.4)
        for q in(-.6,.6):cil((s*2.9+q,1.7,6.8),(s*2.9+q,1.7,7.6),.09,ME)
    marca('bancos',k);k=_n()
    cx((0,-3.4,.0),(20,3.4,5.4),P1,ch=.7);cx((2.9,-2.6,2.9),(3.2,1.6,.7),P1,ch=.3);n=48;xc,zc,R_=2.9,3.9,1.8;y0=-2.1
    fio([(xc+R_*np.cos(a),y0-.35*np.sin(a),zc+R_*np.sin(a)) for a in np.linspace(0,2*np.pi,n)],.20,relevo('#141419',.45,.3,3.))
    for a in(0.,np.pi,-np.pi/2):cil((xc,y0,zc),(xc+R_*np.cos(a),y0-.35*np.sin(a),zc+R_*np.sin(a)),.16,P1)
    cil((xc,y0-.12,zc),(xc,y0+.1,zc),.55,P1)
    for s in(-1,1):cx((s*7.4,-3.6,9.4),(1.1,1.,15),P1,ry=s*-.12,ch=.3)
    cx((0,-3.6,16.2),(18,1.4,1.4),P1,ch=.4);cx((.0,-3.2,14.6),(2.6,.3,.8),P2,ch=.25);marca('painel',k)
def x_verde(p):
    c=p.get('pano','#1fae45');mundo(.8);area((-9,-13,14),(0,2,7),2300,7,'#ffffff');area((9,-13,14),(0,2,7),1900,7,'#ffffff');area((0,2,17),(0,8,6),1300,8,'#ffffff');cx((0,0,-.12),(90,60,.2),relevo('#2a282e',.3,.1,.5,verniz=.6));cx((0,14,14),(90,.4,40),relevo('#3a3742',.8,.5,.62,'tijolo'))
    rg=p.get('vinco',0);nx,nz=160,90;v=[];f=[];r=np.random.default_rng(3);fs=[(r.uniform(.8,3.),r.uniform(-1.2,1.2),r.uniform(0,6)) for _ in range(7)]
    for j in range(nz):
        for i in range(nx):
            x=-8.2+16.4*i/(nx-1);s=j/(nz-1)*24;ang=min(1,s/6);z=(s-4.) if s>7 else 3.*(s/7)**2.2;y=11.5 if s>7 else 11.5-9*(1-s/7);d=sum(np.sin(a*x+b*s*.6+q) for a,b,q in fs)*rg;v.append((x,y+d,z+.04))
    for j in range(nz-1):
        for i in range(nx-1):a=j*nx+i;f.append((a,a+1,a+nx+1,a+nx))
    m=bpy.data.meshes.new('p');m.from_pydata(v,[],f);_o(m,relevo(c,.95,.15,3.,mancha=.02),suave=True);cil((-9,11.4,20),(9,11.4,20),.14,ME);k=_n();softbox(-6.4,1.5,10.6,1,2.6,c='#ffffff',e=1.1);softbox(6.4,1.5,10.6,-1,2.6,c='#ffffff',e=1.1);meio(k)
# ---------- doze passos: a mesma sala ganhando acabamento
def passo(n,p):
    """n = quantos itens já entraram: 1 material, 2 relevo, 3 alfa, 4 sombra, 5 IBL, 6 emissivo, 7 espelho, 9 verniz (8, 10, 11, 12 entram na montagem)"""
    mundo(.42 if n>=5 else 0);sala('ilha' if n else 'neutro',1.,neon=True);luz_sala('ilha' if n else 'neutro',1. if n else .30);k0=_n();cx((-4.7,4,1.3),(2.6,2.2,2.6),relevo('#3a2f52',.5,.2,1));esf((-4.7,3.8,4.),1.45,relevo('#c8381e',.42,.0,1.,mancha=0));cx((5.0,4.5,1.8),(2.6,2.2,3.6),relevo('#3a2f52',.5,.2,1));cil((5.0,4.2,3.6),(5.0,4.2,5.7),1.1,relevo('#d9b36a',.28,.1,1.,me=1),.6);refletor((6.4,6,14.),(0,0,6),'#9a86ff',4)
    if n<5:
        area((0,-20,14),(0,5,8),5200 if n else 900,14,'#ffffff')
    cinza=mat('#8f8d94',.9)
    for o in sc.collection.objects:
        if o.type not in('MESH','CURVE','FONT') or o==None or not o.data.materials:continue
        if o in [x for x in ()]:continue
        m=o.data.materials[0]
        if m is None or not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes or o.name in('nina','caio','lia','teo','bento','dora'):continue
        b=m.node_tree.nodes['Principled BSDF']
        if n<1:o.data.materials[0]=cinza;continue
        c=None
        def copia():
            nonlocal m,b,c
            if c is None:c=m.copy();m=c;b=m.node_tree.nodes['Principled BSDF'];o.data.materials[0]=c
        if n<2 and b.inputs['Normal'].is_linked:copia();m.node_tree.links.remove(b.inputs['Normal'].links[0])
        if n>=2 and b.inputs['Normal'].is_linked:nb=b.inputs['Normal'].links[0].from_node;nb.inputs['Strength'].default_value=min(1,nb.inputs['Strength'].default_value*1.6);nb.inputs['Distance'].default_value=.26
        if n<3 and b.inputs['Alpha'].is_linked:copia();m.node_tree.links.remove(b.inputs['Alpha'].links[0]);b.inputs['Alpha'].default_value=1
        if n<6 and b.inputs['Emission Strength'].default_value>0:copia();cor=list(b.inputs['Emission Color'].default_value);b.inputs['Emission Strength'].default_value=0;b.inputs['Base Color'].default_value=[v*.55 for v in cor[:3]]+[1]
        if b.inputs['Coat Weight'].default_value>0 and n<7:
            copia();b.inputs['Coat Weight'].default_value=0
            for l in list(b.inputs['Roughness'].links):m.node_tree.links.remove(l)
            b.inputs['Roughness'].default_value=.9
        if n>=9 and abs(b.inputs['Base Color'].default_value[0])>=0 and o.type=='MESH' and len(o.data.vertices)>800 and o.location.x<-4 and o.location.z>3.5:copia();b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.02
    if n<4:
        for l in bpy.data.lights:l.use_shadow=False
    else:
        for l in bpy.data.lights:l.use_shadow=True
