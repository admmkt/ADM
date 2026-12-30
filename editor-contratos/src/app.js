/* Interface: lista de contratos, formulário e prévia. */
(async () => {
  const $ = (s, raiz = document) => raiz.querySelector(s);
  const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));

  const inicio = await window.api.carregar();
  const dados = { empresa: null, servicos: [Modelo.copia(Modelo.GALPAO)], contratos: [], tom: 3, tema: 'preto', ...inicio.dados };
  aplicarTema();
  dados.contratos = dados.contratos.map(Modelo.completar);
  const primeiraVez = !dados.empresa;
  dados.empresa = dados.empresa || { ...Modelo.EMPRESA_VAZIA, ...inicio.empresaPadrao };
  let c = null; // contrato aberto
  let temChave = inicio.temChave; // chave da IA guardada neste computador
  let originalCopiado = ''; // descrição enviada pelo caminho gratuito, para comparar as medidas na volta
  let clientesSalvos = []; // clientes dos outros contratos

  /* ---------- Cor do app ---------- */
  function aplicarTema() {
    document.documentElement.dataset.tema = dados.tema;
    for (const b of document.querySelectorAll('.tema [data-tema]')) b.setAttribute('aria-pressed', b.dataset.tema === dados.tema);
    window.api.tema(dados.tema);
  }

  /* ---------- Gravação ---------- */
  let pendente = null;
  function gravar() {
    clearTimeout(pendente);
    pendente = null;
    const erro = window.api.salvar(dados);
    const s = $('#situacao');
    s.classList.toggle('erro', !!erro);
    s.textContent = erro ? `Não foi possível salvar: ${erro}` : 'Salvo';
    return !erro;
  }
  function mudou() {
    c.alterado = Date.now();
    $('#situacao').textContent = 'Salvando…';
    clearTimeout(pendente);
    pendente = setTimeout(gravar, 500);
    desenharPrevia();
  }
  window.addEventListener('beforeunload', () => { if (pendente) gravar(); });
  // No celular o app é encerrado em segundo plano sem avisar.
  document.addEventListener('visibilitychange', () => { if (document.hidden && pendente) gravar(); });

  /* ---------- Diálogos ---------- */
  /* Mostra um diálogo e devolve o valor do botão escolhido ('' ao cancelar). */
  function perguntar(titulo, html, botoes = [['ok', 'Entendi', 'principal']]) {
    const d = $('#dlg');
    $('h2', d).textContent = titulo;
    $('.texto', d).innerHTML = html;
    $('.acoes', d).innerHTML = botoes.map(([v, t, cl = '']) => `<button value="${v}" class="${cl}">${esc(t)}</button>`).join('');
    d.returnValue = '';
    d.showModal();
    // Enter dentro de um campo confirma com o botão principal, não com o primeiro.
    d.onkeydown = (ev) => {
      if (ev.key !== 'Enter' || ev.target.tagName !== 'INPUT') return;
      ev.preventDefault();
      d.close(botoes.at(-1)[0]);
    };
    return new Promise((ok) => { d.onclose = () => ok(d.returnValue); });
  }

  /* ---------- Lista ---------- */
  const { semAcento } = Modelo;
  const seletorSituacao = (x, extra) => `<select class="${x.situacao}" ${extra}>${[['andamento', 'Em andamento'], ['concluido', 'Concluído']].map(([v, t]) => `<option value="${v}" ${x.situacao === v ? 'selected' : ''}>${t}</option>`).join('')}</select>`;
  function desenharLista() {
    const q = semAcento($('#busca').value);
    const grupos = Modelo.porCliente(dados.contratos).filter((g) => semAcento(g.contratos
      .flatMap((x) => [x.cliente.nome, x.cliente.documento, x.servico.nome, x.cliente.cidade, x.obra.cidade]).join(' ')).includes(q));
    const abertos = dados.contratos.filter((x) => x.situacao !== 'concluido').length;
    const falta = dados.contratos.reduce((s, x) => s + (x.valor ? Modelo.faltaReceber(x) : 0), 0);
    $('#totais').hidden = !dados.contratos.length;
    $('#totais').innerHTML = [['Em andamento', abertos], ['Concluídos', dados.contratos.length - abertos], ['Falta receber', `R$ ${Util.moeda(falta)}`]]
      .map(([t, v], i) => `<div class="${i === 2 ? 'destaque' : ''}"><dt>${t}</dt><dd>${v}</dd></div>`).join('');
    $('#lista').innerHTML = grupos.map((g) => `
      <section class="cliente">
        <header>
          <div><h2>${esc(g.cliente.nome || 'Cliente sem nome')}</h2>
            <p class="dica">${[esc(g.cliente.documento), g.contratos.length === 1 ? '1 contrato' : `${g.contratos.length} contratos`, `total de R$ ${Util.moeda(g.total)}`, g.falta ? `<b>falta receber R$ ${Util.moeda(g.falta)}</b>` : g.total ? '<span class="recebido">tudo recebido</span>' : ''].filter(Boolean).join('&ensp;·&ensp;')}</p></div>
          <button data-acao="novo-do-cliente" data-id="${g.contratos[0].id}">Novo contrato deste cliente</button>
        </header>
        ${g.contratos.map((x) => `<div class="linha-contrato">
          <button class="abrir" data-acao="abrir" data-id="${x.id}">
            <span><b>${esc(x.servico.nome || 'Serviço sem nome')}</b><small>${esc([x.servico.medidas, Modelo.cidadeUf(x.obra.mesmo ? x.cliente : x.obra)].filter(Boolean).join(', '))}</small></span>
            <span class="num">${x.valor ? `R$ ${Util.moeda(x.valor)}` : 'Sem valor'}</span>
            <span class="num">${x.data ? x.data.split('-').reverse().join('/') : ''}</span>
          </button>
          <button class="discreto" data-acao="abrir" data-id="${x.id}">Editar</button>
          <button class="discreto" data-acao="duplicar" data-id="${x.id}">Duplicar</button>
          <button class="discreto" data-acao="excluir" data-id="${x.id}">Excluir</button>
          <div class="controle">
            <label>Situação ${seletorSituacao(x, `data-situacao="${x.id}"`)}</label>
            ${x.parcelas.map((p, i) => (p.valor ? `<label class="marca"><input type="checkbox" data-paga="${x.id}" data-i="${i}" ${p.paga ? 'checked' : ''}>${esc(Modelo.nomeParcela(x, i))} R$ ${Util.moeda(p.valor)}</label>` : '')).join('')}
            ${x.valor ? `<span class="falta ${Modelo.faltaReceber(x) ? '' : 'ok'}">${Modelo.faltaReceber(x) ? `Falta receber R$ ${Util.moeda(Modelo.faltaReceber(x))}` : 'Tudo recebido'}</span>` : ''}
          </div>
        </div>`).join('')}
      </section>`).join('') || `<p class="vazia">${q ? 'Nenhum contrato encontrado.' : 'Nenhum contrato ainda. Clique em “Novo contrato” para começar.'}</p>`;
  }
  function irLista() {
    if (pendente) gravar();
    c = null;
    $('#tela-editor').hidden = true;
    $('#tela-lista').hidden = false;
    desenharLista();
  }
  function irEditor(contrato) {
    c = contrato;
    clientesSalvos = Modelo.porCliente(dados.contratos.filter((x) => x !== c && x.cliente.nome.trim())).map((g) => g.cliente)
      .sort((a, b) => a.nome.localeCompare(b.nome, 'pt-BR'));
    $('#tela-lista').hidden = true;
    $('#tela-editor').hidden = false;
    $('#situacao').textContent = '';
    desenharForm();
    ver('form');
    $('#form').scrollTop = 0;
    $('#previa').scrollTop = 0;
    desenharPrevia(true);
  }

  /* ---------- Formulário ---------- */
  const UFS = 'AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split(' ');
  const UNIDADES = ['dias', 'dias corridos', 'dias úteis', 'meses', 'anos'];
  const ler = (o, k) => k.split('.').reduce((a, p) => a?.[p], o);
  const por = (o, k, v) => {
    const partes = k.split('.');
    const ultimo = partes.pop();
    (partes.length ? ler(o, partes.join('.')) : o)[ultimo] = v;
  };

  /* k: caminho do dado. mascara: formata ao digitar. ir: chave que a prévia usa para focar o campo. */
  function campo(k, rotulo, { col = 6, mascara = '', dica = '', tipo = 'text', ir = k, area = false, origem = c, extra = '' } = {}) {
    const v = ler(origem, k);
    const valor = mascara === 'moeda' ? (v ? Util.moeda(v) : '') : v;
    const comum = `data-k="${k}" data-campo="${ir}" data-mascara="${mascara}" placeholder="${esc(dica)}" ${extra}`;
    const controle = area ? `<textarea ${comum}>${esc(valor)}</textarea>` : `<input type="${tipo}" value="${esc(valor)}" ${comum}>`;
    return `<label class="campo c${col}"><span>${rotulo}</span>${controle}</label>`;
  }
  function escolha(k, rotulo, opcoes, { col = 6, origem = c } = {}) {
    const v = ler(origem, k);
    return `<label class="campo c${col}"><span>${rotulo}</span><select data-k="${k}">${opcoes.map((o) => `<option ${o === v ? 'selected' : ''}>${o}</option>`).join('')}</select></label>`;
  }
  const radios = (k, opcoes, ir = k) => `<div class="opcoes">${opcoes.map(([v, t]) => `<label class="marca"><input type="radio" name="${k}" value="${v}" data-k="${k}" data-campo="${ir}" data-redesenha ${ler(c, k) === v ? 'checked' : ''}>${t}</label>`).join('')}</div>`;
  const camposEndereco = (k, origem = c, comCep = true) => {
    const p = k ? `${k}.` : '';
    return (comCep ? campo(`${p}cep`, 'CEP', { col: 2, mascara: 'cep', dica: '00.000-000', origem, extra: 'inputmode="numeric"' })
      + `<button type="button" class="pesquisar" data-acao="pesquisar-cep" data-k-endereco="${k}">Pesquisar CEP</button><p class="dica" data-cep="${k}" role="status">Digite o CEP para preencher o endereço.</p>` : '')
      + campo(`${p}endereco`, 'Rua e número', { dica: 'Rua das Flores, nº 100', origem })
      + (comCep ? campo(`${p}complemento`, 'Complemento (opcional)', { col: 3, dica: 'Apto 101, Bloco B', origem }) : '')
      + campo(`${p}bairro`, 'Bairro', { col: comCep ? 3 : 6, origem })
      + campo(`${p}cidade`, 'Cidade', { col: 4, origem })
      + escolha(`${p}uf`, 'Estado', ['', ...UFS], { col: 2, origem });
  };
  const secao = (titulo, corpo) => `<fieldset><h2>${titulo}</h2><div class="grade">${corpo}</div></fieldset>`;
  const botao = (acao, i, texto, extra = '') => `<button type="button" class="discreto" data-acao="${acao}" data-i="${i}" ${extra}>${texto}</button>`;
  const mover = (acao, i, total) => `<button type="button" class="discreto icone" data-acao="${acao}" data-i="${i}" data-d="-1" aria-label="Subir" title="Subir" ${i === 0 ? 'disabled' : ''}>↑</button>`
    + `<button type="button" class="discreto icone" data-acao="${acao}" data-i="${i}" data-d="1" aria-label="Descer" title="Descer" ${i === total - 1 ? 'disabled' : ''}>↓</button>`;

  const caixaPaga = (i) => `<label class="marca"><input type="checkbox" data-k="parcelas.${i}.paga" ${c.parcelas[i].paga ? 'checked' : ''}>Paga</label>`;
  /* A lista é redesenhada sozinha, para não atrapalhar quem está em outro campo. */
  function desenharParcelas() {
    $('#parcelas').innerHTML = c.parcelas.map((x, i) => (x.entrada ? '' : `<div class="bloco"><div class="barra"><strong>${esc(Modelo.nomeParcela(c, i))}</strong>${caixaPaga(i)}${botao('tirar-parcela', i, 'Remover')}</div><div class="grade">`
      + campo(`parcelas.${i}.valor`, 'Valor (R$)', { col: 2, mascara: 'moeda', dica: '0,00', ir: `parcela.${i}`, extra: 'inputmode="decimal"' })
      + campo(`parcelas.${i}.quando`, 'Quando será pago (opcional)', { col: 4, area: true, dica: 'na finalização da obra' })
      + (c.parcelamento === 'personalizadas' ? campo(`parcelas.${i}.nome`, 'Nome (opcional)', { dica: Modelo.nomeParcela(c, i) }) : '') + '</div></div>')).join('');
    $('#quantas').value = Modelo.semEntrada(c).length;
  }
  /* Recalcula as parcelas iguais e mostra os valores nos campos, sem mexer no que está sendo digitado. */
  function igualarParcelas() {
    Modelo.igualar(c);
    c.parcelas.forEach((p, i) => {
      const el = $(`#form [data-k="parcelas.${i}.valor"]`);
      if (el && el !== document.activeElement) el.value = p.valor ? Util.moeda(p.valor) : '';
    });
  }

  function desenharForm() {
    const pj = c.cliente.tipo === 'pj';
    const topo = $('#form').scrollTop;
    $('#form').innerHTML = [
      secao('Controle', `<label class="campo"><span>Situação do contrato</span>${seletorSituacao(c, 'data-k="situacao"')}</label><p class="dica">A situação e as parcelas pagas não aparecem no contrato.</p>`),
      secao('Cliente', (clientesSalvos.length ? `<label class="campo"><span>Usar um cliente já cadastrado</span><select id="cliente-salvo"><option value="">Escolher…</option>${clientesSalvos.map((x, i) => `<option value="${i}">${esc([x.nome, x.documento].filter(Boolean).join(', '))}</option>`).join('')}</select></label>` : '')
        + radios('cliente.tipo', [['pf', 'Pessoa física'], ['pj', 'Empresa']])
        + campo('cliente.nome', pj ? 'Razão social' : 'Nome completo')
        + (pj ? campo('cliente.documento', 'CNPJ', { col: 3, mascara: 'cnpj', dica: '00.000.000/0000-00' }) + campo('cliente.representante', 'Representante (opcional)', { col: 3 })
          : campo('cliente.documento', 'CPF', { col: 3, mascara: 'cpf', dica: '000.000.000-00' }) + campo('cliente.qualificacao', 'Nacionalidade, estado civil', { col: 3 }))
        + camposEndereco('cliente')),
      secao('Local da obra', `<label class="marca"><input type="checkbox" data-k="obra.mesmo" data-redesenha ${c.obra.mesmo ? 'checked' : ''}>Mesmo endereço do cliente</label>`
        + (c.obra.mesmo ? '' : camposEndereco('obra'))),
      secao('Serviço', `<label class="campo"><span>Usar um serviço salvo</span><select id="servico-salvo"><option value="">Escolher…</option>${dados.servicos.map((s, i) => `<option value="${i}">${esc(s.nome)}</option>`).join('')}</select></label>`
        + campo('servico.nome', 'Tipo de serviço', { col: 3 })
        + campo('servico.medidas', 'Medidas', { col: 3, dica: '27.000 x 11.800 mm' })
        + '<p class="dica">As medidas entram na descrição onde estiver escrito {medidas}.</p>'
        + c.servico.itens.map((x, i) => `<div class="bloco"><div class="barra"><strong>${x.tipo === 'titulo' ? 'Subtítulo' : `Item ${c.servico.itens.slice(0, i + 1).filter((y) => y.tipo === 'item').length}`}</strong>${mover('mover-item', i, c.servico.itens.length)}${botao('tirar-item', i, 'Remover')}</div>`
          + `<textarea data-k="servico.itens.${i}.texto" data-campo="item.${i}" aria-label="Texto do item">${esc(x.texto)}</textarea></div>`).join('')
        + `<div class="botoes"><button type="button" data-acao="colar-descricao">Colar descrição completa</button><button type="button" data-acao="aprimorar">Aprimorar escrita</button>${temChave ? '<button type="button" class="discreto" data-acao="chave-ia">Chave da IA</button>' : ''}`
        + '<button type="button" data-acao="mais-item">Adicionar item</button><button type="button" data-acao="mais-subtitulo">Adicionar subtítulo</button><button type="button" data-acao="salvar-servico">Salvar para usar de novo</button></div>'),
      secao('Valor e pagamento', campo('valor', 'Valor total (R$)', { mascara: 'moeda', dica: '0,00', extra: 'inputmode="decimal"' })
        + '<p class="dica" id="extenso"></p>'
        + `<label class="marca"><input type="checkbox" id="com-entrada" ${Modelo.entrada(c) ? 'checked' : ''}>Com entrada</label>`
        + (Modelo.entrada(c) ? `<div class="bloco"><div class="barra"><strong>${esc(Modelo.nomeParcela(c, 0))}</strong>${caixaPaga(0)}</div><div class="grade">`
          + campo('parcelas.0.valor', 'Valor (R$)', { col: 2, mascara: 'moeda', dica: '0,00', ir: 'parcela.0', extra: 'inputmode="decimal"' })
          + campo('parcelas.0.quando', 'Quando será pago (opcional)', { col: 4, area: true, dica: 'no ato da assinatura' }) + '</div></div>' : '')
        + '<p class="dica" id="restante"></p>'
        + `<label class="campo c2"><span>Nº de parcelas</span><input type="number" id="quantas" min="0" max="60" step="1" value="${Modelo.semEntrada(c).length}"></label>`
        + `<label class="campo c4"><span>Vencimento da 1ª parcela (opcional)</span><input type="date" id="vencimento" value="${esc(c.vencimento)}"></label>`
        + '<p class="dica">Com a data, as outras parcelas vencem no mesmo dia dos meses seguintes.</p>'
        + radios('parcelamento', [['iguais', 'Parcelas iguais'], ['personalizadas', 'Personalizadas']])
        + '<div id="parcelas"></div><p class="dica" id="soma"></p><p class="dica" id="falta"></p>'),
      secao('Prazo de execução', campo('prazo.numero', 'Prazo', { col: 2, mascara: 'inteiro', dica: '45' }) + escolha('prazo.unidade', 'Contado em', UNIDADES, { col: 4 })),
      secao('Garantia', radios('garantia.tipo', [['lei', 'Somente a prevista em lei'], ['periodo', 'Por um período'], ['texto', 'Texto próprio']])
        + (c.garantia.tipo === 'periodo' ? campo('garantia.numero', 'Tempo', { col: 2, mascara: 'inteiro', dica: '12' }) + escolha('garantia.unidade', 'Contado em', UNIDADES, { col: 4 }) : '')
        + (c.garantia.tipo === 'texto' ? campo('garantia.texto', 'Texto da garantia', { area: true }) : '')),
      secao('Obrigações e outras cláusulas', campo('obrigacoes', 'Obrigações da contratada', { area: true })
        + c.extras.map((x, i) => `<div class="bloco"><div class="barra"><strong>Cláusula adicional ${i + 1}</strong>${mover('mover-extra', i, c.extras.length)}${botao('tirar-extra', i, 'Remover')}</div><div class="grade">`
          + campo(`extras.${i}.titulo`, 'Título', { dica: 'DA RESCISÃO', ir: `extra.${i}` }) + campo(`extras.${i}.texto`, 'Texto', { area: true }) + '</div></div>').join('')
        + '<div class="botoes"><button type="button" data-acao="mais-extra">Adicionar cláusula</button></div>'),
      secao('Foro, data e testemunhas', campo('foro', 'Comarca do foro', { col: 3, dica: Modelo.cidadeUf(c.empresa) || 'Cidade/UF' })
        + campo('local', 'Cidade da assinatura', { col: 3, dica: Modelo.cidadeUf(c.empresa) || 'Cidade/UF' })
        + campo('data', 'Data do contrato', { col: 3, tipo: 'date' })
        + '<p class="dica">Testemunhas em branco saem com linha para preencher à mão.</p>'
        + c.testemunhas.map((_, i) => campo(`testemunhas.${i}.nome`, `Testemunha ${i + 1} (opcional)`, { col: 4, ir: `testemunha.${i}` }) + campo(`testemunhas.${i}.cpf`, 'CPF', { col: 2, mascara: 'cpf' })).join('')),
    ].join('');
    $('#secoes').innerHTML = [...document.querySelectorAll('#form fieldset > h2')].map((h, i) => `<button type="button" data-acao="ir-secao" data-i="${i}">${h.textContent}</button>`).join('') + '<p class="legenda"><i></i>Falta preencher</p>';
    desenharParcelas();
    $('#form').scrollTop = topo;
    atualizarResumo();
    marcarSecao();
  }

  /* Atalhos das seções: destaca a que está na tela e marca as que têm algo por preencher. */
  function marcarSecao() {
    const form = $('#form');
    const partes = [...form.querySelectorAll('fieldset')];
    const limite = form.getBoundingClientRect().top + 80;
    let atual = Math.max(0, partes.findLastIndex((p) => p.getBoundingClientRect().top <= limite));
    if (form.scrollTop && form.scrollTop + form.clientHeight >= form.scrollHeight - 4) atual = partes.length - 1;
    document.querySelectorAll('#secoes button').forEach((b, i) => {
      b.classList.toggle('atual', i === atual);
      if (i === atual) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
    });
    // Na tela estreita os atalhos ficam em uma linha que rola para o lado.
    const nav = $('#secoes');
    const aba = $('.atual', nav);
    if (aba) nav.scrollLeft += aba.getBoundingClientRect().left - nav.getBoundingClientRect().left - 14;
  }
  function marcarFaltas() {
    const faltam = new Set(Modelo.pendencias(c).map((p) => $(`#form [data-campo="${p.ir}"]`)?.closest('fieldset')));
    const partes = [...document.querySelectorAll('#form fieldset')];
    document.querySelectorAll('#secoes button').forEach((b, i) => {
      const falta = faltam.has(partes[i]);
      if (falta === !!$('i', b)) return;
      if (falta) b.insertAdjacentHTML('beforeend', '<i role="img" aria-label="falta preencher"></i>'); else $('i', b).remove();
    });
    $('#secoes .legenda').hidden = !document.querySelector('#secoes button i');
  }
  $('#form').addEventListener('scroll', marcarSecao);

  /* Textos do formulário que dependem de outros campos. */
  function atualizarResumo() {
    marcarFaltas();
    $('#titulo-contrato').textContent = c.cliente.nome || 'Novo contrato';
    $('#extenso').textContent = c.valor ? Util.reaisExtenso(c.valor) : '';
    $('#extenso').hidden = !c.valor;
    const dif = (c.valor || 0) - Modelo.somaParcelas(c);
    const soma = $('#soma');
    soma.hidden = !c.valor || !c.parcelas.length;
    soma.classList.toggle('erro', dif !== 0);
    soma.textContent = dif === 0 ? 'As parcelas fecham com o valor total.'
      : dif > 0 ? `Faltam R$ ${Util.moeda(dif)} para fechar o total.` : `As parcelas passam do total em R$ ${Util.moeda(-dif)}.`;
    const resto = Modelo.restante(c);
    $('#restante').hidden = resto === null || !Modelo.entrada(c);
    $('#restante').classList.toggle('erro', resto < 0);
    $('#restante').textContent = resto < 0 ? 'A entrada passa do valor total.' : `Restante depois da entrada: R$ ${Util.moeda(resto || 0)}.`;
    $('#falta').hidden = !c.valor;
    $('#falta').classList.toggle('recebido', !Modelo.faltaReceber(c));
    $('#falta').textContent = Modelo.faltaReceber(c) ? `Falta receber R$ ${Util.moeda(Modelo.faltaReceber(c))}.` : 'Tudo recebido.';
  }

  const MASCARAS = {
    cpf: Util.mascaraCpf,
    cnpj: Util.mascaraCnpj,
    cep: Util.mascaraCep,
    inteiro: (t) => t.replace(/\D/g, '').slice(0, 4),
  };
  function lerCampo(el, ev) {
    if (el.type === 'checkbox') return el.checked;
    const m = el.dataset.mascara;
    if (m === 'moeda') return Util.lerMoeda(el.value);
    // Só reformata com o cursor no fim, para não atrapalhar correções no meio do número.
    if (MASCARAS[m] && (el.selectionStart === el.value.length || ev.type === 'change')) {
      const apagando = ev.inputType?.startsWith('delete');
      if (!apagando) el.value = MASCARAS[m](el.value);
    }
    return el.value;
  }

  $('#form').addEventListener('input', (ev) => {
    const el = ev.target;
    if (!el.dataset.k) return;
    por(c, el.dataset.k, lerCampo(el, ev));
    // Mexer no valor de uma parcela só faz sentido no modo personalizado.
    const parcela = /^parcelas\.(\d+)\.valor$/.exec(el.dataset.k)?.[1];
    if (parcela && !c.parcelas[parcela].entrada && c.parcelamento === 'iguais') {
      c.parcelamento = 'personalizadas';
      $('#form [data-k="parcelamento"][value="personalizadas"]').checked = true;
    }
    if (/^(valor|parcelamento|parcelas\.\d+\.(valor|paga))$/.test(el.dataset.k)) igualarParcelas();
    if (el.dataset.redesenha !== undefined) {
      // CPF e CNPJ têm formatos diferentes.
      if (el.dataset.k === 'cliente.tipo') c.cliente.documento = '';
      desenharForm();
      const mesmo = [...document.querySelectorAll(`#form [data-k="${el.dataset.k}"]`)].find((x) => x.type === 'checkbox' || x.checked);
      mesmo?.focus();
    } else atualizarResumo();
    mudou();
    if (el.dataset.mascara === 'cep') buscarCep(el.dataset.k.split('.')[0]);
  });
  $('#form').addEventListener('change', async (ev) => {
    const el = ev.target;
    if (el.id === 'cliente-salvo') {
      if (!el.value) return;
      c.cliente = Modelo.copia(clientesSalvos[el.value]);
      desenharForm();
      mudou();
      return;
    }
    if (el.id === 'com-entrada') {
      if (!el.checked && Modelo.entrada(c).paga) {
        el.checked = true;
        await perguntar('A entrada já foi paga', 'Desmarque “Paga” na entrada antes de retirá-la.');
        return;
      }
      Modelo.comEntrada(c, el.checked);
      desenharForm();
      mudou();
      if (el.checked) irPara('parcela.0'); else $('#com-entrada').focus();
      return;
    }
    if (el.id === 'quantas' || el.id === 'vencimento') {
      if (el.id === 'quantas') Modelo.quantasParcelas(c, el.value); else Modelo.vencer(c, el.value);
      desenharParcelas();
      atualizarResumo();
      mudou();
      return;
    }
    if (el.id === 'servico-salvo') { await usarServico(dados.servicos[el.value]); return; }
    if (el.dataset.mascara === 'moeda') {
      const v = ler(c, el.dataset.k);
      el.value = v ? Util.moeda(v) : '';
    } else if (MASCARAS[el.dataset.mascara]) {
      por(c, el.dataset.k, lerCampo(el, ev));
      mudou();
    }
  });
  // Entrar num campo de valor seleciona tudo: digitar substitui o que já estava calculado.
  let recemAberto = null;
  $('#form').addEventListener('focusin', (ev) => {
    recemAberto = ev.target.dataset.mascara === 'moeda' ? ev.target : null;
    recemAberto?.select();
  });
  // O clique do mouse desfaz a seleção do foco; refaz só no primeiro clique, para ainda dar para corrigir um dígito.
  $('#form').addEventListener('click', (ev) => {
    if (ev.target === recemAberto && recemAberto.selectionStart === recemAberto.selectionEnd) recemAberto.select();
    recemAberto = null;
  });
  $('#form').addEventListener('submit', (ev) => ev.preventDefault());

  /* ---------- Busca por CEP ---------- */
  const preenchidos = new WeakMap(); // endereço -> { cep, endereco, bairro } postos pela última busca
  async function buscarCep(k, pedido) {
    const contrato = c;
    const o = c[k];
    const cep = o.cep;
    const antes = preenchidos.get(o) || {};
    const avisar = (t, erro) => {
      const el = $(`#form [data-cep="${k}"]`);
      if (el) { el.textContent = t; el.classList.toggle('erro', !!erro); }
    };
    if (cep.replace(/\D/g, '').length !== 8) {
      if (pedido) {
        avisar('Digite os 8 números do CEP.', true);
        $(`#form [data-k="${k}.cep"]`).focus();
      }
      return;
    }
    // Ao digitar, não repete a busca do mesmo CEP; pelo botão, sempre busca.
    if (antes.cep === cep && !pedido) return;
    preenchidos.set(o, { ...antes, cep });
    avisar('Buscando o endereço…');
    const noInicio = { ...o };
    const r = await window.api.buscarCep(cep);
    // Enquanto buscava, a pessoa pode ter trocado de contrato, de cliente ou de CEP.
    if (c !== contrato || c[k] !== o || o.cep !== cep) return;
    if (r.erro) {
      preenchidos.set(o, { ...antes, cep: '' });
      avisar(r.erro === 'nao-encontrado' ? 'CEP não encontrado. Confira ou digite o endereço.' : 'Não foi possível buscar agora. Digite o endereço.', true);
      return;
    }
    const novo = { endereco: r.rua && `${r.rua}, nº `, bairro: r.bairro };
    // Rua e bairro digitados à mão ficam; só troca o que está vazio ou veio da busca anterior.
    // O campo em que a pessoa está digitando agora também fica.
    const digitando = (campo) => document.activeElement.dataset.k === `${k}.${campo}`;
    const livre = (campo) => !digitando(campo) && (!o[campo].trim() || (antes[campo] && o[campo].startsWith(antes[campo].trim())));
    const mantidos = ['endereco', 'bairro'].filter((x) => !livre(x) && o[x].trim() && novo[x] && !semAcento(o[x]).startsWith(semAcento(x === 'endereco' ? r.rua : r.bairro)));
    for (const x of ['endereco', 'bairro']) if (livre(x)) o[x] = novo[x];
    for (const x of ['cidade', 'uf']) if (!digitando(x) && o[x] === noInicio[x]) o[x] = r[x];
    preenchidos.set(o, { cep, ...novo });
    for (const x of ['endereco', 'bairro', 'cidade', 'uf']) if (!digitando(x)) $(`#form [data-k="${k}.${x}"]`).value = o[x];
    avisar(mantidos.length ? `Confira: pelo CEP é ${[r.rua, r.bairro].filter(Boolean).join(', ')}.`
      : r.rua ? 'Endereço preenchido. Complete com o número.' : 'Este CEP só informa a cidade. Digite a rua e o bairro.', mantidos.length);
    if (document.activeElement.dataset.k === `${k}.cep` || document.activeElement.dataset.kEndereco === k) {
      const rua = $(`#form [data-k="${k}.endereco"]`);
      rua.focus();
      rua.setSelectionRange(rua.value.length, rua.value.length);
    }
    mudou();
  }

  /* ---------- Descrição colada ---------- */
  const comoItens = (textos) => textos.map((texto) => ({ tipo: 'item', texto }));
  $('#form').addEventListener('paste', (ev) => {
    const el = ev.target;
    const i = Number(el.dataset.campo?.match(/^item\.(\d+)$/)?.[1]);
    if (Number.isNaN(i) || c.servico.itens[i].tipo !== 'item') return;
    const partes = Modelo.separarItens(ev.clipboardData.getData('text/plain'));
    if (partes.length < 2) return;
    ev.preventDefault();
    partes[0] = el.value.slice(0, el.selectionStart) + partes[0];
    partes[partes.length - 1] += el.value.slice(el.selectionEnd);
    c.servico.itens.splice(i, 1, ...comoItens(partes));
    desenharForm();
    mudou();
    irPara(`item.${i + partes.length - 1}`);
  });
  async function colarDescricao() {
    const espera = perguntar('Colar descrição completa', '<label class="campo"><span>Cole o texto. Cada parágrafo vira um item.</span><textarea id="colado" rows="7"></textarea></label><label class="marca"><input id="colado-aprimorar" type="checkbox" checked>Aprimorar a escrita em seguida</label><div id="colado-aviso"></div><ol id="colado-itens"></ol>',
      [['', 'Cancelar'], ['somar', 'Adicionar ao que já existe'], ['trocar', 'Substituir a descrição', 'principal']]);
    const area = $('#colado');
    const mostrar = () => {
      const itens = Modelo.separarItens(area.value);
      $('#colado-itens').innerHTML = itens.map((t) => `<li>${esc(t)}</li>`).join('');
      $('#colado-aviso').innerHTML = originalCopiado && itens.length ? avisoNumeros(originalCopiado, itens.join('\n')) : '';
      for (const b of document.querySelectorAll('#dlg .acoes button:not([value=""])')) b.disabled = !itens.length;
    };
    // Voltando do Claude, o texto já vem pronto.
    $('#colado-aprimorar').checked = !originalCopiado;
    area.oninput = mostrar;
    mostrar();
    area.focus();
    const r = await espera;
    if (!r) return;
    originalCopiado = '';
    const itens = comoItens(Modelo.separarItens(area.value));
    const emSeguida = $('#colado-aprimorar').checked;
    c.servico.itens = r === 'trocar' ? itens : [...c.servico.itens, ...itens];
    desenharForm();
    mudou();
    if (emSeguida) await aprimorar();
  }

  /* ---------- Aprimorar escrita ---------- */
  function avisoNumeros(antes, depois) {
    const { sumiram, novos } = Util.compararNumeros(antes, depois);
    if (!sumiram.length && !novos.length) return '<p class="dica">As medidas e quantidades são as mesmas do original.</p>';
    return `<p class="dica erro">${[sumiram.length && `Números do original que não estão no texto novo: ${sumiram.map(esc).join('; ')}.`,
      novos.length && `Números que não estavam no original: ${novos.map(esc).join('; ')}.`].filter(Boolean).join(' ')} Confira antes de usar.</p>`;
  }
  const textoDe = (itens) => itens.map((i) => i.texto).join('\n');
  const listaDe = (itens) => itens.map((i) => (i.tipo === 'titulo' ? `<p><b>${esc(i.texto)}</b></p>` : `<p>${esc(i.texto)}</p>`)).join('');

  /* Pede a chave ou oferece o caminho gratuito. Devolve true quando há chave para usar. */
  async function configurarIa(itens, erro, tom = dados.tom) {
    const r = await perguntar('Melhorar com IA', `${erro ? `<p class="dica erro">${esc(erro)}</p>` : ''}<h3>Sem custo</h3><p>O app copia sua descrição com as instruções e abre o Claude no navegador. Cole lá, copie a resposta e use “Colar descrição completa” aqui.</p><h3>Automático</h3><p>O texto volta pronto dentro do app. Precisa de uma chave da API do Claude, que é paga por uso e separada da assinatura do claude.ai. <button type="button" class="discreto" data-acao="pagina-chave">Criar chave</button></p><label class="campo"><span>Chave da API</span><input id="chave-ia" type="password" autocomplete="off" placeholder="sk-ant-…"></label><p class="dica">Só a descrição do serviço é enviada, sem os dados do cliente. A chave fica guardada neste aparelho.</p>`,
      [['', 'Cancelar'], ...(temChave ? [['remover', 'Remover chave']] : []), ['copiar', 'Copiar e abrir o Claude'], ['chave', 'Usar chave', 'principal']]);
    const chave = $('#chave-ia').value.trim();
    $('#chave-ia').value = '';
    if (r === 'copiar') {
      originalCopiado = textoDe(itens);
      await window.api.copiarPedido(itens, tom);
    } else if (r === 'remover') {
      await window.api.guardarChave('');
      temChave = false;
    } else if (r === 'chave') {
      if (!chave) return configurarIa(itens, 'Cole a chave da API para usar o modo automático.', tom);
      const g = await window.api.guardarChave(chave);
      if (g.erro) return configurarIa(itens, g.erro, tom);
      temChave = true;
      return true;
    }
    return false;
  }
  const comparacao = (antes, r) => `${avisoNumeros(textoDe(antes), textoDe(r.itens))}${r.observacoes.length ? `<div class="observacoes"><b>Confira:</b><ul>${r.observacoes.map((o) => `<li>${esc(o)}</li>`).join('')}</ul></div>` : ''}<div class="comparar"><section><h3>Original</h3>${listaDe(antes)}</section><section><h3>Aprimorado</h3>${listaDe(r.itens)}</section></div>`;
  const iguais = (a, b) => JSON.stringify(a) === JSON.stringify(b);

  /* Guarda o texto de antes: ao mudar o tom depois, o ponto de partida é sempre o que a pessoa escreveu. */
  function aplicarAprimorado(antes, depois) {
    c.servico.itens = Modelo.copia(depois);
    c.servico.rascunho = { antes, depois: Modelo.copia(depois) };
    desenharForm();
    mudou();
  }

  async function aprimorar() {
    const contrato = c;
    const ras = c.servico.rascunho;
    const jaAprimorado = !!ras && iguais(ras.depois, c.servico.itens);
    const itens = Modelo.copia(jaAprimorado ? ras.antes : c.servico.itens.filter((i) => i.texto.trim()));
    if (!itens.length) { await perguntar('Não há descrição para aprimorar', 'Escreva ou cole a descrição do serviço primeiro.'); return; }
    let tom = dados.tom;
    let r;
    $('#dlg').classList.add('largo');
    const espera = perguntar('Aprimorar escrita', `<div class="tom"><label for="tom">Tom do texto: <b id="tom-nome"></b></label><input id="tom" type="range" min="1" max="5" step="1" value="${tom}" list="tons"><datalist id="tons">${[1, 2, 3, 4, 5].map((n) => `<option value="${n}"></option>`).join('')}</datalist><div class="tom-pontas"><span>Mais formal</span><span>Neutro</span><span>Mais informal</span></div></div><div id="aprimorado"></div>`,
      [['', 'Cancelar'], ...(jaAprimorado ? [['voltar', 'Voltar ao original']] : []), ['ia', 'Melhorar com IA'], ['ok', 'Usar texto aprimorado', 'principal']]);
    const mostrar = () => {
      tom = Number($('#tom').value);
      $('#tom-nome').textContent = Redator.TONS[tom - 1];
      $('#tom').setAttribute('aria-valuetext', Redator.TONS[tom - 1]);
      r = Redator.aprimorar(itens, tom);
      $('#aprimorado').innerHTML = comparacao(itens, r);
    };
    $('#tom').oninput = mostrar;
    mostrar();
    $('#tom').focus();
    const escolha = await espera;
    $('#dlg').classList.remove('largo');
    if (!escolha || c !== contrato) return;
    if (escolha === 'voltar') {
      c.servico.itens = itens;
      delete c.servico.rascunho;
      desenharForm();
      mudou();
      return;
    }
    dados.tom = tom;
    if (escolha === 'ok') aplicarAprimorado(itens, r.itens);
    else await aprimorarComIa(itens, tom);
  }

  async function aprimorarComIa(itens, tom) {
    const contrato = c;
    if (!temChave && !await configurarIa(itens, '', tom)) return;
    let r;
    for (;;) {
      const espera = perguntar('Aprimorando a escrita…', 'Isso pode levar até um minuto.', [['', 'Cancelar']]);
      r = await Promise.race([espera.then(() => null), window.api.aprimorar(itens, tom)]);
      if (!r) return;
      $('#dlg').close();
      await espera;
      if (!r.chave) break;
      if (!await configurarIa(itens, r.erro, tom)) return;
    }
    if (r.erro) { await perguntar('O texto não foi aprimorado', esc(r.erro)); return; }
    $('#dlg').classList.add('largo');
    const usar = await perguntar('Confira o texto da IA', comparacao(itens, r), [['', 'Manter como estava'], ['ok', 'Usar texto da IA', 'principal']]);
    $('#dlg').classList.remove('largo');
    if (usar && c === contrato) aplicarAprimorado(itens, r.itens);
  }

  /* ---------- Serviços salvos ---------- */
  async function usarServico(s) {
    if (!s) return;
    const atual = JSON.stringify(c.servico.itens);
    const intacto = !c.servico.itens.length || dados.servicos.some((x) => JSON.stringify(x.itens) === atual);
    if (!intacto && !await perguntar('Trocar a descrição do serviço?', 'A descrição que você editou neste contrato será substituída.', [['', 'Cancelar'], ['ok', 'Trocar descrição', 'principal']])) {
      $('#servico-salvo').value = '';
      return;
    }
    c.servico.nome = s.nome;
    c.servico.itens = Modelo.copia(s.itens);
    desenharForm();
    mudou();
  }
  async function salvarServico() {
    const nome = c.servico.nome.trim();
    if (!nome) { await perguntar('Falta o tipo de serviço', 'Preencha o campo “Tipo de serviço”. Ele será o nome do serviço salvo.'); return; }
    const i = dados.servicos.findIndex((s) => semAcento(s.nome) === semAcento(nome));
    if (i >= 0 && !await perguntar('Substituir o serviço salvo?', `Já existe um serviço chamado “${esc(nome)}”. Contratos já feitos não mudam.`, [['', 'Cancelar'], ['ok', 'Substituir', 'principal']])) return;
    dados.servicos.splice(i >= 0 ? i : dados.servicos.length, i >= 0 ? 1 : 0, { nome, itens: Modelo.copia(c.servico.itens) });
    desenharForm();
    if (gravar()) $('#situacao').textContent = 'Serviço salvo';
  }

  /* ---------- Prévia ---------- */
  let quadro = null;
  function desenharPrevia(agora) {
    cancelAnimationFrame(quadro);
    const fazer = () => {
      const folhas = Paginas.montar(Modelo.blocos(c), $('#medidor'));
      $('#previa').replaceChildren(...folhas);
      ajustarZoom();
    };
    if (agora === true) fazer(); else quadro = requestAnimationFrame(fazer);
  }
  function ajustarZoom() {
    const previa = $('#previa');
    const largura = previa.clientWidth - 2 * parseFloat(getComputedStyle(previa).paddingLeft);
    if (largura <= 0) return; // escondida na tela estreita
    const zoom = Math.min(1.25, largura / 794);
    for (const x of document.querySelectorAll('#previa .folha')) x.style.zoom = zoom;
  }
  window.addEventListener('resize', () => { if (c) ajustarZoom(); });

  /* Na tela estreita aparece uma parte por vez: 'form' ou 'previa'. Na larga, as duas. */
  function ver(parte) {
    $('#tela-editor').dataset.ver = parte;
    for (const b of document.querySelectorAll('[data-acao="ver"]')) b.setAttribute('aria-pressed', b.dataset.ver === parte);
    if (parte === 'previa') ajustarZoom();
  }

  function irPara(chave) {
    if (chave === 'empresa') { editarEmpresa(); return; }
    ver('form');
    const el = $(`#form [data-campo="${chave}"]:checked`) || $(`#form [data-campo="${chave}"]`);
    if (!el) return;
    el.scrollIntoView({ block: 'center' });
    el.focus();
  }
  $('#previa').addEventListener('click', (ev) => {
    const alvo = ev.target.closest('[data-ir]');
    if (alvo) irPara(alvo.dataset.ir);
  });

  /* ---------- Empresa ---------- */
  async function editarEmpresa(aviso) {
    const d = $('#dlg-empresa');
    const origem = Modelo.copia(c ? c.empresa : dados.empresa);
    $('#empresa-aviso').textContent = aviso || (c ? 'Vale para este contrato e para os próximos. Os outros contratos já feitos não mudam.' : 'Vale para os próximos contratos. Os já feitos não mudam.');
    const o = { origem };
    $('#empresa-campos').innerHTML = campo('nome', 'Nome da empresa', o)
      + campo('cnpj', 'CNPJ', { col: 3, mascara: 'cnpj', ...o }) + campo('telefone', 'Telefone', { col: 3, ...o })
      + campo('email', 'E-mail', o) + camposEndereco('', origem, false);
    d.returnValue = '';
    d.showModal();
    await new Promise((ok) => { d.onclose = ok; });
    if (d.returnValue !== 'ok') return;
    for (const el of d.querySelectorAll('[data-k]')) origem[el.dataset.k] = el.value.trim();
    dados.empresa = origem;
    if (c) {
      c.empresa = Modelo.copia(origem);
      desenharForm();
      mudou();
    }
    gravar();
  }
  $('#dlg-empresa').addEventListener('input', (ev) => { if (ev.target.dataset.mascara) lerCampo(ev.target, ev); });
  $('#dlg-empresa').addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter' && ev.target.tagName === 'INPUT') { ev.preventDefault(); $('#dlg-empresa').close('ok'); }
  });

  /* ---------- Saída ---------- */
  async function conferir(verbo) {
    const faltas = Modelo.pendencias(c);
    if (!faltas.length) return true;
    const r = await perguntar('Confira antes de continuar', `<ul>${faltas.map((x) => `<li>${esc(x.texto)}</li>`).join('')}</ul>`,
      [['mesmo', `${verbo} mesmo assim`], ['corrigir', 'Corrigir', 'principal']]);
    if (r === 'corrigir') irPara(faltas[0].ir);
    return r === 'mesmo';
  }
  async function gerarPdf() {
    if (!await conferir('Gerar')) return;
    if (pendente) gravar(); // senão o salvamento atrasado apaga o aviso “PDF gerado”
    desenharPrevia(true);
    const r = await window.api.gerarPdf(Modelo.nomeArquivo(c));
    if (r.erro) await perguntar('O PDF não foi gerado', esc(r.erro));
    else if (r.caminho) $('#situacao').textContent = 'PDF gerado';
  }
  async function imprimir() {
    if (!await conferir('Imprimir')) return;
    desenharPrevia(true);
    const r = await window.api.imprimir();
    if (r.erro) await perguntar('Não foi possível imprimir', esc(r.erro));
  }

  /* ---------- Cópia de segurança ---------- */
  const quantos = (n) => (n === 1 ? '1 contrato' : `${n} contratos`);
  async function fazerCopia() {
    const r = await window.api.fazerCopia(dados, `Copia-dos-Contratos-${Util.hoje()}.json`);
    if (r.erro) await perguntar('A cópia não foi feita', esc(r.erro));
    else if (r.caminho) await perguntar('Cópia de segurança feita', `${quantos(dados.contratos.length)} em:\n${esc(r.caminho)}\n\nGuarde este arquivo também fora deste aparelho, em um pen drive ou no Google Drive.`);
  }
  async function restaurarCopia() {
    const r = await window.api.abrirCopia();
    if (r.cancelado) return;
    const novos = Modelo.lerCopia(r.dados);
    if (!novos) { await perguntar('Este arquivo não serve', `“${esc(r.nome)}” não é uma cópia de segurança dos contratos, ou está danificado. Nada foi alterado.`); return; }
    if (!await perguntar('Restaurar esta cópia?', `“${esc(r.nome)}” tem ${quantos(novos.contratos.length)}. No app há ${quantos(dados.contratos.length)} agora, e tudo será trocado pelo que está na cópia.\n\nO app guarda os contratos atuais antes de trocar.`, [['', 'Cancelar'], ['ok', 'Restaurar cópia', 'principal']])) return;
    const guardado = await window.api.guardarAtuais(dados);
    if (guardado.erro) { await perguntar('A cópia não foi restaurada', `Não foi possível guardar os contratos atuais, então nada foi alterado.\n${esc(guardado.erro)}`); return; }
    const antes = { ...dados };
    Object.assign(dados, novos, { empresa: novos.empresa || dados.empresa });
    if (!gravar()) {
      Object.assign(dados, antes);
      await perguntar('A cópia não foi restaurada', esc($('#situacao').textContent));
      return;
    }
    $('#busca').value = '';
    desenharLista();
    await perguntar('Cópia restaurada', `${quantos(dados.contratos.length)} no app. Os que estavam antes foram guardados em:\n${esc(guardado.caminho)}`);
  }

  /* ---------- Ações dos botões ---------- */
  const trocar = (lista, i, d) => { [lista[i], lista[i + d]] = [lista[i + d], lista[i]]; };
  const mudarLista = (fn, foco) => (b) => {
    fn(Number(b.dataset.i), Number(b.dataset.d));
    desenharForm();
    mudou();
    if (foco) irPara(foco());
  };
  const achar = (b) => dados.contratos.find((x) => x.id === b.dataset.id);
  const acoes = {
    novo(_b, cliente) {
      const novo = Modelo.novoContrato(dados.empresa);
      if (cliente) novo.cliente = Modelo.copia(cliente);
      const s = dados.servicos.find((x) => x.nome === novo.servico.nome);
      if (s) novo.servico.itens = Modelo.copia(s.itens);
      dados.contratos.push(novo);
      gravar();
      irEditor(novo);
      irPara(cliente ? 'servico.nome' : 'cliente.nome');
    },
    'novo-do-cliente'(b) {
      const x = achar(b);
      acoes.novo(b, Modelo.porCliente(dados.contratos).find((g) => g.contratos.includes(x)).cliente);
    },
    abrir: (b) => irEditor(achar(b)),
    duplicar(b) {
      const { id, alterado, data } = Modelo.novoContrato(dados.empresa);
      const copia = { ...Modelo.copia(achar(b)), id, alterado, data, situacao: 'andamento' };
      Modelo.limparPagamentos(copia);
      dados.contratos.push(copia);
      gravar();
      irEditor(copia);
    },
    async excluir(b) {
      const x = achar(b);
      if (!await perguntar('Excluir este contrato?', `${esc(x.cliente.nome || 'Cliente sem nome')}, ${esc(x.servico.nome)}. Não dá para desfazer. PDFs já gerados continuam guardados.`, [['', 'Cancelar'], ['ok', 'Excluir contrato', 'perigo']])) return;
      dados.contratos = dados.contratos.filter((y) => y !== x);
      if (!gravar()) await perguntar('Não foi possível salvar', esc($('#situacao').textContent));
      desenharLista();
    },
    voltar: irLista,
    ver: (b) => ver(b.dataset.ver),
    tema(b) {
      dados.tema = b.dataset.tema;
      aplicarTema();
      gravar();
    },
    'ir-secao'(b) {
      const parte = document.querySelectorAll('#form fieldset')[b.dataset.i];
      parte.scrollIntoView();
      $('input:not([type=radio]), select, textarea', parte)?.focus({ preventScroll: true });
    },
    empresa: () => editarEmpresa(),
    pdf: gerarPdf,
    'colar-descricao': colarDescricao,
    aprimorar,
    'chave-ia': async () => { await configurarIa(Modelo.copia(c.servico.itens)); desenharForm(); },
    'pagina-chave': () => window.api.abrirPaginaChave(),
    'pesquisar-cep': (b) => buscarCep(b.dataset.kEndereco, true),
    'fazer-copia': fazerCopia,
    'restaurar-copia': restaurarCopia,
    imprimir,
    'salvar-servico': salvarServico,
    'mais-item': mudarLista(() => c.servico.itens.push({ tipo: 'item', texto: '' }), () => `item.${c.servico.itens.length - 1}`),
    'mais-subtitulo': mudarLista(() => c.servico.itens.push({ tipo: 'titulo', texto: '' }), () => `item.${c.servico.itens.length - 1}`),
    'tirar-item': mudarLista((i) => c.servico.itens.splice(i, 1)),
    'mover-item': mudarLista((i, d) => trocar(c.servico.itens, i, d)),
    'tirar-parcela': mudarLista((i) => {
      c.parcelas.splice(i, 1);
      Modelo.renumerar(c);
      Modelo.igualar(c);
    }),
    'mais-extra': mudarLista(() => c.extras.push({ titulo: '', texto: '' }), () => `extra.${c.extras.length - 1}`),
    'tirar-extra': mudarLista((i) => c.extras.splice(i, 1)),
    'mover-extra': mudarLista((i, d) => trocar(c.extras, i, d)),
  };
  document.addEventListener('click', (ev) => {
    const b = ev.target.closest('[data-acao]');
    if (b) acoes[b.dataset.acao](b);
  });
  $('#lista').addEventListener('change', (ev) => {
    const el = ev.target;
    const { situacao, paga, i } = el.dataset;
    const x = dados.contratos.find((y) => y.id === (situacao || paga));
    if (situacao) x.situacao = el.value;
    else x.parcelas[i].paga = el.checked;
    if (!gravar()) perguntar('Não foi possível salvar', esc($('#situacao').textContent));
    desenharLista();
    $(situacao ? `[data-situacao="${situacao}"]` : `[data-paga="${paga}"][data-i="${i}"]`)?.focus();
  });
  $('#busca').addEventListener('input', desenharLista);

  irLista();
  if (inicio.aviso) await perguntar('Aviso sobre os contratos salvos', esc(inicio.aviso));
  if (primeiraVez && !dados.empresa.nome) editarEmpresa('Preencha uma vez. Estes dados aparecem em todos os contratos.');
})();
