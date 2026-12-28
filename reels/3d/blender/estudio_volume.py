"""uso: estudio_volume.py saida.png largura altura amostras giro_graus malha.npz ..."""
import sys,bpy,numpy as np,time
t0=time.time();import os;sai,w,h,am,giro=sys.argv[1],*map(int,sys.argv[2:5]),float(sys.argv[5]);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;OBJ=[];X=0;lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
mt=bpy.data.materials.new('arte');mt.use_nodes=True;t=mt.node_tree;b=t.nodes['Principled BSDF'];a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='cor';t.links.new(a.outputs[0],b.inputs['Base Color']);t.links.new(a.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.42;b.inputs['Roughness'].default_value=.6;b.inputs['Specular IOR Level'].default_value=.2
if os.environ.get('BARRO'):
    for l in list(t.links):
        if l.from_node==a:t.links.remove(l)
    b.inputs['Base Color'].default_value=(.62,.58,.55,1);b.inputs['Emission Strength'].default_value=0
for p in sys.argv[6:]:
    d=np.load(p);v=d['v']/100;v=np.c_[v[:,0],-v[:,2],v[:,1]-v[:,1].min()];lg=np.ptp(v[:,0]);f=d['f'].astype(np.int32);m=bpy.data.meshes.new('p');m.vertices.add(len(v));m.vertices.foreach_set('co',v.astype(np.float32).ravel());m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32));m.update();m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    c=m.color_attributes.new('cor','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.c_[lin(d['c']),np.ones(len(v))].astype(np.float32).ravel());m.materials.append(mt);o=bpy.data.objects.new('p',m);sc.collection.objects.link(o);OBJ.append(o);o.location=(X+lg/2,0,0);o.rotation_euler=(0,0,np.radians(giro));X+=lg+.35
def luz(p,e,s,c):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);from mathutils import Vector as Q;o.location=p;o.rotation_euler=(Q((X/2,0,5))-Q(p)).to_track_quat('-Z','Y').to_euler()
luz((X/2-9,-16,14),2300,9,(1,.95,.9));luz((X/2+10,8,12),1300,6,(1,.86,.74));luz((X/2-10,8,8),700,6,(.75,.82,1))
from mathutils import Vector as Q
bm=bpy.data.meshes.new('ch');L=80;A_=[(-L,0),(9,0)]+[(9+9*np.sin(a),9-9*np.cos(a)) for a in np.linspace(.08,np.pi/2,20)]+[(18,60)];bm.from_pydata([(x,y,z) for y,z in A_ for x in(-L,L)],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(A_)-1)]);bm.polygons.foreach_set('use_smooth',[True]*len(bm.polygons));g=bpy.data.materials.new('ch');g.use_nodes=True;g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.15,.20,1);bm.materials.append(g);sc.collection.objects.link(bpy.data.objects.new('ch',bm))
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.075,.072,.10,1);wd.node_tree.nodes['Background'].inputs[1].default_value=1.
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co;cd.lens=100;alt=max(11.2,(X+.3)*h/w);D=alt*100/(36*min(1,h/w) if h<w else 36);D=alt/h*w*100/36 if w>=h else alt*100/36;co.location=(X/2-.17,-D,6.6);co.rotation_euler=(Q((X/2-.17,0,5.15))-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.samples=am;sc.cycles.use_denoising=True;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.view_settings.view_transform='Standard';sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_persistent_data=True
# GIROS=ini:fim:passo gera um quadro por posição do balanço (ida e volta) em saida%03d.png
G=os.environ.get('GIROS')
if G:
    N,a0,p=map(int,G.split(':'));qs=[(f'{sai[:-4]}{k:03d}.png',giro*np.cos(np.pi*k/(N-1))) for k in range(a0,N,p)]
else:qs=[(sai,giro)]
for f_,g_ in qs:
    for o in OBJ:o.rotation_euler=(0,0,np.radians(g_))
    sc.render.filepath=os.path.abspath(f_);bpy.ops.render.render(write_still=True)
print('pronto',round(time.time()-t0,1),'s')
