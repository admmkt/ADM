# Gera a narração (Kokoro, pt-BR) e os tempos de cada cena.
# Uso: python3 narracao.py <pasta com kokoro-v1.0.onnx e voices-v1.0.bin> [voz] [pasta de saída] [reels...]   vozes: pm_alex, pm_santa, pf_dora
import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
D=sys.argv[1]; V=sys.argv[2] if len(sys.argv)>2 else 'pm_alex'; OUT=sys.argv[3] if len(sys.argv)>3 else 'voz'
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
 ("Hitchcock já usava esse truque em Festim Diabólico, de mil novecentos e quarenta e oito.",4),
 ("E aí, quantas mudanças você tinha visto?",4.2)],
'regra-180':[
 ("Por que essa conversa parece estranha?",3.2),
 ("Porque os dois estão olhando pro mesmo lado. Parece que ninguém se olha.",4),
 ("Mas, na sala, eles estão frente a frente.",3),
 ("Entre os dois, existe uma linha imaginária.",3.4),
 ("Com a câmera sempre do mesmo lado, um olha pra direita, e o outro, pra esquerda.",4.6),
 ("Cruzou a linha? Ele vira pro lado errado, e a conversa quebra.",4.4),
 ("Essa é a regra dos cento e oitenta graus. Dá pra quebrar, mas só de propósito.",4.6),
 ("Antes de gravar, escolhe um lado, e fica nele.",4.2)],
'cor-e-historia':[
 ("É a mesma cena. Mas são três filmes diferentes.",3.8),
 ("Quente e clara: parece romance.",3.2),
 ("Verde e escura: virou terror.",3.2),
 ("Azul com rosa: ficção científica.",3.2),
 ("Ninguém mexeu no cenário. O desenho é exatamente o mesmo.",4.4),
 ("Repara: a cor esfria, a luz apaga, e o clima muda na hora.",4.6),
 ("Em Matrix, o mundo simulado é esverdeado. Você sente, antes de entender.",4.6),
 ("Então, define a cor antes de gravar a cena.",4.2)],
'angulo-e-poder':[
 ("Quem manda nessa cena?",3.4),
 ("Com a câmera baixa, olhando pra cima, ele parece gigante.",3.8),
 ("Com a câmera alta, olhando pra baixo, ele parece indefeso.",3.8),
 ("E na altura dos olhos, vocês dois ficam iguais.",3.4),
 ("Ele não mudou de pose. Só a câmera mudou de altura.",4.4),
 ("Em um diálogo, mostra um de baixo, e o outro de cima. Já dá pra ver quem manda.",4.8),
 ("Cidadão Kane, de mil novecentos e quarenta e um, ficou famoso pela câmera baixa.",4.4),
 ("Antes de gravar, decide: quem manda na cena?",4.2)],
'match-cut':[
 ("Este osso virou uma nave espacial. Em um único corte.",4),
 ("Isso é um match cut: a forma continua, e a história pula.",3.8),
 ("O segredo: mesmo lugar, mesmo tamanho, e mesmo ângulo.",4.4),
 ("Funciona com qualquer forma. O prato vira a lua.",4),
 ("O ralo do chuveiro vira um olho, como em Psicose.",3.6),
 ("Se a forma não encaixa, o corte parece um erro.",3.6),
 ("Em Dois Mil e Um, esse corte salta milhões de anos.",4.2),
 ("Antes de filmar, procura duas formas iguais.",4.2)],
'quatro-luzes':[
 ("Herói ou vilão? Depende da lâmpada.",3.6),
 ("De frente, a luz apaga as sombras. Ele parece confiável.",3.8),
 ("De lado, metade do rosto some. Ele esconde alguma coisa.",3.8),
 ("De baixo, a sombra sobe. Virou vilão.",3.6),
 ("De cima, os olhos somem, como em O Poderoso Chefão.",3.8),
 ("É o mesmo rosto, parado. Só a luz mudou de lugar.",4),
 ("Testa hoje: apaga tudo, e usa a lanterna do celular.",4.4),
 ("Herói ou vilão? Você escolhe.",4.2)],
'foco-segredo':[
 ("Você olhou pra onde eu mandei.",3.2),
 ("Agora, olha pro fundo. Ela estava ali o tempo todo.",4.2),
 ("A lente escolhe uma distância. O que está fora dela, desfoca.",4.4),
 ("Nosso olhar sempre procura o que está nítido.",3.6),
 ("Trocar o foco no meio da cena revela um segredo, sem precisar cortar.",4.6),
 ("Pra fazer: abre a lente, chega perto, e afasta o fundo.",4.4),
 ("No celular, toca na tela: primeiro em um, depois no outro.",4.4),
 ("O foco decide o que o público sabe.",4.4)]}
if len(sys.argv)>4: R={k:R[k] for k in sys.argv[4:]}  # opcional: só estes reels
FIX={'mˈatʃ kˈutʃ':'mˈɛtʃ kˈɐt','kˈɐ̃ny':'kˈeɪn','dˈoli':'dˈɔli','zˈʊm':'zˈu\u0303ŋ'}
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
