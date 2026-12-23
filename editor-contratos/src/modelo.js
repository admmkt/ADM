/* O contrato modelo: valores iniciais, texto das cláusulas e conferência dos campos. */
const Modelo = (() => {
  const U = typeof module !== 'undefined' ? require('./util.js') : Util;

  const EMPRESA_VAZIA = { nome: '', cnpj: '', telefone: '', email: '', endereco: '', bairro: '', cidade: '', uf: '' };

  const OBRIGACOES = 'Compete à CONTRATADA o fornecimento de todos os materiais, insumos e mão de obra qualificada, necessários à fiel execução do objeto deste contrato, garantindo o cumprimento das normas técnicas aplicáveis e dos princípios éticos inerentes à atividade.';

  const GALPAO = {
    nome: 'Galpão Metálico',
    itens: [
      { tipo: 'item', texto: 'Execução de cobertura em estrutura metálica, nas medidas de {medidas}, conforme discriminação de materiais a seguir:' },
      { tipo: 'item', texto: 'Tesouras de duas águas em perfil metálico 100x50 mm, chapa #14, com perfis complementares em 92x30 mm, chapa #14. Tirante da tesoura em ferro redondo maciço de 5/8". Cada água da tesoura contará com 4 (quatro) terças em perfil 100x50 mm, chapa #14, enrijecidas. Os pontos de fixação das tesouras serão executados com chapa de 400x200 mm, espessura 1/4", fixadas por meio de barras roscadas de 1/2" passantes através da cinta até o lado oposto. O contraventamento será feito com tirantes em ferro redondo de 1/2".' },
      { tipo: 'item', texto: 'As calhas serão do tipo conjugada com pingadeira, em chapa 0,50 mm. A cobertura será executada em telhas tipo sanduíche com núcleo em isopor, com face superior em perfil trapezoidal e face inferior em painel liso, ambas em chapa 0,50 mm.' },
      { tipo: 'item', texto: 'O fechamento frontal e de fundo do telhado será executado em chapa metálica, com acabamento em pingadeira. A pintura de toda a estrutura será realizada em esmalte sintético.' },
      { tipo: 'titulo', texto: 'Opções de chumbação:' },
      { tipo: 'item', texto: 'Fixação das tesouras. 1ª opção: parabolt de 1/2"x5"1/2.' },
      { tipo: 'item', texto: '2ª opção: chumbação química com barra roscada de 1/2".' },
      { tipo: 'item', texto: '3ª opção: barra roscada atravessada na viga com porcas de ambos os lados.' },
      { tipo: 'item', texto: 'A escolha do cliente com consentimento do engenheiro responsável da obra.' },
    ],
  };

  const ATO = 'no ato da assinatura do presente contrato';
  const copia = (o) => JSON.parse(JSON.stringify(o));

  function novoContrato(empresa) {
    return {
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
      alterado: Date.now(),
      situacao: 'andamento',
      empresa: { ...EMPRESA_VAZIA, ...empresa },
      cliente: { tipo: 'pf', nome: '', qualificacao: 'brasileiro(a)', documento: '', representante: '', endereco: '', complemento: '', bairro: '', cidade: '', uf: 'MG', cep: '' },
      obra: { mesmo: true, endereco: '', complemento: '', bairro: '', cidade: '', uf: 'MG', cep: '' },
      servico: { nome: GALPAO.nome, medidas: '', itens: copia(GALPAO.itens) },
      valor: null,
      parcelamento: 'iguais', // ou 'personalizadas'
      vencimento: '', // da 1ª parcela; as outras seguem mês a mês
      parcelas: [ // a entrada, quando existe, é sempre a primeira
        { entrada: true, nome: '', valor: null, quando: ATO },
        { nome: '', valor: null, quando: 'no momento da realização do pedido das telhas' },
        { nome: '', valor: null, quando: 'na finalização da obra' },
      ],
      prazo: { numero: '', unidade: 'dias corridos' },
      garantia: { tipo: 'lei', numero: '', unidade: 'meses', texto: '' },
      obrigacoes: OBRIGACOES,
      extras: [],
      foro: '',
      local: '',
      data: U.hoje(),
      testemunhas: [{ nome: '', cpf: '' }, { nome: '', cpf: '' }],
    };
  }

  /* Separa um texto colado em itens: cada parágrafo, marcador ou linha de lista vira um. */
  function separarItens(texto) {
    const linhas = String(texto).replace(/\r\n?/g, '\n').replace(/[\u00a0\t]/g, ' ').trim().split('\n').map((l) => l.trim());
    const temVazias = linhas.includes('');
    const marcador = /^(?:[•·●▪◦‣]\s*|[-–—*]\s+|\d{1,2}[.)]\s+|[a-z]\)\s+)/i;
    const itens = [];
    let novo = true;
    for (const linha of linhas) {
      if (!linha) { novo = true; continue; }
      const limpa = linha.replace(marcador, '');
      const anterior = itens.at(-1) || '';
      // Linha quebrada no meio da frase (comum ao copiar de PDF) continua o item anterior.
      const continua = !novo && limpa === linha && !/[.;:!?]$/.test(anterior) && (temVazias || !/^\p{Lu}/u.test(linha));
      if (continua) itens[itens.length - 1] = `${anterior} ${linha}`;
      else if (limpa) itens.push(limpa);
      novo = false;
    }
    return itens;
  }

  /* Completa contratos de versões anteriores com os campos que ainda não existiam. */
  function completar(x) {
    const n = novoContrato(null);
    const r = { ...n, ...x };
    for (const k of ['empresa', 'cliente', 'obra', 'servico', 'prazo', 'garantia']) r[k] = { ...n[k], ...x[k] };
    // Antes, a entrada era só a primeira parcela, e a seguinte se chamava "2ª". O texto desses contratos não pode mudar.
    if (!x.parcelamento) {
      r.parcelamento = 'personalizadas';
      const total = r.parcelas.length;
      r.parcelas = r.parcelas.map((p, i) => (total > 1 && i === 0 && !p.nome ? { ...p, entrada: true }
        : total > 1 && !p.nome ? { ...p, nome: `${i + 1}ª parcela` } : p));
    }
    return r;
  }

  /* Confere o conteúdo de uma cópia de segurança. Devolve os dados prontos para uso ou null. */
  function lerCopia(d) {
    const objeto = (o) => !!o && typeof o === 'object' && !Array.isArray(o);
    const itens = (l) => Array.isArray(l) && l.every((i) => objeto(i) && typeof i.texto === 'string');
    const contrato = (x) => objeto(x) && /^[\w-]+$/.test(x.id) && Number.isFinite(x.alterado) && objeto(x.cliente)
      && typeof x.cliente.nome === 'string' && typeof x.cliente.documento === 'string' && objeto(x.obra)
      && objeto(x.servico) && typeof x.servico.nome === 'string' && itens(x.servico.itens)
      && Array.isArray(x.parcelas) && x.parcelas.every(objeto);
    if (!objeto(d) || !Array.isArray(d.contratos) || !d.contratos.every(contrato)) return null;
    if (new Set(d.contratos.map((x) => x.id)).size !== d.contratos.length) return null;
    const servicos = Array.isArray(d.servicos) ? d.servicos.filter((s) => objeto(s) && typeof s.nome === 'string' && itens(s.itens)) : [];
    return {
      empresa: objeto(d.empresa) ? { ...EMPRESA_VAZIA, ...d.empresa } : null,
      servicos: servicos.length ? servicos : [copia(GALPAO)],
      contratos: d.contratos.map(completar),
    };
  }

  const entrada = (c) => (c.parcelas[0]?.entrada ? c.parcelas[0] : null);
  const semEntrada = (c) => c.parcelas.filter((p) => !p.entrada);
  function nomeParcela(c, i) {
    const p = c.parcelas[i];
    const e = entrada(c) ? 1 : 0;
    if (p.nome) return p.nome;
    if (p.entrada) return 'Entrada';
    if (c.parcelas.length - e === 1) return e ? 'Parcela única' : 'Pagamento único';
    return `${i + 1 - e}ª parcela`;
  }
  const somaParcelas = (c) => c.parcelas.reduce((s, p) => s + (p.valor || 0), 0);
  const somaPagas = (c) => c.parcelas.reduce((s, p) => s + (p.paga ? p.valor || 0 : 0), 0);
  const faltaReceber = (c) => Math.max(0, (c.valor || 0) - somaPagas(c));
  /* O que sobra do total depois da entrada; null enquanto falta informar o total ou a entrada. */
  const restante = (c) => (!c.valor || (entrada(c) && !entrada(c).valor) ? null : c.valor - (entrada(c)?.valor || 0));
  /* No modo "iguais", divide o restante entre as parcelas em aberto; as pagas não mudam. */
  function igualar(c) {
    if (c.parcelamento !== 'iguais') return;
    const parcelas = semEntrada(c);
    const abertas = parcelas.filter((p) => !p.paga);
    const falta = (restante(c) || 0) - parcelas.reduce((t, p) => t + (p.paga ? p.valor || 0 : 0), 0);
    const base = Math.floor(falta / abertas.length);
    // Os centavos que sobram ficam na primeira parcela em aberto.
    abertas.forEach((p, i) => { p.valor = falta > 0 ? base + (i === 0 ? falta - base * abertas.length : 0) : null; });
  }
  /* Nomes "2ª parcela" herdados de contratos antigos voltam a ser automáticos quando a quantidade muda. */
  function renumerar(c) {
    for (const p of c.parcelas) if (/^\d+ª parcela$/.test(p.nome)) p.nome = '';
  }
  function comEntrada(c, sim) {
    if (sim === !!entrada(c)) return;
    if (sim) c.parcelas.unshift({ entrada: true, nome: '', valor: null, quando: ATO });
    else c.parcelas.shift();
    renumerar(c);
    igualar(c);
  }
  /* Muda a quantidade de parcelas, sem contar a entrada. Parcelas pagas nunca são retiradas. */
  function quantasParcelas(c, n) {
    const e = entrada(c) ? 1 : 0;
    const minimo = c.parcelas.findLastIndex((p) => p.paga && !p.entrada) + 1 - e;
    const total = Math.max(minimo, Math.min(60, Math.max(0, Math.floor(n) || 0))) + e;
    if (total === c.parcelas.length) return;
    while (c.parcelas.length < total) c.parcelas.push({ nome: '', valor: null, quando: textoVencimento(c.vencimento, c.parcelas.length - e) });
    c.parcelas.length = total;
    renumerar(c);
    igualar(c);
  }
  const VENCIMENTO = 'com vencimento em ';
  /* Mesmo dia nos meses seguintes; dia 31 vira o último dia dos meses menores. */
  function textoVencimento(inicio, i) {
    if (!inicio) return '';
    const [a, m, d] = inicio.split('-').map(Number);
    const ultimo = new Date(a, m + i, 0);
    return `${VENCIMENTO}${[Math.min(d, ultimo.getDate()), ultimo.getMonth() + 1].map((x) => String(x).padStart(2, '0')).join('/')}/${ultimo.getFullYear()}`;
  }
  function vencer(c, inicio) {
    c.vencimento = inicio;
    if (inicio) semEntrada(c).forEach((p, i) => { if (!p.paga) p.quando = textoVencimento(inicio, i); });
  }
  /* Um contrato duplicado começa sem pagamentos e sem as datas de vencimento do original. */
  function limparPagamentos(c) {
    c.vencimento = '';
    for (const p of c.parcelas) {
      p.paga = false;
      if (p.quando.startsWith(VENCIMENTO)) p.quando = '';
    }
  }
  const usaMedidas = (c) => c.servico.itens.some((i) => i.texto.includes('{medidas}'));
  const cidadeUf = (o) => (o.cidade ? o.cidade + (o.uf ? `/${o.uf}` : '') : '');
  const foroDe = (c) => c.foro || cidadeUf(c.empresa);
  const localDe = (c) => c.local || cidadeUf(c.empresa);

  const SINGULAR = { dias: 'dia', 'dias corridos': 'dia corrido', 'dias úteis': 'dia útil', meses: 'mês', anos: 'ano' };
  function periodo(numero, unidade) {
    const n = Number(numero);
    return n ? `${n} (${U.extenso(n)}) ${n === 1 ? SINGULAR[unidade] : unidade}` : '';
  }

  const esc = (t) => String(t).replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));
  /* Parte variável do contrato. `k` liga o trecho ao campo do formulário. */
  const f = (k, valor, rotulo) => (String(valor || '').trim()
    ? `<span class="f" data-ir="${k}">${esc(String(valor).trim())}</span>`
    : `<span class="f vazio" data-ir="${k}">${esc(rotulo)}</span>`);

  function endereco(k, o) {
    const partes = [f(`${k}.endereco`, o.endereco, 'rua e número')];
    if (o.complemento.trim()) partes.push(f(`${k}.complemento`, o.complemento));
    if (o.bairro) partes.push(`Bairro ${f(`${k}.bairro`, o.bairro)}`);
    partes.push(f(`${k}.cidade`, cidadeUf(o), 'cidade'));
    if (o.cep) partes.push(`CEP ${f(`${k}.cep`, o.cep)}`);
    return partes.join(', ');
  }
  const paragrafos = (k, texto, rotulo) => (texto.trim() ? texto.split(/\n+/).filter((t) => t.trim()) : [''])
    .map((t) => ({ tipo: 'p', html: f(k, t, rotulo) }));
  const valorExtenso = (k, v, maiusculo) => {
    if (!v) return `R$\u00a0${f(k, '', 'valor')}`;
    const ext = U.reaisExtenso(v);
    return f(k, `R$\u00a0${U.moeda(v)} (${maiusculo ? ext.toUpperCase() : ext})`);
  };

  const ORDINAIS = ['PRIMEIRA', 'SEGUNDA', 'TERCEIRA', 'QUARTA', 'QUINTA', 'SEXTA', 'SÉTIMA', 'OITAVA', 'NONA', 'DÉCIMA'];
  const ordinal = (n) => (n <= 10 ? ORDINAIS[n - 1]
    : n < 20 ? `DÉCIMA ${ORDINAIS[n - 11]}` : n === 20 ? 'VIGÉSIMA' : `VIGÉSIMA ${ORDINAIS[n - 21]}`);

  /* Devolve o contrato como lista de blocos; a paginação os distribui em folhas A4. */
  function blocos(c) {
    const e = c.empresa;
    const cl = c.cliente;
    const pj = cl.tipo === 'pj';
    const b = [];
    let numero = 0;
    const p = (html) => b.push({ tipo: 'p', html });
    const li = (html) => b.push({ tipo: 'li', html });
    const clausula = (titulo) => b.push({ tipo: 'h', html: `CLÁUSULA ${ordinal(++numero)} – ${titulo}` });

    b.push({
      tipo: 'cabecalho',
      html: `<div class="empresa">${f('empresa', e.nome, 'Nome da empresa')}</div>`
        + (e.telefone ? `<div>Tel: ${f('empresa', e.telefone)}</div>` : '')
        + (e.email ? `<div>E-mail: ${f('empresa', e.email)}</div>` : '')
        + `<div>CNPJ: ${f('empresa', e.cnpj, 'CNPJ')}</div>`
        + `<div>${f('empresa', [e.endereco, e.bairro].filter(Boolean).join(', '), 'endereço')} – ${f('empresa', cidadeUf(e), 'cidade')}</div>`,
    });
    b.push({ tipo: 'titulo', html: 'CONTRATO DE FORNECIMENTO E PRESTAÇÃO DE SERVIÇOS' });

    const quem = pj
      ? `${f('cliente.nome', cl.nome, 'razão social')}, inscrita no CNPJ nº ${f('cliente.documento', cl.documento, 'CNPJ')}, com sede à ${endereco('cliente', cl)}`
        + (cl.representante ? `, neste ato representada por ${f('cliente.representante', cl.representante)}` : '')
      : `${f('cliente.nome', cl.nome, 'nome do cliente')}, ${cl.qualificacao ? `${f('cliente.qualificacao', cl.qualificacao)}, ` : ''}inscrito(a) no CPF nº ${f('cliente.documento', cl.documento, 'CPF')}, residente e domiciliado(a) à ${endereco('cliente', cl)}`;
    const obra = c.obra.mesmo ? 'A obra será executada no mesmo endereço' : `A obra será executada no endereço: ${endereco('obra', c.obra)}`;
    p(`Celebram entre si, de um lado, <b>CONTRATANTE</b>, ${quem}. ${obra};`);
    p(`e, de outro lado, <b>CONTRATADA</b>, a empresa ${f('empresa', e.nome, 'nome da empresa')}, inscrita no CNPJ nº ${f('empresa', e.cnpj, 'CNPJ')}, com sede à ${f('empresa', [e.endereco, e.bairro, cidadeUf(e)].filter(Boolean).join(', '), 'endereço')},`);
    p('têm entre si justo e contratado o que segue:');

    clausula('DO OBJETO');
    p(`Constitui objeto do presente contrato a prestação de serviços de <b>${f('servico.nome', c.servico.nome, 'tipo de serviço')}</b>, conforme especificações a seguir:`);
    c.servico.itens.forEach((item, i) => {
      if (!item.texto.trim()) return;
      const partes = item.texto.trim().split('{medidas}')
        .map((t) => (t ? `<span class="f" data-ir="item.${i}">${esc(t)}</span>` : ''));
      const html = partes.join(f('servico.medidas', c.servico.medidas, 'medidas'));
      b.push({ tipo: item.tipo === 'titulo' ? 'sub' : 'li', html });
    });

    clausula('DO PREÇO');
    p(`Pelos serviços descritos neste contrato, o CONTRATANTE pagará à CONTRATADA o valor total de <b>${valorExtenso('valor', c.valor, true)}</b>.`);
    if (c.parcelas.length) {
      p('O pagamento será realizado da seguinte forma:');
      li(`O valor total dos serviços é de ${valorExtenso('valor', c.valor)}, a ser pago da seguinte forma:`);
      c.parcelas.forEach((x, i) => li(`${f(`parcela.${i}`, nomeParcela(c, i))}: ${valorExtenso(`parcela.${i}`, x.valor)}, ${f(`parcela.${i}`, x.quando, 'quando será pago')}${i === c.parcelas.length - 1 ? '.' : ';'}`));
    }

    clausula('DO PRAZO');
    p(`As partes ajustam o prazo de <b>${f('prazo.numero', periodo(c.prazo.numero, c.prazo.unidade), 'prazo')}</b> para a execução dos serviços objeto deste contrato, contado a partir da data de assinatura do presente instrumento, ressalvadas eventuais intercorrências alheias à vontade da CONTRATADA.`);

    clausula('DAS OBRIGAÇÕES');
    b.push(...paragrafos('obrigacoes', c.obrigacoes, 'obrigações da contratada'));

    clausula('DAS GARANTIAS');
    if (c.garantia.tipo === 'lei') p(`<span class="f" data-ir="garantia.tipo">A CONTRATADA não oferece garantia adicional além do previsto em lei.</span>`);
    else if (c.garantia.tipo === 'periodo') p(`A CONTRATADA oferece garantia de <b>${f('garantia.numero', periodo(c.garantia.numero, c.garantia.unidade), 'tempo de garantia')}</b> sobre os serviços executados, contada a partir da data de conclusão da obra, sem prejuízo da garantia prevista em lei.`);
    else b.push(...paragrafos('garantia.texto', c.garantia.texto, 'texto da garantia'));

    c.extras.forEach((x, i) => {
      clausula(f(`extra.${i}`, x.titulo.toUpperCase(), 'TÍTULO DA CLÁUSULA'));
      b.push(...paragrafos(`extra.${i}`, x.texto, 'texto da cláusula'));
    });

    clausula('DE FORO');
    p(`Fica eleito o foro da Comarca de ${f('foro', foroDe(c), 'comarca')}, com renúncia expressa a qualquer outro, por mais privilegiado que seja, para dirimir quaisquer dúvidas, controvérsias ou omissões oriundas do presente contrato.`);

    const testemunha = (t, i) => `<div class="testemunha"><div>Assinatura: <i class="linha"></i></div>`
      + `<div>Nome: ${t.nome ? f(`testemunha.${i}`, t.nome) : '<i class="linha"></i>'}</div>`
      + `<div>CPF: ${t.cpf ? f(`testemunha.${i}`, t.cpf) : '<i class="linha"></i>'}</div><em>Testemunha ${i + 1}</em></div>`;
    // Um bloco só, para as assinaturas nunca ficarem sozinhas em uma folha.
    b.push({
      tipo: 'fecho',
      html: '<p>E, por estarem justas e contratadas, as partes assinam o presente instrumento em duas vias de igual teor e forma, na presença de duas testemunhas.</p>'
        + `<p class="data">${f('local', localDe(c), 'cidade')} — ${f('data', c.data && U.dataExtenso(c.data), 'data')}.</p>`
        + `<div class="assinaturas"><div class="parte"><b>${f('empresa', e.nome, 'nome da empresa')}</b><div>CNPJ: ${f('empresa', e.cnpj, 'CNPJ')}</div><em>CONTRATADA</em></div>`
        + `<div class="parte"><div>Nome: ${f('cliente.nome', cl.nome, 'nome do cliente')}</div><div>${pj ? 'CNPJ' : 'CPF'}: ${f('cliente.documento', cl.documento, pj ? 'CNPJ' : 'CPF')}</div><em>CONTRATANTE</em></div>`
        + `${c.testemunhas.map(testemunha).join('')}</div>`,
    });
    return b;
  }

  // A busca por CEP preenche "Rua X, nº " e deixa o número para a pessoa completar.
  const semNumero = (o) => /,\s*nº\s*$/.test(o.endereco);

  /* Lista o que falta ou não confere: [{ ir, texto }]. */
  function pendencias(c) {
    const r = [];
    const exige = (ir, ok, texto) => { if (!ok) r.push({ ir, texto }); };
    const pj = c.cliente.tipo === 'pj';
    exige('empresa', c.empresa.nome && c.empresa.cnpj && c.empresa.endereco && c.empresa.cidade, 'Dados da sua empresa incompletos');
    exige('cliente.nome', c.cliente.nome.trim(), 'Nome do cliente');
    if (!c.cliente.documento) exige('cliente.documento', false, pj ? 'CNPJ do cliente' : 'CPF do cliente');
    else exige('cliente.documento', (pj ? U.cnpjValido : U.cpfValido)(c.cliente.documento), `${pj ? 'CNPJ' : 'CPF'} do cliente não é válido, confira os números`);
    exige('cliente.endereco', c.cliente.endereco.trim(), 'Endereço do cliente');
    exige('cliente.endereco', !semNumero(c.cliente), 'Número no endereço do cliente');
    exige('cliente.cidade', c.cliente.cidade.trim(), 'Cidade do cliente');
    if (!c.obra.mesmo) {
      exige('obra.endereco', c.obra.endereco.trim(), 'Endereço da obra');
      exige('obra.endereco', !semNumero(c.obra), 'Número no endereço da obra');
      exige('obra.cidade', c.obra.cidade.trim(), 'Cidade da obra');
    }
    exige('servico.nome', c.servico.nome.trim(), 'Tipo de serviço');
    exige('servico.nome', c.servico.itens.some((i) => i.texto.trim()), 'Descrição do serviço');
    if (usaMedidas(c)) exige('servico.medidas', c.servico.medidas.trim(), 'Medidas da obra');
    exige('valor', c.valor, 'Valor total');
    c.parcelas.forEach((p, i) => exige(`parcela.${i}`, p.valor && p.quando.trim(), `${nomeParcela(c, i)}: valor ou momento do pagamento`));
    if (c.valor && c.parcelas.length && c.parcelas.every((p) => p.valor)) {
      const dif = c.valor - somaParcelas(c);
      exige(`parcela.${c.parcelas.length - 1}`, !dif, dif > 0 ? `Faltam R$ ${U.moeda(dif)} nas parcelas para fechar o total` : `As parcelas passam do total em R$ ${U.moeda(-dif)}`);
    }
    exige('prazo.numero', Number(c.prazo.numero), 'Prazo de execução');
    exige('obrigacoes', c.obrigacoes.trim(), 'Obrigações da contratada');
    if (c.garantia.tipo === 'periodo') exige('garantia.numero', Number(c.garantia.numero), 'Tempo de garantia');
    if (c.garantia.tipo === 'texto') exige('garantia.texto', c.garantia.texto.trim(), 'Texto da garantia');
    c.extras.forEach((x, i) => exige(`extra.${i}`, x.titulo.trim() && x.texto.trim(), `Cláusula adicional ${i + 1}: título ou texto`));
    exige('foro', foroDe(c), 'Comarca do foro');
    exige('local', localDe(c), 'Cidade da assinatura');
    exige('data', c.data, 'Data do contrato');
    c.testemunhas.forEach((t, i) => exige(`testemunha.${i}`, !t.cpf || U.cpfValido(t.cpf), `CPF da testemunha ${i + 1} não é válido`));
    return r;
  }

  const semAcento = (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim().replace(/\s+/g, ' ');

  /* Junta os contratos por cliente: pelo CPF/CNPJ ou, sem ele, pelo nome. Mais recentes primeiro. */
  function porCliente(contratos) {
    const grupos = [];
    const novo = (x) => grupos.push({ doc: x.cliente.documento.replace(/\D/g, ''), contratos: [x] });
    const recentes = [...contratos].sort((a, b) => b.alterado - a.alterado);
    for (const x of recentes.filter((y) => y.cliente.documento)) {
      const g = grupos.find((y) => y.doc === x.cliente.documento.replace(/\D/g, ''));
      if (g) g.contratos.push(x); else novo(x);
    }
    for (const x of recentes.filter((y) => !y.cliente.documento)) {
      const nome = semAcento(x.cliente.nome);
      // Homônimos com documentos diferentes: não dá para saber de quem é, fica separado.
      const iguais = nome ? grupos.filter((y) => y.contratos.some((z) => semAcento(z.cliente.nome) === nome)) : [];
      const g = iguais.length === 1 ? iguais[0] : iguais.find((y) => !y.doc);
      if (g) g.contratos.push(x); else novo(x);
    }
    for (const g of grupos) {
      g.contratos.sort((a, b) => b.alterado - a.alterado);
      g.cliente = (g.contratos.find((x) => x.cliente.documento) || g.contratos[0]).cliente;
      g.total = g.contratos.reduce((s, x) => s + (x.valor || 0), 0);
      g.falta = g.contratos.reduce((s, x) => s + faltaReceber(x), 0);
    }
    return grupos.sort((a, b) => b.contratos[0].alterado - a.contratos[0].alterado);
  }

  const nomeArquivo = (c) => `${['Contrato', c.cliente.nome, c.servico.nome].map((t) => t.replace(/[<>:"/\\|?*\x00-\x1f]/g, ' ').trim()).filter(Boolean).join(' - ')}.pdf`;

  return { EMPRESA_VAZIA, GALPAO, copia, novoContrato, completar, lerCopia, separarItens, nomeParcela, somaParcelas, faltaReceber, entrada, semEntrada, restante, igualar, renumerar, comEntrada, quantasParcelas, vencer, limparPagamentos, usaMedidas, cidadeUf, semAcento, porCliente, blocos, pendencias, nomeArquivo };
})();
if (typeof module !== 'undefined') module.exports = Modelo;
