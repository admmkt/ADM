"""Luz, câmera e render do estúdio."""
import bpy,sys,time,math
from mathutils import Vector
def limpa():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
def luz(p,alvo,tam,w,cor=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.shape='DISK';l.size=tam;l.energy=w;l.color=cor;o=bpy.data.objects.new('l',l);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(alvo)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
def estudio(fundo=(.075,.070,.088),alvo=(0,0,0),e=1.,chao=None):
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree;bg=n.nodes['Background'];bg.inputs[0].default_value=(.55,.52,.62,1);bg.inputs[1].default_value=.5
    a=Vector(alvo);k=e*e;luz(a+Vector((-3.6,-5.2,3.6))*e,a,3.2*e,760*k,(1,.94,.87));luz(a+Vector((4.2,-3.6,.6))*e,a,4*e,130*k,(1,.80,.70));luz(a+Vector((3.4,3.8,3.2))*e,a,2.2*e,420*k,(1,.90,.80));luz(a+Vector((-3.9,3.6,2.2))*e,a,2*e,210*k,(.78,.84,1))
    m=bpy.data.materials.new('fundo');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*fundo,1);b.inputs['Roughness'].default_value=.9;b.inputs['Specular IOR Level'].default_value=.1
    z=chao if chao is not None else a.z-30;pf=[];N=16;R=4.*e;y0=a.y+5*e
    for i in range(N+1):t=i/N*math.pi/2;pf.append((y0+R*math.sin(t),z+R*(1-math.cos(t))))
    pf=[(a.y-40*e,z)]+pf+[(y0+R,z+60*e)];v=[(x,y,c) for x in(-80*e,80*e) for y,c in pf];q=len(pf);me=bpy.data.meshes.new('f');me.from_pydata(v,[],[(i,i+1,i+1+q,i+q) for i in range(q-1)]);me.shade_smooth();me.materials.append(m);o=bpy.data.objects.new('fundo',me);s.collection.objects.link(o)
    if chao is None:o.hide_render=True;bg2=None
def camera(p,alvo,lente=85):
    c=bpy.data.cameras.new('c');c.lens=lente;o=bpy.data.objects.new('c',c);s=bpy.context.scene;s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(alvo)-Vector(p)).to_track_quat('-Z','Y').to_euler();s.camera=o;c.clip_end=1000;return o
def foto(arq,w,h,amostras=48,exp=0.):
    s=bpy.context.scene;r=s.render;r.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=amostras;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.transparent_max_bounces=6;c.sample_clamp_indirect=4
    r.resolution_x,r.resolution_y=w,h;r.resolution_percentage=100;r.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=exp;r.filepath=arq;t=time.time();bpy.ops.render.render(write_still=True);print(arq,round(time.time()-t,1),'s',flush=True)
