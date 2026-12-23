/* Funções puras: números por extenso, dinheiro, documentos e datas. */
const Util = (() => {
  const UNID = ['', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez', 'onze', 'doze',
    'treze', 'quatorze', 'quinze', 'dezesseis', 'dezessete', 'dezoito', 'dezenove'];
  const DEZ = ['', '', 'vinte', 'trinta', 'quarenta', 'cinquenta', 'sessenta', 'setenta', 'oitenta', 'noventa'];
  const CEM = ['', 'cento', 'duzentos', 'trezentos', 'quatrocentos', 'quinhentos', 'seiscentos', 'setecentos',
    'oitocentos', 'novecentos'];
  const MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro',
    'novembro', 'dezembro'];

  function ate999(n) {
    if (n === 100) return 'cem';
    const p = [];
    if (n >= 100) p.push(CEM[Math.floor(n / 100)]);
    const r = n % 100;
    if (r >= 20) {
      p.push(DEZ[Math.floor(r / 10)]);
      if (r % 10) p.push(UNID[r % 10]);
    } else if (r) p.push(UNID[r]);
    return p.join(' e ');
  }

  function extenso(n) {
    if (n === 0) return 'zero';
    const grupos = [
      [Math.floor(n / 1e9), 'bilhão', 'bilhões'],
      [Math.floor(n / 1e6) % 1000, 'milhão', 'milhões'],
      [Math.floor(n / 1000) % 1000, 'mil', 'mil'],
      [n % 1000, '', ''],
    ].filter(([v]) => v);
    return grupos.map(([v, um, varios], i) => {
      const texto = um === 'mil' && v === 1 ? 'mil' : `${ate999(v)} ${v === 1 ? um : varios}`.trim();
      if (i === 0) return texto;
      const ultimo = i === grupos.length - 1;
      return (ultimo && (v < 100 || v % 100 === 0) ? ' e ' : ' ') + texto;
    }).join('');
  }

  function reaisExtenso(centavos) {
    const r = Math.floor(centavos / 100);
    const c = centavos % 100;
    const p = [];
    if (r || !c) p.push(`${extenso(r)} ${r >= 1e6 && r % 1e6 === 0 ? 'de ' : ''}${r === 1 ? 'real' : 'reais'}`);
    if (c) p.push(`${extenso(c)} ${c === 1 ? 'centavo' : 'centavos'}`);
    return p.join(' e ');
  }

  const milhar = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  const moeda = (centavos) => `${milhar(Math.floor(centavos / 100))},${String(centavos % 100).padStart(2, '0')}`;

  /* Aceita "86000", "86.000", "86.000,00", "1500,5" e "1500.50". Devolve centavos ou null. */
  function lerMoeda(texto) {
    let t = String(texto).replace(/[^\d.,]/g, '');
    if (!/\d/.test(t)) return null;
    if (t.includes(',')) t = t.replace(/\./g, '').replace(',', '.');
    else if (!/^\d+\.\d{1,2}$/.test(t)) t = t.replace(/\./g, '');
    const v = Math.round(parseFloat(t) * 100);
    return Number.isFinite(v) && v < 1e14 ? v : null;
  }

  const digitos = (t) => String(t || '').replace(/\D/g, '');

  function aplicar(mascara, texto) {
    const d = digitos(texto);
    let saida = '';
    let i = 0;
    for (const ch of mascara) {
      if (i >= d.length) break;
      saida += ch === '0' ? d[i++] : ch;
    }
    return saida;
  }
  const mascaraCpf = (t) => aplicar('000.000.000-00', t);
  const mascaraCnpj = (t) => aplicar('00.000.000/0000-00', t);
  const mascaraCep = (t) => aplicar('00.000-000', t);

  function digitoVerificador(d, pesos) {
    const r = pesos.reduce((s, p, i) => s + p * Number(d[i]), 0) % 11;
    return r < 2 ? 0 : 11 - r;
  }
  function documentoValido(texto, pesos, tamanho) {
    const d = digitos(texto);
    if (d.length !== tamanho || /^(\d)\1+$/.test(d)) return false;
    return digitoVerificador(d, pesos.slice(1)) === Number(d[tamanho - 2])
      && digitoVerificador(d, pesos) === Number(d[tamanho - 1]);
  }
  const cpfValido = (t) => documentoValido(t, [11, 10, 9, 8, 7, 6, 5, 4, 3, 2], 11);
  const cnpjValido = (t) => documentoValido(t, [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2], 14);

  /* Estado a que pertence a faixa do CEP: [primeiro prefixo de 3 dígitos, UF]. */
  const FAIXAS_CEP = [[10, 'SP'], [200, 'RJ'], [290, 'ES'], [300, 'MG'], [400, 'BA'], [490, 'SE'], [500, 'PE'], [570, 'AL'],
    [580, 'PB'], [590, 'RN'], [600, 'CE'], [640, 'PI'], [650, 'MA'], [660, 'PA'], [689, 'AP'], [690, 'AM'], [693, 'RR'],
    [694, 'AM'], [699, 'AC'], [700, 'DF'], [728, 'GO'], [730, 'DF'], [737, 'GO'], [768, 'RO'], [770, 'TO'], [780, 'MT'],
    [790, 'MS'], [800, 'PR'], [880, 'SC'], [900, 'RS']];
  function ufDoCep(cep) {
    const prefixo = Number(digitos(cep).slice(0, 3));
    return FAIXAS_CEP.findLast(([inicio]) => prefixo >= inicio)?.[1] || '';
  }

  /* Números de um texto em forma comparável: "2.500" = "2500", "1.5" = "1,5", "2,0" = "2". */
  function numeros(texto) {
    return new Set((String(texto).match(/\d+\/\d+|\d+(?:[.,]\d+)*/g) || []).map((n) => {
      if (n.includes('/')) return n;
      const t = /^\d{1,3}(\.\d{3})+(,\d+)?$/.test(n) ? n.replace(/\./g, '') : n;
      return String(parseFloat(t.replace(',', '.'))).replace('.', ',');
    }));
  }
  function compararNumeros(antes, depois) {
    const a = numeros(antes);
    const d = numeros(depois);
    return { sumiram: [...a].filter((n) => !d.has(n)), novos: [...d].filter((n) => !a.has(n)) };
  }

  function hoje() {
    const d = new Date();
    return [d.getFullYear(), d.getMonth() + 1, d.getDate()].map((n) => String(n).padStart(2, '0')).join('-');
  }
  function dataExtenso(iso) {
    const [a, m, d] = iso.split('-').map(Number);
    return `${d === 1 ? '1º' : d} de ${MESES[m - 1]} de ${a}`;
  }

  return { extenso, reaisExtenso, moeda, lerMoeda, mascaraCpf, mascaraCnpj, mascaraCep, cpfValido, cnpjValido, ufDoCep, compararNumeros, hoje, dataExtenso };
})();
if (typeof module !== 'undefined') module.exports = Util;
