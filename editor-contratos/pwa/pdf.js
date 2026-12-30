/* Desenha no PDF as mesmas folhas da prévia. O texto continua sendo texto: dá para pesquisar, copiar e ampliar. */
const Pdf = (() => {
  const PT = 0.75; // 1 px de tela = 0,75 pt
  const SUBIDA = 0.891; // altura da fonte do contrato acima da linha de base
  const ESTILOS = ['normal', 'bold', 'italic'];
  let fontes = null;

  function lerFontes() {
    fontes ??= Promise.all(ESTILOS.map(async (e) => {
      const r = await fetch(`fontes/contrato-${e}.ttf`);
      if (!r.ok) throw new Error('A fonte do contrato não foi carregada. Abra o app com internet e tente de novo.');
      return [e, Array.from(new Uint8Array(await r.arrayBuffer()), (b) => String.fromCharCode(b)).join('')];
    })).catch((e) => { fontes = null; throw e; });
    return fontes;
  }
  /* As folhas são medidas com a fonte, então ela precisa estar pronta antes da primeira prévia. */
  const prepararTela = () => Promise.all(['', 'bold ', 'italic '].map((e) => document.fonts.load(`${e}15px Contrato`)));

  const cor = (texto) => texto.match(/\d+/g).slice(0, 3).map(Number);

  /* Trechos de um texto que ficam na mesma linha: [texto, retângulo]. */
  function trechos(no) {
    const saida = [];
    const faixa = document.createRange();
    const medir = (a, b) => {
      faixa.setStart(no, a);
      faixa.setEnd(no, b);
      return [...faixa.getClientRects()].filter((r) => r.width);
    };
    for (const m of no.data.matchAll(/\S+/g)) {
      const fim = m.index + m[0].length;
      const inteiro = medir(m.index, fim);
      if (inteiro.length === 1) {
        // O espaço seguinte vai junto para o texto copiado do PDF não sair grudado.
        saida.push([m[0] + (/\s/.test(no.data[fim] || '') ? ' ' : ''), inteiro[0]]);
        continue;
      }
      // Palavra quebrada entre duas linhas ("Cidade/UF"): junta letra por letra de cada linha.
      let i = m.index;
      for (const letra of m[0]) {
        const [r] = medir(i, i + letra.length);
        i += letra.length;
        if (!r) continue;
        const ultimo = saida.at(-1);
        if (ultimo?.quebrada === m.index && Math.abs(ultimo[1].top - r.top) < 2) ultimo[0] += letra;
        else saida.push(Object.assign([letra, r], { quebrada: m.index }));
      }
    }
    return saida;
  }

  function desenharFolha(doc, folha) {
    const base = folha.getBoundingClientRect();
    const x = (v) => (v - base.left) * PT;
    const y = (v) => (v - base.top) * PT;
    const traco = (x1, x2, alt, largura, c) => {
      doc.setDrawColor(...cor(c));
      doc.setLineWidth(largura * PT);
      doc.line(x(x1), y(alt), x(x2), y(alt));
    };

    for (const el of folha.querySelectorAll('*')) {
      const s = getComputedStyle(el);
      // Lacuna por preencher: sai em branco, com linha para escrever à mão.
      if (el.matches('.vazio')) {
        for (const r of el.getClientRects()) if (r.width) traco(r.left, r.right, r.bottom, 1, 'rgb(17,17,17)');
        continue;
      }
      const r = el.getBoundingClientRect();
      const [cima, baixo] = [parseFloat(s.borderTopWidth), parseFloat(s.borderBottomWidth)];
      if (cima) traco(r.left, r.right, r.top + cima / 2, cima, s.borderTopColor);
      if (baixo) traco(r.left, r.right, r.bottom - baixo / 2, baixo, s.borderBottomColor);
      if (el.matches('.b-li:not(.continua)')) {
        const p = getComputedStyle(el, '::before');
        const raio = parseFloat(p.width) / 2;
        doc.setFillColor(...cor(p.backgroundColor));
        doc.circle(x(r.left + parseFloat(p.left) + raio), y(r.top + parseFloat(p.top) + raio), raio * PT, 'F');
      }
    }

    const nos = document.createTreeWalker(folha, NodeFilter.SHOW_TEXT);
    while (nos.nextNode()) {
      const no = nos.currentNode;
      if (!no.data.trim() || no.parentElement.closest('.vazio')) continue;
      const s = getComputedStyle(no.parentElement);
      const tamanho = parseFloat(s.fontSize);
      doc.setFont('Contrato', s.fontStyle === 'italic' ? 'italic' : Number(s.fontWeight) >= 600 ? 'bold' : 'normal');
      doc.setFontSize(tamanho * PT);
      doc.setTextColor(...cor(s.color));
      for (const [texto, r] of trechos(no)) doc.text(texto, x(r.left), y(r.top + Math.round(tamanho * SUBIDA)));
    }
  }

  /* Recebe as folhas da prévia e devolve o PDF como Blob. */
  async function gerar(folhas, titulo) {
    const doc = new window.jsPDF({ unit: 'pt', format: 'a4', compress: true, putOnlyUsedFonts: true });
    for (const [e, conteudo] of await lerFontes()) {
      doc.addFileToVFS(`contrato-${e}.ttf`, conteudo);
      doc.addFont(`contrato-${e}.ttf`, 'Contrato', e);
    }
    doc.setProperties({ title: titulo });
    doc.setLanguage('pt-BR');
    // Mede em uma cópia sem o zoom da prévia, que pode estar escondida no celular.
    const mesa = document.createElement('div');
    mesa.className = 'mesa-pdf';
    mesa.append(...[...folhas].map((f) => { const n = f.cloneNode(true); n.style.zoom = ''; return n; }));
    document.body.append(mesa);
    try {
      [...mesa.children].forEach((folha, i) => {
        if (i) doc.addPage();
        desenharFolha(doc, folha);
      });
    } finally {
      mesa.remove();
    }
    return doc.output('blob');
  }

  return { gerar, prepararTela };
})();
