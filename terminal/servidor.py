#!/usr/bin/env python3
"""Servidor do Terminal de bolso: terminal Linux de verdade, arquivos reais e tela para tkinter.

Usa só a biblioteca padrão. Rode com:  python3 servidor.py
Quem entra com o código tem controle total desta conta de usuário: não divulgue o endereço.
"""
import argparse, base64, fcntl, hashlib, hmac, http.server, json, mimetypes, os, pty, re, secrets, select
import shutil, signal, socket, struct, subprocess, sys, tempfile, termios, threading, time, urllib.parse
from pathlib import Path

APP = Path(__file__).resolve().parent
DADOS = Path.home() / '.terminal-bolso'
IGNORAR = {'node_modules', '__pycache__', 'venv', '.venv', '.git'}
LIMITE = 800_000
EXEMPLOS = {
    'ola.py': 'nome = input("Qual é o seu nome? ")\nprint(f"Olá, {nome}!")\n',
    'janela.py': '''import tkinter as tk

janela = tk.Tk()
janela.title("Minha janela")
janela.geometry("340x260+10+30")

toques = 0

def tocar():
    global toques
    toques += 1
    texto.config(text=f"Olá, {campo.get() or 'mundo'}! Toques: {toques}")

texto = tk.Label(janela, text="Escreva seu nome", font=("sans", 14))
texto.pack(pady=20)
campo = tk.Entry(janela, font=("sans", 14))
campo.pack()
campo.focus()
tk.Button(janela, text="Tocar", font=("sans", 14), command=tocar).pack(pady=20)

janela.mainloop()
''',
}


class WS:
    """WebSocket mínimo (RFC 6455), lado do servidor."""
    def __init__(self, sock, leitor):
        self.s, self.f, self.trava = sock, leitor, threading.Lock()

    def enviar(self, dados, op=2):
        n = len(dados)
        cab = bytes([0x80 | op]) + (bytes([n]) if n < 126 else struct.pack('!BH', 126, n) if n < 65536 else struct.pack('!BQ', 127, n))
        with self.trava:
            self.s.sendall(cab + dados)

    def _ler(self, n):
        b = self.f.read(n)
        if len(b) < n:
            raise ConnectionError
        return b

    def receber(self):
        """Devolve a próxima mensagem, ou None quando a conexão termina."""
        partes = b''
        while True:
            a, b = self._ler(2)
            op, n = a & 15, b & 127
            if n == 126: n, = struct.unpack('!H', self._ler(2))
            elif n == 127: n, = struct.unpack('!Q', self._ler(8))
            if not b & 128 or n + len(partes) > 16_000_000:
                return None
            m, d = self._ler(4), self._ler(n)
            if n:
                d = (int.from_bytes(d, 'big') ^ int.from_bytes((m * (n // 4 + 1))[:n], 'big')).to_bytes(n, 'big')
            if op == 8: return None
            if op == 9: self.enviar(d, 10)
            elif op in (0, 1, 2):
                partes += d
                if a & 128: return partes


class Terminal:
    """Um shell que continua vivo quando o celular apaga a tela."""
    def __init__(self, pasta, ambiente):
        self.pasta, self.amb, self.trava = pasta, ambiente, threading.RLock()
        self.clientes, self.hist, self.fd, self.pid = set(), b'', None, None

    def garantir(self):
        with self.trava:
            if self.fd is not None: return
            shell = shutil.which('bash') or os.environ.get('SHELL') or shutil.which('sh')
            pid, fd = pty.fork()
            if pid == 0:
                os.chdir(self.pasta)
                rc = str(DADOS / 'bashrc')
                os.execve(shell, [shell, '--rcfile', rc, '-i'] if shell.endswith('bash') else [shell, '-i'], self.amb)
            self.pid, self.fd, self.hist = pid, fd, b''
            threading.Thread(target=self._ler, args=(fd, pid), daemon=True).start()

    def _ler(self, fd, pid):
        while True:
            try: d = os.read(fd, 65536)
            except OSError: d = b''
            if not d: break
            with self.trava:
                self.hist = (self.hist + d)[-200_000:]
                alvo = list(self.clientes)
            for c in alvo: self._mandar(c, d)
        os.waitpid(pid, 0)
        with self.trava:
            os.close(fd); self.fd = None
            alvo = list(self.clientes)
        for c in alvo: self._mandar(c, '\r\n[shell encerrado, abrindo outro]\r\n'.encode())
        if alvo: self.garantir()

    def _mandar(self, c, d):
        try: c.enviar(d)
        except OSError: self.clientes.discard(c)

    def escrever(self, d):
        self.garantir()
        while d: d = d[os.write(self.fd, d[:1024]):]

    def rodar(self, cmd):
        """Encerra o programa em primeiro plano, se houver, e digita o comando."""
        self.garantir()
        for sinal in (signal.SIGINT, signal.SIGTERM, signal.SIGKILL):
            g = os.tcgetpgrp(self.fd)
            if g == self.pid: break
            try: os.killpg(g, sinal)
            except ProcessLookupError: pass
            fim = time.time() + 0.8
            while time.time() < fim and os.tcgetpgrp(self.fd) != self.pid: time.sleep(0.03)
        self.escrever(b'\x15' + cmd.encode() + b'\n')

    def atender(self, ws):
        self.garantir()
        with self.trava:
            ws.enviar(b'\x1bc' + self.hist); self.clientes.add(ws)
        try:
            while (m := ws.receber()) is not None:
                j = json.loads(m)
                if 'i' in j: self.escrever(j['i'].encode())
                elif 'rodar' in j: self.rodar(j['rodar'])
                elif 'r' in j and self.fd is not None:
                    c, l = (max(2, min(500, int(v))) for v in j['r'])
                    fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack('HHHH', l, c, 0, 0))
        finally: self.clientes.discard(ws)


class Tela:
    """Tela virtual (Xvnc) acessível só por um socket local deste usuário."""
    def __init__(self, ambiente):
        self.sock, self.procs = None, []
        x = shutil.which('Xvnc')
        if not x: return
        dirt = tempfile.mkdtemp(prefix='terminal-bolso-'); sock = os.path.join(dirt, 'tela')
        r, w = os.pipe()
        self.procs.append(subprocess.Popen([x, '-displayfd', str(w), '-geometry', '400x600', '-depth', '24', '-SecurityTypes', 'None', '-rfbport', '-1',
            '-rfbunixpath', sock, '-rfbunixmode', '0600', '-nolisten', 'tcp', '-AlwaysShared'], pass_fds=(w,), stdout=subprocess.DEVNULL, stderr=open(DADOS / 'tela.log', 'w')))
        os.close(w)
        n = os.read(r, 32).decode().strip() if select.select([r], [], [], 15)[0] else ''
        os.close(r)
        if not n: return
        ambiente['DISPLAY'] = ':' + n
        self.sock = sock
        wm = shutil.which('openbox')
        if wm: self.procs.append(subprocess.Popen([wm], env=ambiente, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))

    def atender(self, ws):
        s = socket.socket(socket.AF_UNIX); s.connect(self.sock)
        def volta():
            try:
                while d := s.recv(65536): ws.enviar(d)
            except OSError: pass
            try: ws.s.shutdown(socket.SHUT_RDWR)
            except OSError: pass
        threading.Thread(target=volta, daemon=True).start()
        try:
            while (m := ws.receber()) is not None: s.sendall(m)
        finally:
            try: s.shutdown(socket.SHUT_RDWR)
            except OSError: pass
            s.close()


def listar(raiz):
    out = {}
    for d, pastas, nomes in os.walk(raiz):
        pastas[:] = sorted(p for p in pastas if p not in IGNORAR)
        rel = Path(d).relative_to(raiz).as_posix()
        pre = '' if rel == '.' else rel + '/'
        if pre and not pastas and not nomes: out[pre] = {'x': '', 't': 0}
        for n in sorted(nomes):
            f = os.path.join(d, n)
            try:
                st = os.stat(f)
                if not os.path.isfile(f) or st.st_size > LIMITE: continue
                with open(f, encoding='utf-8', newline='') as h: x = h.read()
                if '\0' in x: continue
            except (OSError, UnicodeDecodeError): continue
            out[pre + n] = {'x': x, 't': st.st_mtime_ns // 1_000_000}
            if len(out) >= 2000: return out
    return out


def gravar(raiz, p, x, apagar):
    alvo = Path(os.path.normpath(raiz / p))
    real = alvo.parent.resolve()
    if alvo == raiz or (real != raiz and raiz not in real.parents): raise ValueError('caminho fora do projeto')
    if alvo.is_symlink(): raise ValueError('não altero atalhos (links)')
    if p.endswith('/'):
        if not apagar: alvo.mkdir(parents=True, exist_ok=True)
        elif alvo.is_dir() and not any(alvo.iterdir()): alvo.rmdir()
    elif apagar: alvo.unlink(missing_ok=True)
    else:
        alvo.parent.mkdir(parents=True, exist_ok=True)
        with open(alvo, 'w', encoding='utf-8', newline='') as h: h.write(x)


class Pedido(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    raiz = term = tela = codigo = hosts = None

    def log_message(self, *a): pass

    def responder(self, cod, corpo=b'', tipo='application/json', **cab):
        if not isinstance(corpo, bytes): corpo = json.dumps(corpo).encode()
        self.send_response(cod)
        for k, v in {'Content-Type': tipo, 'Content-Length': str(len(corpo)), 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', **cab}.items():
            self.send_header(k.replace('_', '-'), v)
        self.end_headers(); self.wfile.write(corpo)

    def origem_ok(self):
        """Recusa chamadas feitas por outros sites abertos no mesmo navegador."""
        host = self.headers.get('Host', '')
        o = self.headers.get('Origin')
        if self.codigo is None and host.split(':')[0] not in self.hosts: return False
        return o is None or urllib.parse.urlparse(o).netloc == host or urllib.parse.urlparse(o).netloc in self.hosts

    def liberado(self):
        if self.codigo is None: return True
        m = re.search(r'(?:^|;\s*)tb=([\w-]+)', self.headers.get('Cookie', ''))
        return bool(m) and hmac.compare_digest(m[1], self.codigo)

    def entrar(self, c):
        if self.codigo is not None and not hmac.compare_digest(str(c).encode(), self.codigo.encode()):
            time.sleep(1); return self.responder(401, {'erro': 'código incorreto'})
        self.responder(200, {}, Set_Cookie=f'tb={self.codigo or ""}; Path=/; HttpOnly; SameSite=Strict; Max-Age=31536000')

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); p = urllib.parse.unquote(u.path)
        if p.startswith(('/api/', '/ws/')):
            if not self.origem_ok(): return self.responder(403, {'erro': 'origem não permitida'})
            if not self.liberado(): return self.responder(401, {'erro': 'falta o código', 'app': 'terminal-bolso'})
            if p == '/api/estado': return self.responder(200, {'app': 'terminal-bolso', 'raiz': str(self.raiz), 'tela': bool(self.tela.sock)})
            if p == '/api/arquivos': return self.responder(200, listar(self.raiz))
            if p == '/ws/terminal': return self.ws(self.term)
            if p == '/ws/tela' and self.tela.sock: return self.ws(self.tela)
            return self.responder(404, {})
        f = (APP / (p.lstrip('/') or 'index.html')).resolve()
        if APP not in f.parents or not f.is_file(): return self.responder(404, b'nada aqui', 'text/plain; charset=utf-8')
        tipo = {'.js': 'text/javascript', '.webmanifest': 'application/manifest+json'}.get(f.suffix) or mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
        self.responder(200, f.read_bytes(), tipo)

    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n > 8_000_000: self.close_connection = True; return self.responder(413, {})
        corpo = self.rfile.read(n)
        if not self.origem_ok(): return self.responder(403, {'erro': 'origem não permitida'})
        try: j = json.loads(corpo)
        except ValueError: return self.responder(400, {'erro': 'JSON inválido'})
        if self.path == '/api/entrar': return self.entrar(j.get('codigo', ''))
        if not self.liberado(): return self.responder(401, {'erro': 'falta o código'})
        if self.path != '/api/gravar': return self.responder(404, {})
        try: gravar(self.raiz, j['p'], j.get('x', ''), j.get('d'))
        except (OSError, ValueError, KeyError) as e: return self.responder(400, {'erro': str(e)})
        self.responder(200, {})

    def ws(self, destino):
        k = self.headers.get('Sec-WebSocket-Key')
        if not k: return self.responder(400, {})
        aceite = base64.b64encode(hashlib.sha1((k + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode()
        self.send_response(101)
        for a, b in (('Upgrade', 'websocket'), ('Connection', 'Upgrade'), ('Sec-WebSocket-Accept', aceite)): self.send_header(a, b)
        self.end_headers(); self.wfile.flush(); self.close_connection = True
        self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        try: destino.atender(WS(self.connection, self.rfile))
        except (OSError, ValueError): pass


def preparar_python(amb):
    """Ambiente próprio, para "pip install" funcionar sem mexer no Python do sistema."""
    v = DADOS / 'venv'
    if not (v / 'bin' / 'pip').exists():
        print('Preparando o Python (só na primeira vez)...', flush=True)
        r = subprocess.run([sys.executable, '-m', 'venv', '--clear', '--system-site-packages', str(v)], capture_output=True, text=True)
        if r.returncode:
            print('Aviso: não consegui criar o ambiente do pip:\n' + (r.stdout + r.stderr).strip()); return
    amb.update(VIRTUAL_ENV=str(v), PATH=f'{v}/bin:' + amb.get('PATH', ''))


def main():
    a = argparse.ArgumentParser(description='Servidor do Terminal de bolso')
    a.add_argument('--porta', type=int, default=8765)
    a.add_argument('--host', default='127.0.0.1', help='use 0.0.0.0 só em rede em que você confia: não há criptografia')
    a.add_argument('--pasta', type=Path, default=Path.home() / 'projeto')
    a.add_argument('--sem-codigo', action='store_true', help='só atrás de um endereço que já pede login, como o Codespaces')
    o = a.parse_args()
    if o.sem_codigo and o.host != '127.0.0.1': a.error('--sem-codigo só funciona com --host 127.0.0.1')
    DADOS.mkdir(mode=0o700, exist_ok=True)
    if not o.pasta.exists():
        o.pasta.mkdir(parents=True)
        for n, x in EXEMPLOS.items(): (o.pasta / n).write_text(x, encoding='utf-8')
    raiz = o.pasta.resolve()
    (DADOS / 'bashrc').write_text('[ -f ~/.bashrc ] && . ~/.bashrc\n[ -n "$VIRTUAL_ENV" ] && export PATH="$VIRTUAL_ENV/bin:$PATH"\nPS1="\\[\\e[36m\\]\\W \\$ \\[\\e[0m\\]"\n')
    amb = {**os.environ, 'TERM': 'xterm-256color', 'COLORTERM': 'truecolor', 'PYTHONUNBUFFERED': '1'}
    amb.setdefault('LANG', 'C.UTF-8')
    Pedido.hosts = {'127.0.0.1', 'localhost'}
    if os.environ.get('CODESPACE_NAME'):
        Pedido.hosts.add(f"{os.environ['CODESPACE_NAME']}-{o.porta}.{os.environ.get('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN', 'app.github.dev')}")
    srv = http.server.ThreadingHTTPServer((o.host, o.porta), Pedido); srv.daemon_threads = True
    preparar_python(amb)
    Pedido.raiz, Pedido.tela, Pedido.codigo = raiz, Tela(amb), None
    Pedido.term = Terminal(raiz, amb)
    if not o.sem_codigo:
        c = DADOS / 'codigo'
        if not c.exists():
            c.touch(mode=0o600); c.write_text(secrets.token_hex(8))
        Pedido.codigo = c.read_text().strip()
    if not Pedido.tela.sock: print('Sem tela gráfica: instale tigervnc para abrir janelas do tkinter.')
    print(f'\nAbra no navegador:  http://localhost:{o.porta}')
    if Pedido.codigo: print(f'Código de entrada:  {Pedido.codigo}')
    print('Ctrl+C encerra.', flush=True)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        for p in reversed(Pedido.tela.procs): p.terminate()
        if Pedido.tela.sock: shutil.rmtree(os.path.dirname(Pedido.tela.sock), ignore_errors=True)
        if Pedido.term.pid and Pedido.term.fd is not None: os.kill(Pedido.term.pid, signal.SIGHUP)


if __name__ == '__main__':
    main()
