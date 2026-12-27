# Gera a narração (Kokoro, pt-BR) e os tempos de cada cena.
# Uso: python3 narracao.py <pasta com kokoro-v1.0.onnx e voices-v1.0.bin> [voz]   vozes: pm_alex, pm_santa, pf_dora
import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
D=sys.argv[1]; V=sys.argv[2] if len(sys.argv)>2 else 'pf_dora'; OUT=sys.argv[3] if len(sys.argv)>3 else 'voz'
# (fala, duração mínima da cena em segundos)
R={
'dolly-zoom':[
 ("Ele não se mexeu. O mundo, sim.",3.4),
 ("Repara no rosto: continua do mesmo tamanho, o tempo todo.",3.4),
 ("O truque junta dois movimentos. Se só a câmera chega perto, ele cresce.",3.4),
 ("Agora, se apenas o zoom abre, ele diminui.",3),
 ("Junta os dois, e um cancela o outro. Apenas o fundo muda.",4),
 ("É que, de perto e com a lente aberta, cabe muito mais cenário atrás dele.",4),
 ("O nome disso é dolly zoom. Está em Um Corpo que Cai, e em Tubarão.",4),
 ("Testa no celular: vai andando, e abrindo o zoom.",4.2)],
'corte-escondido':[
 ("Existe um corte escondido nessa cena. Presta atenção.",5.6),
 ("Viu? Olha de novo.",3),
 ("Ele está aqui: quando a coluna cobre a tela inteira.",4.6),
 ("São duas gravações diferentes. O movimento continua, e o cérebro emenda.",4.4),
 ("Só que mudaram três coisas: a camisa, a mala e o sapato.",4.6),
 ("Pra fazer: cobre a lente, corta nesse quadro, e retoma o mesmo movimento.",4.8),
 ("Hitchcock já escondia cortes assim em Festim Diabólico, de mil novecentos e quarenta e oito.",4),
 ("E aí, quantas mudanças você tinha visto?",4.2)],
'regra-180':[
 ("Por que essa conversa parece estranha?",3.2),
 ("Porque os dois estão olhando pro mesmo lado. Parece que ninguém se olha.",4),
 ("Mas, na sala, eles estão frente a frente.",3),
 ("Entre os dois, existe uma linha imaginária.",3.4),
 ("Com a câmera sempre do mesmo lado, um olha pra direita, e o outro, pra esquerda.",4.6),
 ("Cruzou a linha? Ele vira pro lado errado, e a conversa quebra.",4.4),
 ("Essa é a regra dos cento e oitenta graus. Dá pra quebrar, mas só de propósito.",4.6),
 ("Antes de gravar, escolhe um lado, e fica nele.",4.2)]}
FIX={'dˈoli':'dˈɔli','zˈʊm':'zˈu\u0303ŋ'}
k=Kokoro(D+'/kokoro-v1.0.onnx',D+'/voices-v1.0.bin')
for r,ls in R.items():
    t=0; T=[]; parts=[]
    for i,(s,m) in enumerate(ls):
        ph=k.tokenizer.phonemize(s,'pt-br')
        for a,b in FIX.items(): ph=ph.replace(a,b)
        a,sr=k.create(ph,voice=V,speed=1.1,lang='pt-br',is_phonemes=True)
        on=np.where(np.abs(a)>.01)[0]; a=a[max(0,on[0]-480):on[-1]+2400]
        lead=.12 if i==0 else .22; d=max(m,lead+len(a)/sr+.3)
        d=round(d*30)/30; T.append([round(t,4),round(d,4),round(t+lead,3),round(len(a)/sr,3)]); parts.append((t+lead,a)); t+=d
    x=np.zeros(int(t*sr)+sr)
    for p,a in parts: i=int(p*sr); x[i:i+len(a)]+=a
    x=x[:round(t*sr)]; sf.write(f'{OUT}/{r}.wav',x/np.abs(x).max()*.9,sr,subtype='PCM_16')
    # cena: [início, duração, início da fala, duração da fala]
    json.dump(T,open(f'{OUT}/{r}.json','w')); open(f'{OUT}/{r}.js','w').write('const CENAS='+json.dumps(T)+';\n')
    print(r,V,round(t,2),[c[1] for c in T])
