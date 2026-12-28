"""Narração por personagem + movimento da boca. uso: voz.py pasta_do_kokoro reel..."""
import sys,json,numpy as np,soundfile as sf;from kokoro_onnx import Kokoro;from roteiros import *
src=open('../narracao.py').read();FIX=eval(src[src.index('FIX=')+4:src.index('}',src.index('FIX='))+1]);D=sys.argv[1];k=Kokoro(D+'/kokoro-v1.0.onnx',D+'/voices-v1.0.bin')
for r in sys.argv[2:]:
    t=0;T=[];F=[];P=[]
    for i,(mi,ls) in enumerate(R[r]):
        p=t+(.12 if i==0 else .22);p0=p
        for q,s in ls:
            ph=k.tokenizer.phonemize(s,'pt-br')
            for a,b in FIX.items():ph=ph.replace(a,b)
            a,sr=k.create(ph,voice=VOZ[q],speed=1.1,lang='pt-br',is_phonemes=True);on=np.where(np.abs(a)>.01)[0];a=a[max(0,on[0]-480):on[-1]+2400];a=a/np.sqrt((a[np.abs(a)>.02]**2).mean())*.13
            P.append((p,a));F.append(dict(q=q,s=s,a=round(p,3),d=round(len(a)/sr,3)));p+=len(a)/sr+.18
        d=round(max(mi,p-.18-t+.35)*30)/30;T.append([round(t,4),round(d,4),round(p0,3),round(p-.18-p0,3)]);t+=d
    x=np.zeros(int(t*sr)+sr)
    for p,a in P:i=int(p*sr);x[i:i+len(a)]+=a
    x=x[:round(t*sr)];x/=max(1,np.abs(x).max()/.95);sf.write(f'voz/{r}.wav',x,sr,subtype='PCM_16')
    # boca a 30 quadros/s: abertura pelo volume, largura pelo brilho do som
    n=round(t*30);B=[];L=[];w=int(sr*.045)
    for f in range(n):
        c=int((f+.5)/30*sr);y=x[max(0,c-w//2):c+w//2]
        if len(y)<w//2:B.append(0);L.append(.5);continue
        e=np.sqrt((y**2).mean());sp=np.abs(np.fft.rfft(y*np.hanning(len(y))))**2;fr=np.fft.rfftfreq(len(y),1/sr);v=sp[(fr>200)&(fr<1100)].sum();hi=sp[(fr>1500)&(fr<3500)].sum();s_=sp[fr>4200].sum();B.append(min(1,max(0,(e-.012)/.17))*(1-.6*min(1,s_/(v+hi+s_+1e-9)*1.4)));L.append(float(np.clip(.25+1.6*hi/(v+hi+1e-9),0,1)))
    g=lambda a:np.convolve(np.pad(a,1,'edge'),[.22,.56,.22],'valid').round(3).tolist();json.dump(dict(cenas=T,falas=F,boca=g(B),larga=g(L)),open(f'voz/{r}.mov.json','w'));json.dump(T,open(f'voz/{r}.json','w'));open(f'voz/{r}.js','w').write('const CENAS='+json.dumps(T)+';\n');print(r,round(t,2),[c[1] for c in T])
