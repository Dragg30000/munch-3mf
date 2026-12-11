// 0.15.0 (issue #2) dans Chrome : numero du filament au choix, dans l'onglet et le panneau (vrais messages du plugin, check_0150.py).
// Clic sur le numero d'une couleur -> petite grille des numeros ; un numero pris : echange ; au-dela : cases libres ajoutees.
// Usage : node render_0150.js <page.html> <panel.html> <dossier_donnees> <dossier_captures>
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const [pageFile, panelFile, dataDir, outDir] = process.argv.slice(2);
const fail = (msg, x) => { console.error('ECHEC :', msg, x === undefined ? '' : JSON.stringify(x).slice(0, 1500)); process.exit(1); };
const load = n => JSON.parse(fs.readFileSync(path.join(dataDir, n)));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
fs.mkdirSync(outDir, { recursive: true });
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const bridge = () => {
    window.__sent = []; window.__handlers = [];
    window.orca = { postMessage: m => window.__sent.push(JSON.parse(JSON.stringify(m))), onMessage: f => window.__handlers.push(f), close: () => {} };
    window.__recv = m => window.__handlers.forEach(f => f(JSON.parse(JSON.stringify(m))));
  };
  const state = load('state.json'), hello = load('hello.json'), an = load('analysis.json');
  const S0 = an.files[0].slots, src = i => S0[i].src, out = {};
  const PINK = S0.findIndex(s => s.color === '#FF2DD4');
  if (PINK < 4) fail('rose attendu après les têtes', S0.map(s => s.color));
  // ---- onglet
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1.5 });
  const errors = []; page.on('pageerror', e => errors.push(String(e)));
  await page.addInitScript(bridge);
  await page.goto('file://' + path.resolve(pageFile));
  await page.evaluate(() => document.fonts.ready);
  const recv = m => page.evaluate(m => window.__recv(m), m);
  const lastPlan = async () => (await page.evaluate(() => window.__sent)).filter(m => m.command === 'plan').slice(-1)[0];
  const nums = () => page.evaluate(() => [...document.querySelectorAll('#analysis .tr .num')].map(e => e.textContent));
  await recv(state); await recv(an);
  if ((await page.locator('#analysis button.numb').count()) !== S0.length) fail('onglet : un bouton numéro par ligne');
  await page.locator('#analysis button.numb').nth(PINK).click();
  if (!(await page.isVisible('#numPop'))) fail('onglet : la grille des numéros s\'ouvre');
  const cells = await page.evaluate(() => [...document.querySelectorAll('#numPop button')].map(b => [b.textContent, b.className]));
  if (cells.length !== 16 || cells[PINK][1].indexOf('on') < 0) fail('onglet : 16 numéros, le sien marqué', cells);
  await page.screenshot({ path: path.join(outDir, '1_onglet_numeros.png') });
  await page.keyboard.press('Escape');
  if (await page.isVisible('#numPop')) fail('onglet : Échap ferme');
  // rose -> 1 : échange avec la couleur de la tête 1
  await page.locator('#analysis button.numb').nth(PINK).click();
  await page.click('#numPop button[data-k="1"]');
  let p = await lastPlan();
  if (!same(p.files[0].slots[0].src, src(PINK)) || !same(p.files[0].slots[PINK].src, src(0))) fail('onglet : rose en 1, l\'ancien 1 à sa place', p.files[0].slots);
  if (!same(await nums(), S0.map((_, i) => String(i + 1)))) fail('onglet : numéros 1..n', await nums());
  // la couleur 2 -> 10 : cases libres ajoutées jusqu'à 10
  await page.locator('#analysis button.numb').nth(1).click();
  await page.click('#numPop button[data-k="10"]');
  p = await lastPlan();
  const sl = p.files[0].slots;
  if (sl.length !== 10 || !same(sl[9].src, src(1)) || sl[1].src.length || sl.slice(S0.length, 9).some(s => s.src.length)) fail('onglet : couleur 2 en 10, cases libres entre', sl);
  out.tab = p.files; out.tab_want = { pink: 0, moved: 9, src2: src(1), srcp: src(PINK) };
  await page.screenshot({ path: path.join(outDir, '2_onglet_apres.png'), fullPage: true });
  if (errors.length) fail('onglet : erreurs JavaScript', errors);
  // ---- panneau
  const pan = await browser.newPage({ viewport: { width: 340, height: 900 }, deviceScaleFactor: 2 });
  const perr = []; pan.on('pageerror', e => perr.push(String(e)));
  await pan.addInitScript(bridge);
  await pan.goto('file://' + path.resolve(panelFile));
  await pan.evaluate(() => document.fonts.ready);
  const precv = m => pan.evaluate(m => window.__recv(m), m);
  const plast = async () => (await pan.evaluate(() => window.__sent)).filter(m => m.command === 'plan').slice(-1)[0];
  await precv(hello); await precv(Object.assign({}, an, { replay: true }));
  const nb = pan.locator('#map button.numb');
  if ((await nb.count()) < 3) fail('panneau : boutons numéro', await nb.count());
  const pinkBtn = pan.locator('#map button.numb[data-ns="' + PINK + '"]');
  await pinkBtn.click();
  const box = await pan.evaluate(() => { const r = document.getElementById('numPop').getBoundingClientRect(); return [r.left, r.right, innerWidth]; });
  if (box[0] < 0 || box[1] > box[2] + 0.5) fail('panneau : la grille tient dans la largeur', box);
  await pan.screenshot({ path: path.join(outDir, '3_panneau_numeros.png') });
  await pan.click('#numPop button[data-k="2"]');
  const pp = await plast();
  if (!pp || !same(pp.files[0].slots[1].src, src(PINK)) || !same(pp.files[0].slots[PINK].src, src(1))) fail('panneau : rose en 2, échange', pp && pp.files[0].slots);
  out.panel = pp.files; out.panel_want = { pink: 1 };
  if (perr.length) fail('panneau : erreurs JavaScript', perr);
  fs.writeFileSync(path.join(dataDir, 'sent.json'), JSON.stringify(out));
  await browser.close();
  console.log('numéros OK');
})().catch(e => fail(String(e && e.stack || e)));
