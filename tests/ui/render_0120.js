// Reglages de l'auteur de la 0.12.0 dans Chrome (messages reels du plugin, check_0120.py) : onglet et panneau.
// Usage : node render_0120.js <page.html> <panel.html> <dossier_donnees> <dossier_captures> [chemin_chrome]
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const [pageFile, panelFile, dataDir, outDir, chrome] = process.argv.slice(2);
const fail = (msg, x) => { console.error('ECHEC :', msg, x === undefined ? '' : JSON.stringify(x).slice(0, 1200)); process.exit(1); };
const load = n => JSON.parse(fs.readFileSync(path.join(dataDir, n)));
const texts = f => { const h = fs.readFileSync(f, 'utf-8'); return JSON.parse(h.slice(h.indexOf('var L=') + 6, h.indexOf(';\nvar nav'))); };
fs.mkdirSync(outDir, { recursive: true });
(async () => {
  const browser = await chromium.launch({ executablePath: chrome || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const bridge = () => {
    window.__sent = []; window.__handlers = [];
    window.orca = { postMessage: m => window.__sent.push(JSON.parse(JSON.stringify(m))), onMessage: f => window.__handlers.push(f), close: () => {} };
    window.__recv = m => window.__handlers.forEach(f => f(JSON.parse(JSON.stringify(m))));
  };
  const state = load('state.json'), first = load('analysis.json'), kept = load('kept.json');
  const L = texts(pageFile), lang = state.lang, T = L[lang];
  const boxes = (pg, root) => pg.evaluate(r => [...document.querySelectorAll(r + ' input.keepAuth')].map(c => ({ g: c.getAttribute('data-g'),
    on: c.checked, off: c.disabled, label: c.parentElement.querySelector('span').firstChild.textContent, small: c.parentElement.querySelector('small').textContent })), root);

  // ---- onglet
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1.5 });
  const errors = []; page.on('pageerror', e => errors.push(String(e)));
  await page.addInitScript(bridge);
  await page.goto('file://' + path.resolve(pageFile));
  await page.evaluate(() => document.fonts.ready);
  const recv = m => page.evaluate(m => window.__recv(m), m);
  const sent = () => page.evaluate(() => window.__sent);
  await recv(state);
  await recv(first);
  let b = await boxes(page, '#opWrap');
  if (b.map(x => x.g).join() !== 'quality,strength,speed' || b.some(x => x.on)) fail('trois cases, decochees d\'office', b);
  if (b[0].label !== T.auth_quality || b[1].label !== T.auth_strength || b[2].label !== T.auth_speed) fail('libelles des cases', b);
  const g = {}; first.author.groups.forEach(x => { g[x.id] = x.text; });
  if (b.some(x => x.small !== g[x.g]) || b[0].small.indexOf('0.16') < 0 || b[1].small.indexOf('Gyroid') < 0) fail('resume auteur / toi', b);
  await page.evaluate(() => { window.__sent.length = 0; });
  await page.click('#opWrap input.keepAuth[data-g="strength"]');
  let rp = (await sent()).find(m => m.command === 'replan');
  if (!rp || JSON.stringify(rp.author) !== '["strength"]' || rp.token !== first.token || rp.one_per_plate !== false) fail('Solidite cochee : nouvelle analyse', await sent());
  b = await boxes(page, '#opWrap');
  if (!b.every(x => x.off)) fail('cases grisees pendant la nouvelle analyse', b);
  await recv(kept);
  b = await boxes(page, '#opWrap');
  if (b.map(x => x.on).join() !== 'false,true,true' || b.some(x => x.off)) fail('apres la nouvelle analyse : Solidite et Vitesse cochees', b);
  await page.evaluate(() => { window.__sent.length = 0; });
  await page.click('#opWrap input.keepAuth[data-g="quality"]');
  rp = (await sent()).find(m => m.command === 'replan');
  if (!rp || JSON.stringify(rp.author) !== '["quality","strength","speed"]') fail('Qualite en plus : les trois envoyes', rp);
  await recv(Object.assign({}, kept, { author: Object.assign({}, kept.author, { keep: ['quality', 'strength', 'speed'] }) }));
  await page.waitForTimeout(250);
  await page.screenshot({ path: path.join(outDir, '19_auteur.png') });
  const lb = await page.locator('#opWrap').boundingBox();
  await page.screenshot({ path: path.join(require('os').tmpdir(), 'munch_0120_cases_' + lang + '.png'),
    clip: { x: lb.x - 10, y: lb.y - 10, width: lb.width + 20, height: lb.height + 20 } });
  for (const l of ['de', 'ja', 'th']) {
    await page.selectOption('#lang', l);
    const got = await boxes(page, '#opWrap');
    if (got[2].label !== L[l].auth_speed) fail('langue ' + l, got);
  }
  if (errors.length) fail('erreurs dans la page de l\'onglet', errors);
  await page.close();

  // ---- panneau
  const panel = await browser.newPage({ viewport: { width: 340, height: 1200 }, deviceScaleFactor: 2 });
  const perr = []; panel.on('pageerror', e => perr.push(String(e)));
  await panel.addInitScript(bridge);
  await panel.goto('file://' + path.resolve(panelFile));
  await panel.evaluate(() => document.fonts.ready);
  const precv = m => panel.evaluate(m => window.__recv(m), m);
  const pan = load('panel_analysis.json'), pk = load('panel_kept.json');
  await precv(load('hello.json')); await precv(Object.assign({}, pan, { replay: true }));
  let pb = await boxes(panel, '#map');
  if (pb.map(x => x.g).join() !== 'quality,strength,speed') fail('panneau : trois cases', pb);
  await panel.evaluate(() => { window.__sent.length = 0; });
  await panel.click('#map input.keepAuth[data-g="speed"]');
  const prp = (await panel.evaluate(() => window.__sent)).find(m => m.command === 'replan');
  const order = ['quality', 'strength', 'speed'], had = pan.author.keep;
  const want = JSON.stringify(order.filter(x => x === 'speed' ? had.indexOf(x) < 0 : had.indexOf(x) >= 0));   // Vitesse inversee
  if (!prp || prp.token !== pan.token || JSON.stringify(prp.author) !== want) fail('panneau : nouvelle analyse demandee', [prp, want]);
  await precv(pk);
  pb = await boxes(panel, '#map');
  if (pb.map(x => x.on).join() !== 'true,false,false' || pb.some(x => x.off)) fail('panneau : Qualite cochee apres la nouvelle analyse', pb);
  await panel.waitForTimeout(200);
  await panel.screenshot({ path: path.join(require('os').tmpdir(), 'munch_0120_panneau_' + lang + '.png'), fullPage: true });
  if (perr.length) fail('erreurs dans la page du panneau', perr);
  await browser.close();
  console.log('0.12.0 OK');
})();
