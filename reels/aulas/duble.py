"""Dublê do ator nas placas: a arte do rig recortada num plano. Só faz sombra e reflexo no cenário (a câmera não o vê)."""
import os,sys,bpy,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../3d/rig')
class Duble:
    def __init__(s,q):
        import rig;w,h=940,1180;L,_,_=rig.boneco(q,dict(rig.NEUTRA,esq=(77,-6,4),dir=(77,-6,4)),E=1.,tam=(w,h),orig=(w/2,h-35));D=np.zeros((h,w,4),np.float32)
        for C in L:D=C+D*(1-C[...,3:]/255)
        D=D/255;D[...,:3]=D[...,2::-1]/np.maximum(D[...,3:],.004);im=bpy.data.images.new('d_'+q,w,h,alpha=True);im.pixels.foreach_set(np.clip(D[::-1],0,1).astype(np.float32).ravel());im.pack()
        m=bpy.data.materials.new('d');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im;t.links.new(x.outputs[0],b.inputs['Base Color']);t.links.new(x.outputs[1],b.inputs['Alpha']);b.inputs['Roughness'].default_value=.8
        e=rig.EIXO_X[q];g=bpy.data.meshes.new('d');g.from_pydata([(e-w/200,0,-.35),(e+w/200,0,-.35),(e+w/200,0,h/100-.35),(e-w/200,0,h/100-.35)],[],[(0,1,2,3)]);u=g.uv_layers.new()
        for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=c
        g.materials.append(m);s.o=bpy.data.objects.new('d',g);bpy.context.scene.collection.objects.link(s.o)
    def rosto(s,**k):pass
    def pose(s,x=0,y=0,giro=0,**k):s.o.location=(x,y,0)
