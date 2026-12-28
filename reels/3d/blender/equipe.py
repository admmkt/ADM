"""Elenco Pires Film em cenários 3D. uso: equipe.py saida.png largura altura amostras cena pasta_das_malhas
cenas: equipe | caio | lia | teo | bento | nina | dora"""
import sys,os,bpy,time,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import palco;from palco import *
t0=time.time();sai,w,h,am,cena,pasta=sys.argv[1],*map(int,sys.argv[2:5]),*sys.argv[5:7];palco.PASTA=pasta
# ---------- estúdio
fundo={'equipe':'#2b2833','caio':'#33291f','lia':'#20242f','teo':'#2f2a26','bento':'#1f2b2a','nina':'#262036','dora':'#33261f'}[cena]
cx((0,0,-.1),(90,60,.2),mat('#29262c',.28));cx((0,13,12),(90,.4,30),mat(fundo,.85));cx((0,12.75,.4),(90,.1,.8),PR)
for i in range(-9,10):cx((i*3.4,12.76,12),(.05,.05,30),mat('#1d1b22',.9),ch=.005)
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.10,.10,.14,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.55
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
def filma(p,alvo,lente,foco):co.location=p;co.rotation_euler=(V(alvo)-V(p)).to_track_quat('-Z','Y').to_euler();cam.lens=lente;cam.dof.use_dof=True;cam.dof.focus_distance=foco;cam.dof.aperture_fstop=.15
if cena=='equipe':
    for n,x,y in(('teo',-9.4,.6),('lia',-6.1,0),('caio',-2.2,-.6),('nina',1.7,-.3),('bento',5.7,.5),('dora',10.1,.1)):pessoa(n,x,y)
    txt('PIRES',(-1.2,12.5,15.0),2.5,LZ(1.05),al='RIGHT',ex=.12);txt('film_',(-.6,12.5,15.0),2.5,LZ(1.,'#fff0d8'),al='LEFT',ex=.12);chip(-9.7,12.5,15.0,1.45)
    softbox(-15.2,2.5,9.4,1,3.);camera_cine(14.9,2.2,6.6,-.75);caixas(-12.8,5,.2);cadeira(-3.9,5.5,.15);vara(8,6,10.6);monitor(1.8,7,5.6,4.2,2.4,'linha');mesa(1.8,7,5,2.2,4.7);quadro(12.2,11.6,8,6.4,4)
    refletor((-8,8,17.5),(-3,0,5));refletor((9,8,17.5),(4,0,5));cil((-30,8,18.3),(30,8,18.3),.12,ME)
    area((-15,-13,14),(0,0,5),5200,6,'#fff0dc');area((14,-14,9),(2,0,5),1500,8,'#ccd6ff');area((-9,8.5,16),(-3,0,6),4200,3,'#ffc35a');area((10,8.5,16),(4,0,6),4200,3,'#ffc35a');area((0,9,19),(0,13,14),500,8,AMB)
    filma((0,-46,8.4),(0,0,7.5),55,46)
else:
    pessoa(cena,{'bento':0,'dora':0}.get(cena,0),0)
    T={'caio':'#ffb84a','lia':'#ffd9a0','teo':'#ffc066','bento':'#6fd6c0','nina':'#9a86ff','dora':'#ff9a5a'}[cena]
    if cena=='caio':cadeira(4.6,3.2,-.35);monitor(-5.4,4.2,5,4.4,2.6,'quadro',.35);mesa(-5.4,4.2,3.4,1.8,4.1,PR);claquete(-5.2,3.0,.75,.3,1.1);refletor((6,8,14.5),(0,0,6))
    if cena=='lia':softbox(-5.9,2.2,9.2,1,2.7);refletor((5.2,4,10.5),(0,0,6),'#8fb4ff',7);tripe(5.2,4.1,9.9);camera_cine(4.7,1.4,4.4,-.7)
    if cena=='teo':camera_cine(4.6,1.6,6.2,-.7);caixas(-5.2,2.6,.25);claquete(-5.1,2.5,3.4,.3,1.05);fio([(5,2,.1),(3,0,.1),(1,3,.1),(-2,2.2,.1),(-4,4,.1)],.06,AM)
    if cena=='bento':vara(6.2,3.6,10.2);mesa(-6.2,3.6,4,2.2,4);mesa_som(-6.2,3.5,4.1);monitor(-6.2,6.5,6.4,4.4,2.4,'onda');fones(5.2,1.2,2.2);cx((5.2,1.3,1.1),(2.,1.4,2.2),PR);cx((5.2,.62,1.4),(1.4,.05,.08),AM)
    if cena=='nina':mesa(0,5.4,13.5,2.6,4.3);monitor(-4.7,5.2,5.15,4.6,2.8,'linha',.22);monitor(4.7,5.2,5.15,4.6,2.8,'quadro',-.22);fones(-1.9,4.6,4.4);cx((3.2,4.4,4.45),(2.,.8,.1),GR);[cx((2.4+.27*i,4.2+.24*j,4.53),(.2,.18,.07),AM if (i,j)==(0,0) else PR,ch=.02) for i in range(7) for j in range(3)]
    if cena=='dora':quadro(-1.4,8.5,9.8,13.5,5.2);mesa(5.3,3,3.6,2,4.2);cx((4.7,2.9,4.36),(1.3,1.7,.08),MD,.2);cx((4.7,2.9,4.41),(1.1,1.4,.03),PA,.2,ch=.004);cx((5.8,2.7,4.36),(.5,.95,.08),PR,-.2);cil((5.7,3.5,4.3),(5.7,3.5,5.),.27,AM,.33);caixas(-6,3.4,.15)
    area((-10,-13,13),(0,0,6),3300,4.5,'#fff0dc');area((11,-10,8),(0,0,5),650,7,'#c4d0ff');area((7,7,14),(0,0,6.5),2600,2.5,T);area((-7,7,13),(0,0,6.5),1500,2.5,T);area((0,8,3),(0,13,9),800,6,T)
    L_=(1 if cena!='bento' and cena!='dora' else 1.04);filma((0,-36,8.),(0,0,6.75),92/L_,36.)
sc.render.engine='CYCLES';sc.cycles.samples=am;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.sample_clamp_indirect=6;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.filepath=os.path.abspath(sai);bpy.ops.render.render(write_still=True);print('pronto',cena,round(time.time()-t0,1),'s')
