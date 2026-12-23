'use strict';
// Servidor local: entrega as páginas e troca a sinalização WebRTC.
// O vídeo NÃO passa por aqui: vai direto do celular para o OBS.
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const https = require('https');
const crypto = require('crypto');
const sea = require('node:sea');
const selfsigned = require('selfsigned');
const qrcode = require('qrcode-terminal');

const PHONE_PORT = Number(process.env.PORTA_CELULAR) || 8443;
const OBS_PORT = Number(process.env.PORTA_OBS) || 8088;
const EXE = sea.isSea(); // rodando como .exe, com as páginas embutidas
const DATA = process.env.CAMERA_OBS_DADOS || (EXE
  ? path.join(process.env.LOCALAPPDATA || path.join(os.homedir(), '.local', 'share'), 'CameraOBS')
  : path.join(__dirname, '.dados'));
const PUBLIC = path.join(__dirname, 'public');
const POLL_MS = 20000;
const DEAD_MS = 8000; // tempo sem nenhuma consulta até considerar desconectado
const MAX_BODY = 256 * 1024;

// No .exe a janela fecharia na hora; espera o Enter para dar tempo de ler o erro.
function fatal(text) {
  console.log(`\n${text}`);
  if (!EXE || !process.stdin.isTTY) process.exit(1);
  console.log('\nPressione Enter para fechar.');
  process.stdin.once('data', () => process.exit(1));
}
process.on('uncaughtException', (e) => fatal(`Erro inesperado: ${e.stack || e}`));

// ---------- rede e certificado ----------
function lanIPs() {
  const virtual = /virtual|vmware|vbox|vethernet|docker|wsl|tailscale|zerotier|^br-|^veth/i;
  const found = [];
  for (const [name, addrs] of Object.entries(os.networkInterfaces())) {
    for (const a of addrs) {
      if (a.family !== 'IPv4' || a.internal || a.address.startsWith('169.254.')) continue;
      const score = (virtual.test(name) ? 10 : 0) + (a.address.startsWith('192.168.') ? 0 : 1);
      found.push({ address: a.address, score });
    }
  }
  return found.sort((a, b) => a.score - b.score).map((f) => f.address);
}

function loadState(ips) {
  fs.mkdirSync(DATA, { recursive: true });
  const file = path.join(DATA, 'estado.json');
  let state = {};
  try { state = JSON.parse(fs.readFileSync(file, 'utf8')); } catch { /* primeira execução */ }
  if (!state.token) state.token = crypto.randomBytes(9).toString('base64url');
  const covered = ips.every((ip) => (state.ips || []).includes(ip));
  if (!state.key || !covered || Date.now() > state.expires) {
    const days = 365;
    const pems = selfsigned.generate([{ name: 'commonName', value: 'Camera OBS' }], {
      days, keySize: 2048, algorithm: 'sha256',
      extensions: [
        { name: 'basicConstraints', cA: false },
        { name: 'keyUsage', digitalSignature: true, keyEncipherment: true },
        { name: 'extKeyUsage', serverAuth: true },
        { name: 'subjectAltName', altNames: [
          { type: 2, value: 'localhost' }, ...ips.map((ip) => ({ type: 7, ip })),
        ] },
      ],
    });
    Object.assign(state, {
      key: pems.private, cert: pems.cert, ips, expires: Date.now() + (days - 7) * 864e5,
    });
  }
  fs.writeFileSync(file, JSON.stringify(state), { mode: 0o600 });
  return state;
}

// ---------- caixas de mensagens (consulta longa) ----------
// Usa HTTP comum em vez de WebSocket porque o Safari costuma recusar wss://
// com certificado autoassinado, mesmo depois de o usuário aceitar o aviso.
const clients = new Map(); // id -> { role, queue, waiting, timer, seen, ip }
let phoneId = null;

function flush(c) {
  if (!c.waiting || !c.queue.length) return;
  const res = c.waiting;
  c.waiting = null;
  clearTimeout(c.timer);
  json(res, 200, c.queue.splice(0));
}
function push(id, msg) {
  const c = clients.get(id);
  if (c) { c.queue.push(msg); flush(c); }
}
function toViewers(msg) {
  for (const [id, c] of clients) if (c.role === 'viewer') push(id, msg);
}
function drop(id) {
  const c = clients.get(id);
  if (!c) return;
  clearTimeout(c.timer);
  if (c.waiting) json(c.waiting, 200, []);
  clients.delete(id);
  if (id === phoneId) {
    phoneId = null;
    toViewers({ type: 'phone-gone' });
  } else if (c.role === 'viewer' && phoneId) {
    push(phoneId, { type: 'viewer-gone', from: id });
  }
}
setInterval(() => {
  for (const [id, c] of clients) if (!c.waiting && Date.now() - c.seen > DEAD_MS) drop(id);
}, 2000).unref();

function poll(req, res, role, id) {
  let c = clients.get(id);
  if (c && c.role !== role) return json(res, 409, { error: 'id em uso' });
  if (!c) {
    c = { role, queue: [] };
    clients.set(id, c);
    if (role === 'phone') {
      if (phoneId) { push(phoneId, { type: 'replaced' }); const old = phoneId; phoneId = null; drop(old); }
      phoneId = id;
    }
  }
  if (c.waiting) { clearTimeout(c.timer); json(c.waiting, 200, []); }
  c.seen = Date.now();
  if (role === 'phone') c.ip = req.socket.localAddress.replace(/^::ffff:/, '');
  c.waiting = res;
  c.timer = setTimeout(() => { c.waiting = null; c.seen = Date.now(); json(res, 200, []); }, POLL_MS);
  res.on('close', () => {
    if (c.waiting === res) { c.waiting = null; clearTimeout(c.timer); c.seen = Date.now(); }
  });
  flush(c);
}

// O navegador do OBS esconde o IP local atrás de um nome "xxxx.local".
// Trocamos pelo IP do PC, para a conexão não depender de mDNS na rede.
function revealIP(msg, ip) {
  const fix = (s) => s.replace(/[0-9a-f-]{36}\.local/gi, ip);
  if (msg.candidate && typeof msg.candidate.candidate === 'string') msg.candidate.candidate = fix(msg.candidate.candidate);
  if (typeof msg.sdp === 'string') msg.sdp = fix(msg.sdp);
  return msg;
}

function send(req, res, role, id) {
  if (!/^application\/json/.test(req.headers['content-type'] || '')) return json(res, 415, {});
  let body = '';
  req.setEncoding('utf8');
  req.on('data', (d) => { body += d; if (body.length > MAX_BODY) req.destroy(); });
  req.on('end', () => {
    let msg;
    try { msg = JSON.parse(body); } catch { return json(res, 400, {}); }
    if (!msg || typeof msg !== 'object') return json(res, 400, {});
    msg.from = id;
    if (role === 'viewer') {
      const phone = clients.get(phoneId);
      if (phone) push(phoneId, revealIP(msg, phone.ip));
    } else if (id === phoneId) {
      if (msg.to) push(msg.to, msg); else toViewers(msg);
    }
    json(res, 200, {});
  });
}

// ---------- HTTP ----------
function json(res, code, data) {
  if (res.writableEnded || res.destroyed) return;
  res.writeHead(code, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
  res.end(JSON.stringify(data));
}
function page(res, file) {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' });
  res.end(EXE ? sea.getAsset(file, 'utf8') : fs.readFileSync(path.join(PUBLIC, file)));
}
function sameToken(a, b) {
  const h = (s) => crypto.createHash('sha256').update(String(s)).digest();
  return crypto.timingSafeEqual(h(a), h(b));
}
function handler(role, file, authorized) {
  return (req, res) => {
    const url = new URL(req.url, 'http://x');
    if (!authorized(req, url)) {
      res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
      return res.end('Acesso negado. Abra o endereço completo mostrado no PC (QR code).');
    }
    const id = url.searchParams.get('id') || '';
    if (req.method === 'GET' && url.pathname === '/') return page(res, file);
    if (/^[\w-]{8,64}$/.test(id)) {
      if (req.method === 'GET' && url.pathname === '/poll') return poll(req, res, role, id);
      if (req.method === 'POST' && url.pathname === '/send') return send(req, res, role, id);
      if (req.method === 'POST' && url.pathname === '/bye') { drop(id); return json(res, 200, {}); }
    }
    json(res, 404, {});
  };
}

const ips = lanIPs();
const state = loadState(ips);

const phoneServer = https.createServer({ key: state.key, cert: state.cert },
  handler('phone', 'celular.html', (req, url) => sameToken(url.searchParams.get('t'), state.token)));
// Só aceita conexões deste PC; conferir o Host evita que sites externos a acessem.
const obsServer = http.createServer(
  handler('viewer', 'obs.html', (req) => [`localhost:${OBS_PORT}`, `127.0.0.1:${OBS_PORT}`].includes(req.headers.host)));

for (const s of [phoneServer, obsServer]) {
  s.on('error', (e) => {
    fatal(e.code === 'EADDRINUSE'
      ? `A porta ${e.port} já está em uso. O programa já está aberto em outra janela?`
      : e.message);
  });
}
obsServer.listen(OBS_PORT, '127.0.0.1', () => phoneServer.listen(PHONE_PORT, '0.0.0.0', () => {
  if (!ips.length) console.log('\nNenhuma rede encontrada. Conecte o PC ao roteador e abra de novo.');
  const link = (ip) => `https://${ip}:${PHONE_PORT}/?t=${state.token}`;
  if (ips.length) {
    console.log('\n1) No iPhone, aponte a câmera para o QR code:\n');
    qrcode.generate(link(ips[0]), { small: true });
    console.log(`   ${link(ips[0])}`);
    if (ips.length > 1) console.log(`   Se não abrir, tente:\n${ips.slice(1).map((ip) => `   ${link(ip)}`).join('\n')}`);
  }
  console.log(`\n2) No OBS, adicione uma fonte "Navegador" com o endereço:\n\n   http://localhost:${OBS_PORT}\n`);
  console.log('Deixe esta janela aberta durante o uso.\n');
}));
