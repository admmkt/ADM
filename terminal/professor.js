'use strict';
/* Professor de Python: trilha, lições, revisão e projetos. O progresso fica no arquivo .professor.json do projeto,
   que segue o mesmo caminho dos outros arquivos (aparelho, conta ou Linux). */
{
const FILE = '.professor.json', GOAL = 30, root = document.getElementById('prof');
const h = (tag, p, ...kids) => { const e = Object.assign(document.createElement(tag), p); e.append(...kids.flat().filter(k => k != null && k !== false)); return e; };
const raw = s => { const t = document.createElement('template'); t.innerHTML = s; return t.content.firstElementChild; };
const ICON = { play: '<path d="M8 5l11 7-11 7z" fill="currentColor"/>', check: '<path d="M5 13l5 5 9-11"/>', lock: '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>', code: '<path d="M8 6l-6 6 6 6M16 6l6 6-6 6"/>', fire: '<path d="M12 2c1 4 6 6 6 12a6 6 0 0 1-12 0c0-3 2-4 2-7 2 1 3 2 3 4 1-2 2-5 1-9z"/>', star: '<path d="M12 2l3 7 7 .6-5.300 4.700L18.300 22 12 18l-6.300 4 1.600-7.700L2 9.600 9 9z"/>' };
const icon = n => raw(`<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[n]}</svg>`);
/* Bit, o professor: um monitor com capelo */
const bit = mood => raw(`<svg class="bit" viewBox="0 0 120 120" role="img" aria-label="Bit, o professor" style="stroke:none"><ellipse cx="60" cy="113" rx="34" ry="5" fill="#0006"/><path d="M46 96h28l5 14H41z" fill="#8b9aa8"/><path d="M62 96h12l5 14H64z" fill="#6c7a88"/><rect x="14" y="34" width="92" height="66" rx="14" fill="#dfe7ee"/><path d="M92 34a14 14 0 0 1 14 14v38a14 14 0 0 1-14 14H70c18-6 24-40 22-66z" fill="#b9c6d1"/><rect x="24" y="43" width="72" height="47" rx="8" fill="#0b2b45"/><path d="M24 51a8 8 0 0 1 8-8h40L38 90h-6a8 8 0 0 1-8-8z" fill="#123d61"/><g fill="none" stroke="#7fe3ff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><g class="eye">${mood === 'sad' ? '<path d="M39 58v6M81 58v6"/>' : mood === 'win' ? '<path d="M35 63q5-8 10 0M75 63q5-8 10 0"/>' : '<path d="M36 55l7 6-7 6M76 61h10"/>'}</g><path d="${mood === 'sad' ? 'M51 81q9-8 18 0' : mood === 'win' ? 'M47 73q13 15 26 0z' : 'M50 76q10 7 20 0'}"/></g><path d="M60 6l46 17-46 17L14 23z" fill="#26313b"/><path d="M60 6l46 17-46 17z" fill="#35434f"/><path d="M60 23l34 5v17" fill="none" stroke="#ffc83d" stroke-width="3"/><circle cx="94" cy="48" r="4.500" fill="#ffc83d"/></svg>`);

/* ---------- progresso ---------- */
const day = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const shift = n => { const d = new Date(); d.setDate(d.getDate() + n); return day(d); };
const load = () => { let p; try { p = JSON.parse(bolso.read(FILE)); } catch {} return { dias: {}, feitas: {}, erros: {}, livre: 0, atual: null, ...p }; };
const save = p => { bolso.write(FILE, JSON.stringify(p)); bolso.save(); };
const change = f => { const p = load(); f(p); save(p); return p; };
const total = p => Object.values(p.dias).reduce((a, b) => a + b, 0);
const streak = p => { let n = 0, i = p.dias[day()] ? 0 : -1; while (p.dias[shift(i)]) { n++; i--; } return n; };
const due = p => Object.entries(p.erros).filter(([id, e]) => e.em <= day() && card(id)).map(([id]) => id);
const NODES = CURSO.flatMap((u, n) => [...u.licoes.map((l, i) => ({ id: `${u.id}.${i}`, u, n, l })), { id: u.id + '.projeto', u, n, pr: u.projeto }]);
const card = id => { const [u, l, c] = id.split('.'); return CURSO.find(x => x.id === u)?.licoes[l]?.c[c]; };
const opened = (p, i) => i === 0 || NODES[i].n < p.livre || (NODES[i].n === p.livre && NODES[i].id.endsWith('.0')) || !!p.feitas[NODES[i].id] || !!p.feitas[NODES[i - 1].id];
const plural = (n, a, b) => `${n} ${n === 1 ? a : b}`;

/* ---------- explicação dos erros do Python ---------- */
function explain(err) {
  const line = err.trim().split('\n').pop(), at = [...err.matchAll(/line (\d+)/g)].pop()?.[1], w = at ? `Linha ${at}: ` : '';
  const R = [
    [/unterminated .*string/, 'faltou fechar as aspas.'], [/'(.)' was never closed/, m => `você abriu ${m[1]} e não fechou.`], [/unmatched '(.)'/, m => `há um ${m[1]} sobrando.`],
    [/expected ':'/, 'faltam os dois-pontos : no fim da linha.'], [/Missing parentheses in call to 'print'/, 'o print precisa de parênteses: print(...)'], [/expected an indented block/, 'esta linha precisa ficar recuada com 4 espaços, porque está dentro da linha de cima.'],
    [/unexpected indent/, 'há espaços sobrando no começo da linha.'], [/unindent does not match|inconsistent use of tabs/, 'o recuo não combina com as linhas de cima. Use sempre 4 espaços.'], [/Maybe you meant '=='/, 'para comparar, use == em vez de =.'],
    [/Perhaps you forgot a comma/, 'parece faltar uma vírgula, ou um sinal, entre os valores.'], [/SyntaxError/, 'o Python não entendeu esta escrita. Confira aspas, parênteses e dois-pontos.'],
    [/NameError: name '(.+?)' is not defined(?:.*Did you mean: '(.+?)')?/, m => `"${m[1]}" não existe. ${m[2] ? `Será que era ${m[2]}?` : 'Se for um texto, coloque aspas. Se for uma variável, crie antes de usar.'}`],
    [/can only concatenate str|unsupported operand.*str/, 'você misturou texto com número. Converta com int(...), ou use uma f-string para montar a frase.'], [/invalid literal for int\(\)/, 'o int recebeu um texto que não é número inteiro.'], [/could not convert string to float/, 'o float recebeu um texto que não é número.'],
    [/ZeroDivisionError/, 'não dá para dividir por zero.'], [/list index out of range/, 'essa posição não existe na lista. Lembre que a contagem começa no 0.'], [/KeyError: (.+)/, m => `a chave ${m[1]} não existe no dicionário.`],
    [/EOFError/, 'o programa pediu mais dados do que o exercício fornece. Confira quantos input você usou.'], [/missing \d+ required positional/, 'faltou passar um valor ao chamar a função.'], [/takes \d+ positional arguments? but/, 'a função recebeu mais valores do que aceita.'], [/has no attribute '(.+?)'/, m => `"${m[1]}" não existe para esse tipo de valor. Confira se escreveu certo.`]
  ];
  for (const [re, t] of R) { const m = re.exec(line); if (m) return w + (typeof t === 'function' ? t(m) : t); }
  return w + line;
}
const clean = s => s.replace(/\r/g, '').split('\n').map(l => l.trimEnd()).join('\n').trimEnd();
/* corrige um código: devolve { ok, msg, out } */
async function grade(ex, code, note) {
  if (!code.replace(/#.*/g, '').trim()) return { msg: 'Escreva o seu código primeiro.', empty: 1 };
  for (const [re, m] of ex.regras || []) if (!RegExp(re).test(code.replace(/^\s*#.*$/gm, ''))) return { msg: m };
  let shown = '';
  for (const [inp, want, extra] of ex.t) {
    const r = await bolso.py(code + (extra ? '\n' + extra : ''), inp, note), out = clean(r.out); shown = r.out;
    const given = inp.length ? `Digitando ${inp.map(x => `"${x}"`).join(', ')}, ` : extra ? `Chamando ${extra.replace(/^print\((.*)\)$/, '$1')}, ` : '';
    if (r.fatal) return { msg: 'O Python não carregou. Confira a internet e toque em Verificar de novo.', empty: 1 };
    if (r.slow) return { msg: 'O programa não terminou. Provavelmente uma repetição nunca para: confira se algo muda a cada volta.', out: shown.slice(0, 300) };
    if (r.err) return { msg: explain(r.err), out: shown };
    if (out !== clean(want)) {
      const low = s => clean(s).toLowerCase().replace(/\s+/g, ' ');
      const tip = !out ? '\nSeu programa não mostrou nada. Faltou um print?' : low(out) === low(want) ? '\nEstá quase: confira maiúsculas, espaços e quebras de linha.' : low(out).replace(/[^\wà-ú ]/g, '') === low(want).replace(/[^\wà-ú ]/g, '') ? '\nEstá quase: confira a pontuação.' : '';
      return { msg: `${given ? given + 'o' : 'O'} esperado era:\n${want}${tip}`, out: shown };
    }
  }
  if (ex.must && !RegExp(ex.must[0]).test(code.replace(/#.*/g, ''))) return { msg: 'O resultado está certo, mas falta uma parte. ' + ex.must[1], out: shown };
  return { ok: 1, out: shown };
}
function paint(code, gap) {
  const pre = h('pre'); let hole = null;
  const put = t => { try { bolso.code.StringStream; const m = bolso.code.getMode({ indentUnit: 4 }, 'python'), st = bolso.code.startState(m); t.split('\n').forEach((l, i) => { if (i) pre.append('\n'); const s = new bolso.code.StringStream(l); if (!l) m.blankLine?.(st); while (!s.eol()) { const c = m.token(s, st); pre.append(h('span', { textContent: s.current(), className: c ? 'cm-' + c.split(' ')[0] : '' })); s.start = s.pos; } }); } catch { pre.append(t); } };
  if (!gap) put(code); else { const [a, b] = code.split('___'); hole = h('span', { className: 'gap', textContent: '\u00a0' }); pre.append(a, hole, b); }
  return Object.assign(pre, { hole });
}
const mix = (a, seed) => { a = a.map((v, i) => [v, i]); let s = 7; for (const c of seed) s = Math.imul(s ^ c.charCodeAt(0), 16777619) >>> 0; s = (s + Date.now()) >>> 0; for (let i = a.length - 1; i > 0; i--) { s = Math.imul(s ^ s >>> 15, 2246822519) + 1 >>> 0; const j = s % (i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };

/* ---------- trilha ---------- */
let view = null;
const top = (...k) => h('div', { className: 'top' }, k);
const x = (label, f) => h('button', { className: 'x', ariaLabel: label, textContent: '×', onclick: f });
function home() {
  view = 'home'; const p = load(), pts = p.dias[day()] || 0, st = streak(p), rev = due(p), now = NODES.findIndex((n, i) => !p.feitas[n.id] && opened(p, i));
  const main = h('div', { className: 'main' });
  const say = !total(p) ? 'Oi, eu sou o Bit. Vamos do zero, uma lição curta de cada vez. Toque na primeira para começar.' : pts >= GOAL ? 'Meta de hoje cumprida. Se quiser, dá para ir além.' : st && !pts ? `Uma lição hoje mantém sua ofensiva de ${plural(st, 'dia', 'dias')}.` : now < 0 ? 'Você terminou o curso inteiro. Agora é criar os seus programas.' : 'Bom te ver. Vamos continuar?';
  main.append(h('div', { className: 'in hi' }, bit(pts >= GOAL ? 'win' : ''), h('div', { style: 'flex:1' }, h('p', { textContent: say }), h('div', { className: 'goal' }, h('i', { style: `width:${Math.min(100, pts / GOAL * 100)}%` })), h('small', { textContent: `Hoje: ${pts} de ${GOAL} pontos` }))));
  if (p.atual) main.append(h('div', { className: 'in', style: 'padding-bottom:14px' }, h('button', { className: 'big', textContent: 'Continuar a lição de onde parei', onclick: () => lesson(null, p.atual) })));
  if (rev.length) main.append(h('div', { className: 'in', style: 'padding-bottom:18px' }, h('button', { className: 'big', style: 'background:#8a4fb5', textContent: `Revisar ${plural(rev.length, 'exercício', 'exercícios')} que você errou`, onclick: () => lesson({ rev: rev.slice(0, 10) }) })));
  let cur = null;
  CURSO.forEach((u, n) => {
    const sec = h('section', { style: `--c:${u.cor}` }, h('div', { className: 'unit' }, h('div', { className: 'in' }, h('h2', { textContent: `${n + 1}. ${u.nome}` }), h('p', { textContent: u.sobre })))), path = h('div', { className: 'path' });
    NODES.forEach((nd, i) => { if (nd.u !== u) return; const ok = opened(p, i), done = !!p.feitas[nd.id], k = i - NODES.findIndex(z => z.u === u);
      const b = h('button', { className: `node${done ? ' done' : ok ? '' : ' lock'}${i === now ? ' now' : ''}`, style: `--dx:${[0, 46, 0, -46][k]}px`, onclick: () => ok ? nd.pr ? project(nd) : lesson({ node: nd.id }) : jump(nd) }, h('span', {}, icon(done ? 'check' : !ok ? 'lock' : nd.pr ? 'code' : 'play')), h('span', { textContent: nd.pr ? 'Projeto: ' + nd.pr.nome : nd.l.nome }));
      b.ariaLabel = (nd.pr ? 'Projeto ' + nd.pr.nome : 'Lição ' + nd.l.nome) + (done ? ', concluída' : ok ? '' : ', bloqueada'); if (i === now) cur = b; path.append(b); });
    sec.append(path); main.append(sec);
  });
  root.replaceChildren(top(x('Voltar ao terminal', shut), h('h1', { textContent: 'Aprender Python' }), h('span', { className: 'stat fire', title: 'Dias seguidos' }, icon('fire'), String(st)), h('span', { className: 'stat', title: 'Pontos' }, icon('star'), String(total(p)))), main);
  if (cur && now > 1 && !rev.length && !p.atual) cur.scrollIntoView({ block: 'center' });
}
async function jump(nd) {
  const a = await bolso.ask(`Já sabe o que vem antes? Dá para começar direto na unidade "${nd.u.nome}".`, { buttons: [['Começar por aqui', 'y']] });
  if (a) { change(p => { p.livre = Math.max(p.livre, nd.n); }); home(); }
}

/* ---------- lição ---------- */
function lesson(what, resume) {
  view = 'lesson'; let S = resume;
  if (!S) { const ids = what.rev || NODES.find(n => n.id === what.node).l.c.map((_, i) => `${what.node}.${i}`); S = { node: what.node || null, fila: ids, i: 0, erradas: [], n: ids.length, tk: false }; }
  S.fila = S.fila.filter(card); if (!S.fila[S.i]) { change(p => { p.atual = null; }); return home(); }
  const fill = h('i'), main = h('div', { className: 'main' }), foot = h('div', { className: 'foot' });
  root.replaceChildren(top(x('Sair da lição', home), h('div', { className: 'bar2', role: 'progressbar', ariaLabel: 'Progresso da lição' }, fill)), main, foot);
  const keep = () => change(p => { p.atual = S; });
  const feet = (cls, ...k) => { foot.className = 'foot ' + cls; foot.replaceChildren(h('div', { className: 'in' }, k)); };
  const next = () => { S.i++; S.rascunho = null; if (S.i >= S.fila.length) return finish(S); keep(); show(); };
  function result(ok, text, id, first) {
    const again = S.fila.indexOf(id) !== S.i; // já é a repetição do fim da lição
    change(p => { const e = p.erros[id]; if (!ok) p.erros[id] = { n: 0, em: shift(1) }; else if (e && !again && first) { e.n++; if (e.n >= 3) delete p.erros[id]; else e.em = shift([0, 3, 7][e.n]); } });
    if (!ok) { if (!S.erradas.includes(id)) S.erradas.push(id); S.fila.push(id); }
    const b = h('button', { className: 'big', textContent: 'Continuar', onclick: next });
    fill.style.width = (S.i + 1) / S.fila.length * 100 + '%';
    feet(ok ? 'ok' : 'no', h('div', { className: 'msg', role: 'status' }, h('h3', { textContent: ok ? ['Isso!', 'Certo!', 'Muito bem!', 'Perfeito!'][S.i % 4] : 'Ainda não' }), h('p', { textContent: text })), b); b.focus({ preventScroll: true });
  }
  function show() {
    const id = S.fila[S.i], c = card(id), box = h('div', { className: 'in card' }), tk = CURSO.find(u => id.startsWith(u.id + '.')).tk; main.replaceChildren(box); main.scrollTop = 0; fill.style.width = S.i / S.fila.length * 100 + '%';
    const check = h('button', { className: 'big', textContent: 'Verificar', disabled: true });
    if (S.fila.indexOf(id) < S.i) box.append(h('small', { style: 'display:block;padding-top:16px', textContent: 'De novo, para fixar' }));
    if (c.k === 't') {
      box.append(h('h2', { className: 'q', textContent: c.h }), h('p', { textContent: c.p }), c.c && paint(c.c), c.o && h('pre', { className: 'res', textContent: c.o }));
      return feet('', h('button', { className: 'big', textContent: 'Entendi', onclick: next }));
    }
    box.append(h('h2', { className: 'q', textContent: c.p })); feet('', check);
    if (c.k === 'q' || c.k === 'b') {
      const pre = c.c && paint(c.c, c.k === 'b'), mono = c.k === 'b' || !!c.c && /aparece|agora|sem o f/.test(c.p); if (pre) box.append(pre); let pick = null;
      const os = mix(c.a, id).map(([t, i]) => h('button', { className: 'opt' + (mono ? ' mono' : ''), textContent: t, onclick: e => { pick = i; os.forEach(o => { o.classList.toggle('on', o === e.currentTarget); o.ariaPressed = o === e.currentTarget; }); if (pre?.hole) pre.hole.textContent = t; check.disabled = false; }, _i: i }));
      box.append(h('div', { className: c.k === 'b' ? 'chips' : 'opts' }, os));
      check.onclick = () => { os.forEach(o => { o.disabled = true; if (o._i === 0) o.classList.add('ok'); else if (o._i === pick) o.classList.add('no'); }); result(pick === 0, (pick ? `Resposta: ${c.a[0]}\n` : '') + c.e, id, true); };
    }
    if (c.k === 'o') {
      const all = [...c.l, ...c.x], zone = h('div', { className: 'lines', ariaLabel: 'Seu programa' }), bank = h('div', { className: 'opts' }), order = mix(all, id);
      if (order.every(([, i], k) => i === k)) order.push(order.shift());
      const upd = () => { check.disabled = !zone.children.length; };
      for (const [t, i] of order) { const b = h('button', { className: 'opt mono', textContent: t, _i: i, onclick: () => { (b.parentNode === zone ? bank : zone).append(b); upd(); } }); bank.append(b); }
      box.append(h('small', { textContent: 'Toque nas linhas na ordem. Toque de novo para tirar.' }), h('div', { style: 'height:8px' }), zone, bank);
      check.onclick = async () => {
        const mine = [...zone.children].map(b => b.textContent), right = c.l.join('\n'); [...zone.children, ...bank.children].forEach(b => { b.disabled = true; }); let ok = mine.join('\n') === right;
        if (!ok && !tk && mine.length === c.l.length && !mine.some(l => c.x.includes(l))) { check.disabled = true; check.textContent = 'Conferindo…'; const say = t => { if (t) check.textContent = t; }, a = await bolso.py(mine.join('\n'), ['5', 'sair'], say), b = await bolso.py(right, ['5', 'sair'], say); ok = !a.fatal && !b.fatal && !a.err && !a.slow && !!a.out && a.out === b.out; }
        if (view === 'lesson' && zone.isConnected) result(ok, (ok ? '' : `Uma ordem que funciona:\n${right}\n\n`) + c.e, id, true);
      };
    }
    if (c.k === 'w') {
      const ed = h('div', { className: 'ed' }), out = h('pre', { className: 'res', hidden: true }), tip = h('button', { className: 'ghost', textContent: 'Ver dica' }), draft = S.rascunho?.id === id ? S.rascunho.x : null; let tries = 0;
      const cm = bolso.code(ed, { value: draft ?? c.s, mode: 'python', lineNumbers: true, lineWrapping: true, indentUnit: 4, autoCloseBrackets: true, matchBrackets: true, inputStyle: 'contenteditable', spellcheck: false, autocorrect: false, autocapitalize: false, viewportMargin: Infinity, extraKeys: { Tab: z => z.execCommand('insertSoftTab'), 'Ctrl-Enter': () => check.click(), 'Cmd-Enter': () => check.click() } });
      cm.getInputField().setAttribute('aria-label', 'Seu código');
      const syms = h('div', { className: 'syms' }, ['Tab', '"', '(', ')', '=', ':', '+', '-', '*', '/', '%', '<', '>', '{', '}', '[', ']', ',', '.', '_', '!', '←', '→', '↶'].map(k => h('button', { textContent: k, ariaLabel: { Tab: 'Recuar', '←': 'Esquerda', '→': 'Direita', '↶': 'Desfazer' }[k] || k, onmousedown: e => e.preventDefault(), onclick: () => { const cmd = { Tab: 'insertSoftTab', '←': 'goCharLeft', '→': 'goCharRight', '↶': 'undo' }[k]; cmd ? cm.execCommand(cmd) : cm.replaceSelection(k); cm.focus(); } })));
      box.append(ed, syms, out, tip); setTimeout(() => { cm.refresh(); cm.execCommand('goDocEnd'); }, 30); check.textContent = 'Rodar e verificar'; check.disabled = false;
      let dt; const draftSave = () => { if (!ed.isConnected) return; S.rascunho = { id, x: cm.getValue() }; keep(); }; cm.on('change', () => { clearTimeout(dt); dt = setTimeout(draftSave, 700); });
      tip.onclick = () => { if (tries >= 2) { cm.setValue(c.sol); clearTimeout(dt); lock(); result(false, 'Esta é uma solução. Leia com calma: no fim da lição você tenta de novo.', id, false); } else { tip.hidden = true; box.append(h('p', { textContent: 'Dica: ' + c.d })); main.scrollTop = 1e6; } };
      const lock = () => { cm.setOption('readOnly', 'nocursor'); syms.hidden = tip.hidden = true; };
      check.onclick = async () => {
        if (check.disabled) return; check.disabled = true; check.textContent = 'Rodando…'; document.activeElement?.blur();
        const r = await grade(c, cm.getValue(), t => { if (t) check.textContent = t; }); if (!ed.isConnected) return;
        out.hidden = !r.out; out.textContent = r.out || '';
        if (r.ok) { clearTimeout(dt); lock(); return result(true, 'Seu código passou em todos os testes.', id, tries === 0); }
        if (!r.empty) tries++;
        const retry = h('button', { className: 'big', textContent: 'Tentar de novo', onclick: () => { feet('', check); check.disabled = false; check.textContent = 'Rodar e verificar'; cm.focus(); } });
        if (tries >= 2) { tip.hidden = false; tip.textContent = 'Ver uma solução'; }
        feet('no', h('div', { className: 'msg', role: 'status' }, h('h3', { textContent: r.empty ? 'Espere aí' : 'Quase' }), h('p', { textContent: r.msg })), retry);
      };
    }
  }
  if (!resume) keep(); show();
}
function finish(S) {
  view = 'end'; const best = !S.erradas.length, pts = S.node ? best ? 15 : 10 : 10, before = streak(load());
  const p = change(p => { p.atual = null; p.dias[day()] = (p.dias[day()] || 0) + pts; if (S.node) p.feitas[S.node] = (p.feitas[S.node] || 0) + 1; }), st = streak(p);
  party(S.node ? 'Lição concluída' : 'Revisão concluída', best ? 'Sem nenhum erro.' : `${plural(S.erradas.length, 'exercício volta', 'exercícios voltam')} para revisão amanhã.`, pts, st, before);
}
function party(title, text, pts, st, before) {
  const go = h('button', { className: 'big', textContent: 'Continuar', onclick: home });
  root.replaceChildren(h('div', { className: 'main' }, h('div', { className: 'in end' }, bit('win'), h('h2', { textContent: title }), h('p', { textContent: text }), h('div', { className: 'nums' }, h('div', {}, h('b', { textContent: '+' + pts }), 'pontos'), h('div', {}, h('b', { textContent: st }), (st === 1 ? 'dia seguido' : 'dias seguidos'))), st > before && st > 1 ? h('p', { textContent: 'Sua ofensiva aumentou.' }) : null)), h('div', { className: 'foot' }, h('div', { className: 'in' }, go))); go.focus();
}

/* ---------- projetos: feitos no editor e no terminal ---------- */
function project(nd) {
  view = 'project'; const pr = nd.pr, has = bolso.read(pr.arquivo) !== null, foot = h('div', { className: 'foot' }), out = h('pre', { className: 'res', hidden: true });
  const fix = h('button', { className: 'big', textContent: 'Corrigir meu projeto' }), open = h('button', { className: has ? 'ghost' : 'big', textContent: has ? 'Abrir no editor' : 'Começar no editor', onclick: () => { shut(); bolso.edit(pr.arquivo, pr.s); } }); let tries = 0;
  const base = () => { foot.className = 'foot'; foot.replaceChildren(h('div', { className: 'in' }, has && fix, open)); fix.disabled = false; fix.textContent = 'Corrigir meu projeto'; };
  const box = h('div', { className: 'in card' }, h('h2', { className: 'q', textContent: 'Projeto: ' + pr.nome }), h('p', { textContent: pr.p }), h('p', {}, h('small', { textContent: `Você escreve no editor, testa com Rodar e volta aqui em Aprender para eu corrigir. Arquivo: ${pr.arquivo}` })), out);
  root.replaceChildren(top(x('Voltar à trilha', home), h('h1', { textContent: nd.u.nome })), h('div', { className: 'main' }, box), foot); base();
  fix.onclick = async () => {
    fix.disabled = true; fix.textContent = 'Conferindo…'; const r = await grade(pr, bolso.read(pr.arquivo) || '', t => { if (t) fix.textContent = t; }); if (!fix.isConnected) return;
    out.hidden = !r.out; out.textContent = r.out || '';
    if (r.ok) { const first = !load().feitas[nd.id], pts = first ? 25 : 5, before = streak(load()), p = change(p => { p.feitas[nd.id] = (p.feitas[nd.id] || 0) + 1; p.dias[day()] = (p.dias[day()] || 0) + pts; }); view = 'end'; return party('Projeto aprovado', nd.u.tk ? 'As peças estão no lugar. Abra no modo Linux para ver a janela.' : 'Passou em todos os testes. O arquivo é seu: mude e invente à vontade.', pts, streak(p), before); }
    if (!r.empty) tries++;
    foot.className = 'foot no'; foot.replaceChildren(h('div', { className: 'in' }, h('div', { className: 'msg', role: 'status' }, h('h3', { textContent: 'Ainda falta algo' }), h('p', { textContent: r.msg })), h('button', { className: 'big', textContent: 'Voltar ao editor', onclick: open.onclick }), tries >= 2 && h('button', { className: 'ghost', style: 'color:#fff', textContent: 'Ver uma solução', onclick: () => { box.append(h('p', { textContent: 'Uma solução possível:' }), paint(pr.sol)); base(); box.parentNode.scrollTop = 1e6; } }), h('button', { className: 'ghost', style: 'color:#fff', textContent: 'Corrigir de novo', onclick: () => { base(); fix.click(); } })));
  };
}
function shut() { view = null; root.hidden = true; root.replaceChildren(); document.getElementById('app').inert = false; badge(); }
function badge() { const b = document.getElementById('lbadge'); if (!window.bolso) return; const s = streak(load()); b.textContent = s ? plural(s, 'dia', 'dias') : ''; }
window.professor = { badge, open() { document.activeElement?.blur(); root.hidden = false; document.getElementById('app').inert = true; const p = load(); p.atual ? lesson(null, p.atual) : home(); }, home };
document.addEventListener('keydown', e => { if (root.hidden || document.querySelector('dialog[open]') || e.target.closest?.('.CodeMirror')) return; if (e.key === 'Escape') view === 'home' ? shut() : home(); const n = +e.key; if (n && view === 'lesson') root.querySelectorAll('.card .opts > .opt:not(:disabled), .card .chips > .opt:not(:disabled)')[n - 1]?.click(); });
}
