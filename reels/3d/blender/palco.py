"""Palco 3D da Pires Film: materiais, equipamentos, luzes e personagens parados."""
import os,bpy,numpy as np
from mathutils import Vector as V
PASTA="."
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;AMB='#FFB000';M={}
def lin(c):c=np.array([int(c[i:i+2],16)/255 for i in(1,3,5)])if isinstance(c,str)else c;return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def mat(c,r=.5,me=0,e=0):
    k=(c,r,me,e)
    if k not in M:
        m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];q=(*lin(c),1);b.inputs['Base Color'].default_value=q if e<1 or me else (.01,.01,.01,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=me;b.inputs['Emission Color'].default_value=q;b.inputs['Emission Strength'].default_value=e;M[k]=m
    return M[k]
PR=mat('#17161a',.42);GR=mat('#3a383f',.5);ME=mat('#8b8a90',.3,1);AM=mat(AMB,.45);PA=mat('#efe6d6',.7);LZ=lambda e=6,c=AMB:mat(c,.5,0,e);MD=mat('#6b4426',.55)
def _o(m,mt,p=(0,0,0),suave=False):
    o=bpy.data.objects.new('o',m);sc.collection.objects.link(o);o.location=p;m.materials.append(mt)
    if suave:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    return o
def cx(p,t,mt,rz=0,rx=0,ch=.05,ry=0):
    m=bpy.data.meshes.new('c');a=[(x*t[0]/2,y*t[1]/2,z*t[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)];m.from_pydata(a,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);o=_o(m,mt,p);o.rotation_euler=(rx,ry,rz);b=o.modifiers.new('b','BEVEL');b.width=min(ch,min(t)*.3);b.segments=3;return o
def cil(a,b,r,mt,r2=None,n=40,tampa=True):
    a,b=V(a),V(b);d=b-a;q=d.to_track_quat('Z','Y');r2=r if r2 is None else r2;th=np.linspace(0,2*np.pi,n,endpoint=False);v=[a+q@V((r*np.cos(t),r*np.sin(t),0)) for t in th]+[b+q@V((r2*np.cos(t),r2*np.sin(t),0)) for t in th];f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+([tuple(range(n))[::-1],tuple(range(n,2*n))] if tampa else []);m=bpy.data.meshes.new('c');m.from_pydata(v,[],f);o=_o(m,mt);[setattr(p,'use_smooth',len(p.vertices)==4) for p in m.polygons];return o
def esf(p,r,mt,e=(1,1,1)):
    import bmesh;m=bpy.data.meshes.new('e');b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=40,v_segments=24,radius=r);b.to_mesh(m);b.free();o=_o(m,mt,p,True);o.scale=e;return o
def fio(ps,r,mt):
    c=bpy.data.curves.new('f','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;s=c.splines.new('NURBS');s.points.add(len(ps)-1);[setattr(s.points[i],'co',(*p,1)) for i,p in enumerate(ps)];s.use_endpoint_u=True;s.order_u=4;o=bpy.data.objects.new('f',c);sc.collection.objects.link(o);c.materials.append(mt)
FONTE='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
def txt(s,p,t,mt,rz=0,al='CENTER',ex=.02):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=t;c.align_x=al;c.align_y='CENTER';c.extrude=ex;c.font=bpy.data.fonts.load(FONTE,check_existing=True);o=bpy.data.objects.new('t',c);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(np.pi/2,0,rz);c.materials.append(mt)
def area(p,alvo,e,s,c,s2=None):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;l.color=tuple(lin(c));o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(V(alvo)-V(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
    if s2:l.shape='RECTANGLE';l.size_y=s2
# ---------- equipamentos
def tripe(x,y,z,r=1.5,mt=None):
    for a in(.5,2.6,4.7):cil((x+r*np.cos(a),y+r*np.sin(a),.06),(x,y,z*.86),.07,mt or PR);esf((x+r*np.cos(a),y+r*np.sin(a),.08),.12,PR)
    cil((x,y,z*.6),(x,y,z),.09,ME)
def softbox(x,y,z,d=1,t=2.6,c='#ffdfb0',e=1.25):
    tripe(x-1.1*d,y+1.3,z-.3);a=np.radians(-38*d);R=lambda u,v_,k:V((x+u*np.cos(a)-k*np.sin(a)*-1,y+u*np.sin(a)-k*np.cos(a),z+v_));n=bpy.data.meshes.new('s');q=[(-t/2,-t*.65),(t/2,-t*.65),(t/2,t*.65),(-t/2,t*.65)];vs=[R(u*.22,v_*.22,-1.1) for u,v_ in q]+[R(u,v_,0) for u,v_ in q];n.from_pydata(vs,[],[(0,1,2,3)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]);_o(n,PR);n=bpy.data.meshes.new('s2');n.from_pydata([R(u*.96,v_*.96,.02) for u,v_ in q],[],[(0,1,2,3)]);_o(n,LZ(e,c));cil(R(0,0,-1.8),R(0,0,-1.),.3,GR)
def refletor(p,alvo,c=AMB,e=9):
    p,d=V(p),(V(alvo)-V(p)).normalized();cil(p-d*.7,p+d*.5,.42,PR,.55);cil(p+d*.42,p+d*.46,.5,LZ(e,c));u=d.cross(V((0,0,1))).normalized();z=u.cross(d)
    for k in(z,-z,u,-u):
        o=k.cross(d);n=bpy.data.meshes.new('a');a=p+d*.5+k*.55;n.from_pydata([a-o*.45,a+o*.45,a+d*.55+k*.4+o*.6,a+d*.55+k*.4-o*.6],[],[(0,1,2,3)]);_o(n,PR)
def camera_cine(x,y,z,giro=0,base=True):
    if base:tripe(x,y,z-.55,1.6)
    k0=len(sc.collection.objects);cx((0,0,0),(1.05,1.9,1.15),PR);cx((0,0,.66),(.3,1.5,.16),GR);cx((.56,.1,.05),(.06,1.2,.7),GR);fio([(.6,-.4,-.2),(.6,-.1,.0),(.6,.2,.0),(.6,.5,.2)],.025,LZ(3));esf((.61,-.4,-.2),.055,LZ(3));cil((0,-.95,0),(0,-1.9,0),.42,GR,.46);cil((0,-1.35,0),(0,-1.5,0),.5,AM);cil((0,-1.88,0),(0,-1.93,0),.38,mat('#1a2440',.05,.2));cx((0,-2.15,.05),(1.35,.5,1.1),PR);cil((0,-2.38,.02),(0,-2.42,.02),.4,mat('#0b1020',.04,.3))
    for a in(-.45,.35):cil((-.08,a+.1,1.45),(.12,a+.1,1.45),.5,PR);cil((-.1,a+.1,1.45),(-.12,a+.1,1.45),.16,AM);cil((.12,a+.1,1.45),(.15,a+.1,1.45),.16,AM)
    cx((-.75,.55,.45),(.4,.7,.32),GR);cil((0,0,-.95),(0,0,-.55),.32,GR);esf((-.3,-.97,.42),.06,LZ(8,'#ff3020'))
    e=bpy.data.objects.new('cam',None);sc.collection.objects.link(e)
    for o in list(sc.collection.objects)[k0:-1]:o.parent=e
    e.location=(x,y,z);e.rotation_euler=(0,0,giro)
def caixas(x,y,rz=0):
    cx((x,y,.75),(2.4,1.5,1.5),PR,rz);cx((x+.1,y,2.05),(1.9,1.3,1.05),GR,rz+.12)
    for z,l in((.75,2.42),(2.05,1.92)):cx((x,y,z+.12),(l,1.52 if z<1 else 1.32,.07),ME,rz+(0 if z<1 else .12))
    txt('PIRES film_',(x,y-.78,.45),.34,AM,rz)
def claquete(x,y,z,rz=0,t=1.):
    cx((x,y,z),(2*t,.1,1.35*t),PR,rz);cx((x,y,z+.80*t),(2*t,.12,.2*t),PA,rz);cx((x+.02,y,z+1.12*t),(2*t,.12,.2*t),PA,rz,ry=-.2)
    for i in range(4):cx((x+(-.72+.48*i)*t*np.cos(rz),y+(-.72+.48*i)*t*np.sin(rz)-.01,z+.80*t),(.2*t,.13,.2*t),PR,rz,ry=.45,ch=.005)
    q=lambda dx,dz:(x+dx*t*np.cos(rz)+.07*np.sin(rz),y+dx*t*np.sin(rz)-.07*np.cos(rz),z+dz*t);txt('PIRES film_',q(0,.32),.27*t,AM,rz);txt('CENA 1   TOMADA 3',q(0,-.08),.15*t,PA,rz);cx(q(0,.12),(1.7*t,.02,.015),PA,rz,ch=.001);txt('EQUIPE',q(0,-.38),.17*t,PA,rz)
def cadeira(x,y,rz=0,nome='DIREÇÃO'):
    R=lambda a,b,c:(x+a*np.cos(rz)-b*np.sin(rz),y+a*np.sin(rz)+b*np.cos(rz),c)
    for s in(-1,1):
        for a,b in((-.9,.9),(.9,-.9)):cil(R(a,s*.8,.05),R(b,s*.8,3.3),.085,MD)
        cil(R(s*1.05,-.85,4.1),R(s*1.05,.95,4.1),.11,MD);cil(R(s*.95,.85,3.2),R(s*.95,.95,6.3),.085,MD);cil(R(s*.95,-.8,3.2),R(s*.95,-.8,4.1),.085,MD)
    cx(R(0,0,3.35),(2.,1.8,.12),AM,rz);cx(R(0,.95,5.7),(2.1,.08,1.1),AM,rz);txt(nome,R(0,.88,5.7),.36,PR,rz)
def mesa(x,y,l,p=2.,z=3.6,mt=None):
    cx((x,y,z),(l,p,.18),mt or MD)
    for a in(-1,1):
        for b in(-1,1):cx((x+a*(l/2-.2),y+b*(p/2-.2),z/2),(.16,.16,z-.1),PR)
def monitor(x,y,z,l,a,desenho,rz=0):
    R=lambda u,k,v_:(x+u*np.cos(rz)+k*np.sin(rz),y+u*np.sin(rz)-k*np.cos(rz),z+v_)
    cx(R(0,0,a/2),(l,.18,a),PR,rz);cx(R(0,.10,a/2),(l*.94,.02,a*.9),mat('#141218',.25,0,.6),rz,ch=.004);cx(R(0,-.1,-.3),(.3,.2,.9),GR,rz);cx(R(0,-.1,-.7),(1.3,.8,.08),GR,rz);r=np.random.default_rng(3)
    P_=lambda u,v_,lu,lv,c,e=2.2:cx(R(u*l*.94,.125,a/2+v_*a*.9),(lu*l*.94,.02,lv*a*.9),mat(c,.5,0,e),rz,ch=.003)
    if desenho=='linha':
        P_(-.22,.24,.48,.44,'#2c4a6a',1.);P_(-.30,.18,.1,.22,'#e0a070',1.);P_(.26,.24,.4,.44,'#26242c',1.)
        for i in range(4):P_(.26,.38-.09*i,.34-.05*i,.03,'#6a6672',1.)
        for k,c in enumerate((AMB,'#4f86c6','#57a773','#8d6bc0')):
            u=-.47
            while u<.44:d=r.uniform(.05,.19);d=min(d,.47-u);P_(u+d/2,-.10-.095*k,d-.008,.075,c,1.3);u+=d+r.choice([0,0,.03])
        P_(.08,-.24,.005,.46,'#ffffff',5)
    elif desenho=='quadro':
        P_(0,0,1,1,'#8a5a20',.7);P_(0,-.32,1,.36,'#2a1c14',.8);P_(.14,-.02,.1,.42,'#15110f',.6);P_(.14,.24,.07,.13,'#15110f',.6)
        for u in(-.167,.167):P_(u,0,.003,1,'#ffffff',1.2)
        for v_ in(-.167,.167):P_(0,v_,1,.005,'#ffffff',1.2)
        P_(-.42,.4,.03,.05,'#ff3020',5)
    else:
        for i in range(42):P_(-.46+.0225*i,0,.011,.08+.75*abs(np.sin(i*.55)*np.cos(i*.21))*r.uniform(.5,1),AMB if i%7 else '#fff2d0',2.4)
def vara(x,y,z):
    tripe(x,y,z);cil((x+1.6,y+.3,z-.7),(x-3.4,y-.7,z+1.2),.07,GR);p=V((x-3.4,y-.7,z+1.2));cil(p+V((-.1,-.1,-.1)),p+V((-1.5,-.35,-.75)),.27,mat('#57545c',.95));esf(p+V((-1.5,-.35,-.75)),.27,mat('#57545c',.95));esf(p+V((-.1,-.1,-.1)),.27,mat('#57545c',.95));cil(p+V((-.55,-.21,-.32)),p+V((-.68,-.24,-.40)),.29,AM);fio([(x+1.6,y+.3,z-.7),(x+2,y,z-2.5),(x+1.2,y-.4,1),(x+.6,y-.6,.05),(x-1,y-1.2,.05)],.04,PR)
def fones(x,y,z):
    t=np.linspace(0,np.pi,9);fio([(x+.55*np.cos(a),y,z+.3+.62*np.sin(a)) for a in t],.075,PR)
    for s in(-1,1):cil((x+s*.42,y,z+.3),(x+s*.68,y,z+.3),.33,PR);cil((x+s*.68,y,z+.3),(x+s*.71,y,z+.3),.2,AM)
def mesa_som(x,y,z):
    cx((x,y,z+.2),(2.6,1.5,.35),GR,rx=.16)
    for i in range(7):
        cx((x-1.02+.34*i,y-.2,z+.36),(.05,.75,.03),PR,rx=.16,ch=.004);cx((x-1.02+.34*i,y-.3+.35*np.sin(i*1.7),z+.41+.05*np.sin(i*1.7)),(.18,.13,.1),AM if i%3==0 else PA,rx=.16,ch=.02);cil((x-1.02+.34*i,y+.5,z+.45),(x-1.02+.34*i,y+.49,z+.58),.08,PA)
def quadro(x,y,z,l=6.4,a=4.):
    cx((x,y,z),(l,.15,a),mat('#2a2830',.8));cx((x,y-.04,z),(l+.2,.1,a+.2),MD);cx((x,y-.09,z),(l,.02,a),mat('#2a2830',.8),ch=.002);r=np.random.default_rng(5);C=[AMB,'#efe6d6','#e07a4a','#7fae8a','#6f9bd0']
    for i in range(6):
        cx((x-l/2+.65+i*(l-1.3)/5,y-.12,z+a/2-.3),(.7,.02,.05),PA,ch=.002)
        for j in range(3):
            if r.uniform()<.88:cx((x-l/2+.65+i*(l-1.3)/5+r.uniform(-.04,.04),y-.12,z+a/2-.95-j*.98),(.74,.02,.74),mat(C[r.integers(5)],.8),ry=r.uniform(-.07,.07),ch=.004)
def chip(x,y,z,t):
    m=mat(AMB,.4,0,1.05);cx((x,y,z),(1.5*t,.12,1.5*t),m,ch=.25*t);cx((x,y-.05,z),(1.05*t,.1,1.05*t),PR,ch=.15*t)
    for k in(-.42,0,.42):
        for a,b,c,d in((k,.92,.1,.3),(k,-.92,.1,.3),(.92,k,.3,.1),(-.92,k,.3,.1)):cx((x+a*t,y,z+b*t),(c*t,.1,d*t),m)
    q=lambda a,b:(x+((a*.72+13)/100-.5)*2*t,y-.16,z-((b*.72+12)/100-.5)*2*t);ps=[(34,86),(34,18),(60,18),(72,30),(72,42),(60,54),(34,54)]
    for a,b in zip(ps,ps[1:]):cil(q(*a),q(*b),.055*t,m);esf(q(*b),.055*t,m)
    esf(q(34,86),.11*t,m);cx((x+.32*t,y-.13,z-.38*t),(.16*t,.08,.2*t),m,ch=.005)
# ---------- personagens: arte 2D em relevo, recebendo a luz da cena
ARQ=dict(teo='m-magro',caio='m',bento='m-robusto',lia='f-magra',nina='f',dora='f-robusta')
arte=bpy.data.materials.new('arte');arte.use_nodes=True;_t=arte.node_tree;_b=_t.nodes['Principled BSDF'];_a=_t.nodes.new('ShaderNodeVertexColor');_a.layer_name='cor';_t.links.new(_a.outputs[0],_b.inputs['Base Color']);_t.links.new(_a.outputs[0],_b.inputs['Emission Color']);_b.inputs['Emission Strength'].default_value=.17;_b.inputs['Roughness'].default_value=.62;_b.inputs['Specular IOR Level'].default_value=.22
def pessoa(n,x,y=0,giro=0):
    d=np.load(f'{PASTA}/v-{ARQ[n]}.npz');v=d['v']/100;v=np.c_[v[:,0]-(v[:,0].min()+v[:,0].max())/2,-v[:,2],v[:,1]-v[:,1].min()]
    # assenta os dois pés no chão: o desenho tem o pé de trás um pouco mais alto
    b=v[:,2]<1.1;hx=np.histogram(v[b,0],60);c=(hx[1][1:]+hx[1][:-1])/2;mei=(c>np.quantile(v[b,0],.2))&(c<np.quantile(v[b,0],.8));cor=c[mei][np.argmin(hx[0][mei])]
    for s in(v[:,0]<cor,v[:,0]>=cor):k=np.clip((3.-v[:,2])/3.,0,1);v[:,2]-=np.where(s,v[s,2].min()*k*k*(3-2*k),0)
    f=d['f'].astype(np.int32);m=bpy.data.meshes.new(n);m.vertices.add(len(v));m.vertices.foreach_set('co',v.astype(np.float32).ravel());m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32));m.update();m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.color_attributes.new('cor','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[lin(d['c']),np.ones(len(v))].astype(np.float32).ravel());o=_o(m,arte,(x,y,0));o.rotation_euler=(0,0,np.radians(giro))
