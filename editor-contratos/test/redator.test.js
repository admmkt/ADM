const test = require('node:test');
const assert = require('node:assert/strict');
const R = require('../src/redator.js');
const M = require('../src/modelo.js');
const U = require('../src/util.js');

const itens = (...t) => t.map((texto) => ({ tipo: 'item', texto }));
const refinar = (tom, ...t) => R.aprimorar(itens(...t), tom).itens.map((i) => i.texto);
const GARAGEM = ['1 vaga de garagem .',
  'Testeiras galvanizadas em volta da vaga nas medidas de 5.000x2.500 nas médias da testeira são, 20x70x300x130x100x30mm espessura da chapa 1.5mm',
  'Colunas em tubo quadrado de 80x80mm chapa 2,0mm',
  'Serão chumbados no chão, 4 sapatas de 150x150mm x 1/4 de espessura',
  'Com 4 bengalas cada, com 600mm, para chumbar no chão.',
  'Cobertura com telhas forro/ thermo-acústica com pintura eletrostática amadeirado.',
  'Pintura das estruturas será marrom tabaco, esmalte sintético suvinil.'];

test('descrição da garagem no tom formal', () => {
  assert.deepEqual(refinar(2, ...GARAGEM), [
    'Execução de cobertura para 1 vaga de garagem.',
    'Fornecimento e instalação de testeiras galvanizadas, em chapa de 1,5 mm de espessura, em todo o perímetro da vaga, nas dimensões de 5.000 x 2.500 mm. Perfil da testeira com dobras de 20 x 70 x 300 x 130 x 100 x 30 mm.',
    'Fornecimento e instalação de colunas em tubo quadrado de 80 x 80 mm, com parede de 2,0 mm de espessura.',
    'Instalação de 4 sapatas de 150 x 150 mm, com 1/4" de espessura, chumbadas no piso.',
    'Cada sapata contará com 4 bengalas de 600 mm, para chumbamento no piso.',
    'Execução de cobertura em telhas termoacústicas tipo forro, com pintura eletrostática em acabamento amadeirado.',
    'Pintura das estruturas em esmalte sintético Suvinil, na cor marrom tabaco.',
  ]);
});

test('os cinco tons são diferentes e preservam todos os números', () => {
  const versoes = [1, 2, 3, 4, 5].map((tom) => refinar(tom, ...GARAGEM));
  assert.equal(new Set(versoes.map(String)).size, 5);
  for (const v of versoes) assert.deepEqual(U.compararNumeros(GARAGEM.join('\n'), v.join('\n')), { sumiram: [], novos: [] });
  assert.match(versoes[0][5], /^A CONTRATADA executará a cobertura/);
  assert.match(versoes[4][3], /^A gente vai colocar 4 sapatas .* chumbadas no chão\.$/);
});

test('ações, concordância e contexto', () => {
  assert.deepEqual(refinar(2, 'vamos colocar portao de correr 3.5x2.2m', 'trocar as telhas quebradas', 'colunas serao colocadas no fundo', 'O portao vai ser pintado de preto',
    'Pintura das estruturas metálicas em esmalte sintético Suvinil, na cor marrom tabaco', 'motor de 1/2 HP com parafuso 3/8', 'bengalas de 60cm para fixar as sapatas'), [
    'Instalação de portão de correr 3,5 x 2,2 m.', 'Substituição das telhas quebradas.', 'Colunas serão instaladas no fundo.', 'O portão será pintado de preto.',
    'Pintura das estruturas metálicas em esmalte sintético Suvinil, na cor marrom tabaco.', 'Fornecimento e instalação de motor de 1/2 HP com parafuso 3/8".', 'Fornecimento e instalação de bengalas de 60 cm para fixação das sapatas.']);
});

test('texto que o redator não conhece só recebe correção; o modelo do galpão mantém {medidas} e os subtítulos', () => {
  assert.deepEqual(refinar(3, 'entrega combinada direto com o vizinho'), ['Entrega combinada direto com o vizinho.']);
  for (const tom of [1, 2, 3, 4, 5]) {
    const r = R.aprimorar(M.GALPAO.itens, tom).itens;
    assert.ok(r[0].texto.includes('{medidas}'));
    assert.equal(r[4].texto, 'Opções de chumbação:');
    assert.deepEqual(U.compararNumeros(M.GALPAO.itens.map((i) => i.texto).join('\n'), r.map((i) => i.texto).join('\n')), { sumiram: [], novos: [] });
  }
});
