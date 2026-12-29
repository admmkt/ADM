'use strict';
/* Curso de Python. Tipos de cartão:
   T explicação(título, texto, código, saída) · Q escolha(pergunta, [certa, erradas...], explicação, código)
   B lacuna(pergunta, código com ___, [certa, erradas...], explicação) · O ordenar(pergunta, linhas na ordem, linhas intrusas, explicação)
   W escrever(pergunta, início, solução, [[entradas, saída, código extra]], dica, [regra, aviso])
   Os testes em testes/curso.py executam tudo isto: rode depois de mudar qualquer cartão. */
const CURSO = (() => {
const T = (h, p, c, o) => ({ k: 't', h, p, c, o }), Q = (p, a, e, c) => ({ k: 'q', p, a, e, c }), B = (p, c, a, e) => ({ k: 'b', p, c, a, e });
const O = (p, l, x, e) => ({ k: 'o', p, l, x: x || [], e }), W = (p, s, sol, t, d, must) => ({ k: 'w', p, s, sol, t, d, must });
return [
{ id: 'inicio', nome: 'Primeiros passos', sobre: 'Escrever na tela, fazer contas e guardar valores', cor: '#0a6fc2', licoes: [
  { nome: 'Olá, mundo', c: [
    T('Um programa é uma lista de ordens', 'O computador lê de cima para baixo e obedece. A ordem print mostra algo na tela. O texto vai entre aspas.', 'print("Olá, mundo!")', 'Olá, mundo!'),
    Q('O que aparece na tela?', ['Bom dia', '"Bom dia"', 'print', 'Nada'], 'As aspas só avisam onde o texto começa e termina. Elas não aparecem.', 'print("Bom dia")'),
    B('Complete para mostrar Oi', '___("Oi")', ['print', 'mostrar', 'tela', 'Print'], 'É print, tudo minúsculo. Python diferencia maiúsculas de minúsculas.'),
    Q('O que aparece na tela?', ['Um\nDois', 'Um Dois', 'Dois\nUm', 'UmDois'], 'Cada print escreve em uma linha nova, na ordem do programa.', 'print("Um")\nprint("Dois")'),
    Q('Por que este programa dá erro?', ['Faltam as aspas no texto', 'Falta um ponto final', 'print é com letra maiúscula', 'Faltou um número'], 'Sem aspas, o Python acha que Oi é o nome de alguma coisa e não encontra.', 'print(Oi)'),
    O('Monte o programa que conta de 1 a 3 por extenso', ['print("um")', 'print("dois")', 'print("três")'], [], 'A ordem das linhas é a ordem da execução.'),
    W('Sua vez. Escreva um programa que mostre exatamente: Eu sei programar', '', 'print("Eu sei programar")', [[[], 'Eu sei programar']], 'Use print, parênteses e aspas: print("...")') ] },
  { nome: 'Contas', c: [
    T('Python é uma calculadora', 'Números não levam aspas. Some com +, subtraia com -, multiplique com * e divida com /.', 'print(10 + 5)\nprint(4 * 3)', '15\n12'),
    Q('O que aparece na tela?', ['7', '3 + 4', '34', 'Dá erro'], 'Sem aspas, o Python faz a conta antes de mostrar.', 'print(3 + 4)'),
    Q('E agora, com aspas?', ['3 + 4', '7', '34', 'Dá erro'], 'Entre aspas é texto, e texto o Python não calcula.', 'print("3 + 4")'),
    B('Complete para mostrar 20', 'print(4 ___ 5)', ['*', 'x', '+', '/'], 'O sinal de multiplicar é o asterisco.'),
    T('Divisão e resto', 'A barra / sempre dá um número com ponto. Duas barras // dão só a parte inteira, e % dá o resto.', 'print(7 / 2)\nprint(7 // 2)\nprint(7 % 2)', '3.5\n3\n1'),
    Q('O que aparece na tela?', ['1', '3', '3.33', '10'], '10 dividido por 3 dá 3 e sobra 1. O % mostra a sobra.', 'print(10 % 3)'),
    Q('O que aparece na tela?', ['14', '20', '24', '9'], 'Como na matemática, a multiplicação vem antes: 3 * 4 = 12, mais 2.', 'print(2 + 3 * 4)'),
    W('Mostre quantos minutos tem um dia. Deixe o Python fazer a conta.', '', 'print(24 * 60)', [[[], '1440']], 'Um dia tem 24 horas, e cada hora tem 60 minutos.', ['\\*', 'Use a multiplicação * em vez de escrever o resultado pronto.']) ] },
  { nome: 'Variáveis', c: [
    T('Uma caixa com nome', 'Uma variável guarda um valor para usar depois. O sinal = quer dizer "guarde", não "é igual".', 'idade = 30\nprint(idade)', '30'),
    Q('O que aparece na tela?', ['Ana', 'nome', '"Ana"', 'Dá erro'], 'Sem aspas, nome é a variável. O print mostra o que está guardado nela.', 'nome = "Ana"\nprint(nome)'),
    Q('O que aparece na tela?', ['8', '5', '13', '5 8'], 'O valor novo substitui o antigo.', 'x = 5\nx = 8\nprint(x)'),
    B('Complete para guardar 50 em preco', 'preco ___ 50\nprint(preco)', ['=', '==', ':', '->'], 'Um só = guarda o valor.'),
    Q('Qual destes nomes de variável funciona?', ['nota_final', 'nota final', '2nota', 'nota-final'], 'Sem espaços, sem hífen e sem começar com número. Use _ para separar palavras.'),
    Q('O que aparece na tela?', ['15', '10', '105', '5'], 'O Python calcula total + 5 com o valor atual e guarda o resultado de volta.', 'total = 10\ntotal = total + 5\nprint(total)'),
    O('Monte: guarde o preço, calcule o dobro e mostre', ['preco = 25', 'dobro = preco * 2', 'print(dobro)'], [], 'Uma variável precisa existir antes de ser usada.'),
    W('Crie a variável largura com 6, a variável altura com 4 e mostre a área (largura vezes altura).', '', 'largura = 6\naltura = 4\nprint(largura * altura)', [[[], '24']], 'São três linhas: duas guardam valores e a última faz print da conta.', ['largura\\s*=[\\s\\S]*altura\\s*=|altura\\s*=[\\s\\S]*largura\\s*=', 'Crie as duas variáveis: largura e altura.']) ] }],
  projeto: { nome: 'Conta do churrasco', arquivo: 'curso/1_churrasco.py', p: 'Um churrasco custou 240 reais e foram 8 amigos. Guarde os dois valores em variáveis e mostre quanto cada um paga. A saída deve ser 30.0', s: '# Projeto 1: conta do churrasco\n# Total: 240 reais. Amigos: 8.\n# Mostre quanto cada um paga (30.0)\n\ntotal = 240\n', sol: 'total = 240\namigos = 8\nprint(total / amigos)', t: [[[], '30.0']], must: ['/', 'Use a divisão / para calcular.'] } },
{ id: 'conversa', nome: 'Conversando', sobre: 'Receber dados de quem usa o programa', cor: '#1d7f8c', licoes: [
  { nome: 'Perguntar com input', c: [
    T('O programa também escuta', 'input mostra uma pergunta, espera a pessoa digitar e devolve o que ela escreveu. Guarde em uma variável.', 'nome = input("Seu nome? ")\nprint("Oi", nome)', 'Seu nome? Ana\nOi Ana'),
    Q('Para que serve o input?', ['Ler o que a pessoa digita', 'Mostrar texto na tela', 'Fazer uma conta', 'Encerrar o programa'], 'print é a saída, input é a entrada.'),
    B('Complete para guardar a cidade digitada', 'cidade = ___("Cidade? ")\nprint(cidade)', ['input', 'print', 'ler', 'Input'], 'input lê, e o = guarda na variável.'),
    Q('O que aparece na tela?', ['Oi Bia', 'OiBia', 'Oi nome', 'Oi, Bia'], 'Separando por vírgula, o print coloca um espaço entre as partes.', 'nome = "Bia"\nprint("Oi", nome)'),
    O('Monte: pergunte o nome e cumprimente', ['nome = input("Nome? ")', 'print("Olá", nome)'], ['print("Olá", input)'], 'Primeiro pergunta, depois usa a resposta.'),
    W('Pergunte uma cor com input e mostre: Você escolheu, seguido da cor. Exemplo: Você escolheu azul', '', 'cor = input("Cor? ")\nprint("Você escolheu", cor)', [[['azul'], 'Você escolheu azul'], [['verde'], 'Você escolheu verde']], 'Guarde o input em uma variável e use print("Você escolheu", variavel)') ] },
  { nome: 'Texto vira número', c: [
    T('Tudo que vem do input é texto', 'Mesmo que a pessoa digite 5, chega o texto "5". Para fazer contas, converta com int (inteiro) ou float (com casas decimais).', 'idade = int("30")\nprint(idade + 1)', '31'),
    Q('O que aparece na tela?', ['55', '10', '5 5', 'Dá erro'], 'Somar textos junta um no outro.', 'print("5" + "5")'),
    Q('O que aparece na tela?', ['10', '55', '5 + 5', 'Dá erro'], 'Depois do int, são números de verdade.', 'print(int("5") + int("5"))'),
    B('Complete para somar 1 à idade digitada', 'idade = ___("20")\nprint(idade + 1)', ['int', 'str', 'input', 'texto'], 'int transforma o texto em número inteiro.'),
    Q('Para ler um preço como 9.90, qual usar?', ['float', 'int', 'str', 'print'], 'float aceita casas decimais. No código, elas usam ponto, não vírgula.'),
    Q('O que acontece com int("abc")?', ['Dá erro, porque não é número', 'Vira 0', 'Vira "abc"', 'Vira 3'], 'O Python só converte textos que parecem número.'),
    O('Monte: leia um número e mostre o dobro', ['texto = input("Número? ")', 'numero = int(texto)', 'print(numero * 2)'], [], 'Ler, converter, calcular.'),
    W('Leia o ano de nascimento e mostre quantos anos a pessoa faz em 2030.', 'ano = input("Ano de nascimento? ")\n', 'ano = int(input("Ano de nascimento? "))\nprint(2030 - ano)', [[['2000'], '30'], [['1985'], '45']], 'Converta com int antes de subtrair: 2030 - ano') ] },
  { nome: 'Frases com f-string', c: [
    T('Misturar texto e variáveis', 'Coloque um f antes das aspas e escreva a variável entre chaves. O Python troca pelo valor.', 'nome = "Ana"\nprint(f"Olá, {nome}!")', 'Olá, Ana!'),
    Q('O que aparece na tela?', ['Tenho 9 gatos', 'Tenho {n} gatos', 'Tenho n gatos', 'Dá erro'], 'Com o f, {n} vira o valor de n.', 'n = 9\nprint(f"Tenho {n} gatos")'),
    Q('E sem o f?', ['Tenho {n} gatos', 'Tenho 9 gatos', 'Tenho n gatos', 'Dá erro'], 'Sem o f, as chaves são só texto comum.', 'n = 9\nprint("Tenho {n} gatos")'),
    B('Complete a frase', 'time = "azul"\nprint(f"Time ___")', ['{time}', '(time)', 'time', '[time]'], 'Dentro de uma f-string, a variável vai entre chaves.'),
    Q('O que aparece na tela?', ['Total: 12', 'Total: 3 * 4', 'Total: {3 * 4}', '12'], 'Dá para fazer contas dentro das chaves.', 'print(f"Total: {3 * 4}")'),
    Q('O que aparece na tela?', ['R$ 7.50', 'R$ 7.5', 'R$ 7', 'R$ 8'], ':.2f mostra o número sempre com duas casas decimais. Ótimo para dinheiro.', 'preco = 7.5\nprint(f"R$ {preco:.2f}")'),
    W('Leia o nome e a idade (nessa ordem) e mostre assim: Ana tem 30 anos', '', 'nome = input("Nome? ")\nidade = input("Idade? ")\nprint(f"{nome} tem {idade} anos")', [[['Ana', '30'], 'Ana tem 30 anos'], [['Leo', '8'], 'Leo tem 8 anos']], 'Dois inputs e um print(f"{nome} tem {idade} anos")') ] }],
  projeto: { nome: 'Troco da padaria', arquivo: 'curso/2_troco.py', p: 'Leia o valor da compra e o valor pago (nessa ordem, com casas decimais) e mostre o troco com duas casas, assim: Troco: R$ 3.50', s: '# Projeto 2: troco da padaria\n# Leia a compra, depois o valor pago.\n# Mostre: Troco: R$ 3.50\n\ncompra = float(input("Compra? "))\n', sol: 'compra = float(input("Compra? "))\npago = float(input("Pago? "))\nprint(f"Troco: R$ {pago - compra:.2f}")', t: [[['6.50', '10'], 'Troco: R$ 3.50'], [['12', '20'], 'Troco: R$ 8.00']] } },
{ id: 'decisoes', nome: 'Decisões', sobre: 'Fazer o programa escolher um caminho', cor: '#8a4fb5', licoes: [
  { nome: 'Verdadeiro ou falso', c: [
    T('Comparar dá True ou False', 'Use > (maior), < (menor), >= (maior ou igual), <= (menor ou igual), == (igual) e != (diferente).', 'print(5 > 3)\nprint(5 == 3)', 'True\nFalse'),
    Q('O que aparece na tela?', ['True', 'False', '10 >= 10', 'Dá erro'], '>= vale também quando os dois são iguais.', 'print(10 >= 10)'),
    Q('Qual é a diferença entre = e ==?', ['= guarda, == compara', '= compara, == guarda', 'Nenhuma', '== só serve para texto'], 'Trocar um pelo outro é o erro mais comum de quem começa.'),
    B('Complete para perguntar se são diferentes', 'print(4 ___ 7)', ['!=', '==', '>', '=!'], '!= quer dizer diferente.'),
    Q('O que aparece na tela?', ['False', 'True', 'sim', 'Dá erro'], 'Maiúscula e minúscula são diferentes para o Python.', 'print("Sim" == "sim")'),
    W('Leia um número e mostre True se ele for maior que 100, ou False se não for.', '', 'n = int(input("Número? "))\nprint(n > 100)', [[['150'], 'True'], [['100'], 'False']], 'Dá para colocar a comparação direto no print: print(n > 100)') ] },
  { nome: 'if e else', c: [
    T('Se isso, faça aquilo', 'O if termina com dois-pontos. As linhas de dentro ficam recuadas com 4 espaços. O else é o "senão".', 'idade = 15\nif idade >= 18:\n    print("Pode entrar")\nelse:\n    print("Ainda não")', 'Ainda não'),
    Q('O que aparece na tela?', ['Frio', 'Calor', 'Calor\nFrio', 'Nada'], '12 não é maior que 25, então vale o else.', 'temp = 12\nif temp > 25:\n    print("Calor")\nelse:\n    print("Frio")'),
    Q('O que aparece na tela?', ['Fim', 'Alto\nFim', 'Alto', 'Nada'], 'print("Fim") não está recuado, então está fora do if e sempre roda.', 'n = 3\nif n > 10:\n    print("Alto")\nprint("Fim")'),
    B('O que falta no fim da linha do if?', 'x = 5\nif x > 3___\n    print("ok")', [':', ';', '.', ' then'], 'Toda linha que abre um bloco termina com dois-pontos.'),
    O('Monte: diga se a senha está certa', ['senha = "gato"', 'if senha == "gato":', '    print("Entrou")', 'else:', '    print("Senha errada")'], [], 'if e else ficam na mesma coluna, e o conteúdo de cada um fica recuado.'),
    W('Leia um número e mostre par ou ímpar. Lembre: número par tem resto 0 na divisão por 2.', 'n = int(input("Número? "))\n', 'n = int(input("Número? "))\nif n % 2 == 0:\n    print("par")\nelse:\n    print("ímpar")', [[['4'], 'par'], [['7'], 'ímpar'], [['0'], 'par']], 'A condição é: if n % 2 == 0:', ['\\bif\\b', 'Use if para decidir.']) ] },
  { nome: 'Vários caminhos', c: [
    T('elif: senão, se', 'Com elif você testa outra condição. O Python para no primeiro que for verdadeiro.', 'nota = 7\nif nota >= 9:\n    print("Ótimo")\nelif nota >= 6:\n    print("Passou")\nelse:\n    print("Estude mais")', 'Passou'),
    Q('O que aparece na tela?', ['A', 'B', 'A\nB', 'C'], '20 passa nos dois testes, mas só o primeiro verdadeiro roda.', 'n = 20\nif n > 10:\n    print("A")\nelif n > 5:\n    print("B")\nelse:\n    print("C")'),
    T('Juntar condições', 'and exige que as duas sejam verdadeiras. or aceita qualquer uma. not inverte.', 'idade = 20\ntem_ingresso = True\nprint(idade >= 18 and tem_ingresso)', 'True'),
    Q('O que aparece na tela?', ['False', 'True', '5', 'Dá erro'], '5 > 1 é verdade, mas 5 < 3 não é. Com and, as duas precisam valer.', 'print(5 > 1 and 5 < 3)'),
    B('Complete: feriado ou domingo é folga', 'feriado = False\ndomingo = True\nprint(feriado ___ domingo)', ['or', 'and', 'ou', 'if'], 'Com or basta uma ser verdadeira.'),
    W('Leia uma nota. Mostre Aprovado se for 7 ou mais, Recuperação se for de 5 até menos de 7, e Reprovado abaixo de 5.', 'nota = float(input("Nota? "))\n', 'nota = float(input("Nota? "))\nif nota >= 7:\n    print("Aprovado")\nelif nota >= 5:\n    print("Recuperação")\nelse:\n    print("Reprovado")', [[['8'], 'Aprovado'], [['7'], 'Aprovado'], [['5.5'], 'Recuperação'], [['3'], 'Reprovado']], 'Comece pela maior nota: if nota >= 7, depois elif nota >= 5, depois else.') ] }],
  projeto: { nome: 'Preço do ingresso', arquivo: 'curso/3_ingresso.py', p: 'Leia a idade. Menos de 6 anos: Grátis. De 6 a 17, ou com 60 anos ou mais: Meia. Os outros: Inteira.', s: '# Projeto 3: preço do ingresso\n# Menos de 6: Grátis\n# De 6 a 17, ou 60 ou mais: Meia\n# Os outros: Inteira\n\nidade = int(input("Idade? "))\n', sol: 'idade = int(input("Idade? "))\nif idade < 6:\n    print("Grátis")\nelif idade <= 17 or idade >= 60:\n    print("Meia")\nelse:\n    print("Inteira")', t: [[['3'], 'Grátis'], [['6'], 'Meia'], [['17'], 'Meia'], [['30'], 'Inteira'], [['60'], 'Meia']] } },
{ id: 'repeticao', nome: 'Repetição', sobre: 'Deixar o computador fazer o trabalho repetido', cor: '#b5532a', licoes: [
  { nome: 'for e range', c: [
    T('Repetir um número certo de vezes', 'range(3) gera 0, 1 e 2: três números, começando do zero. A cada volta, i recebe o próximo.', 'for i in range(3):\n    print(i)', '0\n1\n2'),
    Q('Quantas vezes aparece Oi?', ['4', '3', '5', '1'], 'range(4) dá quatro voltas: 0, 1, 2 e 3.', 'for i in range(4):\n    print("Oi")'),
    Q('O que aparece na tela?', ['1\n2\n3', '1\n2\n3\n4', '0\n1\n2\n3', '1\n4'], 'range(1, 4) começa no 1 e para antes do 4.', 'for n in range(1, 4):\n    print(n)'),
    B('Complete para mostrar de 1 a 5', 'for n in range(1, ___):\n    print(n)', ['6', '5', '4', '1'], 'O último número fica de fora, então use um a mais.'),
    Q('O que aparece na tela?', ['a\na\nfim', 'a\nfim\na\nfim', 'a\nfim', 'fim'], 'Só a linha recuada se repete.', 'for i in range(2):\n    print("a")\nprint("fim")'),
    O('Monte: mostre os quadrados de 1 a 3 e depois Pronto', ['for n in range(1, 4):', '    print(n * n)', 'print("Pronto")'], ['for n in range(1, 3):'], 'O que está fora do recuo roda uma vez, no fim.'),
    W('Leia um número e mostre a contagem de 1 até ele, um por linha.', 'fim = int(input("Até quanto? "))\n', 'fim = int(input("Até quanto? "))\nfor n in range(1, fim + 1):\n    print(n)', [[['3'], '1\n2\n3'], [['5'], '1\n2\n3\n4\n5']], 'range para antes do fim, então use range(1, fim + 1)', ['\\b(for|while)\\b', 'Use um for para repetir.']) ] },
  { nome: 'while', c: [
    T('Repetir enquanto', 'while repete enquanto a condição for verdadeira. Algo dentro dele precisa mudar, senão ele nunca para.', 'n = 3\nwhile n > 0:\n    print(n)\n    n = n - 1\nprint("Já!")', '3\n2\n1\nJá!'),
    Q('O que aparece na tela?', ['1\n2', '1\n2\n3', '0\n1\n2', '1'], 'Quando n chega a 3, a condição n < 3 fica falsa e o while termina.', 'n = 1\nwhile n < 3:\n    print(n)\n    n = n + 1'),
    Q('O que acontece neste programa?', ['Repete para sempre', 'Mostra 1 uma vez', 'Dá erro', 'Não mostra nada'], 'x nunca muda, então a condição é sempre verdadeira. No terminal, toque em Parar para sair.', 'x = 1\nwhile x > 0:\n    print(x)'),
    B('Complete para o programa terminar', 'n = 2\nwhile n > 0:\n    print(n)\n    n ___ 1', ['-=', '+=', '=', '=='], 'n -= 1 é o jeito curto de escrever n = n - 1.'),
    T('Sair no meio', 'break interrompe a repetição na hora. Com while True, o programa repete até encontrar um break.', 'n = 0\nwhile True:\n    n += 1\n    if n == 3:\n        break\nprint(n)', '3'),
    O('Monte: pergunte até a pessoa digitar sair', ['while True:', '    texto = input("> ")', '    if texto == "sair":', '        break', 'print("Tchau")'], [], 'O break fica dentro do if, que fica dentro do while.'),
    W('Leia uma senha até a pessoa acertar "python". A cada erro mostre Tente de novo. Quando acertar, mostre Bem-vindo.', '', 'senha = input("Senha? ")\nwhile senha != "python":\n    print("Tente de novo")\n    senha = input("Senha? ")\nprint("Bem-vindo")', [[['python'], 'Bem-vindo'], [['a', 'b', 'python'], 'Tente de novo\nTente de novo\nBem-vindo']], 'Leia antes do while, repita enquanto senha != "python" e leia de novo dentro dele.', ['\\bwhile\\b', 'Use while: não dá para saber quantas tentativas serão.']) ] },
  { nome: 'Somar aos poucos', c: [
    T('O acumulador', 'Comece uma variável em zero e some um pouco a cada volta. No fim, ela tem o total.', 'total = 0\nfor n in range(1, 4):\n    total += n\nprint(total)', '6'),
    Q('O que aparece na tela?', ['6', '2', '3', '0'], 'Soma 2 em cada uma das três voltas.', 'total = 0\nfor i in range(3):\n    total += 2\nprint(total)'),
    Q('Por que o total começa fora do for?', ['Porque dentro ele voltaria a zero a cada volta', 'Porque é mais bonito', 'Porque for não aceita variáveis', 'Tanto faz'], 'Tudo que está dentro do for roda de novo em cada volta.'),
    B('Complete para contar os números pares de 1 a 10', 'pares = 0\nfor n in range(1, 11):\n    if n % 2 == 0:\n        pares ___ 1\nprint(pares)', ['+=', '=', '-=', '=='], 'Para contar, some 1 cada vez que a condição vale.'),
    O('Monte: some os números de 1 a 100', ['soma = 0', 'for n in range(1, 101):', '    soma += n', 'print(soma)'], [], 'Começa em zero, acumula, mostra no fim.'),
    W('Leia três números, um de cada vez, e mostre a soma deles. Use uma repetição.', '', 'total = 0\nfor i in range(3):\n    total += int(input("Número? "))\nprint(total)', [[['1', '2', '3'], '6'], [['10', '-4', '0'], '6']], 'total = 0 antes, e dentro do for some int(input(...))', ['\\b(for|while)\\b', 'Use for para não repetir o input três vezes.']) ] }],
  projeto: { nome: 'Tabuada', arquivo: 'curso/4_tabuada.py', p: 'Leia um número e mostre a tabuada dele de 1 a 10, uma por linha, assim: 7 x 1 = 7', s: '# Projeto 4: tabuada\n# Para o 7, a primeira linha é: 7 x 1 = 7\n\nn = int(input("Tabuada de qual número? "))\n', sol: 'n = int(input("Tabuada de qual número? "))\nfor i in range(1, 11):\n    print(f"{n} x {i} = {n * i}")', t: [[['7'], Array.from({ length: 10 }, (_, i) => `7 x ${i + 1} = ${7 * (i + 1)}`).join('\n')], [['3'], Array.from({ length: 10 }, (_, i) => `3 x ${i + 1} = ${3 * (i + 1)}`).join('\n')]], must: ['\\b(for|while)\\b', 'Use uma repetição em vez de dez prints.'] } },
{ id: 'listas', nome: 'Listas', sobre: 'Guardar vários valores juntos', cor: '#2f8f5b', licoes: [
  { nome: 'Criar e acessar', c: [
    T('Vários valores em ordem', 'Uma lista vai entre colchetes, com vírgulas. Cada item tem uma posição, e a primeira é a zero.', 'frutas = ["uva", "manga", "pera"]\nprint(frutas[0])', 'uva'),
    Q('O que aparece na tela?', ['manga', 'uva', 'pera', 'Dá erro'], 'Posição 1 é o segundo item, porque a contagem começa do zero.', 'frutas = ["uva", "manga", "pera"]\nprint(frutas[1])'),
    Q('O que aparece na tela?', ['30', '10', '20', 'Dá erro'], 'A posição -1 é sempre o último item.', 'n = [10, 20, 30]\nprint(n[-1])'),
    Q('Uma lista tem 3 itens. O que acontece ao pedir lista[3]?', ['Dá erro: essa posição não existe', 'Mostra o terceiro item', 'Mostra o último', 'Mostra 0'], 'As posições são 0, 1 e 2.'),
    B('Complete para trocar o primeiro item por 99', 'n = [1, 2, 3]\nn___ = 99\nprint(n)', ['[0]', '[1]', '(0)', '[3]'], 'Dá para mudar um item guardando um valor na posição dele.'),
    W('Crie a lista dias com "seg", "ter" e "qua". Mostre o primeiro e depois o último, um por linha.', '', 'dias = ["seg", "ter", "qua"]\nprint(dias[0])\nprint(dias[-1])', [[[], 'seg\nqua']], 'dias[0] é o primeiro e dias[-1] é o último.', ['dias\\s*=\\s*\\[', 'Crie a lista com o nome dias.']) ] },
  { nome: 'Crescer e percorrer', c: [
    T('Adicionar e contar', 'append coloca um item no fim. len diz quantos itens existem.', 'lista = ["pão"]\nlista.append("leite")\nprint(len(lista))', '2'),
    Q('O que aparece na tela?', ['[1, 2, 3]', '[3, 1, 2]', '[1, 2]', '3'], 'append sempre adiciona no fim.', 'n = [1, 2]\nn.append(3)\nprint(n)'),
    T('Passar por todos', 'O for também percorre listas. A cada volta, a variável recebe um item.', 'for cor in ["azul", "rosa"]:\n    print(cor)', 'azul\nrosa'),
    Q('O que aparece na tela?', ['2\n4', '1\n2', '[2, 4]', '3'], 'Cada item é multiplicado e mostrado em uma linha.', 'for n in [1, 2]:\n    print(n * 2)'),
    B('Complete para mostrar cada nome', 'nomes = ["Ana", "Leo"]\nfor nome ___ nomes:\n    print(nome)', ['in', 'of', 'em', '='], 'for item in lista: "para cada item na lista".'),
    O('Monte: crie uma lista vazia, adicione dois nomes e mostre quantos são', ['nomes = []', 'nomes.append("Ana")', 'nomes.append("Leo")', 'print(len(nomes))'], ['nomes = append("Ana")'], '[] é uma lista vazia, pronta para crescer.'),
    W('Leia três nomes com um for, guarde em uma lista e depois mostre todos, um por linha, na ordem.', 'nomes = []\n', 'nomes = []\nfor i in range(3):\n    nomes.append(input("Nome? "))\nfor nome in nomes:\n    print(nome)', [[['Ana', 'Leo', 'Bia'], 'Ana\nLeo\nBia']], 'Um for para ler com append, e outro for para mostrar.', ['append', 'Use append para colocar os nomes na lista.']) ] },
  { nome: 'Ferramentas de lista', c: [
    T('Python já traz prontas', 'sum soma, max acha o maior, min acha o menor e sorted devolve em ordem.', 'n = [4, 1, 9]\nprint(sum(n), max(n), min(n))\nprint(sorted(n))', '14 9 1\n[1, 4, 9]'),
    Q('O que aparece na tela?', ['8', '5', '3', '[5, 3]'], 'sum soma todos os itens.', 'print(sum([5, 3]))'),
    Q('O que aparece na tela?', ['True', 'False', '2', 'uva'], 'in pergunta se o item está na lista.', 'print("uva" in ["kiwi", "uva"])'),
    B('Complete para calcular a média', 'notas = [6, 8, 10]\nprint(sum(notas) / ___(notas))', ['len', 'max', 'sum', 'min'], 'Média é a soma dividida pela quantidade.'),
    Q('O que aparece na tela?', ['[1, 2]', '[1, 2, 3]', '[2, 3]', '[1]'], '[0:2] pega da posição 0 até antes da 2.', 'n = [1, 2, 3]\nprint(n[0:2])'),
    Q('O que aparece na tela?', ["['b']", "['a', 'b']", "['a']", 'b'], 'remove tira o item pelo valor.', 'x = ["a", "b"]\nx.remove("a")\nprint(x)'),
    W('A lista precos já existe. Mostre o maior preço, o menor e a soma, um por linha.', 'precos = [12, 5, 30, 8]\n', 'precos = [12, 5, 30, 8]\nprint(max(precos))\nprint(min(precos))\nprint(sum(precos))', [[[], '30\n5\n55']], 'Use max(precos), min(precos) e sum(precos).', ['max[\\s\\S]*min[\\s\\S]*sum', 'Deixe o Python achar os valores com max, min e sum.']) ] }],
  projeto: { nome: 'Boletim', arquivo: 'curso/5_boletim.py', p: 'Leia 4 notas, guarde em uma lista e mostre duas linhas: Média: 7.5 e Maior: 9.0 (a média com uma casa decimal).', s: '# Projeto 5: boletim\n# Leia 4 notas (float) e mostre:\n# Média: 7.5\n# Maior: 9.0\n\nnotas = []\n', sol: 'notas = []\nfor i in range(4):\n    notas.append(float(input("Nota? ")))\nmedia = sum(notas) / len(notas)\nprint(f"Média: {media:.1f}")\nprint(f"Maior: {max(notas)}")', t: [[['6', '7', '8', '9'], 'Média: 7.5\nMaior: 9.0'], [['10', '5', '5', '10'], 'Média: 7.5\nMaior: 10.0']] } },
{ id: 'funcoes', nome: 'Funções', sobre: 'Criar as suas próprias ordens', cor: '#b03a62', licoes: [
  { nome: 'Criar com def', c: [
    T('Dê nome a um pedaço de código', 'def cria a função, mas ela só roda quando você chama pelo nome, com parênteses.', 'def cumprimentar():\n    print("Olá!")\n\ncumprimentar()\ncumprimentar()', 'Olá!\nOlá!'),
    Q('O que aparece na tela?', ['B', 'A\nB', 'A', 'Nada'], 'A função foi criada, mas ninguém a chamou.', 'def f():\n    print("A")\n\nprint("B")'),
    T('Entregar um valor', 'O nome entre parênteses é um parâmetro: ele recebe o valor que você passa ao chamar.', 'def ola(nome):\n    print(f"Oi, {nome}")\n\nola("Ana")', 'Oi, Ana'),
    Q('O que aparece na tela?', ['10', '5', 'n * 2', 'Dá erro'], 'n recebe 5, e a função mostra 5 * 2.', 'def dobro(n):\n    print(n * 2)\n\ndobro(5)'),
    B('Complete para criar a função', '___ oi():\n    print("oi")\n\noi()', ['def', 'function', 'func', 'criar'], 'def vem de define.'),
    O('Monte: crie a função e depois chame', ['def linha():', '    print("-----")', 'linha()'], ['linha:'], 'A função precisa ser criada antes de ser chamada.'),
    W('Crie a função elogiar(nome) que mostra: Ana arrasou! (com o nome recebido). O professor vai chamá-la para testar.', '', 'def elogiar(nome):\n    print(f"{nome} arrasou!")', [[[], 'Ana arrasou!', 'elogiar("Ana")'], [[], 'Leo arrasou!', 'elogiar("Leo")']], 'def elogiar(nome): e, recuado, print(f"{nome} arrasou!"). Não precisa chamar.') ] },
  { nome: 'Devolver com return', c: [
    T('return entrega o resultado', 'print só mostra. return devolve o valor para quem chamou, que pode guardar ou usar em outra conta.', 'def soma(a, b):\n    return a + b\n\nx = soma(2, 3)\nprint(x * 10)', '50'),
    Q('O que aparece na tela?', ['9', '3', 'Nada', 'Dá erro'], 'A função devolve 9, e o print mostra.', 'def quadrado(n):\n    return n * n\n\nprint(quadrado(3))'),
    Q('O que aparece na tela?', ['Nada', '4', 'None', 'Dá erro'], 'O valor foi devolvido, mas ninguém mostrou.', 'def f():\n    return 4\n\nf()'),
    Q('O que aparece na tela?', ['1', '1\n2', '2', 'Nada'], 'return encerra a função. A linha depois dele nunca roda.', 'def f():\n    print(1)\n    return\n    print(2)\n\nf()'),
    B('Complete para a função devolver o maior', 'def maior(a, b):\n    if a > b:\n        ___ a\n    return b\n\nprint(maior(9, 4))', ['return', 'print', 'devolve', 'break'], 'return pode aparecer em mais de um lugar.'),
    W('Crie a função area(base, altura) que devolve a multiplicação dos dois. Use return, não print.', '', 'def area(base, altura):\n    return base * altura', [[[], '20', 'print(area(4, 5))'], [[], '7', 'print(area(2, 3) + 1)']], 'A linha de dentro é: return base * altura', ['\\breturn\\b', 'Use return para devolver o valor.']) ] },
  { nome: 'Funções na prática', c: [
    T('Valor padrão', 'Um parâmetro pode ter um valor que vale quando ninguém informa outro.', 'def cafe(acucar=1):\n    print(f"Café com {acucar}")\n\ncafe()\ncafe(3)', 'Café com 1\nCafé com 3'),
    Q('O que aparece na tela?', ['Oi, você', 'Oi, nome', 'Oi, ', 'Dá erro'], 'Sem valor na chamada, vale o padrão.', 'def ola(nome="você"):\n    print(f"Oi, {nome}")\n\nola()'),
    Q('O que aparece na tela?', ['1', '5', '1\n5', 'Dá erro'], 'A variável x de dentro da função é outra. A de fora não muda.', 'x = 1\ndef f():\n    x = 5\n\nf()\nprint(x)'),
    B('Complete para usar o que a função devolve', 'def triplo(n):\n    return n * 3\n\nr = ___\nprint(r)', ['triplo(4)', 'triplo', 'return 4', 'def triplo'], 'Para rodar a função, use os parênteses com o valor.'),
    Q('Qual é a maior vantagem de usar funções?', ['Escrever uma vez e usar muitas', 'O programa fica maior', 'Funcionam sem Python', 'Não precisam de nome'], 'E, se houver um erro, você corrige em um lugar só.'),
    O('Monte: função com desconto de 10 por padrão', ['def preco_final(preco, desconto=10):', '    return preco - desconto', 'print(preco_final(50))'], [], 'O parâmetro com valor padrão vem depois dos outros.'),
    W('Crie a função eh_par(n) que devolve True se n for par e False se não for.', '', 'def eh_par(n):\n    return n % 2 == 0', [[[], 'True', 'print(eh_par(8))'], [[], 'False', 'print(eh_par(3))']], 'A comparação já dá True ou False: return n % 2 == 0', ['\\breturn\\b', 'Use return para devolver o valor.']) ] }],
  projeto: { nome: 'Calculadora', arquivo: 'curso/6_calculadora.py', p: 'Crie a função calcular(a, sinal, b) que devolve o resultado para os sinais + - * e /. Depois leia um número, o sinal e outro número (nessa ordem) e mostre o resultado.', s: '# Projeto 6: calculadora\n# Entradas: 8, depois *, depois 2\n# Saída: 16.0\n\ndef calcular(a, sinal, b):\n    if sinal == "+":\n        return a + b\n', sol: 'def calcular(a, sinal, b):\n    if sinal == "+":\n        return a + b\n    elif sinal == "-":\n        return a - b\n    elif sinal == "*":\n        return a * b\n    else:\n        return a / b\n\na = float(input("Número? "))\nsinal = input("Sinal? ")\nb = float(input("Número? "))\nprint(calcular(a, sinal, b))', t: [[['8', '*', '2'], '16.0'], [['8', '+', '2'], '10.0'], [['8', '-', '2'], '6.0'], [['8', '/', '2'], '4.0']], must: ['def\\s+calcular', 'Crie a função calcular.'] } },
{ id: 'dicionarios', nome: 'Dicionários', sobre: 'Encontrar valores pelo nome', cor: '#7a6a12', licoes: [
  { nome: 'Chave e valor', c: [
    T('Como uma agenda', 'Um dicionário liga uma chave a um valor. Você procura pela chave, não pela posição.', 'idades = {"Ana": 30, "Leo": 8}\nprint(idades["Leo"])', '8'),
    Q('O que aparece na tela?', ['5', 'maçã', 'preco', 'Dá erro'], 'A chave "maçã" está ligada ao valor 5.', 'preco = {"maçã": 5, "uva": 9}\nprint(preco["maçã"])'),
    B('Complete para adicionar Bia com 25', 'idades = {"Ana": 30}\nidades___ = 25\nprint(idades)', ['["Bia"]', '("Bia")', '.Bia', '{"Bia"}'], 'Guardar em uma chave nova cria o item.'),
    Q('O que aparece na tela?', ['7', '3', '3\n7', 'Dá erro'], 'Cada chave é única. Guardar de novo troca o valor.', 'd = {"x": 3}\nd["x"] = 7\nprint(d["x"])'),
    Q('Qual é a melhor escolha para guardar o telefone de cada amigo?', ['Dicionário: nome é a chave', 'Lista: só os telefones', 'Uma variável por amigo', 'Um texto comprido'], 'Quando você busca por um nome, use dicionário.'),
    W('Crie o dicionário capital com "Brasil" valendo "Brasília" e "Chile" valendo "Santiago". Mostre a capital do Chile.', '', 'capital = {"Brasil": "Brasília", "Chile": "Santiago"}\nprint(capital["Chile"])', [[[], 'Santiago']], 'Chaves { }, com dois-pontos entre chave e valor. Depois print(capital["Chile"])', ['capital\\s*=\\s*\\{', 'Crie o dicionário com o nome capital.']) ] },
  { nome: 'Procurar e percorrer', c: [
    T('Procurar sem medo', 'Pedir uma chave que não existe dá erro. in pergunta antes, e get devolve um valor reserva.', 'd = {"a": 1}\nprint("b" in d)\nprint(d.get("b", 0))', 'False\n0'),
    Q('O que aparece na tela?', ['não tem', 'None', 'b', 'Dá erro'], 'A chave "b" não existe, então vale a reserva.', 'd = {"a": 1}\nprint(d.get("b", "não tem"))'),
    T('Passar por todos os pares', 'items() entrega a chave e o valor juntos em cada volta.', 'for nome, idade in {"Ana": 30, "Leo": 8}.items():\n    print(nome, idade)', 'Ana 30\nLeo 8'),
    Q('O que aparece na tela?', ['a\nb', '1\n2', 'a 1\nb 2', 'Dá erro'], 'Sem items(), o for passa só pelas chaves.', 'for x in {"a": 1, "b": 2}:\n    print(x)'),
    B('Complete para mostrar produto e preço', 'p = {"pão": 1, "leite": 5}\nfor nome, valor in p.___():\n    print(nome, valor)', ['items', 'keys', 'values', 'get'], 'items dá os pares.'),
    W('O dicionário estoque já existe. Leia um produto e mostre a quantidade, ou 0 se ele não existir.', 'estoque = {"caneta": 12, "lápis": 30}\n', 'estoque = {"caneta": 12, "lápis": 30}\nproduto = input("Produto? ")\nprint(estoque.get(produto, 0))', [[['caneta'], '12'], [['lápis'], '30'], [['régua'], '0']], 'get aceita o valor reserva: estoque.get(produto, 0)') ] },
  { nome: 'Contar coisas', c: [
    T('Contador com dicionário', 'Para cada item, pegue a conta atual (ou zero) e some 1.', 'contagem = {}\nfor letra in "banana":\n    contagem[letra] = contagem.get(letra, 0) + 1\nprint(contagem)', "{'b': 1, 'a': 3, 'n': 2}"),
    Q('O que aparece na tela?', ['2', '1', '3', 'Dá erro'], '"sim" aparece duas vezes na lista.', 'votos = {}\nfor v in ["sim", "não", "sim"]:\n    votos[v] = votos.get(v, 0) + 1\nprint(votos["sim"])'),
    B('Complete o contador', 'c = {}\nfor x in ["a", "a"]:\n    c[x] = c.get(x, ___) + 1\nprint(c)', ['0', '1', 'x', '""'], 'Quem ainda não apareceu começa em zero.'),
    O('Monte: some todos os preços do dicionário', ['precos = {"pão": 2, "queijo": 9}', 'total = 0', 'for valor in precos.values():', '    total += valor', 'print(total)'], [], 'values() passa só pelos valores.'),
    Q('O que aparece na tela?', ['2', '1', '3', '4'], 'len conta os pares do dicionário.', 'print(len({"a": 1, "b": 3}))'),
    W('Leia uma palavra e uma letra (nessa ordem) e mostre quantas vezes a letra aparece na palavra.', '', 'palavra = input("Palavra? ")\nletra = input("Letra? ")\ncontagem = {}\nfor l in palavra:\n    contagem[l] = contagem.get(l, 0) + 1\nprint(contagem.get(letra, 0))', [[['banana', 'a'], '3'], [['gato', 'z'], '0']], 'Percorra a palavra com for e some 1 quando a letra for igual.') ] }],
  projeto: { nome: 'Agenda', arquivo: 'curso/7_agenda.py', p: 'Repita perguntando um comando. add: leia nome e telefone e guarde. ver: leia o nome e mostre o telefone, ou Não achei. sair: termine.', s: '# Projeto 7: agenda\n# add  -> lê nome e telefone, guarda\n# ver  -> lê nome, mostra o telefone ou: Não achei\n# sair -> termina\n\nagenda = {}\nwhile True:\n    comando = input("Comando? ")\n    if comando == "sair":\n        break\n', sol: 'agenda = {}\nwhile True:\n    comando = input("Comando? ")\n    if comando == "sair":\n        break\n    elif comando == "add":\n        nome = input("Nome? ")\n        agenda[nome] = input("Telefone? ")\n    elif comando == "ver":\n        print(agenda.get(input("Nome? "), "Não achei"))', t: [[['add', 'Ana', '555-0101', 'ver', 'Ana', 'sair'], '555-0101'], [['ver', 'Leo', 'sair'], 'Não achei']] } },
{ id: 'textos', nome: 'Textos e erros', sobre: 'Tratar textos e não deixar o programa quebrar', cor: '#4a5fc1', licoes: [
  { nome: 'Truques com texto', c: [
    T('Textos têm ferramentas', 'upper deixa maiúsculo, lower minúsculo, strip tira espaços das pontas e replace troca um pedaço.', 'nome = "  Ana "\nprint(nome.strip().upper())', 'ANA'),
    Q('O que aparece na tela?', ['oi', 'OI', 'Oi', 'Dá erro'], 'lower deixa tudo minúsculo.', 'print("OI".lower())'),
    Q('O que aparece na tela?', ['bala', 'bola', 'ala', 'Dá erro'], 'replace troca "o" por "a".', 'print("bola".replace("o", "a"))'),
    Q('O que aparece na tela?', ['Ana', 'ANA', 'ana', 'None'], 'Os métodos devolvem um texto novo. O original não muda se você não guardar.', 'nome = "Ana"\nnome.upper()\nprint(nome)'),
    B('Complete para aceitar SIM, Sim ou sim', 'r = "SIM"\nif r.___() == "sim":\n    print("ok")', ['lower', 'upper', 'strip', 'title'], 'Deixar minúsculo antes de comparar evita surpresas.'),
    Q('O que aparece na tela?', ['P', 'y', 'Python', 'Dá erro'], 'Texto também tem posições, como uma lista.', 'print("Python"[0])'),
    W('Leia um nome e mostre em maiúsculas, sem espaços nas pontas.', '', 'print(input("Nome? ").strip().upper())', [[['  ana '], 'ANA'], [['Leo'], 'LEO']], 'Dá para encadear: texto.strip().upper()') ] },
  { nome: 'Separar e juntar', c: [
    T('De texto para lista e de volta', 'split corta o texto nos espaços e devolve uma lista. join junta uma lista em um texto.', 'partes = "a b c".split()\nprint(partes)\nprint("-".join(partes))', "['a', 'b', 'c']\na-b-c"),
    Q('O que aparece na tela?', ['3', '13', '1', '2'], 'split separa em três palavras, e len conta.', 'print(len("eu sei programar".split()))'),
    Q('O que aparece na tela?', ["['10', '20']", '[10, 20]', '10 20', "['10,20']"], 'Dá para cortar na vírgula. Os pedaços continuam sendo texto.', 'print("10,20".split(","))'),
    B('Complete para juntar com espaço', 'p = ["bom", "dia"]\nprint(" ".___(p))', ['join', 'split', 'append', 'sum'], 'O texto antes do ponto vai entre os itens.'),
    O('Monte: some números digitados em uma linha', ['texto = "4 5 6"', 'total = 0', 'for parte in texto.split():', '    total += int(parte)', 'print(total)'], [], 'Cada parte é texto, por isso o int.'),
    W('Leia uma frase e mostre quantas palavras ela tem.', '', 'frase = input("Frase? ")\nprint(len(frase.split()))', [[['o gato subiu no telhado'], '5'], [['oi'], '1']], 'len(frase.split())') ] },
  { nome: 'Lidar com erros', c: [
    T('Tentar, e ter um plano B', 'O que pode dar errado vai no try. Se der aquele erro, o Python pula para o except em vez de parar.', 'try:\n    n = int("abc")\nexcept ValueError:\n    print("Isso não é um número")', 'Isso não é um número'),
    Q('O que aparece na tela?', ['ops', 'A\nops', 'A', 'Dá erro'], 'A divisão por zero falha antes do print("A").', 'try:\n    x = 1 / 0\n    print("A")\nexcept ZeroDivisionError:\n    print("ops")'),
    Q('O que aparece na tela?', ['8', '8\nerro', 'erro', 'Nada'], 'Sem erro, o except é ignorado.', 'try:\n    print(int("8"))\nexcept ValueError:\n    print("erro")'),
    Q('A última linha do erro diz: NameError: name \'idade\' is not defined. O que houve?', ['A variável idade não foi criada', 'A idade é inválida', 'Falta converter para int', 'O arquivo sumiu'], 'Comece sempre pela última linha: ela diz o tipo do erro e o motivo.'),
    B('Complete para capturar o erro de conversão', 'try:\n    int("x")\n___ ValueError:\n    print("erro")', ['except', 'else', 'catch', 'if'], 'try e except andam juntos.'),
    W('Leia um texto e mostre o dobro do número. Se não for um número inteiro, mostre: Digite só números', '', 'try:\n    n = int(input("Número? "))\n    print(n * 2)\nexcept ValueError:\n    print("Digite só números")', [[['21'], '42'], [['abc'], 'Digite só números']], 'Coloque o int(input(...)) dentro do try e trate com except ValueError:', ['\\btry\\b', 'Use try e except.']) ] }],
  projeto: { nome: 'Jogo de adivinhar', arquivo: 'curso/8_adivinhar.py', p: 'O segredo é 42. Leia palpites até acertar. Mostre Maior se o segredo for maior que o palpite, Menor se for menor, Número inválido se não for número, e Acertou! no fim.', s: '# Projeto 8: adivinhar o número\n# Depois que o professor aprovar, sorteie o segredo:\n#   import random\n#   segredo = random.randint(1, 100)\n\nsegredo = 42\n', sol: 'segredo = 42\nwhile True:\n    try:\n        n = int(input("Palpite? "))\n    except ValueError:\n        print("Número inválido")\n        continue\n    if n == segredo:\n        print("Acertou!")\n        break\n    elif n < segredo:\n        print("Maior")\n    else:\n        print("Menor")', t: [[['10', '90', 'x', '42'], 'Maior\nMenor\nNúmero inválido\nAcertou!'], [['42'], 'Acertou!']] } },
{ id: 'janelas', nome: 'Janelas com tkinter', sobre: 'Programas com botões e campos. A janela abre no modo Linux', cor: '#c2410c', tk: true, licoes: [
  { nome: 'A primeira janela', c: [
    T('Uma janela e um texto', 'Tk cria a janela. Label é um texto. pack coloca na tela. mainloop deixa a janela aberta, esperando toques.', 'import tkinter as tk\n\njanela = tk.Tk()\ntk.Label(janela, text="Olá!").pack()\njanela.mainloop()'),
    Q('O que faz o mainloop?', ['Mantém a janela aberta e esperando', 'Cria um botão', 'Fecha a janela', 'Repete o texto'], 'Sem ele, o programa termina e a janela some.'),
    Q('Você criou um Label, mas ele não aparece. O que faltou?', ['Chamar pack()', 'Usar print', 'Reiniciar o celular', 'Criar outra janela'], 'Criar não basta: é preciso posicionar com pack.'),
    B('Complete para criar a janela', 'import tkinter as tk\njanela = tk.___()', ['Tk', 'Janela', 'Label', 'window'], 'Tk, com T maiúsculo.'),
    O('Monte uma janela com um texto', ['import tkinter as tk', 'janela = tk.Tk()', 'tk.Label(janela, text="Oi").pack()', 'janela.mainloop()'], [], 'Importar, criar, colocar as peças e, por último, mainloop.') ] },
  { nome: 'Botões', c: [
    T('Botão chama função', 'Em command vai o nome da função, sem parênteses. O tkinter a chama quando alguém toca no botão.', 'def tocar():\n    print("Tocou!")\n\ntk.Button(janela, text="Toque", command=tocar).pack()'),
    Q('Por que command=tocar, sem parênteses?', ['Com parênteses ela rodaria na hora, sem toque', 'Porque é mais curto', 'Parênteses são proibidos', 'Tanto faz'], 'Você entrega a função para ser chamada depois.'),
    B('Complete para o botão funcionar', 'tk.Button(janela, text="Ok", ___=salvar).pack()', ['command', 'click', 'print', 'def'], 'command recebe a função.'),
    Q('Como mudar o texto de um Label que já existe?', ['texto.config(text="Novo")', 'print("Novo")', 'texto = "Novo"', 'texto.pack("Novo")'], 'config altera uma peça já criada. Para isso, guarde o Label em uma variável.'),
    O('Monte: função que muda o texto e um botão que a chama', ['def mudar():', '    texto.config(text="Mudou")', 'tk.Button(janela, text="Mudar", command=mudar).pack()'], ['tk.Button(janela, text="Mudar", command=mudar()).pack()'], 'Primeiro a função, depois o botão que usa o nome dela.') ] },
  { nome: 'Campos de texto', c: [
    T('Ler o que a pessoa escreveu', 'Entry é o campo. Dentro da função do botão, get() pega o texto digitado.', 'campo = tk.Entry(janela)\ncampo.pack()\n\ndef ler():\n    print(campo.get())'),
    Q('O que campo.get() devolve?', ['Sempre um texto', 'Sempre um número', 'Uma janela', 'Nada'], 'Igual ao input: para fazer contas, converta com int ou float.'),
    Q('Por que chamar get() dentro da função do botão?', ['Antes do toque o campo ainda está vazio', 'Porque get só existe em funções', 'Para o botão aparecer', 'Para fechar a janela'], 'O código de fora roda antes de a pessoa digitar.'),
    B('Complete para pegar o texto', 'nome = campo.___()', ['get', 'text', 'input', 'pack'], 'get quer dizer pegar.'),
    O('Monte a função que cumprimenta usando o campo', ['def ola():', '    nome = campo.get()', '    texto.config(text=f"Olá, {nome}!")'], ['    nome = input()'], 'Pega do campo e mostra no Label.') ] }],
  projeto: { nome: 'Contador de toques', arquivo: 'curso/9_contador.py', p: 'Faça uma janela com um texto e um botão que soma 1 a cada toque. Para ver a janela, rode no modo Linux. Aqui o professor confere se as peças estão todas no código.', s: '# Projeto 9: contador de toques\n# A janela abre no modo Linux (digite linux no terminal)\nimport tkinter as tk\n\njanela = tk.Tk()\ntoques = 0\n\ndef somar():\n    global toques\n    toques += 1\n    # mude o texto do Label aqui\n\n', sol: 'import tkinter as tk\n\njanela = tk.Tk()\ntoques = 0\n\ndef somar():\n    global toques\n    toques += 1\n    texto.config(text=toques)\n\ntexto = tk.Label(janela, text="0")\ntexto.pack()\ntk.Button(janela, text="Somar", command=somar).pack()\njanela.mainloop()', t: [], regras: [['\\bLabel\\s*\\(', 'Falta o Label que mostra o número.'], ['\\bButton\\s*\\(', 'Falta o Button.'], ['command\\s*=\\s*somar\\s*[,)]', 'Ligue o botão à função com command=somar, sem parênteses.'], ['\\.config(?:ure)?\\s*\\(|\\[["\']text["\']\\]\\s*=', 'Dentro de somar, mude o texto com config(text=toques).'], ['\\.pack\\s*\\(|\\.grid\\s*\\(|\\.place\\s*\\(', 'Coloque as peças na tela com pack().'], ['mainloop\\s*\\(', 'Falta janela.mainloop() no fim.']] } }
];
})();
if (typeof module !== 'undefined') module.exports = CURSO;
