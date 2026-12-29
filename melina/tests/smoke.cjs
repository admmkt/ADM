/* Teste do app no Chromium: node tests/smoke.cjs (precisa do Playwright) */
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), assert = require('assert');
const root = path.join(__dirname, '../www'), shots = process.env.SHOTS;
const MIME = { '.html':'text/html', '.js':'text/javascript', '.json':'application/json', '.png':'image/png', '.woff2':'font/woff2' };

(async () => {
  const server = http.createServer((q, r) => {
    let f = q.url.split('?')[0]; if (f === '/') f = '/index.html';
    fs.readFile(path.join(root, f), (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': MIME[path.extname(f)] || 'text/plain' }); r.end(d); });
  }).listen(0);
  const url = `http://localhost:${server.address().port}/index.html`;
  const browser = await chromium.launch();
  const errors = [];
  const newPage = async (now, opts = {}) => {
    const ctx = await browser.newContext({ timezoneId:'America/Sao_Paulo', locale:'pt-BR', viewport:{ width:390, height:844 }, serviceWorkers:'block', ...opts });
    const p = await ctx.newPage(); p.setDefaultTimeout(8000);
    p.on('pageerror', e => errors.push(e.message));
    p.on('console', m => m.type() === 'error' && errors.push(m.text()));
    if (now) await p.clock.install({ time:new Date(now) });
    return p;
  };
  const ok = m => console.log('ok  ' + m);
  const shot = async (p, n) => { if (shots) { await p.addStyleTag({ content:'*{animation:none!important}' }); await p.screenshot({ path:path.join(shots, n + '.png'), fullPage:true }); } };
  const seed = (p, extra) => p.addInitScript(s => { if (!localStorage.melinaAppState_v1) localStorage.melinaAppState_v1 = JSON.stringify(s); },
    { baby:{ name:'Sofia', birth:'2026-06-10', icon:'🐝' }, events:[], ...extra });
  const at = s => new Date(s + '-03:00').toISOString();

  // --- cadastro e idade ---
  let p = await newPage('2026-12-10T15:00:00-03:00');
  let alerts = []; p.on('dialog', d => { alerts.push(d.message()); d.accept(); });
  await p.goto(url);
  await shot(p, '0-cadastro');
  await p.fill('#ob-name', 'Sofia'); await p.fill('#ob-birth', '2027-01-01'); await p.click('text=Começar');
  assert.match(alerts.pop(), /futuro/);
  await p.fill('#ob-birth', '2026-06-10'); await p.click('text=Começar');
  assert.equal(await p.textContent('#tb-age'), '6 meses');
  ok('cadastro valida data; idade certa no dia do aniversário mensal');
  assert.equal(await p.evaluate(() => predictNextSleep()), null);
  ok('sem histórico não inventa previsão');

  // --- validações, edição, desfazer, injeção ---
  await p.evaluate(() => openEventModal('nap'));
  await p.fill('#ev-start', '2026-12-10T14:00'); await p.fill('#ev-end', '2026-12-10T13:00'); await p.click('text=Salvar >> visible=true');
  assert.match(alerts.pop(), /depois do início/);
  await p.fill('#ev-end', '2026-12-10T14:40'); await p.fill('#ev-note', '<img src=x onerror="window.hacked=1">'); await p.click('text=Salvar >> visible=true');
  await p.click('[data-view=tracker]');
  assert.match(await p.textContent('#tracker-list'), /<img src=x/);
  assert.equal(await p.evaluate(() => window.hacked), undefined);
  ok('fim antes do início é recusado; nota não vira HTML');
  await p.click('#tracker-list >> text=Editar'); await p.fill('#ev-end', '2026-12-10T14:50'); await p.fill('#ev-note', ''); await p.click('text=Salvar >> visible=true');
  assert.match(await p.textContent('#tracker-list'), /50min/);
  await p.click('#tracker-list >> text=Excluir'); assert.equal(await p.evaluate(() => state.events.length), 0);
  await p.click('text=Desfazer'); assert.equal(await p.evaluate(() => state.events.length), 1);
  ok('editar e desfazer exclusão');

  // --- cronômetro conta no resumo ---
  await p.click('[data-view=home]'); await p.click('#mini-play'); await p.clock.runFor(20 * 60000);
  assert.equal(await p.textContent('#sum-sleep'), '1h 10min');
  assert.equal(await p.textContent('#sum-naps'), '2');
  await p.click('#mini-play'); assert.equal(await p.evaluate(() => state.activeTimer), null);
  ok('sono em andamento entra no resumo de hoje');

  // --- perfil, backup e restauração ---
  await p.click('.topbar-baby'); await p.fill('#st-name', 'Maria'); await shot(p, '5-perfil'); await p.click('text=Salvar perfil');
  assert.match(await p.textContent('#tb-name'), /Maria/);
  await p.click('.topbar-baby');
  const [dl] = await Promise.all([p.waitForEvent('download'), p.click('text=Fazer backup')]);
  const file = await dl.path();
  const p2 = await newPage(); p2.on('dialog', d => { alerts.push(d.message()); d.accept(); });
  await p2.goto(url);
  await p2.setInputFiles('#backup-file', { name:'x.json', mimeType:'application/json', buffer:Buffer.from('{"a":1}') });
  await p2.waitForTimeout(100); assert.match(alerts.pop(), /não é um backup/);
  await p2.setInputFiles('#backup-file', file); await p2.waitForSelector('#onboarding', { state:'hidden' });
  assert.equal(await p2.evaluate(() => state.baby.name + state.events.length), 'Maria2');
  ok('backup e restauração em outro aparelho');

  // --- noites ---
  const events = [
    { id:'a', type:'night', start:at('2026-12-08T20:00'), end:at('2026-12-09T01:00') },
    { id:'b', type:'night', start:at('2026-12-09T01:20'), end:at('2026-12-09T06:00') },
    { id:'c', type:'nap', start:at('2026-12-09T08:20'), end:at('2026-12-09T09:20') },
    { id:'d', type:'night', start:at('2026-12-09T20:30'), end:at('2026-12-10T06:30') },
    { id:'e', type:'nap', start:at('2026-12-10T08:45'), end:at('2026-12-10T09:30') },
    { id:'f', type:'feed', subtype:'Peito', start:at('2026-12-10T09:40'), end:null },
    { id:'g', type:'feed', subtype:'Sólidos', start:at('2026-12-10T10:00'), end:null },
    { id:'h', type:'diaper', subtype:'Molhada', start:at('2026-12-10T10:05'), end:null, note:'tudo certo' }];
  p = await newPage('2026-12-10T10:30:00-03:00'); await seed(p, { events }); await p.goto(url);
  const r = await p.evaluate(() => ({ bed:estimateBedtime(), ww:currentWakeWindow(), hoje:sleepMsOnDay(new Date())/3600000,
    ontem:sleepMsOnDay(shiftDays(new Date(), -1))/3600000 }));
  assert.equal(r.bed, 8.25);                 // 20h15
  assert.equal(r.hoje, 7.25);                // 6h30 da noite + 45min
  assert(Math.abs(r.ontem - (1 + 4 + 40/60 + 1 + 3.5)) < 1e-6);
  assert(r.ww > 130, 'despertar noturno não pode encurtar a janela: ' + r.ww);
  assert.equal(await p.textContent('#sum-feeds'), '1');
  ok('hora de dormir, janela de vigília e sono dividido à meia-noite');
  await shot(p, '1-inicio');
  await p.click('[data-view=trends]');
  assert.deepEqual(await p.evaluate(() => chartWakings.data.datasets[0].data), [0,0,0,0,1,0,0]);
  await p.waitForTimeout(100); await p.clock.runFor(2000); await shot(p, '3-tendencias');
  ok('gráfico de despertares conta interrupções, não blocos');
  await p.click('#theme-toggle'); await p.clock.runFor(2000); await shot(p, '3-tendencias-escuro');
  for (const v of ['home', 'tracker', 'sounds', 'courses']) { await p.click(`[data-view=${v}]`); await shot(p, '4-escuro-' + v); }
  await p.evaluate(() => { switchView('tracker'); openEventModal('feed'); }); await p.keyboard.press('Escape');
  assert(await p.isHidden('#event-modal'));

  // --- sons ---
  p = await newPage(); await seed(p); await p.goto(url); await p.click('[data-view=sounds]');
  for (const id of await p.evaluate(() => SOUNDS.map(s => s.id))) await p.click(`#sc-card-${id} .sound-toggle`);
  await p.click('#sc-card-birds .sound-toggle'); await p.waitForTimeout(4000);
  const n = await p.evaluate(() => activeNodes.length); assert(n < 8, 'nós acumulados: ' + n);
  await p.fill('#sc-volume', '20'); assert.equal(await p.evaluate(() => +activeNodes._mainGain.gain.value.toFixed(2)), 0.2);
  await p.selectOption('#sc-timer', '15'); assert(await p.evaluate(() => !!sleepTimerHandle));
  await p.click('.stopbtn'); assert(await p.isHidden('#sound-controls'));
  ok('8 sons tocam, sem acúmulo de memória; volume e timer valem durante a reprodução');

  // --- app Android (Capacitor simulado) ---
  p = await newPage('2026-12-10T10:30:00-03:00', { });
  await seed(p, { events });
  await p.addInitScript(() => {
    window.calls = []; window.listeners = {};
    const plug = (name, res) => new Proxy({}, { get:(_, m) => (a, cb) => {
      if (m === 'addListener') { listeners[name + '.' + a] = cb; return Promise.resolve(); }
      calls.push([m, JSON.parse(JSON.stringify(a || {}))]); return Promise.resolve(res[m] || {}); } });
    window.Capacitor = { isNativePlatform:() => true, Plugins:{ App:plug('App', {}), MelinaSound:plug('MelinaSound', {}), Filesystem:plug('Fs', { writeFile:{ uri:'file:///x' } }), Share:plug('Share', {}),
      LocalNotifications:plug('LN', { requestPermissions:{ display:'granted' }, checkExactNotificationSetting:{ exact_alarm:'granted' } }) } };
  });
  await p.goto(url); await p.click('#alarm-toggle'); await p.waitForFunction(() => calls.some(c => c[0] === 'schedule'));
  const sch = await p.evaluate(() => ({ all:calls.filter(c => c[0] === 'schedule'), at:predictNextSleep().predicted.toISOString() }));
  assert.equal(sch.all.length, 1); assert.equal(sch.all[0][1].notifications[0].schedule.at, sch.at);
  await p.evaluate(() => calls.length = 0); await p.click('#mini-play'); await p.waitForFunction(() => calls.some(c => c[0] === 'cancel'));
  assert(!await p.evaluate(() => calls.some(c => c[0] === 'schedule')));
  ok('Android: alarme agendado no sistema uma vez e cancelado quando o bebê dorme');
  await p.click('[data-view=sounds]'); await p.click('#sc-card-pink .sound-toggle');
  assert(await p.evaluate(() => calls.some(c => c[0] === 'start')));
  await p.evaluate(() => listeners['MelinaSound.stopRequested']()); assert(await p.isHidden('#sound-controls'));
  await p.evaluate(() => listeners['App.backButton']()); assert(await p.isVisible('#view-home'));
  await p.evaluate(() => listeners['App.backButton']()); assert(await p.evaluate(() => calls.some(c => c[0] === 'minimizeApp')));
  await p.evaluate(() => exportBackup()); assert(await p.evaluate(() => calls.some(c => c[0] === 'share')));
  ok('Android: som em 2º plano, botão voltar e backup');

  // --- despertar noturno e alarme velho ---
  p = await newPage('2026-12-11T02:00:00-03:00');
  await seed(p, { alarmEnabled:true, events:[{ id:'n', type:'night', start:at('2026-12-10T20:00'), end:at('2026-12-11T01:40') }] }); await p.goto(url);
  assert.equal(await p.textContent('#home-state-label'), 'DESPERTAR NOTURNO'); await p.clock.runFor(3 * 3600000 - 60000);
  assert(await p.isHidden('#alarm-banner')); ok('acordar às 2h não arma alarme de soneca');
  p = await newPage('2026-12-10T15:00:00-03:00'); await seed(p, { alarmEnabled:true, events }); await p.goto(url);
  assert(await p.isHidden('#alarm-banner')); ok('reabrir o app horas depois não dispara alarme velho');
  p = await newPage('2026-12-10T10:30:00-03:00'); await seed(p, { alarmEnabled:true, events }); await p.goto(url); await p.clock.runFor(3 * 3600000);
  assert(await p.isVisible('#alarm-banner')); ok('na web o alarme dispara na hora prevista');

  // --- dados antigos/corrompidos e offline ---
  p = await newPage(); await p.addInitScript(() => localStorage.melinaAppState_v1 = '{quebrado'); await p.goto(url);
  assert(await p.isVisible('#onboarding')); assert.equal(await p.evaluate(() => localStorage.melinaAppState_v1_corrompido), '{quebrado');
  p = await newPage(null, { serviceWorkers:'allow' }); await seed(p); await p.goto(url);
  await p.evaluate(() => navigator.serviceWorker.ready); await p.waitForTimeout(500); await p.reload(); await p.context().setOffline(true); await p.reload();
  assert.equal(await p.evaluate(() => typeof Chart), 'function'); assert.match(await p.textContent('#tb-name'), /Sofia/);
  ok('dados corrompidos são preservados; abre sem internet');

  assert.deepEqual(errors, []); ok('nenhum erro no console');
  await browser.close(); server.close();
})().catch(e => { console.error('FALHOU', e); process.exit(1); });
