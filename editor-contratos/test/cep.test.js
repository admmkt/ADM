const test = require('node:test');
const assert = require('node:assert');
const Cep = require('../src/cep.js');

const resposta = (corpo, status = 200) => ({ ok: status === 200, status, json: async () => corpo });
console.error = () => {};

test('CEP: usa o primeiro serviço quando ele responde', async () => {
  const pedidos = [];
  const r = await Cep.buscar('88.330-000', async (url) => { pedidos.push(url); return resposta({ logradouro: 'Rua A', bairro: 'Centro', localidade: 'Balneário Camboriú', uf: 'SC' }); });
  assert.deepEqual(r, { rua: 'Rua A', bairro: 'Centro', cidade: 'Balneário Camboriú', uf: 'SC' });
  assert.deepEqual(pedidos, ['https://viacep.com.br/ws/88330000/json/']);
});

test('CEP: passa para o segundo serviço e recusa estado que não bate com o CEP', async () => {
  const com = (state) => async (url) => { if (url.includes('viacep')) throw new Error('fora do ar'); return resposta({ street: 'Rua B', neighborhood: 'Centro', city: 'Itajaí', state }); };
  assert.equal((await Cep.buscar('88330000', com('SC'))).cidade, 'Itajaí');
  assert.deepEqual(await Cep.buscar('88330000', com('SP')), { erro: 'nao-encontrado' });
});

test('CEP: inexistente, incompleto e sem resposta', async () => {
  assert.deepEqual(await Cep.buscar('88330000', async () => resposta({ erro: true })), { erro: 'nao-encontrado' });
  assert.deepEqual(await Cep.buscar('123', async () => assert.fail()), { erro: 'nao-encontrado' });
  assert.deepEqual(await Cep.buscar('88330000', async () => resposta({}, 500)), { erro: 'sem-resposta' });
});
