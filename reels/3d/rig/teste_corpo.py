"""uso: teste_corpo.py pasta fonte.ttf [quadro ...] : vídeo de teste do rig do corpo inteiro (ou só os quadros pedidos)"""
import sys,os,subprocess,math;from multiprocessing import Pool;from rig import *;from prancha import fundo,poe,N,T as FT,Image,ImageDraw,ImageFont
P,F=sys.argv[1:3];Q=list(N);S5=lambda a,b,t:float(SS(a,b,t));sin=math.sin;cv2.setNumThreads(1);FPS=24;CORTE=12.;FIM=16.5
faixa=lambda a,b,t,r=.35:S5(a,a+r,t)*(1-S5(b-r,b,t))
def soma(p,k,**d): # mistura a pose d em p com peso k
    for c,v in d.items():p[c]=tuple(np.array(p[c],float)*(1-k)+np.array(v,float)*k) if isinstance(v,tuple) else p[c]*(1-k)+v*k
def pisca(t,i):
    x=(t+i*.83)%3.1;return S5(0,.09,x)*(1-S5(.13,.27,x))
def corpo_todo(t,i):
    u=t-.05*i;p=dict(NEUTRA);solto=S5(1.6,2.3,u);R=lambda f,a=1:a*sin(u*f+i)
    soma(p,solto,esq=(73+R(2.1,2),-8+R(2.1,2),4),dir=(73+R(2.1,2),-8+R(2.1,2),4),resp=.5+.5*sin(u*2.4+i),cabeca=R(1.3,1.5))
    k=faixa(2.4,4.6,u);g=sin((u-2.4)*2*math.pi/1.1);soma(p,k,bacia=(20*g,5*abs(g),3*g),tronco=-6*g,cabeca=5*g,vira=3*g) # peso
    k=faixa(4.5,6.0,u,.4);b=.5-.5*math.cos((u-4.5)*2*math.pi/.75);soma(p,k,bacia=(0,12+40*b,0),esq=(50,-40-20*b,0),dir=(50,-40-20*b,0),resp=0.) # agacha
    k=faixa(5.9,8.3,u,.3);f=(u-5.9)*2*math.pi/.8;e,d=max(0,sin(f)),max(0,-sin(f));c=sin(f);soma(p,k,bacia=(9*c,3-5*abs(c),-1.5*c),pe_e=(4*e,-62*e,-7*e),pe_d=(-4*d,-62*d,7*d),tronco=2.5*c,esq=(68-14*c,-20+34*d*-1,4),dir=(68+14*c,-20-34*e,4),cabeca=-2*c) # marcha
    k=faixa(8.2,10.,u,.3);o=sin(u*9);soma(p,k,dir=(-28,-52+16*o,-6+12*o),cabeca=5.,bacia=(-12,3,-2),tronco=2.,boca=.75,larga=.9,sob=.7) # aceno
    x=(u-10.)/1.5
    if 0<x<1: # pulo
        ag=S5(0,.2,x)*(1-S5(.3,.42,x))+S5(.68,.76,x)*(1-S5(.8,1,x));v=max(0,1-((x-.52)/.18)**2) if .34<x<.70 else 0;al=62*v;k=faixa(10.,11.5,u,.2);soma(p,k,bacia=(0,42*ag-al*1.0,0),pe_e=(0,-al,-8*v),pe_d=(0,-al,8*v),esq=(72-90*v,-8-30*v,0),dir=(72-90*v,-8-30*v,0),tronco=0.,boca=.9*v,larga=.8,resp=0.)
    p['pisca']=max(pisca(t,i),0) if t>1.4 else 0.;p['ossos']=max(0.,1-S5(7.6,8.2,t));return p
def rostos(t,i):
    p=dict(NEUTRA);u=t+i*.37;f=max(0,.42+.5*sin(u*13)+.35*sin(u*7.3+1))*faixa(.3,4.3,t-.0*i,.2);x=sin(u*1.7)
    p.update(esq=(73,-8,4),dir=(60+8*x,-70-14*sin(u*2.9),0),resp=.5+.5*sin(u*2.4),boca=min(1,f),larga=.5+.45*sin(u*9.1),sob=.6*sin(u*2.3),cabeca=4.5*x,vira=6*sin(u*1.7+.6),acena=2.5*sin(u*3.4),olhar=(.8*sin(u*.9),.2*sin(u*1.3)),pisca=pisca(t,i),bacia=(8*x,0,1.5*x),tronco=-2*x);return p
def quadro(f):
    t=f/FPS;B=fundo(1080,1920);ro=t>=CORTE
    for i,q in enumerate(Q):
        x,y=(i%2)*540,250+(i//2)*540
        if ro:
            sola=carrega(q)[5];n=PESCOCO[q][1];e=dict(bento=1.,dora=1.05).get(q,1.25);D=boneco(q,rostos(t-CORTE,i),E=e,W=int(540/e),H=1130);oy=int((1116-sola+n-(275 if q=='dora' else 235))*e);D=D[oy:oy+470];poe(B,D,x,y)
        else:
            p=corpo_todo(t,i);D=boneco(q,p,E=.8,W=1360,H=1230);D=cv2.resize(D,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);yc=y+452-486+4;cx=x+270 # sombra dos pés
            m=np.zeros(B.shape[:2],np.float32);A=JUNTA[q][4]
            for s_,l in((-1,'e'),(1,'d')):dx,dy,_=p['pe_'+l];k=1/(1+max(0,-dy)/45);cv2.ellipse(m,(int(cx+(s_*(A[0]+8)+dx)*.4),yc+486-2),(int(27*(.7+.3*k)),5),0,0,360,.55*k,-1,cv2.LINE_AA)
            m=cv2.GaussianBlur(m,(0,0),4);B*=1-m[...,None];poe(B,D,x-2,yc)
    I=Image.fromarray(B.clip(0,255).astype(np.uint8)[...,::-1]);d=ImageDraw.Draw(I);d.text((540,130),'Equipe Pires Film: rig do corpo inteiro' if not ro else 'Equipe Pires Film: rig do rosto',font=FT(F,46),fill='#f3ead9',anchor='mm')
    for i,q in enumerate(Q):d.text(((i%2)*540+270,250+(i//2)*540+492),N[q][0]+' · '+N[q][1],font=FT(F,30),fill='#ffb000',anchor='mm')
    I.save(f'{P}/f{f:04d}.jpg',quality=95)
if __name__=='__main__':
    os.makedirs(P,exist_ok=True);n=int(FIM*FPS);L=[int(x) for x in sys.argv[3:]] or range(n)
    with Pool(4) as p:p.map(quadro,L,4)
    if len(sys.argv)<4:subprocess.run(f'ffmpeg -v error -y -framerate {FPS} -i {P}/f%04d.jpg -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart {P}/rig-corpo-inteiro.mp4 && rm {P}/f0*.jpg',shell=True,check=True)
