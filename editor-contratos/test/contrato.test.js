const test = require('node:test');
const assert = require('node:assert/strict');
const U = require('../src/util.js');
const M = require('../src/modelo.js');

test('valores por extenso', () => {
  const casos = {
    8600000: 'oitenta e seis mil reais', 2800000: 'vinte e oito mil reais', 100: 'um real', 1: 'um centavo',
    100000: 'mil reais', 110000: 'mil e cem reais', 123456: 'mil duzentos e trinta e quatro reais e cinquenta e seis centavos',
    100000000: 'um milhão de reais', 100100000: 'um milhão e mil reais', 200050000: 'dois milhões e quinhentos reais',
    10000: 'cem reais', 10100: 'cento e um reais', 1500005: 'quinze mil reais e cinco centavos',
  };
  for (const [v, t] of Object.entries(casos)) assert.equal(U.reaisExtenso(Number(v)), t);
});

test('leitura de dinheiro digitado', () => {
  const casos = { 86000: 8600000, '86.000': 8600000, '86.000,00': 8600000, '1500,5': 150050, '1500.50': 150050, 'R$ 1.234.567,89': 123456789, '': null, abc: null };
  for (const [t, v] of Object.entries(casos)) assert.equal(U.lerMoeda(t), v, t);
  assert.equal(U.moeda(123456789), '1.234.567,89');
  assert.equal(U.moeda(5), '0,05');
});

test('CPF, CNPJ, CEP e data', () => {
  assert.ok(U.cpfValido('529.982.247-25'));
  assert.ok(!U.cpfValido('529.982.247-24'));
  assert.ok(!U.cpfValido('111.111.111-11'));
  assert.ok(U.cnpjValido('11.222.333/0001-81'));
  assert.ok(!U.cnpjValido('11.222.333/0001-80'));
  assert.equal(U.mascaraCnpj('11222333000181999'), '11.222.333/0001-81');
  assert.equal(U.mascaraCep('30110000'), '30.110-000');
  assert.equal(U.dataExtenso('2026-08-30'), '30 de agosto de 2026');
  assert.equal(U.dataExtenso('2026-09-01'), '1º de setembro de 2026');
});

const empresa = { nome: 'Serralheria Exemplo', cnpj: '11.222.333/0001-81', endereco: 'Rua A, 1', bairro: 'Centro', cidade: 'Belo Horizonte', uf: 'MG' };
function preenchido() {
  const c = M.novoContrato(empresa);
  Object.assign(c.cliente, { nome: 'Fulano & Filhos <x>', documento: '529.982.247-25', endereco: 'Rua B, 2', cidade: 'Contagem' });
  c.servico.medidas = '27.000 x 11.800 mm';
  c.valor = 8600000;
  [3000000, 2800000, 2800000].forEach((v, i) => { c.parcelas[i].valor = v; });
  c.prazo.numero = '45';
  return c;
}
const texto = (c) => M.blocos(c).map((b) => b.html.replace(/<[^>]+>/g, '').replaceAll('\u00a0', ' ')).join('\n');

test('contrato completo não tem pendências nem campos vazios', () => {
  const c = preenchido();
  assert.deepEqual(M.pendencias(c), []);
  assert.ok(!M.blocos(c).some((b) => b.html.includes('vazio')));
  const t = texto(c);
  for (const trecho of ['R$ 86.000,00 (OITENTA E SEIS MIL REAIS)', 'Entrada: R$ 30.000,00 (trinta mil reais), no ato', '1ª parcela: R$ 28.000,00', '2ª parcela: R$ 28.000,00',
    'prazo de 45 (quarenta e cinco) dias corridos para', 'medidas de 27.000 x 11.800 mm,', 'CLÁUSULA SEXTA – DE FORO', 'Comarca de Belo Horizonte/MG', 'Fulano &amp; Filhos &lt;x&gt;']) {
    assert.ok(t.includes(trecho), trecho);
  }
});

test('cláusulas adicionais renumeram o foro', () => {
  const c = preenchido();
  c.extras.push({ titulo: 'Da rescisão', texto: 'Texto.' });
  assert.match(texto(c), /CLÁUSULA SEXTA – DA RESCISÃO[\s\S]*CLÁUSULA SÉTIMA – DE FORO/);
});

test('pendências apontam soma das parcelas e campos em branco', () => {
  const c = preenchido();
  c.parcelas[2].valor -= 100000;
  assert.deepEqual(M.pendencias(c).map((p) => p.texto), ['Faltam R$ 1.000,00 nas parcelas para fechar o total']);
  assert.ok(M.pendencias(M.novoContrato(null)).length > 8);
});

test('nome do arquivo não leva caracteres proibidos no Windows', () => {
  assert.doesNotMatch(M.nomeArquivo(preenchido()), /[<>:"/\\|?*]/);
});

test('contratos agrupados por cliente', () => {
  const novo = (id, nome, documento, valor) => {
    const c = M.novoContrato(empresa);
    Object.assign(c, { id, valor, alterado: id });
    Object.assign(c.cliente, { nome, documento });
    return c;
  };
  const ids = (l) => M.porCliente(l).map((g) => g.contratos.map((c) => c.id));
  const lista = [novo(1, 'José Silva', '529.982.247-25', 100), novo(2, 'jose  silva', '', 50), novo(3, 'J. Silva', '52998224725', 7), novo(4, 'Ana', '', 1), novo(5, 'ana', '', 1), novo(6, '', '', 1), novo(7, '', '', 1)];
  assert.deepEqual(ids(lista), [[7], [6], [5, 4], [3, 2, 1]]);
  assert.equal(M.porCliente(lista)[3].total, 157);
  assert.deepEqual(ids([lista[0], lista[1]]), [[2, 1]]);
  // Homônimos com CPFs diferentes não se misturam.
  assert.deepEqual(ids([lista[0], novo(8, 'José Silva', '111.444.777-35', 1), lista[1]]), [[8], [2], [1]]);
});

test('parcelas pagas, valor a receber e divisão do restante', () => {
  const c = preenchido();
  assert.equal(M.faltaReceber(c), 8600000);
  c.parcelas[0].paga = true;
  assert.equal(M.faltaReceber(c), 5600000);
  assert.equal(M.porCliente([c])[0].falta, 5600000);
  c.valor = 8600001;
  M.igualar(c);
  assert.deepEqual(c.parcelas.map((p) => p.valor), [3000000, 2800001, 2800000]);
  c.parcelas.forEach((p) => { p.paga = true; });
  assert.equal(M.faltaReceber(c), 0);
  assert.ok(!texto(c).includes('Paga'));
});

test('endereço vindo do CEP sem número vira pendência', () => {
  const c = preenchido();
  c.cliente.endereco = 'Rua B, nº ';
  assert.deepEqual(M.pendencias(c).map((p) => p.texto), ['Número no endereço do cliente']);
});

test('complemento aparece no contrato só quando preenchido', () => {
  const c = preenchido();
  assert.ok(texto(c).includes('Rua B, 2, Contagem/MG'));
  c.cliente.complemento = 'Apto 101';
  c.obra = { mesmo: false, endereco: 'Rua C, 3', complemento: 'Fundos', bairro: 'Sul', cidade: 'Betim', uf: 'MG', cep: '' };
  const t = texto(c);
  assert.ok(t.includes('Rua B, 2, Apto 101, Contagem/MG'));
  assert.ok(t.includes('Rua C, 3, Fundos, Bairro Sul, Betim/MG'));
});

test('cópia de segurança: aceita versões antigas e recusa arquivos errados', () => {
  const c = preenchido();
  const ida = JSON.parse(JSON.stringify({ empresa, servicos: [M.GALPAO], contratos: [c] }));
  assert.deepEqual(M.lerCopia(ida).contratos, [c]);
  delete ida.contratos[0].situacao;
  delete ida.contratos[0].cliente.complemento;
  const lida = M.lerCopia(ida).contratos[0];
  assert.equal(lida.situacao, 'andamento');
  assert.equal(lida.cliente.complemento, '');
  for (const ruim of [null, [], {}, { contratos: 'x' }, { contratos: [{}] }, { contratos: [{ ...c, id: '"><b' }] }, { contratos: [c, c] }]) assert.equal(M.lerCopia(ruim), null);
});

test('texto colado é separado em itens', () => {
  const garagem = `Execução de cobertura para 1 vaga de garagem.

Fornecimento e instalação de testeiras em chapa galvanizada com espessura de 1,5 mm, em todo o perímetro da vaga, nas dimensões de 5.000 x 2.500 mm. Perfil da testeira com dobras de 20 x 70 x 300 x 130 x 100 x 30 mm.

Colunas de sustentação em tubo quadrado de 80 x 80 mm, com parede de 2,0 mm de espessura.

Fixação das colunas ao piso por meio de 4 sapatas metálicas de 150 x 150 mm, com 1/4" de espessura.

Cada sapata contará com 4 bengalas de ancoragem de 600 mm de comprimento, chumbadas no piso.

Cobertura em telhas termoacústicas tipo forro, com pintura eletrostática em acabamento amadeirado.

Pintura das estruturas metálicas em esmalte sintético Suvinil, na cor marrom tabaco.`;
  const sete = garagem.split('\n\n');
  assert.equal(sete.length, 7);
  assert.deepEqual(M.separarItens(garagem), sete);
  assert.deepEqual(M.separarItens(garagem.replaceAll('\n', '\r\n')), sete);
  assert.deepEqual(M.separarItens(garagem.replaceAll('\n\n', '\n')), sete);
  assert.deepEqual(M.separarItens('• Um\n•Dois\n- Três\n4. Quatro\n5) Cinco'), ['Um', 'Dois', 'Três', 'Quatro', 'Cinco']);
  assert.deepEqual(M.separarItens('Tubo de\n80 x 80 mm com\nparede fina.\nPintura branca'), ['Tubo de 80 x 80 mm com parede fina.', 'Pintura branca']);
  assert.deepEqual(M.separarItens('Esmalte sintético\nSuvinil marrom.\n\nTelhas'), ['Esmalte sintético Suvinil marrom.', 'Telhas']);
  assert.deepEqual(M.separarItens('2.500 mm de vão'), ['2.500 mm de vão']);
  assert.deepEqual(M.separarItens('  \n '), []);
});

test('conferência de medidas e estado do CEP', () => {
  const antes = 'Vaga 5.000x2.500, chapa 1.5mm, parede 2,0mm, 4 sapatas x 1/4 de espessura';
  assert.deepEqual(U.compararNumeros(antes, '5000 x 2500 mm, 1,5 mm, 2 mm, 4 sapatas de 1/4"'), { sumiram: [], novos: [] });
  assert.deepEqual(U.compararNumeros(antes, '5.000 x 2.600 mm, 1,5 mm, 2,0 mm, 4 sapatas de 1/4"'), { sumiram: ['2500'], novos: ['2600'] });
  const ufs = { '01001-000': 'SP', '32.186-010': 'MG', 70040010: 'DF', 72800000: 'GO', 73000000: 'DF', 69300000: 'RR', 69400000: 'AM', 69900000: 'AC', 68900000: 'AP', 76800000: 'RO', 99999999: 'RS' };
  for (const [cep, uf] of Object.entries(ufs)) assert.equal(U.ufDoCep(cep), uf, cep);
});

test('entrada de 3.000 e o restante de 10.000 em 6 parcelas iguais, mês a mês', () => {
  const c = preenchido();
  c.valor = 1000000;
  c.parcelas[0].valor = 300000;
  M.quantasParcelas(c, 6);
  M.vencer(c, '2027-01-31');
  assert.deepEqual(c.parcelas.map((p) => p.valor), [300000, 116670, 116666, 116666, 116666, 116666, 116666]);
  assert.equal(M.somaParcelas(c), 1000000);
  assert.deepEqual(M.pendencias(c), []);
  const t = texto(c);
  assert.match(t, /Entrada: R\$ 3\.000,00 \(três mil reais\), no ato da assinatura/);
  assert.match(t, /1ª parcela: R\$ 1\.166,70 .*com vencimento em 31\/01\/2027;/);
  assert.match(t, /2ª parcela: .*com vencimento em 28\/02\/2027;/);
  assert.match(t, /6ª parcela: .*com vencimento em 30\/06\/2027\./);
  // Paga não muda nem é retirada; o resto se ajusta.
  c.parcelas[1].paga = true;
  M.quantasParcelas(c, 0);
  assert.equal(c.parcelas.length, 2);
  M.quantasParcelas(c, 3);
  assert.deepEqual(c.parcelas.map((p) => p.valor), [300000, 116670, 291665, 291665]);
  assert.match(c.parcelas[3].quando, /31\/03\/2027$/);
});

test('sem entrada, personalizadas e entrada maior que o total', () => {
  const c = preenchido();
  M.comEntrada(c, false);
  assert.deepEqual(c.parcelas.map((p) => p.valor), [4300000, 4300000]);
  M.quantasParcelas(c, 1);
  assert.match(texto(c), /Pagamento único: R\$ 86\.000,00/);
  M.comEntrada(c, true);
  assert.equal(M.restante(c), null);
  assert.equal(c.parcelas[1].valor, null);
  c.parcelas[0].valor = 9000000;
  M.igualar(c);
  assert.equal(M.restante(c), -400000);
  assert.equal(c.parcelas[1].valor, null);
  c.parcelamento = 'personalizadas';
  c.parcelas[1].valor = 5;
  M.igualar(c);
  assert.equal(c.parcelas[1].valor, 5);
});

test('contratos salvos antes da entrada separada continuam com o mesmo texto', () => {
  const antigo = preenchido();
  delete antigo.parcelamento;
  delete antigo.vencimento;
  antigo.parcelas = [30, 25, 31].map((v) => ({ nome: '', valor: v * 100000, quando: 'x' }));
  const c = M.completar(antigo);
  assert.deepEqual(c.parcelas.map((_, i) => M.nomeParcela(c, i)), ['Entrada', '2ª parcela', '3ª parcela']);
  assert.deepEqual(c.parcelas.map((p) => p.valor), [3000000, 2500000, 3100000]);
  assert.equal(c.parcelamento, 'personalizadas');
  assert.deepEqual(M.completar(c), c);
  M.quantasParcelas(c, 3);
  assert.deepEqual(c.parcelas.map((_, i) => M.nomeParcela(c, i)), ['Entrada', '1ª parcela', '2ª parcela', '3ª parcela']);
});

test('parcela sem data termina no valor, sem lacuna nem pendência', () => {
  const c = preenchido();
  c.parcelas.forEach((p) => { p.quando = ' '; });
  assert.deepEqual(M.pendencias(c), []);
  assert.ok(!M.blocos(c).some((b) => b.html.includes('vazio')));
  assert.match(texto(c), /Entrada: R\$ 30\.000,00 \(trinta mil reais\);\n1ª parcela: R\$ 28\.000,00 \(vinte e oito mil reais\);\n2ª parcela: R\$ 28\.000,00 \(vinte e oito mil reais\)\./);
});
