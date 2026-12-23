/* Redator interno: reescreve a descrição do serviço sem internet.
   Decide por regras: identifica do que cada item trata, usa os itens anteriores como contexto e escolhe
   os termos conforme o tom (1 = mais formal, 3 = neutro, 5 = mais informal).
   O que uma regra não entende por completo fica como está, só com a correção de grafia. */
const Redator = (() => {
  const U = typeof module !== 'undefined' ? require('./util.js') : Util;
  const TONS = ['Mais formal', 'Formal', 'Neutro', 'Informal', 'Mais informal'];

  const maiuscula = (t) => t.replace(/^\p{L}/u, (l) => l.toUpperCase());
  const minuscula = (t) => (/^\p{Lu}{2}/u.test(t) ? t : t.replace(/^\p{L}/u, (l) => l.toLowerCase()));
  /* Palavra inteira, respeitando acentos (o \b do JavaScript não respeita). */
  const pal = (fonte, marcas = 'giu') => new RegExp(`(?<![\\p{L}\\d])(?:${fonte})(?![\\p{L}])`, marcas);

  /* ---------- Vocabulário ---------- */
  const GRAFIA = {
    'thermo[- ]?ac[uú]stic([oa]s?)': 'termoacústic$1', 'termo[- ]ac[uú]stic([oa]s?)': 'termoacústic$1', 'termoacustic([oa]s?)': 'termoacústic$1',
    'galvani[sz]ad([oa]s?)': 'galvanizad$1', 'eletrostatic([oa]s?)': 'eletrostátic$1', 'eletro[- ]est[aá]tic([oa]s?)': 'eletrostátic$1',
    'sintetic([oa]s?)': 'sintétic$1', 'metalic([oa]s?)': 'metálic$1', 'aluminio': 'alumínio', 'aco': 'aço', 'inox': 'inox',
    'automatic([oa]s?)': 'automátic$1', 'eletric([oa]s?)': 'elétric$1', 'eletronic([oa]s?)': 'eletrônic$1', 'quimic([oa]s?)': 'químic$1',
    'portao': 'portão', 'portoes': 'portões', 'retratil': 'retrátil', 'retrateis': 'retráteis', 'demao': 'demão', 'demaos': 'demãos', 'vao': 'vão', 'vaos': 'vãos', 'corrimao': 'corrimão', 'chao': 'chão',
    'instalacao': 'instalação', 'fixacao': 'fixação', 'execucao': 'execução', 'remocao': 'remoção', 'substituicao': 'substituição',
    'protecao': 'proteção', 'vedacao': 'vedação', 'manutencao': 'manutenção', 'sustentacao': 'sustentação', 'iluminacao': 'iluminação',
    'area': 'área', 'areas': 'áreas', 'agua': 'água', 'aguas': 'águas', 'terca': 'terça', 'tercas': 'terças', 'trelica': 'treliça', 'trelicas': 'treliças',
    'policarbonado': 'policarbonato', 'espesura': 'espessura', 'expessura': 'espessura', 'expesura': 'espessura', 'parafuzo(s?)': 'parafuso$1',
    'sao': 'são', 'sera': 'será', 'serao': 'serão', 'nao': 'não', 'tambem': 'também', 'ate': 'até', 'pra': 'para', 'pro': 'para o', 'pras': 'para as',
    'epoxi': 'epóxi', 'maximo': 'máximo', 'minimo': 'mínimo', 'padrao': 'padrão', 'patio': 'pátio', 'predio': 'prédio', 'residencia': 'residência',
    'suvinil': 'Suvinil', 'gerdau': 'Gerdau', 'peccinin': 'Peccinin', 'garen': 'Garen', 'vc|vcs': 'você', 'tb|tbm': 'também', 'qdo': 'quando', 'c/': 'com', 'p/': 'para',
  };
  /* Peças e serviços: gênero e plural irregular. */
  const FEM = 'testeira coluna sapata bengala telha calha tesoura terça grade escada viga pingadeira chapa estrutura porta janela lona cobertura roldana fechadura treliça base barra esquadria tela cantoneira dobradiça travessa ripa placa folha laje marquise pérgola cerca'.split(' ');
  const MASC = 'portão toldo corrimão pilar tirante rufo tubo motor parafuso parabolt suporte perfil fechamento guarda-corpo trilho metalon painel braço portal alçapão mezanino galpão quadro batente arremate contraventamento caibro poste gradil telhado forro'.split(' ');
  function singular(p) {
    const w = p.toLowerCase();
    if (/ões$/.test(w)) return w.replace(/ões$/, 'ão');
    if (/ãos$/.test(w)) return w.slice(0, -1);
    if (/(ar|or)es$/.test(w)) return w.slice(0, -2);
    if (w === 'perfis') return 'perfil';
    if (/éis$/.test(w)) return w.replace(/éis$/, 'el');
    if (/ais$/.test(w)) return w.replace(/ais$/, 'al');
    if (w === 'gradis') return 'gradil';
    return w.replace(/s$/, '');
  }
  function peca(palavra) {
    const s = singular(palavra);
    const genero = FEM.includes(s) ? 'a' : MASC.includes(s) ? 'o' : '';
    return genero && { singular: s, genero, plural: s !== palavra.toLowerCase() };
  }
  const flexao = (p) => p.genero + (p.plural ? 's' : '');

  const COR = '(?:marrom|preto|preta|branco|branca|cinza|grafite|chumbo|verde|azul|bege|amarelo|amarela|vermelho|vermelha|bronze|prata|dourado|dourada|areia|gelo|palha)(?:[- ](?:tabaco|café|fosco|fosca|brilhante|acetinado|grafite|chumbo|escuro|escura|claro|clara|colonial|musgo|bandeira|marinho|royal|gelo|neve|médio))*';
  const TINTA = '(?:tinta\\s+)?(?:esmalte(?:\\s+sintético)?|epóxi|automotiva|eletrostática|poliuretano|PU|primer|zarcão|verniz)(?:\\s+(?:Suvinil|fosco|brilhante|acetinado))*';
  const NUM = '\\d+(?:[.,]\\d+)*';
  const DIMS = `${NUM}(?: x ${NUM})+`;

  /* Verbo da fala -> [nome da ação, artigo, infinitivo formal]. */
  const ACOES = {
    fazer: ['execução', 'a'], executar: ['execução', 'a'], colocar: ['instalação', 'a'], botar: ['instalação', 'a'], instalar: ['instalação', 'a'],
    trocar: ['substituição', 'a'], substituir: ['substituição', 'a'], pintar: ['pintura', 'a'], montar: ['montagem', 'a'], soldar: ['soldagem', 'a'],
    reforçar: ['reforço', 'o'], tirar: ['remoção', 'a'], retirar: ['remoção', 'a'], remover: ['remoção', 'a'], arrancar: ['remoção', 'a'],
    arrumar: ['reparo', 'o'], consertar: ['reparo', 'o'], cortar: ['corte', 'o'], lixar: ['lixamento', 'o'], limpar: ['limpeza', 'a'],
    fechar: ['fechamento', 'o'], fornecer: ['fornecimento', 'o'], entregar: ['entrega', 'a'], nivelar: ['nivelamento', 'o'], vedar: ['vedação', 'a'],
  };
  const NOMES_ACAO = new Map(Object.values(ACOES).concat([['fabricação', 'a'], ['fixação', 'a'], ['manutenção', 'a'], ['revisão', 'a']]).map(([n, a]) => [n, a]));
  const VERBO = pal('é|são|será|serão|vai|vão|fica|ficará|ficarão|terá|terão|tem|têm|contará|contarão|leva|levam|deve|devem|pode|podem|foi|está|estão|inclui|incluem', 'iu');

  /* ---------- Correção de grafia, medidas e concordância ---------- */
  function corrigir(texto, obs) {
    let t = ` ${texto} `.replace(/\s+/g, ' ');
    for (const [de, para] of Object.entries(GRAFIA)) {
      t = t.replace(de.includes('/') ? new RegExp(`(?<=\\s)${de}\\s*`, 'giu') : pal(de), de.includes('/') ? `${para} ` : para);
    }
    t = t.replace(/(\d)\s*[xX×*]\s*(?=\d)/g, '$1 x ')
      .replace(/(\d)\.(\d{1,2})(?!\d)/g, '$1,$2')
      .replace(/(\d)\s*(?:mts?|metros?)(?![\p{L}])/giu, '$1 m')
      .replace(/(\d)\s*(?:mm|milímetros?)(?![\p{L}\d])/giu, '$1 mm')
      .replace(/(\d)\s*(?:cm|centímetros?)(?![\p{L}\d])/giu, '$1 cm')
      .replace(/(\d)\s*m(?:2|²)(?![\p{L}\d])/giu, '$1 m²')
      .replace(/(\d)\s*(m|kg)(?![\p{L}\d²])/gu, '$1 $2');
    // "nas médias da testeira são 20 x 70": a palavra seguida de números é "medidas".
    t = t.replace(/(?<!\p{L})médias(?=[^.;]*\d)/giu, 'medidas');
    // Fração sozinha, em serralheria, é polegada.
    if (pal('chapa|espessura|barra|ferro|parafusos?|parabolt|tubo|rosca|redondo|cantoneira', 'iu').test(t)) {
      t = t.replace(/(?<![\d/.,"”])(\d{1,2}\/(?:2|4|8|16|32))(?![\d/"”'’]|\s*(?:pol|hp|cv))/gi, (n) => {
        obs.add(`${n} foi entendido como polegada (${n}").`);
        return `${n}"`;
      });
    }
    // Medidas sem unidade ao lado de outras em mm.
    if (/\d mm/.test(t)) {
      t = t.replace(new RegExp(`(?<![\\d.,x]|x )(${DIMS})(?!\\s*(?:mm|cm|m|["”])|\\s*x|[\\d.,]*\\d)`, 'gu'), (d) => {
        obs.add(`${d} estava sem unidade; foi usado mm.`);
        return `${d} mm`;
      });
    }
    // Adjetivo logo depois da peça concorda com ela.
    t = t.replace(/(?<!\p{L})([\p{L}-]+) (galvanizad|metálic|quadrad|termoacústic|redond|automátic|pintad|enrijecid|soldad|parafusad)[oa]s?(?!\p{L})/giu, (tudo, nome, raiz) => {
      const p = peca(nome);
      return p ? `${nome} ${raiz}${flexao(p)}` : tudo;
    });
    t = t.replace(/(?<!\p{L})(telhas?) forro\s*\/?\s*(?:termoacústicas?|\/\s*termoacústicas?)/giu, (x, n) => `${n} termoacústica${/s$/i.test(n) ? 's' : ''} tipo forro`)
      .replace(/(?<!\p{L})(telhas?) termoacústicas?\s*\/?\s*forro(?!\p{L})/giu, (x, n) => `${n} termoacústica${/s$/i.test(n) ? 's' : ''} tipo forro`)
      .replace(pal('pintura eletrostática amadeirad[oa]'), 'pintura eletrostática em acabamento amadeirado')
      .replace(pal('na cor da cor|na cor cor'), 'na cor')
      .replace(/(?<!\p{L})(\p{L}{2,}) \1(?!\p{L})/giu, '$1')
      .replace(/\s*\/\s+/g, ' / ')
      .replace(/\s+([.,;:!?])/g, '$1').replace(/([,;:])(?=\p{L})/gu, '$1 ').replace(/,\s*,/g, ',').replace(/\.{2,}/g, '.');
    return t.trim().replace(/[\s,;.]+$/, '');
  }

  /* ---------- Termos conforme o tom ---------- */
  function ajustarTom(texto, tom) {
    const escolha = (formal, neutro, informal) => (tom <= 2 ? formal : tom === 3 ? neutro : informal);
    let t = texto;
    const troca = (de, para) => { t = t.replace(pal(de), (x, ...g) => (/^\p{Lu}/u.test(x) ? maiuscula : (y) => y)(typeof para === 'function' ? para(x, ...g) : para)); };
    if (tom <= 3) {
      troca('(no|ao|do|pelo) chão', (x, g) => `${g} piso`);
      troca('(?:vai|vão) ser', (x) => (/^vão/i.test(x) ? 'serão' : 'será'));
      troca('(?:vai|vão) ficar', (x) => (/^vão/i.test(x) ? 'ficarão' : 'ficará'));
      troca('vai ter|vai levar', escolha('contará com', 'terá', ''));
      troca('vão ter|vão levar', escolha('contarão com', 'terão', ''));
      troca('para (chumbar|fixar)( [oa]s?(?= ))?', (x, v, art) => `para ${/^c/i.test(v) ? 'chumbamento' : 'fixação'}${art ? ` d${art.trim()}` : ''}`);
      troca('para segurar', escolha('para sustentar', 'para sustentar', ''));
      troca('coloca(d[oa]s?)', (x, g) => `instala${g}`);
      troca('bem (reforçad[oa]s?|fixad[oa]s?|acabad[oa]s?)', (x, g) => escolha(`devidamente ${g}`, `bem ${g}`, ''));
      troca('tudo incluso|tudo incluído', escolha('com todos os itens inclusos', 'com tudo incluso', ''));
    } else {
      troca('(no|ao|do|pelo) piso(?=\\s*(?:[,.;]|$))', (x, g) => `${g} chão`);
      troca('será', 'vai ser');
      troca('serão', 'vão ser');
      troca('utilizar', 'usar');
      troca('realizad([oa]s?)|executad([oa]s?)', (x, a, b) => `feit${a || b}`);
      troca('contará com', 'vai ter');
      troca('contarão com', 'vão ter');
      troca('residência', 'casa');
      troca('por meio de|através de', 'com');
    }
    if (tom <= 2) {
      troca('usar', 'utilizar');
      troca('usad([oa]s?)', (x, g) => `utilizad${g}`);
      troca('feit([oa]s?)', (x, g) => `executad${g}`);
      troca('casa(?! (?:de|do|da)(?!\\p{L}))', 'residência');
    }
    troca('(?:em volta|em torno|ao redor|em todo o perímetro) d([oae])(s?)', (x, a, s) => `${escolha('em todo o perímetro', 'ao redor', 'em volta')} d${a}${s}`);
    troca('(?:nas?|com) (?:medidas?|dimensões|dimensão) de|medindo|no tamanho de', tom <= 2 ? 'nas dimensões de' : tom === 5 ? 'medindo' : 'nas medidas de');
    return t;
  }

  /* ---------- Estrutura da frase ---------- */
  const abrir = (tom, nominal, verbal, resto, artigo = '') => {
    if (tom === 1) return `A CONTRATADA ${verbal[0]} ${artigo && `${artigo} `}${resto}`;
    if (tom === 2) return `${nominal ? `${nominal} de ` : ''}${resto}`;
    if (tom === 3) return resto;
    return `${tom === 4 ? 'Vamos' : 'A gente vai'} ${verbal[1]} ${artigo && `${artigo} `}${resto}`;
  };
  const juntarDe = (artigo) => (artigo ? `d${artigo}` : 'de');

  /* "Vamos trocar as telhas", "Colocar portão": ação dita como verbo. */
  function acaoVerbal(t, tom) {
    const m = t.match(new RegExp(`^(?:(?:eu |nós )?(?:vou|vamos|iremos|irei)\\s+|a gente vai\\s+|precisa\\s+)?(${Object.keys(ACOES).join('|')})\\s+(?:(os?|as?|uma?|uns|umas)\\s+)?(.+)$`, 'iu'));
    if (!m) return null;
    const [, verbo, artigo = '', resto] = m;
    const [nome, art] = ACOES[verbo.toLowerCase()];
    const definido = /^(o|a|os|as)$/i.test(artigo);
    const complemento = `${definido ? juntarDe(artigo.toLowerCase()) : `de${artigo ? ` ${artigo.toLowerCase()}` : ''}`} ${resto}`;
    if (tom === 1) return `A CONTRATADA realizará ${art} ${nome} ${complemento}`;
    if (tom <= 3) return `${nome} ${complemento}`;
    return `${tom === 4 ? 'Vamos' : 'A gente vai'} ${verbo.toLowerCase()} ${artigo ? `${artigo.toLowerCase()} ` : ''}${resto}`;
  }

  /* "Serão chumbados no chão, 4 sapatas de...": põe a peça antes e acerta a concordância. */
  function invertida(t, tom) {
    const m = t.match(/^(?:serão|será|vão ser|vai ser)?\s*(chumbad|fixad|soldad|parafusad|instalad|colocad|presos?|presas?)(?:[oa]s?)?\s+((?:n[oa]s?|ao?s?|à|em)\s+[^,\d]+?),?\s+(?:com\s+)?((?:\d+\s+)?)([\p{L}-]+)(.*)$/iu);
    const p = m && peca(m[4]);
    if (!p) return null;
    const verbo = `${m[1].toLowerCase().replace(/^pres.*/, 'pres').replace('colocad', 'instalad')}${flexao(p)}`;
    const resto = `${m[3]}${m[4].toLowerCase()}${m[5]}`.replace(/,?\s*x (\d+\/\d+"?) de espessura/, ', com $1 de espessura');
    return `${abrir(tom, 'Instalação', ['instalará', 'colocar'], resto)}, ${verbo} ${m[2]}`;
  }

  /* "Com 4 bengalas cada, com 600 mm": o sujeito está no item anterior. */
  function continuacao(t, tom, ctx) {
    const m = t.match(/^(?:com|leva|vai|tendo)\s+(.+?)\s+(?:em\s+)?cada(?:\s+uma?)?(?:\s*,\s*|\s+|$)(.*)$/iu);
    if (!m || !ctx.anterior) return null;
    const verbo = tom <= 2 ? 'contará com' : tom === 3 ? 'terá' : 'vai ter';
    const resto = m[2].replace(/^(?:com|de)\s+(?=\d)/i, 'de ');
    return `Cada ${ctx.anterior} ${verbo} ${m[1]}${resto ? (/^de \d/.test(resto) ? ' ' : ', ') : ''}${resto}`;
  }

  function pintura(t, tom) {
    const m = t.match(/^(?:(?:execução|realização) d[ea]\s+)?pintura(?:\s+(d[aeo]s?\s+(?:(?!(?:em|na|com|de|cor|será|vai)\s)[\p{L}-]+\s?){1,3}?))?(?=\s*(?:,|:|\s(?:será|vai ser|em|na cor|com|de cor|cor|esmalte|tinta)\s|$))(.*)$/iu);
    if (!m) return null;
    let resto = m[2];
    const tirar = (fonte) => { let achado = ''; resto = resto.replace(pal(fonte, 'iu'), (x) => { achado = x; return ' '; }); return achado.trim(); };
    const tinta = tirar(TINTA);
    const cor = tirar(COR);
    // Sobrou algo que a regra não entende: não mexe na estrutura.
    if (!cor || resto.replace(pal('será|vai ser|feita|na|da|de|cor|em|com|e|a|tinta'), '').replace(/[\s,:.]/g, '')) return null;
    const alvo = (m[1] || '').trim();
    const material = tinta ? ` ${tom <= 3 ? 'em' : 'com'} ${tinta.replace(/^\p{Lu}/u, (l) => l.toLowerCase())}` : '';
    const fim = `${material}${material ? ',' : ''} na cor ${cor.toLowerCase()}`;
    if (tom === 1) return `A CONTRATADA executará a pintura${alvo && ` ${alvo}`}${fim}`;
    if (tom <= 3 || !/^d[ao]s? /.test(alvo)) return `Pintura${alvo && ` ${alvo}`}${fim}`;
    return `${tom === 4 ? 'Vamos' : 'A gente vai'} pintar ${alvo.slice(1)}${fim}`;
  }

  /* "1 vaga de garagem": o serviço em si vem dos outros itens. */
  function escopo(t, tom, ctx) {
    if (ctx.indice !== 0 || !ctx.cobertura || !/^(?:\d+|uma?|duas|dois)\s+(?:vagas?|garage(?:m|ns)|áreas?|varandas?|quintal|corredor|pátio)/iu.test(t) || VERBO.test(t)) return null;
    if (tom >= 4) return `${tom === 4 ? 'Vamos' : 'A gente vai'} fazer a cobertura de ${t}`;
    return abrir(tom, 'Execução', ['executará', 'fazer'], `cobertura para ${t}`, 'a');
  }

  /* Item que começa pela peça: "Colunas em tubo quadrado de 80 x 80 mm chapa 2,0 mm". */
  function componente(t, tom) {
    let base = t.replace(/^(?:fornecimento e instalação|fornecimento|instalação|execução) de\s+/iu, '');
    const m = base.match(/^(\d+\s+)?([\p{L}-]+)/u);
    const p = m && peca(m[2]);
    if (!p) return null;
    let perfil = '';
    base = base.replace(new RegExp(`[,;]?\\s*(?:e\\s+)?(?:n?as\\s+)?(?:medidas|dobras|dimensões)\\s+(d[ao]s?)\\s+([\\p{L}-]+)\\s*(?:são|:|é)?\\s*,?\\s*(?:de\\s+)?(${DIMS}(?: mm| cm)?)`, 'iu'), (x, de, nome, dims) => {
      const dobras = dims.split(' x ').length >= 4;
      perfil = tom <= 3 ? `. ${dobras ? `Perfil ${de} ${nome} com dobras de` : `Medidas ${de} ${nome}:`} ${dims}`
        : `. As ${dobras ? 'dobras' : 'medidas'} ${de} ${nome} são ${dims}`;
      return ' ';
    });
    let espessura = '';
    base = base.replace(new RegExp(`,?\\s*(?:com\\s+|em\\s+|na\\s+)?(?:espessura\\s+d[ae]\\s+chapa|chapa(?:\\s+com\\s+espessura)?)\\s*(?:de|da|:)?\\s*(${NUM} mm|\\d+\\/\\d+")(?:\\s+de\\s+espessura)?(?=\\s|,|$)`, 'iu'), (x, v) => { espessura = v; return ' '; });
    base = base.replace(/\s+/g, ' ').replace(/\s+,/g, ',').replace(/[\s,]+$/, '');
    if (espessura) {
      const tubo = pal('tubos?|metalon', 'iu').test(base);
      const jaTemChapa = pal('chapa', 'iu').test(base);
      const trecho = tubo ? `, com parede de ${espessura}${tom <= 3 ? ' de espessura' : ''}`
        : jaTemChapa ? `, com ${espessura} de espessura` : `, em chapa de ${espessura}${tom <= 2 ? ' de espessura' : ''}`;
      const corte = tubo ? -1 : base.search(/,?\s+(?:em volta|ao redor|em torno|em todo|nas? (?:medidas?|dimens)|com \d|medindo)/iu);
      base = corte < 0 ? base + trecho : base.slice(0, corte) + trecho + base.slice(corte);
    }
    base = base.replace(/(?<!,)\s+(?=(?:em volta|em torno|ao redor|em todo o perímetro) d)/iu, ', ').replace(/(?<!,)\s+(?=nas (?:medidas|dimensões) de)/iu, ', ');
    if (/^cobertura$/.test(p.singular)) base = base.replace(/^(cobertura) (?:com|de) (?=telhas?|policarbonato|lona|chapa)/iu, tom <= 3 ? '$1 em ' : '$1 com ');
    base = base.replace(/(?<!,)(?<=telhas? .*?)\s+(?=com pintura)/iu, ', ');
    base = base.replace(/(\d (?:mm|cm|m)) (?=lona|policarbonato|telhas?)/giu, '$1, em ');
    if (VERBO.test(base)) return base + perfil;
    const execucao = /^(cobertura|fechamento|telhado|estrutura|contraventamento)$/.test(p.singular);
    const artigo = execucao && !m[1] ? flexao(p) : '';
    return abrir(tom, execucao ? 'Execução' : 'Fornecimento e instalação', execucao ? ['executará', 'fazer'] : ['fornecerá e instalará', 'colocar'], tom === 3 ? base : minuscula(base), artigo) + perfil;
  }

  /* "Instalação de...", "Montagem da...": ação já dita como nome. */
  function acaoNominal(t, tom) {
    const m = t.match(/^([\p{L}]+)(\s+e\s+[\p{L}]+)?\s+(d[eoa]s?\s+.+)$/iu);
    const artigo = m && NOMES_ACAO.get(m[1].toLowerCase());
    if (!artigo || tom === 2 || tom === 3 || VERBO.test(t)) return null;
    return `${tom === 1 ? 'A CONTRATADA realizará' : tom === 4 ? 'Vamos fazer' : 'A gente vai fazer'} ${artigo} ${minuscula(t)}`;
  }

  const REGRAS = [continuacao, invertida, pintura, escopo, acaoVerbal, componente, acaoNominal];

  function reescrever(texto, tom, ctx, obs) {
    const frases = texto.split(/(?<=[.;!?])\s+(?=\p{Lu})/u);
    // Texto já elaborado em várias frases: só corrige e ajusta os termos.
    const saida = frases.map((frase) => {
      const fim = /[:!?]\s*$/.exec(frase)?.[0].trim() || '.';
      const t = corrigir(frase.replace(/[:!?]\s*$/, ''), obs);
      let r = null;
      if (frases.length === 1 && fim === '.' && !/[.;]\s/.test(t)) for (const regra of REGRAS) { r = regra(t, tom, ctx); if (r) break; }
      return maiuscula(ajustarTom(r || t, tom).replace(/\s+/g, ' ').replace(/\s+([.,;:])/g, '$1').trim()) + fim;
    }).join(' ');
    return saida;
  }

  function aprimorar(itens, tom = 3) {
    const obs = new Set();
    const cobertura = itens.some((i) => pal('coberturas?|telhas?|telhados?', 'iu').test(i.texto));
    let anterior = '';
    const saida = itens.map((item, indice) => {
      if (item.tipo === 'titulo') return { ...item, texto: maiuscula(corrigir(item.texto.replace(/:\s*$/, ''), obs)) + (/:\s*$/.test(item.texto) ? ':' : '') };
      const local = new Set();
      let texto = reescrever(item.texto, tom, { indice, cobertura, anterior }, local);
      const { sumiram, novos } = U.compararNumeros(item.texto, texto);
      if (sumiram.length || novos.length) texto = item.texto.trim(); // nunca troca uma medida
      else local.forEach((o) => obs.add(o));
      // A peça principal deste item vira o assunto do próximo ("com 4 bengalas cada").
      const principal = [...item.texto.matchAll(/\d+\s+([\p{L}-]+)/gu), ...item.texto.matchAll(/^([\p{L}-]+)/gu)].map((m) => peca(m[1])).find(Boolean);
      if (principal && !/^com\s/i.test(item.texto.trim())) anterior = principal.singular;
      return { ...item, texto };
    });
    return { itens: saida, observacoes: [...obs] };
  }

  return { TONS, aprimorar };
})();
if (typeof module !== 'undefined') module.exports = Redator;
