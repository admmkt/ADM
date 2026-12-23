const { app, BrowserWindow, ipcMain, dialog, shell, Menu, net, safeStorage, clipboard, nativeTheme } = require('electron');
const path = require('node:path');
const fs = require('node:fs');
const IA = require('./ia.js');
const Util = require('./src/util.js');

const arquivo = () => path.join(app.getPath('userData'), 'contratos.json');
// Fica fora do contratos.json para não ir junto nas cópias de segurança.
const arquivoChave = () => path.join(app.getPath('userData'), 'chave-ia.bin');
let janela;

// Datas dos campos em dia/mês/ano, qualquer que seja o idioma do Windows.
app.commandLine.appendSwitch('lang', 'pt-BR');

function lerJson(caminho) {
  try {
    return JSON.parse(fs.readFileSync(caminho, 'utf8'));
  } catch (e) {
    if (e.code !== 'ENOENT') console.error(`Falha ao ler ${caminho}:`, e.message);
    return null;
  }
}

function carregar() {
  const principal = arquivo();
  let dados = lerJson(principal);
  let aviso = null;
  if (!dados) {
    // Arquivo ilegível: preserva uma cópia antes que o próximo salvamento o substitua.
    if (fs.existsSync(principal)) {
      const copia = `${principal}.danificado-${Date.now()}`;
      fs.copyFileSync(principal, copia);
      aviso = `O arquivo de contratos estava danificado. Uma cópia foi guardada em:\n${copia}`;
    }
    dados = lerJson(`${principal}.bak`);
    if (dados) aviso = `${aviso || 'O arquivo de contratos não foi encontrado.'}\n\nOs contratos foram recuperados da última cópia de segurança.`;
  }
  // Cópia de segurança a cada abertura, só quando o conteúdo é válido.
  if (dados && !aviso) fs.copyFileSync(principal, `${principal}.bak`);
  return { dados, aviso, temChave: fs.existsSync(arquivoChave()), empresaPadrao: lerJson(path.join(__dirname, 'empresa.local.json')) };
}

function salvar(dados) {
  const destino = arquivo();
  const temporario = `${destino}.tmp`;
  fs.mkdirSync(path.dirname(destino), { recursive: true });
  fs.writeFileSync(temporario, JSON.stringify(dados, null, 2));
  fs.renameSync(temporario, destino);
}

// Síncrono para que a última alteração seja gravada mesmo ao fechar a janela.
ipcMain.on('salvar', (ev, dados) => {
  try {
    salvar(dados);
    ev.returnValue = null;
  } catch (e) {
    ev.returnValue = e.message;
  }
});

ipcMain.handle('carregar', () => carregar());

// A barra de título do Windows acompanha a cor do app.
function aplicarTema(tema) {
  nativeTheme.themeSource = tema === 'branco' ? 'light' : 'dark';
  janela?.setBackgroundColor(tema === 'branco' ? '#f4f2ee' : '#0b0906');
}
ipcMain.on('tema', (_ev, tema) => aplicarTema(tema));

ipcMain.handle('fazer-copia', async (_ev, dados, nome) => {
  const { canceled, filePath } = await dialog.showSaveDialog(janela, {
    title: 'Salvar cópia de segurança',
    defaultPath: path.join(app.getPath('documents'), nome),
    filters: [{ name: 'Cópia de segurança', extensions: ['json'] }],
  });
  if (canceled || !filePath) return { cancelado: true };
  try {
    fs.writeFileSync(filePath, JSON.stringify(dados, null, 2));
    return { caminho: filePath };
  } catch (e) {
    return { erro: e.message };
  }
});

ipcMain.handle('abrir-copia', async () => {
  const { canceled, filePaths } = await dialog.showOpenDialog(janela, {
    title: 'Escolher cópia de segurança',
    defaultPath: app.getPath('documents'),
    properties: ['openFile'],
    filters: [{ name: 'Cópia de segurança', extensions: ['json', 'bak'] }],
  });
  if (canceled || !filePaths.length) return { cancelado: true };
  return { dados: lerJson(filePaths[0]), nome: path.basename(filePaths[0]) };
});

// Guarda os contratos atuais antes de a restauração os substituir.
ipcMain.handle('guardar-atuais', (_ev, dados) => {
  try {
    const destino = path.join(app.getPath('userData'), `antes-de-restaurar-${Date.now()}.json`);
    fs.writeFileSync(destino, JSON.stringify(dados, null, 2));
    return { caminho: destino };
  } catch (e) {
    return { erro: e.message };
  }
});

// Só o CEP é enviado. O segundo serviço entra quando o primeiro não responde.
const SERVICOS_CEP = [
  {
    nome: 'ViaCEP',
    url: (d) => `https://viacep.com.br/ws/${d}/json/`,
    ler: (j) => !j.erro && { rua: j.logradouro, bairro: j.bairro, cidade: j.localidade, uf: j.uf },
  },
  {
    nome: 'BrasilAPI',
    url: (d) => `https://brasilapi.com.br/api/cep/v1/${d}`,
    // Este serviço às vezes inventa um endereço para CEP inexistente; o estado denuncia.
    ler: (j, d) => Util.ufDoCep(d) === j.state && { rua: j.street, bairro: j.neighborhood, cidade: j.city, uf: j.state },
  },
];

ipcMain.handle('buscar-cep', async (_ev, cep) => {
  const d = String(cep).replace(/\D/g, '');
  if (d.length !== 8) return { erro: 'nao-encontrado' };
  for (const servico of [...SERVICOS_CEP, SERVICOS_CEP[0]]) {
    try {
      const r = await net.fetch(servico.url(d), { signal: AbortSignal.timeout(4500) });
      if (r.status === 404) return { erro: 'nao-encontrado' };
      if (r.ok) {
        const e = servico.ler(await r.json(), d);
        if (!e || !e.cidade) return { erro: 'nao-encontrado' };
        return { rua: e.rua || '', bairro: e.bairro || '', cidade: e.cidade, uf: e.uf || '' };
      }
      console.error(`Busca de CEP, ${servico.nome}: resposta ${r.status}`);
    } catch (e) {
      console.error(`Busca de CEP, ${servico.nome}:`, e.message);
    }
  }
  return { erro: 'sem-resposta' };
});

// A chave é cifrada pelo Windows para o usuário atual e nunca volta para a tela.
ipcMain.handle('guardar-chave', (_ev, chave) => {
  try {
    if (!chave) { fs.rmSync(arquivoChave(), { force: true }); return {}; }
    if (!safeStorage.isEncryptionAvailable()) return { erro: 'Este computador não permite guardar a chave com segurança.' };
    fs.writeFileSync(arquivoChave(), safeStorage.encryptString(chave));
    return {};
  } catch (e) {
    return { erro: e.message };
  }
});

ipcMain.handle('aprimorar', (_ev, itens, tom) => {
  let chave;
  try {
    chave = safeStorage.decryptString(fs.readFileSync(arquivoChave()));
  } catch {
    return { erro: 'Não foi possível ler a chave guardada. Informe a chave de novo.', chave: true };
  }
  return IA.aprimorar(chave, itens, tom);
});

ipcMain.handle('copiar-pedido', (_ev, itens, tom) => {
  clipboard.writeText(IA.pedido(itens, tom));
  shell.openExternal('https://claude.ai/new');
});

ipcMain.handle('abrir-pagina-chave', () => { shell.openExternal('https://platform.claude.com/settings/keys'); });

ipcMain.handle('gerar-pdf', async (_ev, nome) => {
  const { canceled, filePath } = await dialog.showSaveDialog(janela, {
    title: 'Salvar contrato em PDF',
    defaultPath: path.join(app.getPath('documents'), nome),
    filters: [{ name: 'PDF', extensions: ['pdf'] }],
  });
  if (canceled || !filePath) return { cancelado: true };
  try {
    const pdf = await janela.webContents.printToPDF({ preferCSSPageSize: true, printBackground: true });
    fs.writeFileSync(filePath, pdf);
  } catch (e) {
    const aberto = e.code === 'EBUSY' || e.code === 'EPERM';
    return { erro: aberto ? 'O arquivo está aberto em outro programa. Feche-o e tente de novo.' : e.message };
  }
  shell.openPath(filePath);
  return { caminho: filePath };
});

ipcMain.handle('imprimir', () => new Promise((ok) => {
  janela.webContents.print({ pageSize: 'A4', margins: { marginType: 'none' } }, (feito, motivo) => {
    ok(feito || /cancel/i.test(motivo) ? {} : { erro: motivo });
  });
}));

function abrir() {
  janela = new BrowserWindow({
    width: 1360,
    height: 860,
    minWidth: 980,
    minHeight: 620,
    show: false,
    backgroundColor: '#0b0906',
    webPreferences: { preload: path.join(__dirname, 'preload.js') },
  });
  janela.once('ready-to-show', () => { janela.maximize(); janela.show(); });
  janela.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  janela.webContents.on('will-navigate', (ev) => ev.preventDefault());
  // Botão direito: recortar, copiar e colar nos campos.
  janela.webContents.on('context-menu', (_ev, p) => {
    if (!p.isEditable && !p.selectionText) return;
    Menu.buildFromTemplate([
      { label: 'Recortar', role: 'cut', enabled: p.isEditable },
      { label: 'Copiar', role: 'copy' },
      { label: 'Colar', role: 'paste', enabled: p.isEditable },
      { label: 'Selecionar tudo', role: 'selectAll' },
    ]).popup();
  });
  janela.loadFile(path.join(__dirname, 'src', 'index.html'));
}

// Duas janelas gravando o mesmo arquivo perderiam contratos.
if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (!janela) return;
    if (janela.isMinimized()) janela.restore();
    janela.focus();
  });
  app.whenReady().then(() => {
    Menu.setApplicationMenu(null);
    abrir();
    aplicarTema(lerJson(arquivo())?.tema);
  });
  app.on('window-all-closed', () => app.quit());
}
