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
 ("O foco decide o que o público sabe.",4.4)],
'som-antes':[
 ("Você ouviu o trem antes de ver.",4.4),
 ("Isso é o corte em jota: o som da próxima cena entra antes da imagem.",4.6),
 ("Sem ele, imagem e som trocam juntos. O corte dá um tranco.",4.2),
 ("Com ele, o ouvido chega primeiro, e puxa o olhar.",4.4),
 ("O contrário é o corte em éle: a imagem muda, e o som continua.",4.4),
 ("Por isso o diálogo no cinema parece tão natural.",4),
 ("Pra fazer: separa o áudio do vídeo, e começa o som antes do corte.",4.8),
 ("No próximo filme, fecha os olhos e escuta.",4.4)],
'ritmo-do-corte':[
 ("É a mesma perseguição. Só o corte mudou.",4),
 ("Com um plano longo, parece que ele tem tempo.",3.8),
 ("Cortando a cada segundo, começa a pressa.",4),
 ("Com cortes bem curtos, o coração dispara.",3.6),
 ("Ninguém correu mais rápido. Os planos é que ficaram menores.",4.4),
 ("Mas, se tudo é rápido, nada parece rápido.",4),
 ("Então, segura um plano longo, e só depois acelera.",4.6),
 ("Na próxima cena de ação, conta os cortes.",4.2)],
'paralaxe':[
 ("Isto é uma foto. E ela se mexe.",4),
 ("O truque é a paralaxe: o que está perto anda mais.",4),
 ("Da janela do carro, o poste voa, e a montanha quase não sai do lugar.",4.6),
 ("Pra fazer, recorta a foto em camadas.",3.8),
 ("Depois, preenche o buraco que sobrou atrás do recorte.",4.2),
 ("E move cada camada com uma velocidade diferente.",4.2),
 ("A Disney já fazia isso em mil novecentos e trinta e sete, com placas de vidro.",5),
 ("Escolhe uma foto sua, e testa.",4.2)],
'roda-ao-contrario':[
 ("Por que a roda gira ao contrário?",3.6),
 ("O carro vai pra frente. Quem se confunde é a câmera.",4),
 ("Ela não filma movimento. No cinema, são vinte e quatro fotos por segundo.",4.8),
 ("Entre uma foto e outra, a roda dá quase uma volta inteira.",4.4),
 ("Seu cérebro escolhe o caminho mais curto: pra trás.",4),
 ("E se a roda gira no ritmo exato da câmera, ela parece parada.",4.4),
 ("É por isso que, em alguns vídeos, a hélice do helicóptero congela.",4.6),
 ("Filma um ventilador, e me conta o que apareceu.",4.4)],
'fundo-verde':[
 ("Ele foi gravar de camisa verde. E o corpo sumiu.",4),
 ("No fundo verde, o computador apaga uma cor só, e troca pelo cenário.",4.6),
 ("Por que verde? Porque fica bem longe do tom da pele.",4.2),
 ("E porque a câmera digital capta mais verde do que as outras cores.",4.4),
 ("Antes, o fundo era azul. E ainda usam, quando a roupa é verde.",4.4),
 ("O segredo é a luz: o pano bem esticado, sem sombra, e sem dobra.",4.2),
 ("E fica longe do pano, senão o verde reflete em você.",4.2),
 ("E você, iria pra onde?",4.2)],
'selfie-engana':[
 ("Este rosto está mudando, e ninguém encostou nele.",4),
 ("Bem de perto, o nariz cresce, e as orelhas somem.",4),
 ("De longe, tudo volta pro lugar.",3.4),
 ("Muita gente põe a culpa na lente. Mas quem muda o rosto é a distância.",4.4),
 ("De perto, o nariz está bem mais próximo da câmera do que a orelha.",4.4),
 ("Por isso a selfie engana. Seu nariz não é daquele tamanho.",4.4),
 ("Pra um retrato melhor: dá dois passos pra trás, e usa o zoom.",4.6),
 ("Tira as duas fotos, e compara.",4.2)],
'doze-camadas':[
 ("Este carro é só código. Faltam doze coisas para parecer cinema.",4),
 ("Material físico. O plástico vira cromo e couro.",3),
 ("Mapa de normais. O asfalto ganha textura.",3),
 ("Mapa alfa. O quadrado vira folha.",3),
 ("Sombras. O carro encosta no chão.",3),
 ("Luz da imagem. O céu ilumina a cena.",3),
 ("Material emissivo: a cidade acende.",3),
 ("Reflexo planar. O chão molhado vira espelho.",3),
 ("Partículas: começa a chover.",3),
 ("Camada de verniz. A pintura ganha brilho.",3),
 ("Luz volumétrica. O farol aparece no ar.",3),
 ("Brilho HDR. A luz vaza, como numa lente.",3),
 ("Desfoque de movimento. Agora parece cinema.",3.6),
 ("Antes, e depois. Qual mudou mais?",4),
 ("Me conta nos comentários.",3.6)]}
if len(sys.argv)>4: R={k:R[k] for k in sys.argv[4:]}  # opcional: só estes reels
FIX={'mˈatʃ kˈutʃ':'mˈɛtʃ kˈɐt','kˈutʃ':'kˈɐt','kˈɐ̃ny':'kˈeɪn','dˈoli':'dˈɔli','zˈʊm':'zˈu\u0303ŋ'}
k=Kokoro(D+'/kokoro-v1.0.onnx',D+'/voices-v1.0.bin')
for r,ls in R.items():
    t=0; T=[]; parts=[]
    for i,(s,m) in enumerate(ls):
        ph=k.tokenizer.phonemize(s,'pt-br')
        for a,b in FIX.items(): ph=ph.replace(a,b)
        a,sr=k.create(ph,voice=V,speed=1.1,lang='pt-br',is_phonemes=True)
        on=np.where(np.abs(a)>.01)[0]; a=a[max(0,on[0]-480):on[-1]+2400]
        lead=(1.75 if r=='som-antes' else .12) if i==0 else .22; # no J-cut, o trem toca sozinho antes da voz
        d=max(m,lead+len(a)/sr+.3)
        d=round(d*30)/30; T.append([round(t,4),round(d,4),round(t+lead,3),round(len(a)/sr,3)]); parts.append((t+lead,a)); t+=d
    x=np.zeros(int(t*sr)+sr)
    for p,a in parts: i=int(p*sr); x[i:i+len(a)]+=a
    x=x[:round(t*sr)]; sf.write(f'{OUT}/{r}.wav',x/np.abs(x).max()*.9,sr,subtype='PCM_16')
    # cena: [início, duração, início da fala, duração da fala]
    json.dump(T,open(f'{OUT}/{r}.json','w')); open(f'{OUT}/{r}.js','w').write('const CENAS='+json.dumps(T)+';\n')
    print(r,V,round(t,2),[c[1] for c in T])
