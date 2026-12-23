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
  for (const trecho of ['R$ 86.000,00 (OITENTA E SEIS MIL REAIS)', 'Entrada: R$ 30.000,00 (trinta mil reais), no ato', '3ª parcela: R$ 28.000,00',
    'prazo de 45 (quarenta e cinco) dias para', 'medidas de 27.000 x 11.800 mm,', 'CLÁUSULA SEXTA – DE FORO', 'Comarca de Belo Horizonte/MG', 'Fulano &amp; Filhos &lt;x&gt;']) {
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
