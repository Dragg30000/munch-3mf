// Captures 0.17.0 (make_0170_captures.py) : la fenetre « a la main » (tous les morceaux, toutes les plaques),
// la fete de fin, la piece reconstruite avec son apercu et « Reduire a … % ».
// Usage : node render_0170_captures.js <page.html> <dossier_donnees> <dossier_captures> [chemin_chrome]
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const [pageFile, dataDir, outDir, chrome] = process.argv.slice(2);
const fail = (msg, x) => { console.error('ECHEC :', msg, x === undefined ? '' : JSON.stringify(x).slice(0, 800)); process.exit(1); };
const load = n => JSON.parse(fs.readFileSync(path.join(dataDir, n)));
fs.mkdirSync(outDir, { recursive: true });

(async () => {
  const browser = await chromium.launch({ executablePath: chrome || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const pg = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const errors = []; pg.on('pageerror', e => errors.push(String(e)));
  await pg.addInitScript(() => {
    window.__sent = []; window.__handlers = [];
    window.orca = { postMessage: m => window.__sent.push(JSON.parse(JSON.stringify(m))), onMessage: f => window.__handlers.push(f), close: () => {} };
    window.__recv = m => window.__handlers.forEach(f => f(JSON.parse(JSON.stringify(m))));
  });
  await pg.goto('file://' + path.resolve(pageFile));
  await pg.evaluate(() => document.fonts.ready);
  const state = load('state.json'), an = load('an.json'), an2 = load('an2.json'), pv1 = load('pv1.json'), pv2 = load('pv2.json');
  await pg.evaluate(m => window.__recv(m), state);
  await pg.evaluate(m => window.__recv(m), an);
  await pg.evaluate(m => window.__recv(m), { command: 'preview', token: an.token, plates: pv1 });
  await pg.waitForTimeout(400);
  await pg.click('#notes button.rbm');
  await pg.click('#rbAll');
  await pg.waitForTimeout(200);
  await pg.screenshot({ path: path.join(outDir, '22_fenetre.png') });
  await pg.click('#rbGo');
  await pg.evaluate(t => window.__recv({ command: 'progress', text: '…', token: t, frac: 0.6 }), an.token);
  await pg.evaluate(m => window.__recv(m), an2);
  await pg.evaluate(m => window.__recv(m), { command: 'preview', token: an.token, plates: pv2 });
  await pg.waitForTimeout(3700);     // U1 rote les confettis
  if (!(await pg.$('#rbParty .tx'))) fail('fete');
  await pg.screenshot({ path: path.join(outDir, '24_fete.png') });
  await pg.click('#rbParty');
  await pg.waitForTimeout(700);
  if (!(await pg.$('#notes button.rbs'))) fail('bouton Reduire');
  await pg.screenshot({ path: path.join(outDir, '23_reconstruite.png') });
  if (errors.length) fail('erreurs JavaScript', errors);
  await browser.close();
})();
