'use strict';
// Gera dist/CameraOBS.exe: o Node.js oficial com o programa e as páginas embutidos.
// Uso: npm run exe            (Windows x64, funciona em qualquer sistema)
//      npm run exe -- local   (para o sistema atual, útil em testes)
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { execFileSync } = require('child_process');
const esbuild = require('esbuild');
const { inject } = require('postject');

const dist = path.join(__dirname, 'dist');
const local = process.argv[2] === 'local';

async function officialNode() {
  const base = `https://nodejs.org/dist/${process.version}`;
  const get = async (f) => {
    const r = await fetch(`${base}/${f}`);
    if (!r.ok) throw new Error(`${base}/${f}: HTTP ${r.status}`);
    return Buffer.from(await r.arrayBuffer());
  };
  const [exe, sums] = await Promise.all([get('win-x64/node.exe'), get('SHASUMS256.txt')]);
  const hash = crypto.createHash('sha256').update(exe).digest('hex');
  if (!sums.toString().includes(`${hash}  win-x64/node.exe`)) throw new Error('node.exe baixado não confere com o SHA-256 oficial');
  return exe;
}

// Alterar o node.exe invalida a assinatura digital dele; melhor sem assinatura
// do que com uma corrompida. Remove a tabela de certificados do cabeçalho PE.
function unsign(exe) {
  const optional = exe.readUInt32LE(0x3c) + 24;
  if (exe.readUInt16LE(optional) !== 0x20b) throw new Error('node.exe em formato inesperado (não é PE32+)');
  const entry = optional + 112 + 4 * 8;
  const start = exe.readUInt32LE(entry), size = exe.readUInt32LE(entry + 4);
  if (!size) return exe;
  if (start + size !== exe.length) throw new Error('Assinatura em posição inesperada no node.exe');
  exe.fill(0, entry, entry + 8);
  return exe.subarray(0, start);
}

(async () => {
  fs.mkdirSync(dist, { recursive: true });
  const at = (f) => path.join(dist, f);
  esbuild.buildSync({
    entryPoints: [path.join(__dirname, 'server.js')], outfile: at('pacote.js'),
    bundle: true, platform: 'node', target: 'node20', external: ['node:sea'],
  });
  fs.writeFileSync(at('sea.json'), JSON.stringify({
    main: at('pacote.js'), output: at('pacote.blob'),
    disableExperimentalSEAWarning: true, useSnapshot: false, useCodeCache: false,
    assets: Object.fromEntries(['celular.html', 'obs.html'].map((f) => [f, path.join(__dirname, 'public', f)])),
  }));
  execFileSync(process.execPath, ['--experimental-sea-config', at('sea.json')], { stdio: 'inherit' });
  const out = at(local && process.platform !== 'win32' ? 'CameraOBS' : 'CameraOBS.exe');
  fs.writeFileSync(out, local ? fs.readFileSync(process.execPath) : unsign(await officialNode()), { mode: 0o755 });
  await inject(out, 'NODE_SEA_BLOB', fs.readFileSync(at('pacote.blob')), {
    sentinelFuse: 'NODE_SEA_FUSE_fce680ab2cc467b6e072b8b5df1996b2',
  });
  console.log(`\nPronto: ${out} (${(fs.statSync(out).size / 1048576).toFixed(0)} MB)`);
})().catch((e) => { console.error(e); process.exit(1); });
