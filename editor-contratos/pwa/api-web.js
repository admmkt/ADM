/* Faz no navegador o que o main.js faz no .exe: o app.js usa a mesma window.api nos dois. */
(() => {
  const CHAVE = 'contratos';
  const CHAVE_IA = 'chave-ia'; // separada, para não ir junto nas cópias de segurança
  const IOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const TOQUE = matchMedia('(pointer: coarse)').matches;
  const instalado = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  const esc = (t) => String(t).replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));

  /* ---------- Cópias internas (IndexedDB, para não disputar espaço com os contratos) ---------- */
  function cofre(modo, fazer) {
    return new Promise((ok, falha) => {
      const abrir = indexedDB.open('editor-de-contratos', 1);
      abrir.onupgradeneeded = () => abrir.result.createObjectStore('copias');
      abrir.onerror = () => falha(abrir.error);
      abrir.onsuccess = () => {
        const t = abrir.result.transaction('copias', modo);
        const pedido = fazer(t.objectStore('copias'));
        t.oncomplete = () => { abrir.result.close(); ok(pedido.result); };
        t.onerror = t.onabort = () => { abrir.result.close(); falha(t.error); };
      };
    });
  }
  const guardar = (nome, valor) => cofre('readwrite', (c) => c.put(valor, nome));
  const pegar = (nome) => cofre('readonly', (c) => c.get(nome)).catch((e) => { console.error('Cópia interna:', e.message); });

  function ler(texto) {
    try { return JSON.parse(texto); } catch (e) { console.error('Falha ao ler os contratos:', e.message); return null; }
  }

  /* ---------- Avisos próprios do PWA ---------- */
  const d = document.createElement('dialog');
  d.innerHTML = '<form method="dialog"><h2></h2><div class="texto"></div><div class="acoes"></div></form>';
  document.body.append(d);
  /* botoes: [texto, ação ao tocar, principal]. A ação roda dentro do toque, como exigem compartilhar e abrir páginas. */
  function avisar(titulo, html, botoes = []) {
    d.querySelector('h2').textContent = titulo;
    d.querySelector('.texto').innerHTML = html;
    d.querySelector('.acoes').replaceChildren(...[['Fechar'], ...botoes].map(([texto, acao, principal]) => {
      const b = document.createElement('button');
      b.textContent = texto;
      if (principal) b.className = 'principal';
      if (acao) b.addEventListener('click', acao);
      return b;
    }));
    d.showModal();
  }

  /* ---------- Arquivos ---------- */
  function baixar(arquivo) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(arquivo);
    a.download = arquivo.name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 60_000);
  }
  const podeCompartilhar = (arquivo) => TOQUE && !!navigator.canShare?.({ files: [arquivo] });
  const compartilhar = (arquivo) => navigator.share({ files: [arquivo] }).catch((e) => {
    if (e.name !== 'AbortError') baixar(arquivo);
  });

  /* ---------- Outra aba ou janela com o app ---------- */
  let desatualizado = false;
  window.addEventListener('storage', (ev) => {
    if (ev.key !== CHAVE || desatualizado) return;
    // Gravar daqui apagaria o que a outra janela acabou de salvar.
    desatualizado = true;
    for (const x of document.querySelectorAll('dialog[open]')) x.close();
    d.addEventListener('close', () => location.reload());
    avisar('Os contratos mudaram em outra janela', 'O app está aberto em outra aba ou janela. Ao fechar este aviso, esta aqui é atualizada.');
  });

  async function pdfDaPrevia(nome) {
    const blob = await Pdf.gerar(document.querySelectorAll('#previa .folha'), nome.replace(/\.pdf$/, ''));
    return new File([blob], nome, { type: 'application/pdf' });
  }

  window.api = {
    async carregar() {
      await Pdf.prepararTela().catch((e) => console.error('Fonte do contrato:', e.message));
      navigator.storage?.persist?.(); // pede para o navegador não apagar os contratos quando faltar espaço
      const texto = localStorage.getItem(CHAVE);
      let dados = texto && ler(texto);
      let aviso = null;
      if (dados) await guardar('ultima', texto).catch((e) => console.error('Cópia interna:', e.message));
      else {
        if (texto) {
          await guardar(`danificado-${Date.now()}`, texto).catch((e) => console.error('Cópia interna:', e.message));
          aviso = 'Os contratos salvos estavam danificados.';
        }
        const copia = await pegar('ultima');
        dados = copia ? ler(copia) : null;
        if (dados) aviso = `${aviso || 'Os contratos salvos não foram encontrados.'}\n\nEles foram recuperados da última cópia interna.`;
      }
      return { dados, aviso, temChave: !!localStorage.getItem(CHAVE_IA), empresaPadrao: null };
    },
    salvar(dados) {
      if (desatualizado) return 'o app está aberto em outra janela.';
      try {
        localStorage.setItem(CHAVE, JSON.stringify(dados));
        return null;
      } catch (e) {
        return e.name === 'QuotaExceededError' ? 'acabou o espaço do app. Faça uma cópia de segurança e exclua contratos antigos.' : e.message;
      }
    },
    tema(tema) {
      document.querySelector('meta[name="theme-color"]').content = tema === 'branco' ? '#f4f2ee' : '#0b0906';
    },

    async fazerCopia(dados, nome) {
      const arquivo = new File([JSON.stringify(dados, null, 2)], nome, { type: 'application/json' });
      if (podeCompartilhar(arquivo)) {
        try {
          await navigator.share({ files: [arquivo] });
          return { caminho: nome };
        } catch (e) {
          if (e.name === 'AbortError') return { cancelado: true };
        }
      }
      baixar(arquivo);
      return { caminho: `${nome}, na pasta de downloads` };
    },
    abrirCopia: () => new Promise((ok) => {
      const campo = document.createElement('input');
      campo.type = 'file';
      // O iPhone deixa o arquivo apagado na lista quando não reconhece o tipo; o conteúdo é conferido depois.
      if (!IOS) campo.accept = '.json,.bak,application/json';
      campo.hidden = true;
      document.body.append(campo);
      const fim = (r) => { campo.remove(); ok(r); };
      campo.addEventListener('cancel', () => fim({ cancelado: true }));
      campo.addEventListener('change', async () => {
        const [arquivo] = campo.files;
        fim(arquivo ? { dados: ler(await arquivo.text()), nome: arquivo.name } : { cancelado: true });
      });
      campo.click();
    }),
    async guardarAtuais(dados) {
      try {
        await guardar('antes-de-restaurar', JSON.stringify(dados));
        botaoDesfazer.hidden = false;
        return { caminho: 'este aparelho. Para voltar a eles, use “Desfazer restauração” na tela inicial.' };
      } catch (e) {
        return { erro: e.message };
      }
    },

    buscarCep: (cep) => Cep.buscar(cep, (url, o) => fetch(url, o)),

    async guardarChave(chave) {
      try {
        if (chave) localStorage.setItem(CHAVE_IA, chave); else localStorage.removeItem(CHAVE_IA);
        return {};
      } catch (e) {
        return { erro: e.message };
      }
    },
    aprimorar: (itens, tom) => IA.aprimorar(localStorage.getItem(CHAVE_IA), itens, tom),
    async copiarPedido(itens, tom) {
      const abrir = () => window.open('https://claude.ai/new', '_blank');
      try {
        await navigator.clipboard.writeText(IA.pedido(itens, tom));
      } catch {
        avisar('Não foi possível copiar', 'O navegador não deixou copiar o texto. Tente de novo.');
        return;
      }
      if (!abrir()) avisar('Texto copiado', 'Agora abra o Claude e cole.', [['Abrir o Claude', abrir, true]]);
    },
    async abrirPaginaChave() { window.open('https://platform.claude.com/settings/keys', '_blank'); },

    async gerarPdf(nome) {
      try {
        const arquivo = await pdfDaPrevia(nome);
        if (podeCompartilhar(arquivo)) {
          avisar('PDF pronto', esc(nome), [['Baixar', () => baixar(arquivo)], ['Enviar ou salvar', () => compartilhar(arquivo), true]]);
        } else baixar(arquivo);
        return { caminho: nome };
      } catch (e) {
        console.error('PDF:', e);
        return { erro: e.message };
      }
    },
    async imprimir() {
      // O iPhone põe margens por conta própria ao imprimir páginas; pelo PDF sai no tamanho certo.
      if (!IOS) { window.print(); return {}; }
      try {
        const arquivo = await pdfDaPrevia('Contrato.pdf');
        avisar('Pronto para imprimir', 'Toque em “Continuar” e escolha “Imprimir” na lista.', [['Continuar', () => compartilhar(arquivo), true]]);
        return {};
      } catch (e) {
        console.error('Impressão:', e);
        return { erro: e.message };
      }
    },
  };

  /* ---------- Botões que só existem no PWA ---------- */
  const lateral = document.querySelector('.lateral');
  const botaoLateral = (texto, acao) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = texto;
    b.hidden = true;
    b.addEventListener('click', acao);
    lateral.querySelector('.tema').before(b);
    return b;
  };
  const botaoDesfazer = botaoLateral('Desfazer restauração', async () => {
    const antes = await pegar('antes-de-restaurar');
    if (!antes) return;
    const n = ler(antes).contratos.length;
    avisar('Desfazer a restauração?', `Voltam os contratos de antes da restauração (${n}). Os que estão no app agora ficam guardados no lugar deles, e dá para trocar de novo.`, [['Desfazer restauração', async () => {
      try {
        await guardar('antes-de-restaurar', localStorage.getItem(CHAVE));
        localStorage.setItem(CHAVE, antes);
        location.reload();
      } catch (e) {
        avisar('Não foi possível desfazer', esc(e.message));
      }
    }, true]]);
  });
  pegar('antes-de-restaurar').then((x) => { if (x) botaoDesfazer.hidden = false; });

  let convite = null;
  const botaoInstalar = botaoLateral('Instalar o app', async () => {
    if (!convite) {
      avisar('Instalar no iPhone ou iPad', 'No Safari, toque em Compartilhar e depois em “Adicionar à Tela de Início”.\n\nFaça isso antes de cadastrar os contratos: o app instalado guarda os dados separados dos do Safari.');
      return;
    }
    convite.prompt();
    await convite.userChoice;
    convite = null;
    botaoInstalar.hidden = true;
  });
  botaoInstalar.className = 'instalar';
  botaoInstalar.hidden = instalado || !IOS;
  window.addEventListener('beforeinstallprompt', (ev) => {
    ev.preventDefault();
    convite = ev;
    botaoInstalar.hidden = false;
  });
  window.addEventListener('appinstalled', () => { botaoInstalar.hidden = true; });

  /* ---------- Botão Voltar do celular: do contrato para a lista, sem sair do app ---------- */
  const editor = document.querySelector('#tela-editor');
  history.replaceState(null, '');
  new MutationObserver(() => {
    if (!editor.hidden && !history.state?.editor) history.pushState({ editor: true }, '');
    else if (editor.hidden && history.state?.editor) history.back();
  }).observe(editor, { attributeFilter: ['hidden'] });
  window.addEventListener('popstate', () => {
    if (editor.hidden || history.state?.editor) return;
    const aberto = document.querySelector('dialog[open]');
    if (aberto) { aberto.close(); history.pushState({ editor: true }, ''); return; }
    editor.querySelector('[data-acao="voltar"]').click();
  });

  navigator.serviceWorker?.register('sw.js', { updateViaCache: 'none' }).catch((e) => console.error('Uso sem internet:', e.message));
})();
