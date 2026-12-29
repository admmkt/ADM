# som do arquivo final x boca filmada, só nas falas de quem está em cena
import sys,subprocess as sp,numpy as np;import os;S=os.environ['TRAB']+'/';sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..')
from atuacao import pista,liga;from filmes import filme
for r in sys.argv[1:]:
    a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{S}ok/{r}.mp4','-ac','1','-ar','24000','-af','highpass=f=180,lowpass=f=3500','-f','f32le','-'],capture_output=True).stdout,np.float32)
    e=np.array([np.sqrt((a[i*800:(i+1)*800]**2).mean()+1e-9) for i in range(len(a)//800)]);pl,m=filme(r);liga(pl);X=[];Y=[];F=[]
    for p in pl:
        if p.get('banco'):continue
        for at in p['at']:
            P=pista(at,p,m)
            for k,o in enumerate(P):
                i=round(p['t0']*30)+k;t=(i+.5)/30
                if at['fala'] and any(f['q']==at['q'] and f['a']<=t<f['a']+f['d'] for f in m['falas']):Y.append(o['boca']);F.append(i)
    Y=np.array(Y);F=np.array(F);C={l:np.corrcoef(Y,np.sqrt(e[np.clip(F+l,0,len(e)-1)]))[0,1] for l in range(-6,7)};b=max(C,key=C.get);print(r,'melhor atraso',b,'quadros; correlação',round(C[b],2),'em zero',round(C[0],2))
