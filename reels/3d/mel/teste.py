"""folha de poses. uso: teste.py mel.npz pasta"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../blender',H+'/../../aulas']
import palco;from palco import *;import cenarios,math;from mel import Boneca
b=Boneca(sys.argv[1]);A=(0,0,5.5);area((-7,-12,15.5),A,2500,3.6,'#ffeeda');area((9,-9,9),A,620,7,'#c4d0ff');area((6.5,6.5,14.5),A,1150,2.2,'#ffc27a');area((-6.5,6.5,13.5),A,950,2.2,'#ffc27a');cenarios.mundo(.42);cx((0,6,5),(60,.2,40),mat('#2b3a5e',.8));cx((0,0,-.1),(60,40,.2),mat('#23202a',.4))
def mao(a,**k):return dict(alvo=a,**k)
PO=[(dict(),0,5.2,13),
(dict(giro=35,brD=mao((.45,.35,.05),cot=(.6,-.3,-1),dir=(.35,.2,1),palma=(-.2,1,.1),garra=.05,leque=1),boca=.7,sorri=.8,cab=(0,8,-6),col=(0,4,0)),0,5.2,13),
(dict(baixa=.42,qy=.05,quad=(14,0,0),col=(16,0,0),cab=(-24,0,0),brE=mao((.35,-.55,-.55),cot=(.4,-.4,.6)),brD=mao((.35,-.55,-.55),cot=(.4,-.4,.6)),estica=.92,sobr=-.4,sorri=.2),0,5.2,13),
(dict(z=.9,estica=1.12,peE=(-.02,-.12,.05,35),peD=(-.02,.05,.25,40),brE=mao((.45,.05,.85),dir=(.3,0,1),palma=(0,1,0),garra=0,leque=1),brD=mao((.45,.05,.85),dir=(.3,0,1),palma=(0,1,0),garra=0,leque=1),boca=1,sorri=1,sobr=1,cabelo=(0,0,.10,.05)),0,6.4,15),
(dict(boca=.0,sorri=.6),0,8.4,4.4),(dict(boca=.9,sorri=.7,larga=.7,sobr=.8,olhar=(.5,.2)),0,8.4,4.4),(dict(pisca=1,boca=.35,larga=.2),0,8.4,4.4),(dict(giro=32,pisca=.45,brava=.6,sorri=-.4),0,8.4,4.4),
(dict(brD=mao((.25,.45,.02),cot=(.8,-.2,-1),dir=(-.1,.1,1),palma=(0,1,0),aponta=1,garra=.9),brE=mao((.40,.42,-.30),cot=(.6,-.6,-.6),dir=(.5,.7,.1),palma=(0,.0,1),garra=.1)),0,6.6,6.5),
(dict(brD=mao((.25,.45,.02),cot=(.8,-.2,-1),dir=(-.1,.1,1),palma=(0,1,0),aponta=1,garra=.9)),1.6,6.9,2.2),(dict(brD=mao((.45,.35,.05),cot=(.6,-.3,-1),dir=(.35,.2,1),palma=(-.2,1,.1),garra=.05,leque=1)),2.1,7.,2.2)]
sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='HORIZONTAL';sc.render.resolution_x=432;sc.render.resolution_y=640
S_=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else range(len(PO))
for i in S_:
    P,x,z,Hh=PO[i];b.pose(P);co.location=(x,-36,z);co.rotation_euler=(math.pi/2,0,0);cam.lens=36*36/(Hh*432/640);sc.render.filepath=f'{sys.argv[2]}/t{i}.png';bpy.ops.render.render(write_still=True)
