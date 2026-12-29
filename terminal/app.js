'use strict';
{
const $ = i => document.getElementById(i), KEY = 'terminal-bolso';
const el = (tag, props, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };

/* ---------- arquivos: caminho -> {x: texto, t: hora, d: apagado}; pasta vazia = caminho com "/" no fim ---------- */
const SAMPLES = {
  'ola.py': 'import random\n\nnome = input("Qual é o seu nome? ")\nprint(f"Olá, {nome}!")\n\nfrases = ["Bora programar.", "Seu celular virou um computador.", "Hoje sai código."]\nprint(random.choice(frases))\n',
  'tabuada.js': 'const n = Number(process.argv[2] || 7);\n\nfor (let i = 1; i <= 10; i++) {\n  console.log(`${n} x ${i} = ${n * i}`);\n}\n',
  'site/index.html': '<!DOCTYPE html>\n<html lang="pt-BR">\n<head>\n  <meta charset="utf-8">\n  <meta name="viewport" content="width=device-width">\n  <title>Meu site</title>\n  <link rel="stylesheet" href="estilo.css">\n</head>\n<body>\n  <h1>Meu primeiro site</h1>\n  <button id="b">Toques: 0</button>\n  <script src="site.js"></script>\n</body>\n</html>\n',
  'site/estilo.css': 'body {\n  font-family: sans-serif;\n  text-align: center;\n  padding: 40px 16px;\n  background: #ffe8a3;\n}\n\nbutton {\n  font-size: 20px;\n  padding: 12px 24px;\n}\n',
  'site/site.js': 'let toques = 0;\nconst b = document.getElementById("b");\n\nb.onclick = () => {\n  toques++;\n  b.textContent = "Toques: " + toques;\n  console.log("toque", toques);\n};\n'
};
let real = null, files = {}, ui = { tabs: ['tabuada.js', 'ola.py', 'site/index.html'], cur: 'tabuada.js', hist: [], fs: 14, th: 48 };
let cwd = '', last = 0, env = {}, saveT, sync = null;
const live = p => files[p] && !files[p].d;
const paths = () => Object.keys(files).filter(live).sort();
const isDir = d => d === '' || paths().some(p => p.startsWith(d + '/'));
const parent = p => p.replace(/\/$/, '').split('/').slice(0, -1).join('/');
const base = p => p.replace(/\/$/, '').split('/').pop();
const under = d => paths().filter(p => !d || p.startsWith(d + '/'));
const norm = p => { const o = /^[/~]/.test(p) ? [] : cwd.split('/').filter(Boolean); for (const s of p.replace(/^~/, '').split('/')) if (s === '..') o.pop(); else if (s && s !== '.') o.push(s); return o.join('/'); };
function entries(d) { const m = new Map(); for (const p of under(d)) { const r = p.slice(d ? d.length + 1 : 0); if (!r) continue; const [n, ...q] = r.split('/'); if (n) m.set(n, m.get(n) || q.length > 0); } return [...m].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])); }

function touchSave() { clearTimeout(saveT); saveT = setTimeout(flush, 250); }
function flush() { clearTimeout(saveT); try { localStorage.setItem(KEY + (real ? '-linux' : ''), JSON.stringify(real ? { ui } : { files, ui })); if (!sync) $('s3').textContent = 'Salvo no aparelho'; } catch { $('s3').textContent = 'Não foi possível salvar'; } }
function put(p, x) {
  if (live(p) && files[p].x === x) return;
  const fresh = !live(p);
  files[p] = { x, t: Date.now() }; sync?.mark(p); touchSave();
  if (docs[p] && docs[p].getValue() !== x) docs[p].setValue(x);
  if (fresh) tree();
}
function del(p) {
  const up = parent(p);
  files[p] = { x: '', t: Date.now(), d: 1 }; sync?.mark(p); touchSave();
  if (up && !isDir(up)) put(up + '/', '');
  close(p); tree();
}
function mkParents(p) { const u = parent(p); if (live(u)) throw u + ': é um arquivo, não uma pasta'; }

/* ---------- editor ---------- */
const docs = {}, MODES = { js: 'javascript', json: { name: 'javascript', json: true }, py: 'python', html: 'htmlmixed', css: 'css', sh: 'shell', md: 'markdown', svg: 'xml', xml: 'xml' };
const LANG = { js: 'JavaScript', json: 'JSON', py: 'Python', html: 'HTML', css: 'CSS', sh: 'Shell', md: 'Markdown' };
const ext = p => p.split('.').pop().toLowerCase();
const cm = CodeMirror($('cm'), { lineNumbers: true, lineWrapping: true, autoCloseBrackets: true, matchBrackets: true, styleActiveLine: true, indentUnit: 2, inputStyle: 'contenteditable', spellcheck: false, autocorrect: false, autocapitalize: false,
  extraKeys: { Tab: c => c.somethingSelected() ? c.indentSelection('add') : c.execCommand('insertSoftTab'), 'Shift-Tab': 'indentLess', 'Ctrl-/': 'toggleComment', 'Cmd-/': 'toggleComment', 'Ctrl-S': flush, 'Cmd-S': flush, 'Ctrl-Enter': () => runCur(), 'Cmd-Enter': () => runCur() } });
cm.on('change', () => { if (ui.cur && live(ui.cur)) { const v = cm.getValue(); if (files[ui.cur].x !== v) { files[ui.cur] = { x: v, t: Date.now() }; sync?.mark(ui.cur); $('s3').textContent = 'Salvando…'; touchSave(); } } });
cm.on('cursorActivity', status);
function status() { const c = cm.getCursor(); $('s1').textContent = ui.cur || 'Terminal de bolso'; $('s2').textContent = ui.cur ? `${LANG[ext(ui.cur)] || 'Texto'}  ${c.line + 1}:${c.ch + 1}` : ''; }
function open(p) {
  if (!ui.tabs.includes(p)) ui.tabs.push(p);
  ui.cur = p; $('view').hidden = true; if (real?.rfb) real.rfb.disconnect(); $('view').replaceChildren(); $('scr').classList.remove('on'); $('ed').hidden = false;
  if (!docs[p]) docs[p] = CodeMirror.Doc(files[p].x, MODES[ext(p)] || null);
  cm.swapDoc(docs[p]); cm.setOption('indentUnit', ext(p) === 'py' ? 4 : 2);
  $('empty').hidden = true; bars(); touchSave(); requestAnimationFrame(() => cm.refresh());
}
function close(p) {
  const i = ui.tabs.indexOf(p); delete docs[p]; if (i < 0) return;
  ui.tabs.splice(i, 1);
  if (ui.cur === p) { ui.cur = null; const n = ui.tabs[Math.min(i, ui.tabs.length - 1)]; if (n) return open(n); cm.swapDoc(CodeMirror.Doc('')); $('empty').hidden = false; }
  bars(); touchSave();
}
function bars() {
  $('tabs').replaceChildren(...ui.tabs.map(p => el('div', { className: 'tab' + (p === ui.cur ? ' on' : '') }, el('button', { textContent: base(p), title: p, onclick: () => open(p) }), el('button', { textContent: '×', ariaLabel: 'Fechar ' + base(p), onclick: () => close(p) }))));
  $('tabs').querySelector('.on')?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  tree(); status(); runBtn();
}
const shut = new Set();
function tree() {
  const rows = [];
  const walk = (d, k) => { for (const [n, dir] of entries(d)) {
    if (n === '.professor.json') continue;
    const p = d ? d + '/' + n : n, b = el('button', { textContent: n, className: dir ? 'dir' + (shut.has(p) ? ' shut' : '') : '', onclick: () => { if (dir) { shut.has(p) ? shut.delete(p) : shut.add(p); tree(); } else { open(p); nav(false); } } });
    b.style.paddingLeft = 16 + k * 16 + 'px';
    rows.push(el('div', { className: 'row' + (p === ui.cur ? ' on' : '') }, b, el('button', { textContent: '⋯', ariaLabel: 'Opções de ' + n, onclick: () => fileMenu(p, dir) })));
    if (dir && !shut.has(p)) walk(p, k + 1);
  } };
  walk('', 0); window.professor?.badge(); $('tree').replaceChildren(...rows);
}

/* ---------- janelas ---------- */
function ask(text, { value, buttons = [['OK', true]] } = {}) {
  return new Promise(res => {
    const d = $('dlg'), f = $('dv'); let r = null;
    $('dt').textContent = text; f.hidden = value === undefined; f.value = value ?? '';
    $('db').replaceChildren(...buttons.map(([t, v], i) => el('button', { textContent: t, type: 'submit', className: i || buttons.length > 2 ? '' : 'pri', onclick: () => { r = v === true && value !== undefined ? f.value.trim() : v; } })), el('button', { textContent: 'Cancelar', type: 'button', onclick: () => d.close() }));
    d.onclose = () => res(r || null); d.showModal();
    if (!f.hidden) { f.focus(); const i = f.value.lastIndexOf('/') + 1, j = f.value.lastIndexOf('.'); f.setSelectionRange(i, j > i ? j : f.value.length); }
  });
}
async function fresh(dir = '') {
  const n = await ask('Nome do arquivo, com extensão (.py, .js, .html)', { value: dir ? dir + '/' : '' }); if (!n) return;
  const p = norm('/' + n); if (!p || n.endsWith('/')) return;
  if (isDir(p)) return void ask(`"${p}" já é uma pasta.`);
  try { mkParents(p); } catch (e) { return void ask(e); }
  if (!live(p)) put(p, ''); open(p); nav(false); cm.focus();
}
async function newDir() { const n = await ask('Nome da pasta', { value: '' }); const p = n && norm('/' + n); if (!p) return; if (live(p) || isDir(p)) return void ask(`"${p}" já existe.`); put(p + '/', ''); }
function move(a, b) {
  if (a === b || (b + '/').startsWith(a + '/')) throw 'não dá para mover para dentro de si mesmo';
  mkParents(b);
  if (live(a)) { const x = files[a].x, was = ui.tabs.includes(a); del(a); put(b, x); if (was) open(b); }
  else for (const p of under(a)) { const x = files[p].x; del(p); put(b + p.slice(a.length), x); }
}
async function fileMenu(p, dir) {
  const a = await ask(p, { buttons: [...(dir ? [['Novo arquivo aqui', 'new']] : [['Rodar', 'run']]), ['Renomear ou mover', 'mv'], ['Baixar', 'dl'], ['Apagar', 'rm']] });
  if (a === 'new') fresh(p);
  if (a === 'run') { open(p); nav(false); runCur(); }
  if (a === 'dl') download(p).catch(e => ask(String(e.message || e)));
  if (a === 'mv') { const n = await ask('Novo nome', { value: p }), q = n && norm('/' + n); if (q && q !== p) { if (live(q) || isDir(q)) return void ask(`"${q}" já existe.`); try { move(p, q); } catch (e) { ask(String(e)); } } }
  if (a === 'rm' && await ask(`Apagar "${p}"? Não dá para desfazer.`, { buttons: [['Apagar', 'y']] })) { (dir ? under(p) : [p]).forEach(del); if (dir && live(p + '/')) del(p + '/'); if (!isDir(cwd)) cwd = ''; prompt$(); }
}
const nav = on => { document.body.classList.toggle('nav', on); $('shade').hidden = !on; };

/* ---------- baixar e importar ---------- */
function zip(list) {
  const enc = new TextEncoder(), T = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const parts = [], dir = []; let off = 0;
  for (const [name, text] of list) {
    const n = enc.encode(name), b = enc.encode(text); let c = -1; for (const x of b) c = T[(c ^ x) & 255] ^ (c >>> 8); c = (c ^ -1) >>> 0;
    const head = (sig, size, central) => { const v = new DataView(new ArrayBuffer(size)); v.setUint32(0, sig, true); let o = 4; if (central) { v.setUint16(o, 20, true); o += 2; } [20, 0x800, 0, 0, 33].forEach(x => { v.setUint16(o, x, true); o += 2; }); [c, b.length, b.length].forEach(x => { v.setUint32(o, x, true); o += 4; }); v.setUint16(o, n.length, true); if (central) v.setUint32(42, off, true); return v.buffer; };
    parts.push(head(0x04034b50, 30), n, b); dir.push(head(0x02014b50, 46, true), n); off += 30 + n.length + b.length;
  }
  const size = dir.reduce((s, x) => s + x.byteLength, 0), e = new DataView(new ArrayBuffer(22));
  e.setUint32(0, 0x06054b50, true); e.setUint16(8, list.length, true); e.setUint16(10, list.length, true); e.setUint32(12, size, true); e.setUint32(16, off, true);
  return new Blob([...parts, ...dir, e.buffer], { type: 'application/zip' });
}
async function download(p) {
  const file = live(p), data = file ? new Blob([files[p].x], { type: 'text/plain' }) : zip(under(p).filter(q => !q.endsWith('/')).map(q => [q, files[q].x]));
  const filename = file ? base(p) : (base(p) || 'projeto') + '.zip';
  if (window.hospedeiro?.use) { const d = await hospedeiro.use('downloads'); if (!d) throw Error('Baixar arquivos não está disponível aqui.'); await d.save({ filename, data }); }
  else { const a = el('a', { href: URL.createObjectURL(data), download: filename }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5e3); }
  return filename;
}
$('pick').onchange = async e => {
  const bad = []; let one;
  for (const f of [...e.target.files]) { try { if (f.size > 8e5) throw 0; const x = new TextDecoder('utf-8', { fatal: true }).decode(await f.arrayBuffer()); if (x.includes('\0')) throw 0; const p = norm(f.name); if (isDir(p)) throw 0; if (live(p) && !await ask(`Substituir "${p}"?`, { buttons: [['Substituir', 'y']] })) continue; put(p, x); one = p; } catch { bad.push(f.name); } }
  e.target.value = ''; if (one) { open(one); nav(false); }
  if (bad.length) ask('Só entram arquivos de texto de até 800 KB. Ficou de fora: ' + bad.join(', '));
};

/* ---------- saída do terminal ---------- */
const ANSI = { 30: '#777', 31: '#f48771', 32: '#89d185', 33: '#e5c07b', 34: '#6cb6ff', 35: '#d38bd8', 36: '#4ec9b0', 37: '#eee', 90: '#a0a0a0' };
const red = s => `\x1b[31m${s}\x1b[0m`, dirc = s => `\x1b[34m${s}\x1b[0m`;
let color = '', bold = false, size = 0;
let queue = '', drawT = 0;
function print(s) { queue += s; if (queue.length > 20000) queue = queue.slice(-20000); drawT ||= setTimeout(draw, 40); }
function wipe() { queue = ''; $('out').replaceChildren(); if (real) real.term.clear(); }
function draw() {
  clearTimeout(drawT); drawT = 0; const s = queue; queue = ''; if (!s) return;
  const t = $('term'), stick = t.scrollHeight - t.scrollTop - t.clientHeight < 60, f = document.createDocumentFragment();
  s.replace(/\r\n/g, '\n').split(/(\x1b\[[\d;]*[A-Za-z])/).forEach(p => {
    const m = /^\x1b\[([\d;]*)([A-Za-z])$/.exec(p);
    if (m) { if (m[2] === 'm') for (const c of (m[1] || '0').split(';').map(Number)) { if (!c) { color = ''; bold = false; } else if (c === 1) bold = true; else if (c === 39) color = ''; else color = ANSI[c] || ANSI[c - 60] || color; } }
    else if (p) { const e = el('span', { textContent: p }); if (color) e.style.color = color; if (bold) e.style.fontWeight = 700; f.append(e); }
  });
  if (!$('out').firstChild) size = 0;
  $('out').append(f); size += s.length;
  while ($('out').childNodes.length > 1500 || size > 60000 && $('out').childNodes.length > 1) { size -= $('out').firstChild.textContent.length; $('out').firstChild.remove(); }
  if (stick) t.scrollTop = t.scrollHeight;
}
const where = () => '~' + (cwd && '/' + cwd);
let running = null, reader = null, repl = false;
function prompt$() { $('ps').textContent = reader ? reader.label : running ? '' : where() + ' $ '; $('in').readOnly = !!running && !reader; }
function readLine(label = '') { draw(); return new Promise(res => { reader = { label, res }; prompt$(); $('term').scrollTop = 1e9; if (document.activeElement !== $('in')) $('in').focus(); }); }
function runBtn() { const b = $('run'); b.className = running ? 'stop' : ''; b.textContent = running ? 'Parar' : /\.html?$/.test(ui.cur || '') ? 'Ver' : 'Rodar'; }

/* ---------- execução de JS em um Worker, sem eval ---------- */
function jsWorker(job) {
  const C = 'color', files = job.files, changes = {}, mods = self.__mods;
  let skip = job.skip, buf = '', lastF = 0, sent = 0, born = Date.now(), timers = new Set(), ended = false, tick;
  const flush = () => { clearTimeout(tick); tick = 0; if (buf) { sent += buf.length; postMessage({ o: buf }); buf = ''; while (sent > 2e5 && (sent - 2e5) / 100 > Date.now() - born); } lastF = Date.now(); };
  const RealST = self.setTimeout.bind(self);
  const emit = s => { if (skip > 0) { const k = Math.min(skip, s.length); skip -= k; s = s.slice(k); } if (!s) return; buf += s; if (buf.length > 8000 || Date.now() - lastF > 40) flush(); else tick ||= RealST(flush, 40); };
  const show = (v, d = 0, seen = []) => {
    if (typeof v === 'string') return d ? JSON.stringify(v) : v;
    if (typeof v === 'function') return `[Function ${v.name || 'anônima'}]`; if (typeof v === 'bigint') return v + 'n';
    if (v === null || typeof v !== 'object') return String(v);
    if (v instanceof Error) return v.stack?.includes(v.message) ? v.stack : `${v.name}: ${v.message}\n${v.stack || ''}`;
    if (v instanceof Date) return v.toISOString(); if (v instanceof RegExp) return String(v); if (v instanceof Promise) return 'Promise {}';
    if (seen.includes(v)) return '[Circular]'; if (d > 3) return Array.isArray(v) ? '[…]' : '{…}';
    const s2 = [...seen, v], sub = x => show(x, d + 1, s2); let a, o = '{', c = '}', pre = '';
    if (Array.isArray(v) || ArrayBuffer.isView(v)) { a = Array.from(v).slice(0, 100).map(sub); if (v.length > 100) a.push(`… mais ${v.length - 100}`); o = '['; c = ']'; }
    else if (v instanceof Map) { pre = `Map(${v.size}) `; a = [...v].map(([k, x]) => sub(k) + ' => ' + sub(x)); }
    else if (v instanceof Set) { pre = `Set(${v.size}) `; a = [...v].map(sub); }
    else { const n = v.constructor?.name; if (n && n !== 'Object') pre = n + ' '; a = Object.keys(v).map(k => (/^[\w$]+$/.test(k) ? k : JSON.stringify(k)) + ': ' + sub(v[k])); }
    const one = a.join(', '); return pre + (a.length ? one.length > 60 ? `${o}\n${'  '.repeat(d + 1)}${a.join(',\n' + '  '.repeat(d + 1))}\n${'  '.repeat(d)}${c}` : o === '[' ? `[ ${one} ]` : `{ ${one} }` : o + c);
  };
  const fmt = a => { a = [...a]; if (typeof a[0] === 'string') a[0] = a[0].replace(/%[sdifoO]/g, m => a.length > 1 ? show(a.splice(1, 1)[0]) : m); return a.map(x => show(x)).join(' ') + '\n'; };
  const err = (...a) => emit('\x1b[31m' + fmt(a) + '\x1b[0m'), log = (...a) => emit(fmt(a)), T = {};
  self.console = { log, info: log, debug: log, dir: log, table: log, group: log, groupEnd() {}, error: err, trace: err, warn: (...a) => emit('\x1b[33m' + fmt(a) + '\x1b[0m'), time: (n = 'default') => { T[n] = performance.now(); }, timeEnd: (n = 'default') => log(`${n}: ${(performance.now() - T[n]).toFixed(2)} ms`), assert: (c, ...a) => { if (!c) err('Assertion failed', ...a); } };
  let seed = job.seed; Math.random = () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const NEED = { need: 1 }, EXIT = { exit: 1 };
  const finish = m => { if (ended) return; ended = true; flush(); postMessage(m.need ? m : { ...m, changes }); };
  self.prompt = self.input = (q = '') => { emit(String(q)); if (job.inputs.length) return job.inputs.shift(); if (job.eof) return null; finish({ need: 1 }); throw NEED; };
  const abs = p => { const o = /^[/~]/.test(p) ? [] : job.cwd.split('/').filter(Boolean); for (const s of String(p).replace(/^~/, '').split('/')) if (s === '..') o.pop(); else if (s && s !== '.') o.push(s); return o.join('/'); };
  const fsErr = p => Object.assign(Error(`ENOENT: arquivo ou pasta não existe, '${p}'`), { code: 'ENOENT' });
  const set = (p, x) => { p = abs(p); files[p] = changes[p] = String(x); };
  const fs = { readFileSync: p => { const x = files[abs(p)]; if (x === undefined) throw fsErr(p); return x; }, writeFileSync: set, appendFileSync: (p, x) => set(p, (files[abs(p)] || '') + x), existsSync: p => { p = abs(p); return !p || p in files || Object.keys(files).some(f => f.startsWith(p + '/')); }, unlinkSync: p => { p = abs(p); if (!(p in files)) throw fsErr(p); delete files[p]; changes[p] = null; }, mkdirSync: p => { set(p + '/', ''); p = abs(p); delete files[p]; delete changes[p]; files[p + '/'] = changes[p + '/'] = ''; }, readdirSync: (p = '.') => { p = abs(p); return [...new Set(Object.keys(files).filter(f => !p || f.startsWith(p + '/')).map(f => f.slice(p ? p.length + 1 : 0).split('/')[0]).filter(Boolean))]; } };
  fs.promises = {}; for (const k of Object.keys(fs)) if (k.endsWith('Sync')) { const f = fs[k], n = k.slice(0, -4); fs.promises[n] = async (...a) => f(...a); fs[n] = (...a) => { const cb = a.pop(); fs.promises[n](...a).then(r => cb(null, r), cb); }; }
  const path = { sep: '/', join: (...a) => { const s = a.join('/'), o = []; for (const x of s.split('/')) if (x === '..' && o.length && o.at(-1) !== '..') o.pop(); else if (x && x !== '.') o.push(x); return (s[0] === '/' ? '/' : '') + o.join('/') || '.'; }, resolve: (...a) => '/' + abs(a.reduce((x, y) => y[0] === '/' ? y : x + '/' + y, '.')), basename: (p, e = '') => { const b = p.split('/').pop(); return e && b.endsWith(e) ? b.slice(0, -e.length) : b; }, dirname: p => p.split('/').slice(0, -1).join('/') || (p[0] === '/' ? '/' : '.'), extname: p => (/[^/](\.[^./]*)$/.exec(p) || ['', ''])[1] };
  const readline = { createInterface: () => ({ question: (q, o, cb = o) => { const v = prompt(q); Promise.resolve().then(() => cb(v)).catch(fail); }, close() {}, on() { return this; } }) };
  readline.promises = { createInterface: () => ({ question: async q => prompt(q), close() {} }) };
  self.process = { argv: ['node', '/' + job.main, ...job.args], env: job.env, platform: 'navegador', cwd: () => '/' + job.cwd, exit: (c = 0) => { finish({ code: c }); throw EXIT; }, stdout: { write: s => (emit(String(s)), true) }, stderr: { write: s => (emit('\x1b[31m' + s + '\x1b[0m'), true) }, stdin: {}, on() {}, nextTick: (f, ...a) => queueMicrotask(() => f(...a)), hrtime: { bigint: () => BigInt(Math.round(performance.now() * 1e6)) }, uptime: () => performance.now() / 1000 };
  self.global = self;
  const builtin = { fs, path, readline, 'fs/promises': fs.promises, 'readline/promises': readline.promises, process: self.process }, cache = {};
  const load = p => { if (cache[p]) return cache[p].exports; const m = cache[p] = { exports: {} }; if (p.endsWith('.json')) return m.exports = JSON.parse(files[p]); mods[p](m.exports, req(p), m, '/' + p, '/' + p.split('/').slice(0, -1).join('/')); return m.exports; };
  const req = from => n => { n = n.replace(/^node:/, ''); if (builtin[n]) return builtin[n]; if (!/^[./]/.test(n)) throw Error(`Módulo '${n}' não existe aqui: pacotes do npm não funcionam neste terminal.`); const b = path.join(n[0] === '/' ? '' : from.split('/').slice(0, -1).join('/'), n).replace(/^\//, ''); for (const c of [b, b + '.js', b + '.json', b + '/index.js']) if (c in files && (mods[c] || c.endsWith('.json'))) return load(c); throw Error(`Não encontrei o módulo '${n}'`); };
  function fail(e) { if (e === NEED || e === EXIT) return; if (ended) return; emit('\x1b[31m' + show(e) + '\n\x1b[0m'); finish({ code: 1 }); }
  const idle = () => { if (mainDone && !timers.size) RealST(() => { if (!timers.size) finish({ code: 0 }); }, 0); };
  let mainDone = false;
  const wrap = (reg, clr, once) => { const R = self[reg].bind(self), X = self[clr].bind(self); self[reg] = (f, ms, ...a) => { const id = R(() => { try { const r = f(...a); r?.catch?.(fail); } catch (e) { fail(e); } if (once) { timers.delete(id); idle(); } }, ms); timers.add(id); return id; }; self[clr] = id => { X(id); timers.delete(id); idle(); }; };
  wrap('setTimeout', 'clearTimeout', true); wrap('setInterval', 'clearInterval', false);
  if (self.fetch) { const F = self.fetch.bind(self); self.fetch = async (...a) => { const k = {}; timers.add(k); try { return await F(...a); } finally { RealST(() => { timers.delete(k); idle(); }, 50); } }; }
  self.addEventListener('unhandledrejection', e => { e.preventDefault(); fail(e.reason); });
  const mm = { exports: {} };
  self.__main(mm.exports, req(job.main), mm, '/' + job.main, '/' + job.main.split('/').slice(0, -1).join('/')).then(() => { mainDone = true; idle(); }, fail);
}
function buildJs(job) {
  const src = job.code ?? files[job.main].x, map = []; let text = 'self.__mods={};\n', line = 2; const seen = new Set([job.main]);
  const add = (name, head, code, tail) => { text += head + '\n'; line++; const n = code.split('\n').length; map.push([line, line + n, name]); text += code + '\n' + tail + '\n'; line += n + 1; };
  const deps = (from, code) => { for (const m of code.matchAll(/require\(\s*['"]([./][^'"]*)['"]\s*\)/g)) { const b = norm('/' + parent(from) + '/' + m[1]); for (const c of [b, b + '.js', b + '/index.js']) if (live(c) && !seen.has(c) && /\.js$/.test(c)) { seen.add(c); add(c, `self.__mods[${JSON.stringify(c)}]=function(exports,require,module,__filename,__dirname){`, files[c].x, '};'); deps(c, files[c].x); } } };
  deps(job.main, src);
  add(job.main, 'self.__main=async function(exports,require,module,__filename,__dirname){', src, '};');
  text += `(${jsWorker})(${JSON.stringify(job).replace(/\u2028|\u2029/g, ' ')});`;
  const loc = n => { const m = map.find(([a, b]) => n >= a && n < b); return m && `${m[2]}:${n - m[0] + 1}`; };
  const fix = s => s.split('\n').filter(l => { const m = /blob:[^\s)]*?:(\d+):\d+/.exec(l); return !m || loc(+m[1]); }).join('\n').replace(/blob:[^\s)]*?:(\d+):(\d+)/g, (_, n, c) => loc(+n) + ':' + c).replace(/self\.__main/g, 'main');
  return { text, loc, fix };
}

/* ---------- Python (Pyodide) em um Worker ---------- */
const PYCDN = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
const PY = `
import os
os.environ['MPLBACKEND'] = 'AGG'
import warnings
warnings.filterwarnings('ignore', message='.*non-interactive.*')
import sys, io, js, json, builtins, random, time, traceback, runpy, code
R = '/projeto'
class Need(BaseException): pass
class W(io.TextIOBase):
    def __init__(self, e): self.e = e
    def writable(self): return True
    def write(self, s):
        s = str(s)
        if s: js.emit('\\x1b[31m' + s + '\\x1b[0m' if self.e else s)
        return len(s)
    def flush(self): js.flushOut()
class In(io.TextIOBase):
    q = []; eof = True
    def readable(self): return True
    def readline(self, n=-1):
        if self.q: return self.q.pop(0) + '\\n'
        if self.eof: return ''
        raise Need()
    def read(self, n=-1): return ''.join(iter(self.readline, ''))
calado = False
def _input(p=''):
    if not calado: sys.stdout.write(str(p))
    s = sys.stdin.readline()
    if not s: raise EOFError('sem entrada para ler')
    return s[:-1]
builtins.input = _input
_sleep = time.sleep
def sleep(n):
    if js.skipping(): return
    js.flushOut(); _sleep(n)
time.sleep = sleep
sys.stdout, sys.stderr, sys.stdin = W(0), W(1), In()
def reset(cwd):
    for k, m in list(sys.modules.items()):
        if (getattr(m, '__file__', None) or '').startswith(R): del sys.modules[k]
    os.chdir(R + ('/' + cwd if cwd else ''))
def run(j):
    global calado
    j = json.loads(j); calado = j.get('calado', False); reset(j['cwd']); sys.stdout, sys.stderr, sys.stdin = W(0), W(1), In()
    sys.stdin.q = j['inputs']; sys.stdin.eof = j['eof']; random.seed(j['seed']); keep = sys.path[:]
    try:
        if j.get('code') is not None:
            sys.argv = ['-c'] + j['args']; sys.path.insert(0, os.getcwd())
            exec(compile(j['code'], '<comando>', 'exec'), {'__name__': '__main__'})
        else:
            f = R + '/' + j['main']; sys.argv = [f] + j['args']; sys.path.insert(0, os.path.dirname(f))
            runpy.run_path(f, run_name='__main__')
        figs(); return 0
    except Need: return -1
    except SystemExit as e:
        if e.code is None or isinstance(e.code, int): return e.code or 0
        sys.stderr.write(str(e.code) + '\\n'); return 1
    except BaseException as e:
        tb = e.__traceback__
        while tb and not (tb.tb_frame.f_code.co_filename.startswith(R) or tb.tb_frame.f_code.co_filename == '<comando>'): tb = tb.tb_next
        sys.stderr.write(''.join(traceback.format_exception(type(e), e, tb)).replace(R + '/', '')); return 1
    finally: sys.path[:] = keep
def figs():
    plt = sys.modules.get('matplotlib.pyplot')
    if not plt: return
    import base64
    for n in plt.get_fignums():
        b = io.BytesIO(); plt.figure(n).savefig(b, format='png', dpi=110); js.figure(base64.b64encode(b.getvalue()).decode())
    plt.close('all')
async def baixar(n):
    import micropip
    try: await micropip.install(n); return ''
    except Exception as e: return str(e) or type(e).__name__
con = None
def start(cwd):
    global con
    reset(cwd); con = code.InteractiveConsole({'__name__': '__console__'})
    if '' not in sys.path: sys.path.insert(0, '')
def push(line):
    try:
        more = con.push(line); figs(); return 1 if more else 0
    except SystemExit: return 2
    except Need: sys.stderr.write('input() só funciona em arquivos, não no modo interativo\\n'); con.resetbuffer(); return 0
`;
const pyWorker = `(${function (PY, bases, zip) {
  let py, skip = 0, buf = '', lastF = 0, sent = 0, born = 0, snap = {}, bytes = 0, have = new Set(); const F = self.fetch.bind(self), R = '/projeto';
  self.skipping = () => skip > 0;
  /* laço que imprime sem parar: segura o ritmo para a tela acompanhar */
  self.flushOut = () => { if (buf) { sent += buf.length; postMessage({ o: buf }); buf = ''; while (sent > 2e5 && (sent - 2e5) / 100 > Date.now() - born); } lastF = Date.now(); };
  self.emit = s => { if (skip > 0) { const k = Math.min(skip, s.length); skip -= k; s = s.slice(k); } if (!s) return; buf += s; if (buf.length > 8000 || Date.now() - lastF > 40) flushOut(); };
  /* onde o zip da biblioteca padrão não é servido, monta um a partir de stdlib.json */
  const get = async (u, o) => { const std = /python_stdlib\.zip$/.test(String(u?.url || u)); let r, e; try { r = await F(u, o); } catch (x) { e = x; } if (std && !r?.ok) { const j = await F(String(u?.url || u).replace('python_stdlib.zip', 'stdlib.json')); if (j.ok) return new Response(zip(await j.json())); } if (e) throw e; return r; };
  const counted = async (u, o) => { const r = await get(u, o); if (!r.ok || !r.body) return r; const rd = r.body.getReader(); return new Response(new ReadableStream({ async pull(c) { const { done, value } = await rd.read(); if (done) return c.close(); bytes += value.length; postMessage({ p: bytes }); c.enqueue(value); } }), { status: r.status, headers: r.headers }); };
  const boot = (async () => { let e; self.fetch = counted; for (const b of bases) try { importScripts(b + 'pyodide.js'); py = await loadPyodide({ indexURL: b }); break; } catch (x) { e = x; } self.fetch = F; if (!py) throw e; py.FS.mkdirTree(R); py.runPython(PY); postMessage({ ready: 1 }); })();
  self.figure = b => postMessage({ img: b });
  const libs = async (names, src) => {
    self.fetch = counted; const note = { messageCallback() {}, errorCallback() {} };
    try {
      if (src) await py.loadPackagesFromImports(src, note);
      const miss = names.filter(n => !have.has(n)); if (!miss.length) return;
      await py.loadPackage('micropip', note); const get = py.globals.get('baixar');
      for (const n of miss) { const e = await get(n); if (e) throw Error(e); have.add(n); }
    } finally { self.fetch = F; }
  };
  const scan = () => { const o = {}, dec = new TextDecoder('utf-8', { fatal: true }); const walk = d => { const k = py.FS.readdir(d).filter(n => n !== '.' && n !== '..' && n !== '__pycache__'); if (!k.length && d !== R) o[d.slice(R.length + 1) + '/'] = ''; for (const n of k) { const p = d + '/' + n, s = py.FS.stat(p); if (py.FS.isDir(s.mode)) walk(p); else try { if (s.size > 8e5) throw 0; o[p.slice(R.length + 1)] = dec.decode(py.FS.readFile(p)); } catch { emit('\x1b[33mAviso: ' + n + ' não foi guardado (só texto de até 800 KB)\x1b[0m\n'); } } }; walk(R); return o; };
  const load = files => { py.FS.chdir('/'); const wipe = d => { for (const n of py.FS.readdir(d)) if (n !== '.' && n !== '..') { const p = d + '/' + n; if (py.FS.isDir(py.FS.stat(p).mode)) { wipe(p); py.FS.rmdir(p); } else py.FS.unlink(p); } }; wipe(R); for (const [p, x] of Object.entries(files)) { const f = R + '/' + p; if (p.endsWith('/')) { py.FS.mkdirTree(f.slice(0, -1)); continue; } py.FS.mkdirTree(f.slice(0, f.lastIndexOf('/'))); py.FS.writeFile(f, x); } snap = scan(); };
  const diff = () => { const now = scan(), c = {}; for (const p in now) if (now[p] !== snap[p]) c[p] = now[p]; for (const p in snap) if (!(p in now)) c[p] = null; snap = now; return c; };
  onmessage = async ({ data: j }) => {
    try { await boot; } catch (e) { return postMessage({ fatal: String(e && e.message || e) }); }
    try {
      if (j.push !== undefined) { const r = py.globals.get('push')(j.push), changes = diff(); flushOut(); return postMessage({ more: r, changes }); }
      if (j.pip) { bytes = 0; await libs(j.pip); return postMessage({ code: 0 }); }
      bytes = 0; if (j.libs) try { await libs(j.pips, Object.entries(j.files).filter(([p]) => p.endsWith('.py')).map(([, x]) => x).join('\n') + '\n' + (j.code || '')); } catch (e) { if (!j.skip) postMessage({ o: '\x1b[33mAviso: nem todas as bibliotecas carregaram: ' + String(e.message || e).trim().split('\n').pop() + '\x1b[0m\n' }); }
      skip = j.skip || 0; sent = 0; born = Date.now(); load(j.files);
      if (j.repl) { py.globals.get('start')(j.cwd); return postMessage({ more: 0, changes: {} }); }
      const { files, ...rest } = j, code = py.globals.get('run')(JSON.stringify(rest));
      if (code === -1) { flushOut(); return postMessage({ need: 1 }); }
      const changes = diff(); flushOut(); postMessage({ code, changes });
    } catch (e) { flushOut(); postMessage({ fatal: String(e && e.message || e) }); }
  };
}})(${JSON.stringify(PY)},BASES,${zip})`;
let pyw = null;
function spawn(text) { const u = URL.createObjectURL(new Blob([text], { type: 'text/javascript' })), w = new Worker(u); setTimeout(() => URL.revokeObjectURL(u), 1e4); return w; }
function apply(changes = {}) { for (const [p, x] of Object.entries(changes)) if (x === null) { if (live(p)) del(p); } else put(p, x); }
/* conversa com um worker até ele responder; "parar" encerra o worker */
function talk(w, msg, out, fix = s => s, loc) {
  return new Promise(res => {
    const end = r => { running && (running.kill = null); $('prog').textContent = ''; res(r); };
    running.kill = () => { w.terminate(); if (w === pyw) pyw = null; end({ killed: 1 }); };
    w.onmessage = ({ data: d }) => { if (d.o) out(fix(d.o)); else if (d.img) image(d.img); else if (d.p) $('prog').textContent = `Baixando: ${(d.p / 1048576).toFixed(1)} MB`; else if (d.ready) $('prog').textContent = ''; else end(d); };
    w.onerror = e => { e.preventDefault(); if (w === pyw) pyw = null; const l = loc?.(e.lineno); w.terminate(); end({ fatal: (e.message || 'Não foi possível iniciar o programa').replace(/^Uncaught /, '') + (l ? `\n    em ${l}` : '') }); };
    if (msg) w.postMessage(msg);
  });
}
function python() { if (!pyw) { $('prog').textContent = 'Preparando Python…'; pyw = spawn(pyWorker.replace('BASES', () => JSON.stringify(window.hospedeiro ? [new URL('lib/pyodide/', location.href).href] : [PYCDN, new URL('lib/pyodide/', location.href).href]))); } return pyw; }
const snapshot = () => Object.fromEntries(paths().map(p => [p, files[p].x]));
/* input(): o programa recomeça do zero com as respostas já dadas e a saída repetida é omitida */
async function exec(kind, job, io) {
  const inputs = io.in == null ? [] : io.in.replace(/\n$/, '').split('\n').filter((l, i, a) => a.length > 1 || l), seed = Math.random() * 2 ** 31 | 0; let seen = 0;
  for (;;) {
    let raw = 0; const j = { ...job, libs: !window.hospedeiro, pips: ui.pips || [], cwd, env, seed, inputs: [...inputs], eof: io.in != null, skip: seen, files: snapshot() }; let r;
    if (kind === 'py') { const w = python(); r = await talk(w, j, s => { raw += s.length; io.out(s); }); }
    else { const b = buildJs(j), w = spawn(b.text); r = await talk(w, null, s => io.out(s), s => { raw += s.length; return b.fix(s); }, b.loc); w.terminate(); }
    seen += raw;
    if (r.killed) return 130;
    if (r.fatal) { io.out(red((kind === 'py' && !pyReady(r) ? 'Python não carregou. Confira a internet e tente de novo.\n' : '') + r.fatal + '\n')); if (kind === 'py' && pyw) { pyw.terminate(); pyw = null; } return 1; }
    if (r.need) { const l = await readLine(); if (l === null) return 130; print(l + '\n'); inputs.push(l); continue; }
    apply(r.changes); if (kind === 'py' && r.code && /^\s*(?:import|from)\s+(tkinter|customtkinter|turtle|pygame|PyQt\d|PySide\d|kivy)\b/m.test(job.code ?? files[job.main].x)) io.out('\x1b[33mProgramas com janela só abrem no modo Linux. Digite linux para ver como.\x1b[0m\n'); return r.code;
  }
}
const pyReady = r => !/fetch|import|load|network|script/i.test(r.fatal);
async function pyRepl(io) {
  let r = await talk(python(), { repl: 1, libs: !window.hospedeiro, pips: ui.pips || [], cwd, files: snapshot() }, io.out);
  if (r.fatal) { io.out(red('Python não carregou. ' + r.fatal + '\n')); pyw?.terminate(); pyw = null; return 1; }
  if (r.killed) return 130;
  io.out('Python interativo. Digite exit() para sair.\n');
  for (;;) { const label = r.more ? '... ' : '>>> ', l = await readLine(label); if (l === null) return 130; print(label + l + '\n'); if (/^\s*(exit|quit)\s*(\(\))?\s*$/.test(l)) return 0; r = await talk(python(), { push: l }, io.out); if (r.killed) return 130; if (r.fatal) { io.out(red(r.fatal + '\n')); return 1; } apply(r.changes); if (r.more === 2) return 0; }
}

function image(b) { draw(); const i = el('img', { src: 'data:image/png;base64,' + b, alt: 'Gráfico gerado pelo programa' }); i.style.cssText = 'display:block;max-width:100%;margin:6px 0'; i.onload = () => { $('term').scrollTop = 1e9; }; $('out').append(i); }
async function pip(a, io) {
  const [cmd, ...r] = a, names = r.filter(x => x[0] !== '-');
  if (cmd === 'list') return io.out((ui.pips || []).join('\n') + '\n');
  if (cmd === 'uninstall') { ui.pips = (ui.pips || []).filter(n => !names.includes(n)); touchSave(); pyw?.terminate(); pyw = null; return; }
  if (cmd !== 'install' || !names.length) throw 'use: pip install nome';
  const gui = names.find(n => GUI.test('import ' + n)); if (gui) throw gui + ' abre janelas e só funciona no modo Linux (digite linux)';
  if (window.hospedeiro) throw 'nesta versão não dá para baixar bibliotecas, só usar as que já vêm com o Python.\nUse a versão do site para numpy, pandas e outras, ou o modo Linux para todas (digite linux)';
  const d = await talk(python(), { pip: names }, io.out); if (d.killed) return 130;
  if (d.fatal) { const t = d.fatal.trim().split('\n').pop().slice(0, 200); throw `não consegui instalar: ${t}\nAqui só entram bibliotecas feitas para o navegador. No modo Linux todas funcionam (digite linux).`; }
  ui.pips = [...new Set([...(ui.pips || []), ...names])]; touchSave(); io.out('Instalado: ' + names.join(', ') + '\n');
}
const GUI = /^\s*(?:import|from)\s+(tkinter|customtkinter|turtle|pygame|PyQt\d|PySide\d|kivy|wx|pyglet|arcade|matplotlib|cv2|ttkbootstrap)\b/mi;
const LINUX = 'O modo Linux usa um Python completo: tkinter, pip sem limites, git, tudo.\nEle precisa de um computador por trás, que pode ser o próprio Android (com o Termux)\nou uma máquina gratuita do GitHub (serve também para iPhone).\nPasso a passo: github.com/admmkt/ADM, pasta terminal, arquivo LEIA-ME.md.\n';

/* ---------- prévia de HTML ---------- */
function preview(p) {
  const rel = h => norm('/' + parent(p) + '/' + h.split(/[?#]/)[0]), d = new DOMParser().parseFromString(files[p].x, 'text/html');
  const ok = h => h && !/^([a-z]+:|\/\/)/i.test(h) && live(rel(h));
  d.querySelectorAll('link[rel~=stylesheet]').forEach(l => { const h = l.getAttribute('href'); if (ok(h)) { const s = d.createElement('style'); s.textContent = files[rel(h)].x.replace(/<\/style/gi, '<\\/style'); l.replaceWith(s); } });
  d.querySelectorAll('script[src]').forEach(s => { const h = s.getAttribute('src'); if (ok(h)) { s.removeAttribute('src'); s.textContent = files[rel(h)].x.replace(/<\/script/gi, '<\\/script'); if (s.defer || s.async) d.body.append(s); } });
  d.querySelectorAll('img[src]').forEach(i => { const h = i.getAttribute('src'); if (ok(h) && ext(h) === 'svg') i.src = 'data:image/svg+xml,' + encodeURIComponent(files[rel(h)].x); });
  const s = d.createElement('script');
  s.textContent = `{const S=v=>{if(typeof v==='string')return v;if(v instanceof Error)return String(v);try{return JSON.stringify(v)??String(v)}catch{return String(v)}};for(const k of['log','info','warn','error']){const o=console[k];console[k]=(...a)=>{o(...a);parent.postMessage({term:k,t:a.map(S).join(' ')},'*')}}addEventListener('error',e=>parent.postMessage({term:'error',t:e.message},'*'));addEventListener('unhandledrejection',e=>parent.postMessage({term:'error',t:S(e.reason)},'*'))}`;
  d.head.prepend(s);
  const f = el('iframe', { title: 'Prévia de ' + p }); f.setAttribute('sandbox', 'allow-scripts allow-forms allow-modals'); f.srcdoc = '<!DOCTYPE html>' + d.documentElement.outerHTML;
  $('view').replaceChildren(f); $('view').hidden = false; $('ed').hidden = true; layout();
}
addEventListener('message', e => { const f = $('view').firstChild; if (f && e.source === f.contentWindow && e.data?.term) print((e.data.term === 'error' ? red : String)('[página] ' + String(e.data.t).slice(0, 4000)) + '\n'); });

/* ---------- shell ---------- */
function lex(s) {
  const out = []; let w = null, i = 0; const add = (c, m) => { w ||= []; const l = w.at(-1); l && l[1] === m ? l[0] += c : w.push([c, m]); }, end = () => { if (w) out.push({ w }); w = null; };
  while (i < s.length) {
    const c = s[i], two = s.slice(i, i + 2);
    if (c === '\\') { if (i + 1 < s.length) add(s[i + 1], 2); i += 2; }
    else if (c === "'") { const j = s.indexOf("'", i + 1); if (j < 0) throw 'faltou fechar a aspa \''; add(s.slice(i + 1, j), 2); i = j + 1; }
    else if (c === '"') { let t = ''; i++; add('', 1); while (i < s.length && s[i] !== '"') { if (s[i] === '\\' && /["\\$]/.test(s[i + 1] || '')) { add(t, 1); t = ''; add(s[i + 1], 2); i += 2; } else t += s[i++]; } if (i >= s.length) throw 'faltou fechar a aspa "'; add(t, 1); i++; }
    else if (/\s/.test(c)) { end(); i++; } else if (c === '#' && !w) break;
    else if (['&&', '||', '>>'].includes(two)) { end(); out.push({ op: two }); i += 2; }
    else if ('|;<>'.includes(c)) { end(); out.push({ op: c }); i++; }
    else { add(c, 0); i++; }
  }
  end(); return out;
}
const vars = s => s.replace(/\$(\?|\w+|\{\w+\})/g, (_, n) => { n = n.replace(/[{}]/g, ''); return n === '?' ? last : n === 'PWD' ? where() : n === 'HOME' ? '~' : env[n] ?? ''; });
function expand({ w }) {
  const text = w.map(([t, m]) => m === 2 ? t : vars(t)).join('');
  if (!w.some(([t, m]) => m === 0 && /[*?]/.test(t))) return [text];
  const esc = t => t.replace(/[.+^${}()|[\]\\*?]/g, '\\$&'), re = RegExp('^' + w.map(([t, m]) => m ? esc(m === 1 ? vars(t) : t) : vars(t).replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '[^/]*').replace(/\?/g, '[^/]')).join('') + '$');
  const pre = cwd ? cwd + '/' : '', all = new Set(); for (const p of under(cwd)) { const s = p.slice(pre.length).replace(/\/$/, '').split('/'); s.forEach((_, i) => all.add(s.slice(0, i + 1).join('/'))); }
  const hit = [...all].filter(p => p && re.test(p) && (text[0] === '.' || !p.startsWith('.'))).sort(); return hit.length ? hit : [text];
}
const getf = a => { const p = norm(a); if (!live(p) || !p) throw isDir(p) ? `${a}: é uma pasta` : `${a}: arquivo não encontrado`; return files[p].x; };
const lines = s => s === '' ? [] : s.replace(/\n$/, '').split('\n');
const opts = a => { const o = {}, r = []; let stop = false; for (const x of a) if (stop || !/^-[a-zA-Z]/.test(x)) { if (x === '--') stop = true; else r.push(x); } else for (const c of x.slice(1)) o[c] = 1; return [o, r]; };
const input = (a, io) => a.length ? a.map(getf).join('') : io.in ?? '';
const dest = (t, src) => { const p = norm(t); return isDir(p) ? (p ? p + '/' : '') + base(norm(src)) : p; };
const cut = (a, io, f) => { let n = 10; const r = []; for (let i = 0; i < a.length; i++) if (a[i] === '-n') n = +a[++i]; else if (/^-\d+$/.test(a[i])) n = +a[i].slice(1); else r.push(a[i]); if (!(n >= 0)) throw 'quantidade inválida'; const l = f(lines(input(r, io)), n); if (l.length) io.out(l.join('\n') + '\n'); };
const no = t => () => { throw t; };
const CMDS = {
  ajuda: [' ', 'mostra esta lista', (a, io) => { const w = 23; io.out(Object.entries(CMDS).filter(([, c]) => c[1]).map(([n, c]) => `\x1b[36m${(n + ' ' + c[0].trim()).padEnd(w)}\x1b[0m ${c[1]}`).join('\n') + '\n\nTambém valem |  >  >>  <  &&  ||  ;  *  e $VARIAVEL\n'); }],
  ls: ['[-la] [pasta]', 'lista arquivos', (a, io) => { const [o, r] = opts(a); for (const x of r.length ? r : ['.']) { const p = norm(x); if (live(p) && p) { io.out(x + '\n'); continue; } if (!isDir(p)) throw `${x}: não existe`; if (r.length > 1) io.out(x + ':\n'); const e = entries(p).filter(([n]) => o.a || n[0] !== '.'); if (!e.length) continue; io.out(o.l ? e.map(([n, d]) => { const f = files[(p ? p + '/' : '') + n]; return `${d ? 'pasta' : String(new Blob([f.x]).size).padStart(5)}  ${d ? '' : ''}${d ? dirc(n + '/') : n}`; }).join('\n') + '\n' : io.tty ? e.map(([n, d]) => d ? dirc(n + '/') : n).join('  ') + '\n' : e.map(([n]) => n).join('\n') + '\n'); } }],
  cd: ['[pasta]', 'entra na pasta', a => { const p = norm(a[0] || '~'); if (!isDir(p)) throw `${a[0]}: pasta não encontrada`; cwd = p; }],
  pwd: ['', 'mostra a pasta atual', (a, io) => io.out(where() + '\n')],
  cat: ['arquivo', 'mostra o conteúdo', (a, io) => io.out(input(a, io).replace(/([^\n])$/, '$1\n'))],
  code: ['arquivo', 'abre no editor', a => { if (!a[0]) throw 'diga qual arquivo'; const p = norm(a[0]); if (!p || isDir(p)) throw `${a[0]}: é uma pasta`; mkParents(p); if (!live(p)) put(p, ''); open(p); }],
  python: ['[arquivo]', 'roda Python; sozinho, abre o modo interativo', (a, io) => { if (a[0] === '--version' || a[0] === '-V') return io.out('Python 3.12 (Pyodide 0.27.7)\n'); if (a[0] === '-c') return exec('py', { main: '', code: a[1] ?? '', args: a.slice(2) }, io); if (!a[0]) return io.in != null ? exec('py', { main: '', code: io.in, args: [] }, { ...io, in: '' }) : pyRepl(io); getf(a[0]); return exec('py', { main: norm(a[0]), args: a.slice(1) }, io); }],
  node: ['arquivo', 'roda JavaScript (ou node -e "código")', (a, io) => { let main, code; if (a[0] === '-e') { main = (cwd ? cwd + '/' : '') + 'comando'; code = a[1] ?? ''; a = a.slice(1); } else { if (!a[0]) throw 'use: node arquivo.js  ou  node -e "console.log(1)"'; code = getf(a[0]); main = norm(a[0]); } if (/^\s*(import\s[^(]*from\s|import\s*['"]|export\s)/m.test(code)) throw 'import e export não funcionam aqui; use require() e module.exports'; return exec('js', { main, code, args: a.slice(1) }, io); }],
  pip: ['install nome', 'instala bibliotecas Python', pip],
  professor: ['', 'abre o curso de Python', () => { window.professor.open(); }],
  linux: ['', 'como usar tkinter e um Linux completo', (a, io) => io.out(LINUX)],
  ver: ['pagina.html', 'abre a prévia da página', a => { getf(a[0] || ''); preview(norm(a[0])); }],
  sh: ['script.sh', 'roda um script de comandos', async (a, io) => { if ((io.depth || 0) > 20) throw 'scripts chamando scripts demais'; const old = env; env = { ...env, 0: a[0] }; a.slice(1).forEach((x, i) => { env[i + 1] = x; }); let c = 0; try { for (const l of lines(getf(a[0] || ''))) { c = await line(l, { ...io, depth: (io.depth || 0) + 1 }); if (c === 130 || running?.stop) return 130; } } finally { env = old; } return c; }],
  mkdir: ['pasta', 'cria pasta', a => { const [o, r] = opts(a); if (!r.length) throw 'diga o nome da pasta'; for (const x of r) { const p = norm(x); if (live(p)) throw `${x}: já existe um arquivo com esse nome`; if (isDir(p)) { if (o.p) continue; throw `${x}: já existe`; } mkParents(p); put(p + '/', ''); } }],
  touch: ['arquivo', 'cria arquivo vazio', a => { for (const x of a) { const p = norm(x); if (!p || isDir(p)) continue; mkParents(p); if (!live(p)) put(p, ''); } }],
  cp: ['[-r] origem destino', 'copia', a => { const [o, r] = opts(a), t = r.pop(); if (!r.length) throw 'use: cp origem destino'; if (r.length > 1 && !isDir(norm(t))) throw `${t}: não é uma pasta`; for (const x of r) { const p = norm(x), q = dest(t, x); if (live(p)) { if (isDir(q)) throw `${q}: é uma pasta`; mkParents(q); put(q, files[p].x); } else if (!isDir(p)) throw `${x}: não existe`; else if (!o.r && !o.R) throw `${x}: é uma pasta (use cp -r)`; else if ((q + '/').startsWith(p + '/')) throw 'não dá para copiar uma pasta para dentro dela mesma'; else { mkParents(q); for (const f of under(p)) put(q + f.slice(p.length), files[f].x); } } }],
  mv: ['origem destino', 'move ou renomeia', a => { const [, r] = opts(a), t = r.pop(); if (!r.length) throw 'use: mv origem destino'; if (r.length > 1 && !isDir(norm(t))) throw `${t}: não é uma pasta`; for (const x of r) { const p = norm(x); if (!p || !live(p) && !isDir(p)) throw `${x}: não existe`; const q = dest(t, x); if (isDir(q)) throw `${q}: é uma pasta`; move(p, q); } if (!isDir(cwd)) cwd = ''; }],
  rm: ['[-r] arquivo', 'apaga (sem lixeira)', a => { const [o, r] = opts(a); if (!r.length && !o.f) throw 'diga o que apagar'; for (const x of r) { const p = norm(x); if (!p) throw 'não vou apagar a pasta principal'; if (live(p)) del(p); else if (isDir(p)) { if (!o.r && !o.R) throw `${x}: é uma pasta (use rm -r)`; under(p).forEach(del); if (live(p + '/')) del(p + '/'); } else if (!o.f) throw `${x}: não existe`; } if (!isDir(cwd)) cwd = ''; }],
  echo: ['texto', 'escreve o texto', (a, io) => { const n = a[0] === '-n'; io.out((n ? a.slice(1) : a).join(' ') + (n ? '' : '\n')); }],
  grep: ['[-inrvcl] texto arq', 'procura texto', (a, io) => { const [o, r] = opts(a), pat = r.shift(); if (pat == null) throw 'use: grep texto arquivo'; let re; try { re = RegExp(pat, o.i ? 'i' : ''); } catch { throw 'expressão inválida: ' + pat; } let list = []; if (o.r) for (const x of r.length ? r : ['.']) { const p = norm(x); if (live(p) && p) list.push([x, files[p].x]); else for (const f of under(p)) if (!f.endsWith('/')) list.push([cwd && f.startsWith(cwd + '/') ? f.slice(cwd.length + 1) : f, files[f].x]); } else list = r.length ? r.map(x => [x, getf(x)]) : [['', io.in ?? '']]; let hit = 0; for (const [n, x] of list) { const m = lines(x).map((l, i) => [l, i + 1]).filter(([l]) => re.test(l) !== !!o.v); hit += m.length; const pre = list.length > 1 || o.r ? `\x1b[35m${n}\x1b[0m:` : ''; if (o.l) { if (m.length) io.out(n + '\n'); } else if (o.c) io.out(pre + m.length + '\n'); else if (m.length) io.out(m.map(([l, i]) => pre + (o.n ? i + ':' : '') + l).join('\n') + '\n'); } return hit ? 0 : 1; }],
  find: ['[pasta] [-name "*.py"]', 'lista tudo dentro da pasta', (a, io) => { const i = a.indexOf('-name'), pat = i >= 0 ? a[i + 1] || '' : '*', d = a[0] && a[0][0] !== '-' ? a[0] : '.', p = norm(d); if (!isDir(p)) throw `${d}: pasta não encontrada`; const re = RegExp('^' + pat.replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*').replace(/\?/g, '.') + '$'); for (const f of under(p)) if (re.test(base(f))) io.out(d.replace(/\/$/, '') + '/' + f.slice(p ? p.length + 1 : 0) + '\n'); }],
  tree: ['[pasta]', 'mostra a árvore', (a, io) => { const go = (d, pre) => entries(d).forEach(([n, dir], i, all) => { const l = i === all.length - 1; io.out(pre + (l ? '└── ' : '├── ') + (dir ? dirc(n) : n) + '\n'); if (dir) go(d ? d + '/' + n : n, pre + (l ? '    ' : '│   ')); }); const p = norm(a[0] || '.'); if (!isDir(p)) throw `${a[0]}: pasta não encontrada`; io.out((a[0] || '.') + '\n'); go(p, ''); }],
  head: ['[-n 10] arq', 'primeiras linhas', (a, io) => cut(a, io, (l, n) => l.slice(0, n))],
  tail: ['[-n 10] arq', 'últimas linhas', (a, io) => cut(a, io, (l, n) => n ? l.slice(-n) : [])],
  wc: ['arquivo', 'conta linhas, palavras e bytes', (a, io) => { const [o, r] = opts(a), x = input(r, io), v = [(x.match(/\n/g) || []).length, (x.match(/\S+/g) || []).length, new Blob([x]).size]; const k = ['l', 'w', 'c'].map((c, i) => o[c] && v[i]).filter(n => n !== undefined); io.out((k.length ? k : v).join(' ') + (r.length === 1 ? ' ' + r[0] : '') + '\n'); }],
  sort: ['[-nru] arq', 'ordena linhas', (a, io) => { const [o, r] = opts(a); let l = lines(input(r, io)).sort(o.n ? (x, y) => (parseFloat(x) || 0) - (parseFloat(y) || 0) : (x, y) => x.localeCompare(y)); if (o.r) l.reverse(); if (o.u) l = [...new Set(l)]; if (l.length) io.out(l.join('\n') + '\n'); }],
  uniq: ['[-c]', 'junta linhas repetidas seguidas', (a, io) => { const [o, r] = opts(a), g = []; for (const l of lines(input(r, io))) g.at(-1)?.[0] === l ? g.at(-1)[1]++ : g.push([l, 1]); if (g.length) io.out(g.map(([l, n]) => (o.c ? String(n).padStart(4) + ' ' : '') + l).join('\n') + '\n'); }],
  export: ['NOME=valor', 'define uma variável', a => { for (const x of a) { const i = x.indexOf('='); if (i > 0) env[x.slice(0, i)] = x.slice(i + 1); } }],
  env: ['', 'lista as variáveis', (a, io) => io.out(Object.entries(env).map(([k, v]) => `${k}=${v}\n`).join(''))],
  date: ['', 'data e hora', (a, io) => io.out(new Date().toLocaleString('pt-BR', { dateStyle: 'full', timeStyle: 'medium' }) + '\n')],
  history: ['', 'comandos anteriores', (a, io) => io.out(ui.hist.map((h, i) => `${String(i + 1).padStart(4)}  ${h}\n`).join(''))],
  baixar: ['[arquivo]', 'baixa um arquivo, ou tudo em .zip', async (a, io) => { const p = norm(a[0] || '~'); if (p && !live(p) && !isDir(p)) throw `${a[0]}: não existe`; io.out('Enviado para download: ' + await download(p) + '\n'); }],
  clear: ['', 'limpa a tela', () => wipe()],
  true: ['', '', () => 0], false: ['', '', () => 1], sleep: ['', '', a => new Promise(r => { const t = setTimeout(() => r(0), (+a[0] || 0) * 1000); running.kill = () => { clearTimeout(t); r(130); }; })],
};
for (const k of ['git', 'npm', 'npx', 'apt', 'sudo', 'ssh', 'curl', 'wget', 'docker']) CMDS[k] = ['', '', no('não existe aqui: este terminal roda dentro do navegador (digite linux para ver como ter um completo)')];
const ALIAS = { help: 'ajuda', python3: 'python', py: 'python', pip3: 'pip', js: 'node', nano: 'code', vim: 'code', vi: 'code', bash: 'sh', cls: 'clear', open: 'ver', ll: 'ls' };
async function line(s, io) {
  let t; try { t = lex(s); } catch (e) { io.out(red(e + '\n')); return last = 2; }
  let i = 0, go = true;
  while (i < t.length) {
    const pipe = [{ w: [], r: [] }];
    for (; i < t.length && !['&&', '||', ';'].includes(t[i].op); i++) { const x = t[i]; if (x.op === '|') pipe.push({ w: [], r: [] }); else if (x.op) { if (!t[i + 1]?.w) { io.out(red(`falta o arquivo depois de ${x.op}\n`)); return last = 2; } pipe.at(-1).r.push([x.op, t[++i]]); } else pipe.at(-1).w.push(x); }
    if (go) {
      if (pipe.some(c => !c.w.length && !c.r.length)) { io.out(red('comando incompleto\n')); return last = 2; }
      let data = io.in ?? null;
      for (let k = 0; k < pipe.length; k++) {
        const c = pipe[k]; let buf = '', target = null; const end = k === pipe.length - 1, clean = x => x.replace(/\x1b\[[\d;]*m/g, '');
        try {
          for (const [op, w] of c.r) { const f = expand(w)[0]; if (op === '<') data = getf(f); else { const p = norm(f); if (!p || isDir(p)) throw `${f}: é uma pasta`; mkParents(p); target = [op, p]; } }
          const a = c.w.flatMap(expand); let n = a.shift();
          const io2 = { ...io, in: data, tty: io.tty && end && !target, out: x => { if (end && !target) io.out(x); else if ((buf += x).length > 2e6) { buf = buf.slice(0, 2e6); running?.kill?.(); } } };
          if (n === undefined) last = 0;
          else if (/^[A-Za-z_]\w*=/.test(n) && !a.length) { const j = n.indexOf('='); env[n.slice(0, j)] = n.slice(j + 1); last = 0; }
          else {
            if (n === 'll') a.unshift('-l');
            if (/^\.?\/.*\.(js|py|sh)$/.test(n)) { a.unshift(n); n = { js: 'node', py: 'python', sh: 'sh' }[ext(n)]; }
            const f = Object.hasOwn(CMDS, ALIAS[n] || n) && CMDS[ALIAS[n] || n];
            if (!f) { io.out(red(`${n}: comando não encontrado (digite ajuda)\n`)); last = 127; } else try { last = await f[2](a, io2) || 0; } catch (e) { if (typeof e !== 'string' && !e?.message) throw e; io.out(red(`${n}: ${e.message || e}\n`)); last = 1; }
          }
          if (target) { const [op, p] = target; put(p, (op === '>>' && live(p) ? files[p].x : '') + clean(buf)); }
        } catch (e) { io.out(red((e.message || e) + '\n')); last = 1; }
        data = clean(buf); if (last === 130 || running?.stop) { last = 130; return 130; }
      }
    }
    if (i < t.length) { const op = t[i++].op; go = op === ';' || (op === '&&' ? last === 0 : last !== 0); }
  }
  return last;
}
let hi = null;
async function submit(s) {
  if (real) return real.run(s);
  if (reader) { const r = reader; reader = null; prompt$(); return r.res(s); }
  if (running) return;
  print(`\x1b[36m${where()} $ \x1b[0m${s}\n`); hi = null; if (!s.trim()) return;
  if (ui.hist.at(-1) !== s) { ui.hist.push(s); ui.hist = ui.hist.slice(-200); touchSave(); }
  running = {}; runBtn(); prompt$(); $('term').scrollTop = 1e9;
  try { await line(s, { out: print, tty: true }); } catch (e) { print(red('Erro interno: ' + (e.message || e) + '\n')); }
  running = null; color = ''; bold = false;
  draw(); const l = $('out').lastChild; if (l && !l.textContent.endsWith('\n')) print('\n');
  runBtn(); prompt$(); $('term').scrollTop = 1e9;
}
function stop() { if (real) return real.key('\x03'); if (!running) { $('in').value = ''; return; } running.stop = true; print('^C\n'); if (reader) { const r = reader; reader = null; r.res(null); } running.kill?.(); }
function runCur() {
  if (running) return; if (!ui.cur) return;
  if (real) { flush(); const r = ui.cur, q = "'" + (real.root + '/' + r).replace(/'/g, "'\\''") + "'", c = { js: 'node', py: 'python3', sh: 'bash' }[ext(r)];
    if (/^html?$/.test(ext(r))) return preview(r); if (!c) return void ask('Só arquivos .js, .py, .html e .sh podem ser rodados.');
    const gui = c === 'python3' && GUI.test(files[r].x); real.save().then(() => real.run(`${c} ${q}`)).catch(() => ask('Não consegui gravar o arquivo no Linux, então não rodei.')); if (gui) real.screen(); return; }
  flush(); const c = { js: 'node', py: 'python', html: 'ver', htm: 'ver', sh: 'sh' }[ext(ui.cur)];
  if (!c) return void ask('Só arquivos .js, .py, .html e .sh podem ser rodados.');
  const p = cwd ? '~/' + ui.cur : ui.cur; if (document.activeElement !== $('in')) document.activeElement?.blur();
  submit(`${c} ${/^[\w./~-]+$/.test(p) ? p : JSON.stringify(p)}`);
}
function complete() {
  const f = $('in'), v = f.value.slice(0, f.selectionStart), w = /[^\s|;&<>]*$/.exec(v)[0], first = /(^|[|;&]\s*)$/.test(v.slice(0, v.length - w.length));
  const cut = w.lastIndexOf('/') + 1, dir = w.slice(0, cut), n = w.slice(cut);
  const c = first && !cut ? Object.keys(CMDS).filter(k => CMDS[k][1] && k.startsWith(w)).map(k => k + ' ') : entries(norm(dir || '.')).filter(([k]) => k.startsWith(n)).map(([k, d]) => dir + k + (d ? '/' : ' '));
  if (!c.length) return; let p = c[0]; for (const x of c) while (!x.startsWith(p)) p = p.slice(0, -1);
  if (p.length > w.length) f.setRangeText(p, f.selectionStart - w.length, f.selectionStart, 'end'); else if (c.length > 1) print(c.map(x => x.trim()).join('  ') + '\n');
}
function hist(d) { if (reader || running) return; const h = ui.hist; hi = Math.max(0, Math.min(h.length, (hi ?? h.length) + d)); const f = $('in'); f.value = h[hi] || ''; f.setSelectionRange(1e4, 1e4); }

/* ---------- teclado, layout e botões ---------- */
$('cmd').onsubmit = e => { e.preventDefault(); if (running && !reader) return; const v = $('in').value; $('in').value = ''; submit(v); };
$('in').onkeydown = e => { const k = e.key; if (k === 'Tab' && !e.shiftKey) { e.preventDefault(); complete(); } else if (k === 'ArrowUp') { e.preventDefault(); hist(-1); } else if (k === 'ArrowDown') { e.preventDefault(); hist(1); } else if (e.ctrlKey && k === 'c' && !String(getSelection())) { e.preventDefault(); stop(); } else if (e.ctrlKey && k === 'l') { e.preventDefault(); wipe(); } };
$('term').onclick = e => { if (real) return; if (!String(getSelection()) && e.target !== $('in')) $('in').focus(); };
let focus = 't';
const KEYS = ['Tab', 'Esc', '^D', '←', '→', '↑', '↓', '^C', '↶', '↷', ...'/-|>~$"\'(){}[]=;:.,<&*#_\\!'];
$('keys').append(...KEYS.map(k => el('button', { textContent: k, type: 'button', hidden: k === 'Esc' || k === '^D', ariaLabel: { '^C': 'Parar programa', '^D': 'Fim da entrada', '↶': 'Desfazer', '↷': 'Refazer', '←': 'Esquerda', '→': 'Direita', '↑': 'Acima', '↓': 'Abaixo' }[k] || k, onmousedown: e => e.preventDefault(), onclick: () => {
  if (k === '^C') return stop();
  if (k === '↶' || k === '↷') return cm.execCommand(k === '↶' ? 'undo' : 'redo');
  if (focus === 'e' && ui.cur) { const m = { '←': 'goCharLeft', '→': 'goCharRight', '↑': 'goLineUp', '↓': 'goLineDown' }[k]; if (m) cm.execCommand(m); else if (k === 'Tab') cm.options.extraKeys.Tab(cm); else cm.replaceSelection(k); return cm.focus(); }
  if (real) { const a = { '↑': 'A', '↓': 'B', '→': 'C', '←': 'D' }[k]; real.key(a ? (real.term.modes.applicationCursorKeysMode ? '\x1bO' : '\x1b[') + a : { Tab: '\t', Esc: '\x1b', '^D': '\x04' }[k] || k); return real.term.focus(); }
  const f = $('in'); if (k === 'Tab') complete(); else if (k === '↑') hist(-1); else if (k === '↓') hist(1); else if (k === '←' || k === '→') { const n = Math.max(0, f.selectionStart + (k === '←' ? -1 : 1)); f.setSelectionRange(n, n); } else if (!f.readOnly) f.setRangeText(k, f.selectionStart, f.selectionEnd, 'end');
  f.focus();
} })));
/* com o teclado aberto sobra pouco espaço: mostra só o painel em uso */
function layout() {
  const vv = window.visualViewport; if (vv && window.top === window) document.documentElement.style.setProperty('--h', vv.height + 'px');
  const a = document.activeElement, typing = a === $('in') || $('xt').contains(a) || $('cm').contains(a), small = $('app').clientHeight < 460 && typing;
  const b = document.body.classList; b.toggle('small', small); b.toggle('kb', small); b.toggle('fe', small && focus === 'e'); b.toggle('ft', small && focus === 't');
  document.documentElement.style.setProperty('--th', ui.th + '%'); document.documentElement.style.setProperty('--fs', ui.fs + 'px'); cm.refresh(); real?.fit();
}
$('ed').addEventListener('focusin', () => { focus = 'e'; layout(); }); $('in').addEventListener('focus', () => { focus = 't'; layout(); $('term').scrollTop = 1e9; });
document.addEventListener('focusout', () => setTimeout(layout, 60));
window.visualViewport?.addEventListener('resize', () => { layout(); scrollTo(0, 0); }); addEventListener('resize', layout);
$('grip').onpointerdown = e => { if (e.target.closest('button')) return; const g = $('grip'), m = document.querySelector('main').getBoundingClientRect(); g.setPointerCapture(e.pointerId); g.onpointermove = v => { ui.th = Math.max(12, Math.min(86, (m.bottom - v.clientY - 22) / m.height * 100)); layout(); }; g.onpointerup = g.onpointercancel = () => { g.onpointermove = null; touchSave(); }; };
$('clr').onclick = () => wipe();
$('run').onclick = () => running ? stop() : runCur();
$('nav').onclick = () => nav(!document.body.classList.contains('nav')); $('shade').onclick = () => nav(false);
$('nf').onclick = $('enew').onclick = () => fresh(); $('nd').onclick = newDir; $('imp').onclick = () => $('pick').click();
$('more').onclick = async () => {
  const a = await ask('Opções', { buttons: [['Buscar no arquivo', 'find'], ['Aumentar letra', '+'], ['Diminuir letra', '-'], ['Copiar saída do terminal', 'copy'], ['Baixar projeto (.zip)', 'zip'], [real ? 'Reiniciar conexão' : 'Comandos do terminal', 'help']] });
  if (a === 'find' && ui.cur) { cm.focus(); cm.execCommand('findPersistent'); }
  if (a === '+' || a === '-') { ui.fs = Math.max(11, Math.min(24, ui.fs + (a === '+' ? 2 : -2))); layout(); touchSave(); }
  if (a === 'copy') navigator.clipboard?.writeText($('out').textContent).catch(() => ask('O navegador não deixou copiar.'));
  if (a === 'zip') download('').catch(e => ask(String(e.message || e)));
  if (a === 'help') real ? location.reload() : submit('ajuda');
};
addEventListener('pagehide', flush); document.addEventListener('visibilitychange', () => { if (document.hidden) flush(); else sync?.pull(); });

/* ---------- cópia na conta: um documento por arquivo, vence a edição mais recente ---------- */
function merge(p, f) { if (!f || typeof f.x !== 'string' || (files[p]?.t ?? -1) >= f.t) return false; files[p] = { x: f.x, t: f.t, ...(f.d ? { d: 1 } : {}) }; if (f.d) close(p); else if (docs[p] && docs[p].getValue() !== f.x) docs[p].setValue(f.x); return true; }
async function connect() {
  if (!window.hospedeiro?.use) return;
  const [db, user] = await Promise.all([hospedeiro.use('db'), hospedeiro.use('user')]), id = db && user && await user.id(); if (!id) return;
  const col = 'data/users/' + id, key = p => 'f' + Array.from(new TextEncoder().encode(p), b => b.toString(16).padStart(2, '0')).join(''), dirty = new Set(); let busy = false, timer;
  const say = t => { $('s3').textContent = t; };
  const push = async () => { if (busy) return; busy = true; let bad = false; for (const p of [...dirty]) { const f = files[p]; dirty.delete(p); try { await db.doc(col + '/' + key(p)).set({ p, x: f.x, t: f.t, d: f.d ? 1 : 0 }); } catch { dirty.add(p); bad = true; } } busy = false; say(bad ? 'Salvo só no aparelho' : 'Salvo na conta'); if (dirty.size) { clearTimeout(timer); timer = setTimeout(push, bad ? 15000 : 800); } };
  const s = { mark(p) { dirty.add(p); clearTimeout(timer); timer = setTimeout(push, 1200); }, async pull() { const r = await db.collection(col).get(); if (r.metadata?.fromCache) return; const there = {}; let n = 0; for (const d of r.docs) { const f = d.data(); if (typeof f.p !== 'string') continue; there[f.p] = f.t; if (merge(f.p, f)) n++; } for (const p in files) if (files[p].t && files[p].t > (there[p] ?? 0)) dirty.add(p); if (n) { ui.tabs = ui.tabs.filter(live); flush(); bars(); } push(); } };
  await s.pull(); sync = { mark: s.mark, pull: () => s.pull().catch(() => {}) };
  for (const p in files) if (files[p].t > Date.now() - 6e4) s.mark(p);
}

/* ---------- modo Linux: servidor.py por trás ---------- */
async function linux(st) {
  await new Promise((ok, no) => { document.head.append(el('link', { rel: 'stylesheet', href: 'lib/xterm.css' }), el('script', { src: 'lib/xterm.js', onload: ok, onerror: no })); });
  const term = new Terminal({ fontFamily: 'ui-monospace,Menlo,"Roboto Mono",Consolas,monospace', fontSize: ui.fs, cursorBlink: true, scrollback: 5000, theme: { background: '#181818', foreground: '#d8d8d8' } }), fit = new FitAddon.FitAddon();
  for (const b of $('keys').querySelectorAll('[hidden]')) b.hidden = false;
  $('out').hidden = $('cmd').hidden = true; $('xt').hidden = false; $('term').classList.add('x'); $('scr').hidden = !st.tela;
  term.loadAddon(fit); term.open($('xt'));
  let ws, wait = 500; const wsUrl = p => location.origin.replace(/^http/, 'ws') + p, send = m => { if (ws?.readyState === 1) ws.send(JSON.stringify(m)); };
  const link = () => { ws = new WebSocket(wsUrl('/ws/terminal')); ws.binaryType = 'arraybuffer'; ws.onopen = () => { wait = 500; $('prog').textContent = ''; real.fit(true); }; ws.onmessage = e => term.write(new Uint8Array(e.data)); ws.onclose = () => { $('prog').textContent = 'Reconectando…'; setTimeout(link, wait = Math.min(wait * 2, 8000)); }; };
  let size = ''; term.onData(d => send({ i: d }));
  const dirty = new Set(); let busy = null, t;
  const post = async (u, b) => { const r = await fetch(u, { method: 'POST', body: JSON.stringify(b) }); if (!r.ok) throw Error((await r.json().catch(() => ({}))).erro || r.status); };
  const save = () => busy ||= (async () => { await null; clearTimeout(t); try { while (dirty.size) { const p = [...dirty].sort((a, b) => !!files[b]?.d - !!files[a]?.d || (files[a]?.d ? b.length - a.length : a.length - b.length))[0], f = files[p]; await post('api/gravar', { p, x: f.x, d: !!f.d }); if (files[p] === f) dirty.delete(p); } $('s3').textContent = 'Salvo no Linux'; } catch (e) { $('s3').textContent = 'Não salvou: ' + e.message; t = setTimeout(() => save().catch(() => {}), 4000); throw e; } finally { busy = null; } })();
  const pull = async () => { if (dirty.size || busy) return; const r = await fetch('api/arquivos'); if (!r.ok) return; const now = await r.json(); if (dirty.size || busy) return; let n = 0;
    for (const p in now) if (!live(p) || files[p].x !== now[p].x) { if (!live(p)) n++; files[p] = now[p]; if (docs[p] && docs[p].getValue() !== now[p].x) { const c = docs[p].getCursor(); docs[p].setValue(now[p].x); docs[p].setCursor(c); } }
    for (const p in files) if (!(p in now)) { const was = live(p); delete files[p]; if (was) { close(p); n++; } } if (n) tree(); };
  real = { term, root: st.raiz, rfb: null, save: async () => { await busy; await save(); }, key: d => send({ i: d }), run: c => { send({ rodar: c }); },
    fit(force) { if (term.options.fontSize !== ui.fs) term.options.fontSize = ui.fs; fit.fit(); const s = term.cols + 'x' + term.rows; if (force || s !== size) { size = s; send({ r: [term.cols, term.rows] }); } },
    async screen() {
      const { default: RFB } = await import('./lib/novnc/core/rfb.js'); real.rfb?.disconnect();
      const box = el('div', { className: 'rfb' }), type = el('input', { id: 'vk', placeholder: 'Digitar na janela', ariaLabel: 'Digitar na janela', autocomplete: 'off', spellcheck: false }); type.setAttribute('autocapitalize', 'off'); type.setAttribute('autocorrect', 'off');
      $('view').replaceChildren(box, type); $('ed').hidden = true; $('view').hidden = false; $('scr').classList.add('on'); focus = 'e';
      const rfb = real.rfb = new RFB(box, wsUrl('/ws/tela'), { shared: true }); rfb.resizeSession = true; rfb.scaleViewport = true; rfb.background = '#2b2b2b'; rfb.showDotCursor = true;
      rfb.addEventListener('disconnect', () => { if (real.rfb !== rfb) return; real.rfb = null; if (!box.isConnected) return; box.textContent = 'Reconectando a tela…'; setTimeout(() => { if (box.isConnected && !real.rfb) real.screen().catch(() => { box.textContent = 'A tela não abriu. Toque em Tela para tentar de novo.'; }); }, 1200); });
      let old = ''; const key = (k, c) => rfb.sendKey(k, c);
      type.oninput = () => { const v = type.value; let i = 0; while (i < old.length && old[i] === v[i]) i++; for (const _ of [...old.slice(i)]) key(0xff08, 'Backspace'); for (const c of v.slice(i)) { const n = c.codePointAt(0); key(n < 256 ? n : 0x1000000 + n, null); } old = v; };
      type.onkeydown = e => { const k = { Enter: 0xff0d, Tab: 0xff09, Escape: 0xff1b }[e.key]; if (k || e.key === 'Backspace' && !type.value) { e.preventDefault(); key(k || 0xff08, e.key); if (k) type.value = old = ''; } };
    } };
  sync = { mark(p) { dirty.add(p); clearTimeout(t); t = setTimeout(() => save().catch(() => {}), 500); }, pull: () => pull().catch(() => {}) };
  link(); await pull(); setInterval(() => { if (!document.hidden) sync.pull(); }, 2500); new ResizeObserver(() => real.fit()).observe($('term'));
  $('s3').textContent = 'Salvo no Linux';
}
async function probe() {
  if (window.hospedeiro || location.protocol === 'file:') return null;
  for (let msg = 'Código de entrada (aparece onde o servidor foi iniciado)';;) {
    let r, j; try { r = await fetch('api/estado'); j = await r.json(); } catch { return null; }
    if (j?.app !== 'terminal-bolso') return null; if (r.ok) return j;
    const c = await ask(msg, { value: '' }); if (c) { const e = await fetch('api/entrar', { method: 'POST', body: JSON.stringify({ codigo: c }) }); if (!e.ok) msg = 'Código incorreto. Tente de novo'; }
  }
}

/* ---------- início ---------- */
async function start(d) {
  const st = await probe(); if (st) return begin(st);
  let s; try { s = JSON.parse(localStorage.getItem(KEY)); } catch {}
  s = d?.files ? d : s;
  if (s?.files) { files = s.files; Object.assign(ui, s.ui); } else for (const p in SAMPLES) files[p] = { x: SAMPLES[p], t: 0 };
  ui.tabs = ui.tabs.filter(live); const c = live(ui.cur) ? ui.cur : ui.tabs[0]; ui.cur = null; layout();
  if (c) open(c); else { $('empty').hidden = false; bars(); }
  print('Toque em Rodar para executar o arquivo aberto.\nToque em Aprender para o curso de Python.\nDigite \x1b[36majuda\x1b[0m para ver os comandos.\n\n'); submit('ls').then(() => { if (!s) { ui.hist = []; } });
  connect().catch(() => {});
  arrive();
  if ('serviceWorker' in navigator && !window.hospedeiro) navigator.serviceWorker.register('sw.js').catch(() => {});
}
const arrive = () => { window.professor.badge(); if (location.hash === '#aprender') window.professor.open(); };
async function begin(st) {
  try { Object.assign(ui, { tabs: [], cur: null }, JSON.parse(localStorage.getItem(KEY + '-linux'))?.ui); } catch {}
  const want = ui.cur; ui.cur = null; files = {}; layout();
  try { await linux(st); } catch (e) { return void ask('Não consegui abrir o modo Linux: ' + (e.message || e)); }
  ui.tabs = ui.tabs.filter(live); if (!ui.tabs.length) ui.tabs = paths().filter(p => /\.(py|js|html)$/.test(p)).slice(0, 3);
  const c = live(want) ? want : ui.tabs[0]; if (c) open(c); else { $('empty').hidden = false; bars(); } layout(); arrive();
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
}
$('scr').onclick = () => real.rfb ? open(ui.cur && live(ui.cur) ? ui.cur : ui.tabs[0] || paths()[0]) : real.screen();
/* ---------- o que o Professor usa ---------- */
let warm = null;
window.bolso = {
  read: p => live(p) ? files[p].x : null, write: (p, x) => put(p, x), save: flush, code: CodeMirror, ask, linux: () => !!real,
  edit(p, x) { if (!live(p)) put(p, x); open(p); nav(false); layout(); },
  /* roda Python sem perguntas na tela; devolve { out, err, slow, fatal } */
  async py(code, inputs = [], note) {
    if (running && !real) stop();
    while (running) await new Promise(r => setTimeout(r, 40));
    running = {}; runBtn(); prompt$();
    const go = async (c, i, ms) => { let out = ''; const job = { code: c, args: [], inputs: i, eof: true, calado: true, files: {}, cwd: '', env: {}, seed: 7, skip: 0 }; const t = ms && setTimeout(() => running?.kill?.(), ms); const r = await talk(python(), job, s => { if (out.length < 20000) out += s; }); clearTimeout(t); return { r, out }; };
    try {
      if (!pyw || warm !== pyw) { const tick = setInterval(() => note?.($('prog').textContent), 200); const w = await go('', []); clearInterval(tick); if (w.r.fatal || w.r.killed) { pyw?.terminate(); pyw = null; return { out: '', err: '', fatal: w.r.fatal || 'interrompido' }; } warm = pyw; note?.(''); }
      const { r, out } = await go(code, inputs, 6000); if (r.fatal) { pyw?.terminate(); pyw = null; }
      const err = [...out.matchAll(/\x1b\[31m([\s\S]*?)\x1b\[0m/g)].map(m => m[1]).join('');
      return { out: out.replace(/\x1b\[31m[\s\S]*?\x1b\[0m/g, '').replace(/\x1b\[[\d;]*m/g, ''), err, slow: !!r.killed, fatal: r.fatal };
    } finally { running = null; runBtn(); prompt$(); }
  }
};
$('learn').onclick = $('learn2').onclick = () => { nav(false); window.professor.open(); };
const hot = window.hospedeiro?.hot; hot?.snapshot?.(() => ({ files, ui }));
if (hot?.ready) hot.ready(start); else start(hot?.data);
}
