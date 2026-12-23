/* Distribui os blocos em folhas A4. A prévia e o PDF usam exatamente estas folhas. */
const Paginas = (() => {
  function novaFolha(medidor) {
    const folha = document.createElement('section');
    folha.className = 'folha';
    folha.innerHTML = '<div class="corpo"></div><div class="visto"></div><div class="rodape"></div>';
    medidor.append(folha);
    return folha;
  }

  function elemento(bloco) {
    const el = document.createElement('div');
    el.className = `b-${bloco.tipo}`;
    el.innerHTML = bloco.html;
    return el;
  }

  /* Posições (nó, deslocamento) onde o texto pode ser cortado: depois de cada espaço. */
  function cortes(el) {
    const r = [];
    const it = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (it.nextNode()) {
      for (const m of it.currentNode.data.matchAll(/\s+/g)) r.push([it.currentNode, m.index + m[0].length]);
    }
    return r;
  }

  /* Coloca em `corpo` o começo de `el` que couber e devolve o resto (ou null se nem duas linhas cabem). */
  function dividir(el, corpo, cabe) {
    const pontos = cortes(el);
    const parte = (i) => {
      const faixa = document.createRange();
      faixa.setStart(el, 0);
      faixa.setEnd(...pontos[i]);
      const p = el.cloneNode(false);
      p.append(faixa.cloneContents());
      return p;
    };
    let ini = 0;
    let fim = pontos.length - 1;
    let melhor = -1;
    while (ini <= fim) {
      const meio = (ini + fim) >> 1;
      const teste = parte(meio);
      corpo.append(teste);
      if (cabe()) { melhor = meio; ini = meio + 1; } else fim = meio - 1;
      teste.remove();
    }
    if (melhor < 0) return null;
    const comeco = parte(melhor);
    comeco.classList.add('cortado');
    corpo.append(comeco);
    const linha = parseFloat(getComputedStyle(comeco).lineHeight);
    if (comeco.offsetHeight < linha * 1.9 && corpo.children.length > 1) { comeco.remove(); return null; }
    const faixa = document.createRange();
    faixa.setStart(...pontos[melhor]);
    faixa.setEnd(el, el.childNodes.length);
    const resto = el.cloneNode(false);
    resto.classList.add('continua');
    resto.append(faixa.cloneContents());
    return resto;
  }

  function montar(blocos, medidor) {
    medidor.replaceChildren();
    let folha = novaFolha(medidor);
    let corpo = folha.firstElementChild;
    const cabe = () => corpo.scrollHeight <= corpo.clientHeight + 1;
    const virar = () => {
      // Título de cláusula ou subtítulo não fica sozinho no pé da folha.
      const presos = [];
      while (corpo.children.length > 1 && corpo.lastElementChild.matches('.b-h, .b-sub')) {
        presos.unshift(corpo.lastElementChild);
        corpo.lastElementChild.remove();
      }
      folha = novaFolha(medidor);
      corpo = folha.firstElementChild;
      corpo.append(...presos);
    };
    for (const bloco of blocos) {
      let el = elemento(bloco);
      while (el) {
        corpo.append(el);
        if (cabe()) break;
        el.remove();
        const divisivel = bloco.tipo === 'p' || bloco.tipo === 'li';
        const resto = divisivel ? dividir(el, corpo, cabe) : null;
        if (resto) { virar(); el = resto; continue; }
        // Folha já vazia e ainda não cabe: aceita como está em vez de repetir para sempre.
        if (!corpo.children.length) { corpo.append(el); break; }
        const soPresos = [...corpo.children].every((x) => x.matches('.b-h, .b-sub'));
        if (soPresos) { corpo.append(el); break; }
        virar();
      }
    }
    const folhas = [...medidor.children];
    folhas.forEach((x, i) => {
      x.querySelector('.rodape').textContent = `Página ${i + 1} de ${folhas.length}`;
      if (i === folhas.length - 1) x.querySelector('.visto').remove();
    });
    return folhas;
  }

  return { montar };
})();
