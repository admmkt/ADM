/* Monta o PWA em dist/pwa: a pasta src do app, mais o que é próprio do navegador. */
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const esbuild = require('esbuild');

const raiz = path.join(__dirname, '..');
const saida = path.join(raiz, 'dist', 'pwa');
const noSaida = (...p) => path.join(saida, ...p);

function trocar(texto, de, para) {
  if (texto.split(de).length !== 2) throw new Error(`Esperava encontrar uma vez: ${de}`);
  return texto.replace(de, () => para);
}

fs.rmSync(saida, { recursive: true, force: true });
fs.cpSync(path.join(raiz, 'src'), saida, { recursive: true });
fs.cpSync(__dirname, saida, { recursive: true, filter: (f) => !['gerar.js', 'libs.js'].includes(path.basename(f)) });
esbuild.buildSync({
  entryPoints: [path.join(__dirname, 'libs.js')],
  outfile: noSaida('libs.js'),
  bundle: true,
  minify: true,
  format: 'iife',
  target: ['safari16.4', 'chrome111'],
  external: ['html2canvas', 'dompurify', 'canvg'], // recursos do jsPDF que o app não usa
  legalComments: 'eof',
});

let html = fs.readFileSync(noSaida('index.html'), 'utf8');
html = trocar(html, "style-src 'self' 'unsafe-inline'; font-src 'self'", "style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self'; manifest-src 'self'; worker-src 'self'; connect-src 'self' https://viacep.com.br https://brasilapi.com.br https://api.anthropic.com");
html = trocar(html, '<link rel="stylesheet" href="app.css">', `<link rel="stylesheet" href="app.css">
<link rel="stylesheet" href="pwa.css">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" href="icones/icone-192.png">
<link rel="apple-touch-icon" href="icones/icone-apple.png">
<meta name="theme-color" content="#0b0906">
<meta name="robots" content="noindex">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Contratos">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">`);
html = trocar(html, '<script src="app.js"></script>', ['cep.js', 'libs.js', 'pdf.js', 'api-web.js', 'app.js'].map((s) => `<script src="${s}"></script>`).join('\n'));
fs.writeFileSync(noSaida('index.html'), html);

// Sem o arquivo da fonte própria, tira a referência para o navegador não procurar por ela a cada abertura.
if (!fs.existsSync(noSaida('fontes', 'PiresTrilha-Bold.woff2'))) {
  const css = fs.readFileSync(noSaida('app.css'), 'utf8');
  fs.writeFileSync(noSaida('app.css'), css.replace(/^@font-face \{ font-family: "Pires Trilha".*\n/m, ''));
}

const arquivos = fs.readdirSync(saida, { recursive: true, withFileTypes: true })
  .filter((f) => f.isFile() && !['_headers', 'sw.js'].includes(f.name) && !f.name.endsWith('.txt'))
  .map((f) => path.relative(saida, path.join(f.parentPath, f.name)).replaceAll('\\', '/')).sort();
const resumo = crypto.createHash('sha256');
for (const a of arquivos) resumo.update(a).update(fs.readFileSync(noSaida(a)));
const sw = fs.readFileSync(noSaida('sw.js'), 'utf8');
fs.writeFileSync(noSaida('sw.js'), trocar(trocar(sw, '__VERSAO__', `contratos-${resumo.digest('hex').slice(0, 12)}`),
  '__ARQUIVOS__', JSON.stringify(arquivos.map((a) => (a === 'index.html' ? './' : a)))));
console.log(`PWA em ${path.relative(raiz, saida)}: ${arquivos.length} arquivos.`);
