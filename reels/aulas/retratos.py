"""Foto de cada personagem, de frente, no próprio cenário. uso: retratos.py pasta_dos_quadros pasta_das_fotos (depois de aula.py e rigado.py com ESC=1, reel 'retratos')"""
import os,sys,json
from filmes import A,C,P,F,AQUI
EQ=[('caio','direcao'),('lia','luz'),('teo','camera'),('bento','som'),('nina','ilha'),('dora','producao')]
def retratos(T,m):return [P(T[i],T[i+1],s,C(0,5.5,8.0,D=36,alt=6.4),[A(q,0,0,0,olha=0,sob=.15)],None,((0,0,0,1),(0,0,0,1))) for i,(q,s) in enumerate(EQ)]
F['retratos']=retratos
if __name__=='__main__':
    T,S=sys.argv[1:3];sys.argv=['comp.py','retratos',T,S];import comp,cv2,numpy as np
    for i,(q,_) in enumerate(EQ):
        p=comp.planos[i];t=p['t0']+(comp.tomados(i,0)[0]+.5)/30-p['t0'];I=comp.acaba(comp.cena3d(p,t),p,t);cv2.imwrite(f"{S}/{'clara' if q=='nina' else q}.png",np.clip(I,0,255).astype(np.uint8)[...,::-1])
