// Selecteur de couleur d'Orca de la 0.13.0 dans Chrome (messages reels du plugin, check_0130.py) : onglet et panneau.
// Usage : node render_0130.js <page.html> <panel.html> <dossier_donnees> <dossier_captures> [chemin_chrome]
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const [pageFile, panelFile, dataDir, outDir, chrome] = process.argv.slice(2);
const fail = (msg, x) => { console.error('ECHEC :', msg, x === undefined ? '' : JSON.stringify(x).slice(0, 1500)); process.exit(1); };
const load = n => JSON.parse(fs.readFileSync(path.join(dataDir, n)));
fs.mkdirSync(outDir, { recursive: true });
(async () => {
  const browser = await chromium.launch({ executablePath: chrome || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const bridge = () => {
    window.__sent = []; window.__handlers = [];
    window.orca = { postMessage: m => window.__sent.push(JSON.parse(JSON.stringify(m))), onMessage: f => window.__handlers.push(f), close: () => {} };
    window.__recv = m => window.__handlers.forEach(f => f(JSON.parse(JSON.stringify(m))));
  };
  const cpk = load('cpk.json'), T = cpk.strings;
  const frame = async pg => { const h = await pg.waitForSelector('.cpk iframe'); return h.contentFrame(); };
  const open = async (pg, sel, first) => {
    await pg.evaluate(() => { window.__sent.length = 0; });
    await pg.click(sel);
    if (first) {
      const s = await pg.evaluate(() => window.__sent);
      if (!s.some(m => m.command === 'cpk_open') || await pg.$('.cpk')) fail('premiere fois : textes demandes au plugin', s);
      await pg.evaluate(m => window.__recv(m), cpk);
    }
    await pg.waitForSelector('.cpk:not(.wait)', { timeout: 5000 });
    return frame(pg);
  };

  // ---- onglet
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1.5 });
  const errors = []; page.on('pageerror', e => errors.push(String(e)));
  await page.addInitScript(bridge);
  await page.goto('file://' + path.resolve(pageFile));
  await page.evaluate(() => document.fonts.ready);
  const recv = m => page.evaluate(m => window.__recv(m), m);
  await recv(load('state.json'));
  const an = load('an_dragon.json');
  await recv(an);
  const pick = 'input.pick[data-cf="0"][data-cs="1"]';
  let f = await open(page, pick, true);
  const opts = await f.$$eval('#paletteCombo option', o => o.filter(x => !x.hidden).map(x => x.textContent));
  if (opts[0] !== T['Basic Colors'] || opts.length !== 4) fail('listes du selecteur traduites (Uni / Degrade : 4 listes)', opts);
  const title = await page.textContent('.cpk .cpkh b');
  if (title !== T['Color Picker']) fail('titre', title);
  const box = await page.$eval('.cpk iframe', e => [e.offsetWidth, e.offsetHeight]);
  if (box[0] < 300 || box[1] < 300) fail('taille du cadre donnee par la page d\'Orca', box);
  // volet des listes ouvert, puis une couleur de base (Orange) et OK
  await f.click('#paletteToggle');
  let s = await page.evaluate(() => window.__sent);
  if (!s.some(m => m.command === 'cpk_ui' && m.ui.sidebar_open === true)) fail('volet retenu par le plugin', s);
  await f.click('#palette .color-item:nth-child(2)');
  if ((await f.inputValue('#hexInput')).toUpperCase() !== 'FF8000FF') fail('couleur de base choisie', await f.inputValue('#hexInput'));
  await page.waitForTimeout(250);
  await page.screenshot({ path: path.join(outDir, 'onglet_selecteur.png') });
  const ib = await page.$eval('.cpk .cpkw', e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; });
  await page.screenshot({ path: path.join(outDir, '13_palette.png'), clip: { x: ib[0] - 1, y: ib[1] - 1, width: ib[2] + 2, height: ib[3] + 2 } });
  // variantes de la couleur en cours dans les places libres (0.13.1) : rondes, 16 au plus, un clic la prend
  const vars = await f.$$eval('#userColors .saved-swatch.variant', x => x.map(e => [e.title, getComputedStyle(e).borderRadius]));
  if (vars.length < 12 || vars.length > 16 || vars.some(v => !/^#[0-9A-F]{6}$/.test(v[0]) || v[1] !== '50%') || new Set(vars.map(v => v[0])).size !== vars.length) fail('variantes proposees', vars);
  await page.screenshot({ path: path.join(outDir, 'onglet_variantes.png') });
  await f.click('#userColors .saved-swatch.variant >> nth=2');
  if ((await f.inputValue('#hexInput')).toUpperCase() !== vars[2][0].slice(1) + 'FF') fail('variante choisie', [await f.inputValue('#hexInput'), vars[2]]);
  await f.click('#palette .color-item:nth-child(2)');
  // couleur gardee (l'etoile)
  await page.evaluate(() => { window.__sent.length = 0; });
  await f.click('#colorPreview');
  s = await page.evaluate(() => window.__sent);
  const fav = s.find(m => m.command === 'cpk_fav');
  if (!fav || fav.favorites[0].colors[0] !== '#FF8000FF') fail('couleur gardee envoyee au plugin', s);
  if (await f.$$eval('#userColors .saved-swatch:not(.empty):not(.variant)', x => x.length) !== 1) fail('couleur gardee affichee');
  if (await f.$$eval('#userColors .saved-swatch.variant', x => x.length) !== Math.min(vars.length, 15)) fail('une place de moins pour les variantes');
  await page.evaluate(() => { window.__sent.length = 0; });
  await f.click('#confirmBtn');
  await page.waitForSelector('.cpk', { state: 'detached' });
  let v = await page.$eval(pick, e => [e.value, e.getAttribute('data-full')]);
  if (v[0].toUpperCase() !== '#FF8000' || v[1] !== '#FF8000') fail('pastille changee', v);
  s = await page.evaluate(() => window.__sent);
  const plan = s.filter(m => m.command === 'plan').pop();
  if (!plan || plan.files[0].slots[1].color !== '#FF8000') fail('plan envoye avec la couleur', s);
  // degrade
  f = await open(page, pick, false);
  if (await f.$$eval('#userColors .saved-swatch:not(.empty):not(.variant)', x => x.length) !== 1) fail('couleurs gardees a la reouverture');
  if (!(await f.isVisible('#palettePanel.open'))) fail('volet reste ouvert');
  await f.click('#modeControls .switch-slider');
  await f.click('#gradientAdd');
  await page.evaluate(() => { window.__sent.length = 0; });
  await f.click('#confirmBtn');
  await page.waitForSelector('.cpk', { state: 'detached' });
  v = await page.$eval(pick, e => [e.value, e.getAttribute('data-full'), e.getAttribute('data-g'), getComputedStyle(e).getPropertyValue('--g')]);
  if (v[1].split(' ').length !== 3 || v[2] !== '1' || v[3].indexOf('linear-gradient') < 0 || v[0].toUpperCase() !== v[1].slice(0, 7)) fail('degrade a 3 couleurs sur la pastille', v);
  s = await page.evaluate(() => window.__sent);
  const p2 = s.filter(m => m.command === 'plan').pop();
  if (!p2 || p2.files[0].slots[1].color !== v[1]) fail('degrade envoye au plugin', [p2 && p2.files[0].slots[1], v]);
  // Annuler, Echap, clic a cote : rien ne change
  for (const how of ['cancel', 'esc', 'out', 'x']) {
    f = await open(page, pick, false);
    await f.click('#palette .color-item:nth-child(7)');
    if (how === 'cancel') await f.click('#cancelBtn');
    else if (how === 'esc') await f.press('#hexInput', 'Escape');
    else if (how === 'x') await page.click('.cpk .cpkx');
    else await page.mouse.click(5, 5);
    await page.waitForSelector('.cpk', { state: 'detached' });
    const w = await page.$eval(pick, e => e.getAttribute('data-full'));
    if (w !== v[1]) fail('rien de change apres ' + how, w);
  }
  await page.screenshot({ path: path.join(outDir, 'onglet_degrade.png') });
  if (errors.length) fail('erreurs dans la page de l\'onglet', errors);
  await page.close();

  // ---- panneau (340 px)
  const panel = await browser.newPage({ viewport: { width: 340, height: 760 }, deviceScaleFactor: 2 });
  const perr = []; panel.on('pageerror', e => perr.push(String(e)));
  await panel.addInitScript(bridge);
  await panel.goto('file://' + path.resolve(panelFile));
  await panel.evaluate(() => document.fonts.ready);
  const precv = m => panel.evaluate(m => window.__recv(m), m);
  await precv(load('hello.json')); await precv(Object.assign({}, load('panel_an.json'), { replay: true }));
  const pp = '#map input.pick';
  const first = await panel.$eval(pp, e => e.getAttribute('data-full'));
  f = await open(panel, pp, true);
  const pb = await panel.$eval('.cpk .cpkw', e => { const r = e.getBoundingClientRect(); return [r.x, r.right, r.y, r.bottom]; });
  if (pb[0] < -1 || pb[1] > 341 || pb[2] < -1 || pb[3] > 761) fail('selecteur dans la fenetre du panneau', pb);
  // spectre : un clic au milieu donne une couleur (coordonnees justes malgre la reduction)
  const sp = await f.$eval('#spectrum', e => { const r = e.getBoundingClientRect(); return [r.width, r.height]; });
  // clic de la souris dans la page (cadre reduit par transform : Playwright ne sait pas viser dedans)
  const ir = await panel.$eval('.cpk iframe', e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width / e.offsetWidth]; });
  const sr = await f.$eval('#spectrum', e => { const r = e.getBoundingClientRect(); return [r.left, r.top]; });
  await panel.mouse.click(ir[0] + (sr[0] + sp[0] * 0.5) * ir[2], ir[1] + (sr[1] + sp[1] * 0.5) * ir[2]);
  const hv = await f.$eval('#hValue', e => +e.value);
  if (Math.abs(hv - 180) > 3) fail('panneau : clic sur le spectre au bon endroit', [hv, sp, await f.$eval('#spectrum', e => [e.width, e.height, e.getBoundingClientRect().left, e.getBoundingClientRect().width]), await f.evaluate(() => innerWidth)]);
  await f.fill('#hexInput', '3366CCFF');
  await panel.screenshot({ path: path.join(outDir, 'panneau_selecteur.png') });
  await panel.evaluate(() => { window.__sent.length = 0; });
  await f.click('#confirmBtn');
  await panel.waitForSelector('.cpk', { state: 'detached' });
  const pv = await panel.$eval(pp, e => e.getAttribute('data-full'));
  const ps = await panel.evaluate(() => window.__sent);
  if (pv !== '#3366CC' || !ps.some(m => m.command === 'plan')) fail('panneau : couleur changee et plan envoye', [first, pv, ps]);
  if (perr.length) fail('erreurs dans la page du panneau', perr);
  await browser.close();
  console.log('0.13.0 OK');
})();
