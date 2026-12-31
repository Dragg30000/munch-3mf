// Conversion toute seule d'un 3MF de MakerWorld (0.20.0, check_0200.py). Usage : node render_0200.js <page.html> <donnees> <captures>
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const [page, dataDir, outDir] = process.argv.slice(2);
const load = n => JSON.parse(fs.readFileSync(path.join(dataDir, n)));
const fail = (m, x) => { console.error('ECHEC :', m, x === undefined ? '' : JSON.stringify(x)); process.exitCode = 1; };
fs.mkdirSync(outDir, { recursive: true });
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const pg = await b.newPage({ viewport: { width: 1280, height: 900 } });
  const errors = []; pg.on('pageerror', e => errors.push(String(e)));
  await pg.addInitScript(() => { window.__sent = []; window.__h = []; window.orca = { postMessage: m => window.__sent.push(m), onMessage: f => window.__h.push(f), close: () => {} }; });
  const msg = m => pg.evaluate(m => window.__h.forEach(f => f(m)), m);
  const sent = c => pg.evaluate(c => window.__sent.filter(x => x.command == c).length, c);
  const state = load('state.json'), full = load('an.json');
  // 4 couleurs au plus, pour les 4 tetes : rien a choisir
  const few = a => { a = JSON.parse(JSON.stringify(a)); a.files[0].slots = a.files[0].slots.slice(0, 4);
    a.files[0].slots.forEach(s => { const p = a.profiles[s.base]; if (p) s.type = p.base; }); a.filaments.forEach(f => { f.type = f.base = 'PLA'; }); a.multiace = false; return a; };
  const start = async (a, auto = 'on', st = state) => { await pg.goto('file://' + path.resolve(page)); await msg(Object.assign({}, st, { lang: 'fr', news: [], auto })); await msg(a); await msg({ command: 'auto', token: a.token }); };
  const simple = few(full);
  await start(simple); await pg.waitForTimeout(500);
  if (await sent('convert') || !(await pg.innerText('body')).includes('Clique n\'importe où')) fail('attente annoncée');
  await pg.screenshot({ path: path.join(outDir, 'auto_fr.png') });
  await pg.waitForTimeout(2000);
  if (await sent('convert') != 1 || await sent('auto_wait')) fail('converti une fois', await pg.evaluate(() => window.__sent.map(x => x.command)));
  await start(simple); await pg.waitForTimeout(500); await pg.mouse.click(640, 5); await pg.waitForTimeout(2200);
  if (await sent('convert') || !(await pg.innerText('body')).includes('À toi de jouer')) fail('arrêté par un clic');
  await start(Object.assign({}, full, { multiace: false })); await pg.waitForTimeout(2500);
  if (await sent('convert') || await sent('auto_wait') != 1) fail('7 couleurs, 4 têtes : attend');
  await pg.screenshot({ path: path.join(outDir, 'attend_fr.png') });
  const ace = JSON.parse(JSON.stringify(full)); ace.multiace = true;
  const petg = ace.filaments.filter(f => f.base != 'PLA').map(f => f.index);
  ace.files[0].slots = ace.files[0].slots.filter(s => !s.src.some(i => petg.includes(i)));
  await start(ace); await pg.waitForTimeout(2500);
  if (ace.files[0].slots.length < 5 || await sent('convert') != 1) fail('multiACE, 6 couleurs : converti', ace.files[0].slots.length);
  await start(simple, 'on', Object.assign({}, state, { saved: null })); await pg.waitForTimeout(2500);
  if (await sent('convert') || await sent('auto_wait') != 1) fail('sans réglages mémorisés : attend');
  // 0.21.0
  await start(simple, 'none', Object.assign({}, state, { spools: 'on' }));
  await pg.evaluate(() => document.getElementById('dlg').classList.remove('hidden'));
  if (!await pg.isChecked('#sbOpt') || !await pg.isVisible('#sbRow')) fail('case des bobines'); await pg.locator('#sbRow').scrollIntoViewIfNeeded(); await pg.screenshot({ path: path.join(outDir, 'bobines_fr.png') });
  await pg.click('#sbOpt'); if (await pg.evaluate(() => (window.__sent.find(x => x.command == 'spools_opt') || {}).on) !== false) fail('case des bobines envoyée');
  // Reglages
  await start(simple, 'none'); if (await pg.evaluate(() => !document.getElementById('auRow').classList.contains('hidden'))) fail('autre système : pas de case');
  await start(simple, 'off'); await pg.evaluate(() => { document.getElementById('dlg').classList.remove('hidden'); });
  if (await pg.isChecked('#auOpt')) fail('case décochée');
  await pg.click('#auOpt'); if (await pg.evaluate(() => (window.__sent.find(x => x.command == 'auto_open') || {}).on) !== true) fail('case envoyée');
  await pg.screenshot({ path: path.join(outDir, 'reglages_fr.png') });
  if (errors.length) fail('erreurs de page', errors);
  console.log(process.exitCode ? 'ECHEC' : 'ok'); await b.close();
})();
