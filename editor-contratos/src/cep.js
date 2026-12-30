/* Busca de endereço pelo CEP. Só o CEP é enviado. O segundo serviço entra quando o primeiro não responde. */
const Cep = (() => {
  const U = typeof module !== 'undefined' ? require('./util.js') : Util;
  const SERVICOS = [
    {
      nome: 'ViaCEP',
      url: (d) => `https://viacep.com.br/ws/${d}/json/`,
      ler: (j) => !j.erro && { rua: j.logradouro, bairro: j.bairro, cidade: j.localidade, uf: j.uf },
    },
    {
      nome: 'BrasilAPI',
      url: (d) => `https://brasilapi.com.br/api/cep/v1/${d}`,
      // Este serviço às vezes inventa um endereço para CEP inexistente; o estado denuncia.
      ler: (j, d) => U.ufDoCep(d) === j.state && { rua: j.street, bairro: j.neighborhood, cidade: j.city, uf: j.state },
    },
  ];

  /* `pedir` é o fetch de quem chama: o do Electron no .exe, o do navegador no PWA. */
  async function buscar(cep, pedir) {
    const d = String(cep).replace(/\D/g, '');
    if (d.length !== 8) return { erro: 'nao-encontrado' };
    for (const servico of [...SERVICOS, SERVICOS[0]]) {
      try {
        const r = await pedir(servico.url(d), { signal: AbortSignal.timeout(4500) });
        if (r.status === 404) return { erro: 'nao-encontrado' };
        if (r.ok) {
          const e = servico.ler(await r.json(), d);
          if (!e || !e.cidade) return { erro: 'nao-encontrado' };
          return { rua: e.rua || '', bairro: e.bairro || '', cidade: e.cidade, uf: e.uf || '' };
        }
        console.error(`Busca de CEP, ${servico.nome}: resposta ${r.status}`);
      } catch (e) {
        console.error(`Busca de CEP, ${servico.nome}:`, e.message);
      }
    }
    return { erro: 'sem-resposta' };
  }

  return { buscar };
})();
if (typeof module !== 'undefined') module.exports = Cep;
