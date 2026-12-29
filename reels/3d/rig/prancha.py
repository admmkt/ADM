"""uso: prancha.py pasta fonte.ttf [video] : PNG transparente de cada um, prancha e vídeo de teste do rig"""
import sys,os,subprocess;from multiprocessing import Pool;from tpose import *;from PIL import Image,ImageDraw,ImageFont
P,F=sys.argv[1:3];os.makedirs(P,exist_ok=True);T=ImageFont.truetype;N=dict(teo=('Téo','câmera'),caio=('Caio','direção'),bento=('Bento','som'),lia=('Lia','luz'),nina=('Clara','edição'),dora=('Dora','produção'));Q=list(N)
def fundo(w,h):
    Y,X=np.mgrid[:h,:w].astype(np.float32);d=np.exp(-(((X-w/2)/(w*.6))**2+((Y-h*.42)/(h*.6))**2));return np.array([24,28,34],np.float32)+d[...,None]*np.array([26,34,44],np.float32)
def um(q):
    D=personagem(q,W=1360);A=D[...,3:]/255;I=np.dstack([np.clip(D[...,:3]/np.maximum(A,.004),0,255),D[...,3]]).round().astype(np.uint8);cv2.imwrite(f'{P}/tpose-{q}.png',I);return cv2.resize(D,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
def poe(B,D,x,y):
    if x<0:D=D[:,-x:];x=0
    h,w=D.shape[:2];r=B[y:y+h,x:x+w];D=D[:r.shape[0],:r.shape[1]];r[:]=D[...,:3]+r*(1-D[...,3:]/255)
S5=lambda a,b,t:float(SS(a,b,t))
def quadro(f):
    t=f/24;B=fundo(1080,1920);import math
    for i,q in enumerate(Q):
        u=t-.07*i;ab=S5(1.4,2.1,u)*(1-S5(8.2,8.9,u));ac=S5(2.5,3.0,u)*(1-S5(4.7,5.2,u));ex=S5(5.2,5.8,u)*(1-S5(7.6,8.2,u));on=math.sin(u*9)
        e=np.array([72,-8,4.])*ab;d=e.copy();d=d*(1-ac)+np.array([-28,-52+16*on,-6+12*on])*ac
        g=math.sin(u*3.1);e=e*(1-ex)+np.array([58+6*g,-88-16*g,-6])*ex;d=d*(1-ex)+np.array([58-6*g,-88+16*g,-6])*ex
        D=personagem(q,tuple(e),tuple(d),E=.6,W=1360,H=1130,cabeca=(5*ac+4*g*ex+1.2*math.sin(u*1.7))*ab,quadril=9*math.sin(u*1.9)*ab,ossos=max(0,1-S5(4.7,5.2,t)));D=cv2.resize(D,(544,452),interpolation=cv2.INTER_AREA);poe(B,D,(i%2)*540-2,250+(i//2)*540)
    I=Image.fromarray(B.clip(0,255).astype(np.uint8)[...,::-1]);d=ImageDraw.Draw(I);d.text((540,130),'Equipe Pires Film: teste do rig',font=T(F,50),fill='#f3ead9',anchor='mm')
    for i,q in enumerate(Q):x=(i%2)*540+270;y=250+(i//2)*540+474;d.text((x,y),N[q][0]+' · '+N[q][1],font=T(F,30),fill='#ffb000',anchor='mm')
    I.save(f'{P}/f{f:04d}.jpg',quality=95)
if __name__=='__main__':
    with Pool(4) as p:
        L=p.map(um,Q,1);B=fundo(3200,2560);CX=(470,1370,2490)
        for i,D in enumerate(L):poe(B,D,CX[i%3]-680,150+(i//3)*1190)
        I=Image.fromarray(B.clip(0,255).astype(np.uint8)[...,::-1]);d=ImageDraw.Draw(I);d.text((1600,90),'Equipe Pires Film em T-pose',font=T(F,84),fill='#f3ead9',anchor='mm')
        for i,q in enumerate(Q):d.text((CX[i%3],150+i//3*1190+1130),N[q][0]+' · '+N[q][1],font=T(F,48),fill='#ffb000',anchor='mm')
        I.save(f'{P}/tpose-equipe.png')
        if len(sys.argv)<4:sys.exit()  # só a prancha
        # os quadros parados do começo são copiados
        p.map(quadro,[0]+list(range(33,240)),1)
        for f in range(1,33):__import__('shutil').copy(f'{P}/f0000.jpg',f'{P}/f{f:04d}.jpg')
    subprocess.run(f'ffmpeg -v error -y -framerate 24 -i {P}/f%04d.jpg -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart {P}/teste-rig.mp4 && rm {P}/f0*.jpg',shell=True,check=True)
