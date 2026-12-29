# conf.py reel...: folha de contato (24 quadros), duração e volume
import sys,subprocess as sp,cv2,numpy as np,re
import os;S=os.environ['TRAB']+'/'
for r in sys.argv[1:]:
    f=f'{S}ok/{r}.mp4';c=cv2.VideoCapture(f);n=int(c.get(7));I=[]
    alvo={int((k+.5)*n/24) for k in range(24)};ant=None;par=0;mx=0
    for i in range(n):
        ok,q=c.read()
        if not ok:print(r,'quadro ruim',i);break
        g=cv2.resize(q,(54,96),interpolation=cv2.INTER_AREA)
        if ant is not None and np.abs(g.astype(int)-ant).max()==0:par+=1;mx=max(mx,par)
        else:par=0
        ant=g.astype(int)
        if i in alvo:I.append(cv2.resize(q,(225,400),interpolation=cv2.INTER_AREA))
    cv2.imwrite(f'{S}c-{r}.png',np.vstack([np.hstack(I[k:k+12]) for k in(0,12)]))
    e=sp.run(['ffmpeg','-i',f,'-af','loudnorm=print_format=summary','-vn','-f','null','-'],capture_output=True,text=True).stderr
    print(r,int(c.get(3)),int(c.get(4)),n,f'{n/30:.2f}s','parado max',mx,re.findall(r'Input (?:Integrated|True Peak):\s+(\S+)',e))
