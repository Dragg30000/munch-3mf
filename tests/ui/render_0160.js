// Nouveautes de la 0.16.0 dans Chrome (messages reels du plugin, check_0160.py) : onglet puis panneau.
// Usage : node render_0160.js <page.html> <panel.html> <dossier_donnees> <dossier_captures> [chemin_chrome]
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const [pageFile, panelFile, dataDir, outDir, chrome] = process.argv.slice(2);
const fail = (msg, x) => { console.error('ECHEC :', msg, x === undefined ? '' : JSON.stringify(x).slice(0, 1500)); process.exit(1); };
const load = n => JSON.parse(fs.readFileSync(path.join(dataDir, n)));
const texts = f => { const h = fs.readFileSync(f, 'utf-8'); return JSON.parse(h.slice(h.indexOf('var L=') + 6, h.indexOf(';\nvar nav'))); };
fs.mkdirSync(outDir, { recursive: true });
const lastPlan = pg => pg.evaluate(() => { const p = window.__sent.filter(m => m.command === 'plan'); return p.length ? p[p.length - 1].files : null; });
const physOf = f => f[0].slots.filter(s => !s.mix);
const mixesOf = f => f[0].slots.filter(s => s.mix);
const pre = s => s.split('{0}')[0].trim();

(async () => {
  const browser = await chromium.launch({ executablePath: chrome || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const bridge = () => {
    window.__sent = []; window.__handlers = [];
    window.orca = { postMessage: m => window.__sent.push(JSON.parse(JSON.stringify(m))), onMessage: f => window.__handlers.push(f), close: () => {} };
    window.__recv = m => window.__handlers.forEach(f => f(JSON.parse(JSON.stringify(m))));
  };
  const state = load('state.json'), hello = load('hello.json'), an = load('an.json'), pan = load('panel_an.json');
  const L = texts(pageFile), T = L[state.lang];
  const src = an.files[0].slots.map(s => s.src).filter(s => s.length);
  if (src.length != 7 || an.multiace !== false || !Array.isArray(an.height_only)) fail('analyse : 7 couleurs, multiace, height_only', an);

  // ---- onglet
  const pg = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1.5 });
  const errors = []; pg.on('pageerror', e => errors.push(String(e)));
  await pg.addInitScript(bridge);
  await pg.goto('file://' + path.resolve(pageFile));
  await pg.evaluate(() => document.fonts.ready);
  // nouveautes au premier lancement : une fenetre, « J'ai compris » -> news_seen, pas remontree
  await pg.evaluate(m => window.__recv(m), Object.assign({}, state, { news: ['news_0160_a', 'news_0160_b', 'news_0160_c', 'news_0160_d'] }));
  const nw = await pg.evaluate(() => { const d = document.getElementById('news'); return d ? { t: d.querySelector('.evoh b').textContent, n: d.querySelectorAll('li').length } : null; });
  if (!nw || nw.n != 4 || !nw.t.includes(state.version)) fail('onglet : nouveautés montrées', nw);
  await pg.waitForTimeout(100);
  await pg.screenshot({ path: path.join(outDir, 'onglet_nouveautes.png') });
  await pg.click('#newsOk');
  if (await pg.$('#news') || !(await pg.evaluate(() => window.__sent.some(m => m.command == 'news_seen')))) fail('onglet : nouveautés fermées, vues');
  await pg.evaluate(m => window.__recv(m), Object.assign({}, state, { news: ['news_0160_a'] }));
  if (await pg.$('#news')) fail('onglet : nouveautés pas remontrées');
  await pg.evaluate(m => window.__recv(m), state);
  await pg.evaluate(m => window.__recv(m), an);
  const before = await lastPlan(pg);
  let nt = await pg.evaluate(() => document.querySelector('#notes').textContent);
  if (!(await pg.$('button.amx')) || !nt.includes(T.auto_do)) fail('onglet : « Avec mes bobines » proposé (7 couleurs, 4 têtes)', nt);
  if (await pg.$('#pzOpt')) fail('onglet : pas d\'option des pauses sans couleurs par hauteur');
  await pg.click('button.amx');
  let p = await lastPlan(pg), ph = physOf(p), mx = mixesOf(p);
  const used = [].concat(...p[0].slots.map(s => s.src)).sort((a, b) => a - b);
  if (ph.length != 4 || !mx.length || used.join() != [].concat(...src).sort((a, b) => a - b).join()) fail('onglet : 4 têtes, des mélanges, toutes les couleurs gardées', p);
  if (mx.some(m => m.mix.of.some(k => k < 1 || k > 4) || !m.mix.auto)) fail('onglet : mélanges de tes bobines, automatiques', mx);
  nt = await pg.evaluate(() => document.querySelector('#notes').textContent);
  if (!(await pg.$('button.amu')) || await pg.$('button.amx') || !nt.includes(pre(T.auto_done))) fail('onglet : fait, « Défaire »', nt);
  let rows = await pg.evaluate(() => [...document.querySelectorAll('#analysis .tr.mxrow')].map(r => ({ tx: r.textContent, sw: r.querySelector('button.mixsw').style.background, r: !!r.querySelector('a.mxr') })));
  if (!rows.length || rows.some(r => !r.tx.includes(T.auto_tag) || r.r) || !rows.some(r => [T.auto_q1, T.auto_q2, T.auto_q3].some(q => r.tx.includes(q)))) fail('onglet : lignes en mélange auto avec la ressemblance', rows);
  await pg.waitForTimeout(150);
  await pg.screenshot({ path: path.join(outDir, 'onglet_auto.png'), fullPage: true });
  // une bobine change de couleur : les melanges automatiques sont refaits
  const mx0 = JSON.stringify(mx.map(m => [m.mix.of, m.mix.ratios]));
  await pg.evaluate(() => { const i = document.querySelector('#analysis input.pick[data-cs="0"]'); i.value = '#00A0FF'; i.dispatchEvent(new Event('change', { bubbles: true })); });
  p = await lastPlan(pg); mx = mixesOf(p);
  if (JSON.stringify(mx.map(m => [m.mix.of, m.mix.ratios])) == mx0 || mx.some(m => !m.mix.auto)) fail('onglet : mélanges recalculés après un changement de couleur', [mx0, mx]);
  // « modifier » puis « Melanger » : manuel ; « recalculer » : de nouveau auto
  await pg.click('#analysis .tr.mxrow a.mxe');
  await pg.click('.mixd .mxok');
  p = await lastPlan(pg);
  const manual = mixesOf(p).filter(m => !m.mix.auto).length;
  if (manual != 1 || !(await pg.$('#analysis a.mxr'))) fail('onglet : mélange modifié = manuel, « recalculer » proposé', mixesOf(p));
  await pg.click('#analysis a.mxr');
  p = await lastPlan(pg);
  if (mixesOf(p).some(m => !m.mix.auto) || await pg.$('#analysis a.mxr')) fail('onglet : « recalculer » le remet en automatique', mixesOf(p));
  // Defaire : le plan d'avant
  await pg.click('button.amu');
  p = await lastPlan(pg);
  if (JSON.stringify(p) != JSON.stringify(before) || !(await pg.$('button.amx'))) fail('onglet : « Défaire » remet le plan', [before, p]);
  // pauses : proposees si les couleurs apres les tetes ne servent que par hauteur
  const an2 = Object.assign({}, an, { height_only: [].concat(...src) });
  await pg.evaluate(m => window.__recv(m), an2);
  if (!(await pg.$('#pzOpt'))) fail('onglet : option des pauses proposée');
  await pg.click('#pzOpt');
  p = await lastPlan(pg);
  if (!p[0].pauses) fail('onglet : pauses dans le plan', p);
  await pg.evaluate(m => window.__recv(m), Object.assign({}, an2, { multiace: true }));
  if (await pg.$('#pzOpt')) fail('onglet : pas d\'option des pauses avec multiACE');
  // 0.16.2 : « Convertir » envoie les vignettes repeintes (eclairee + sans lumiere) des plaques dont l'apercu est pret
  await pg.evaluate(m => window.__recv(m), an);
  await pg.waitForTimeout(1500);
  await pg.evaluate(() => document.getElementById('convert').click());
  await pg.waitForFunction(() => window.__sent.some(m => m.command == 'convert'), null, { timeout: 10000 });
  const cv = await pg.evaluate(() => { const m = window.__sent.filter(m => m.command == 'convert').pop(); const th = m.thumbs || {};
    return { n: Object.keys(th).length, ok: Object.values(th).every(v => /^data:image\/png;base64,/.test(v.lit) && /^data:image\/png;base64,/.test(v.flat)), plates: (window.S && S.an ? 0 : 0) } });
  if (!cv.n || !cv.ok) fail('onglet : vignettes repeintes envoyées avec « Convertir »', cv);
  fs.writeFileSync(path.join(outDir, 'convert.json'), JSON.stringify(await pg.evaluate(() => window.__sent.filter(m => m.command == 'convert').pop())));
  // multiACE Bridge propose apres la conversion
  const res = { command: 'result', token: an.token, bridge: true, files: [{ name: 'x.3mf', path: '/tmp/x.3mf', plates: [1], filaments: 7, colors: 7, warnings: [] }] };
  await pg.evaluate(m => window.__recv(m), res);
  const br = await pg.evaluate(() => ({ b: !!document.querySelector('#result button.brg'), tx: (document.querySelector('#result .bridge') || {}).textContent }));
  if (!br.b || !br.tx.includes('multiACE Bridge')) fail('onglet : multiACE Bridge proposé', br);
  await pg.screenshot({ path: path.join(outDir, 'onglet_bridge.png') });
  await pg.click('#result button.brg');
  if (!(await pg.evaluate(() => window.__sent.some(m => m.command == 'bridge_link')))) fail('onglet : lien multiACE Bridge');
  await pg.click('#result button.brx');
  if (await pg.$('#result button.brg')) fail('onglet : Fermer');
  await pg.evaluate(m => window.__recv(m), Object.assign({}, res, { bridge: false, token: 'autre' }));
  if (errors.length) fail('onglet : erreurs JavaScript', errors);

  // ---- panneau de Preparer
  const pp = await browser.newPage({ viewport: { width: 340, height: 900 }, deviceScaleFactor: 2 });
  const perr = []; pp.on('pageerror', e => perr.push(String(e)));
  await pp.addInitScript(bridge);
  await pp.goto('file://' + path.resolve(panelFile));
  await pp.evaluate(() => document.fonts.ready);
  await pp.evaluate(m => window.__recv(m), Object.assign({}, hello, { news: ['news_0160_a', 'news_0160_b', 'news_0160_c', 'news_0160_d'] }));
  if (!(await pp.$('#news li'))) fail('panneau : nouveautés montrées');
  await pp.waitForTimeout(100);
  await pp.screenshot({ path: path.join(outDir, 'panneau_nouveautes.png') });
  await pp.keyboard.press('Escape');
  if (await pp.$('#news') || !(await pp.evaluate(() => window.__sent.some(m => m.command == 'news_seen')))) fail('panneau : Échap ferme les nouveautés');
  await pp.evaluate(m => window.__recv(m), Object.assign({}, pan, { replay: true }));
  if (!(await pp.$('#notes button.amx'))) fail('panneau : « Avec mes bobines » proposé');
  await pp.click('#notes button.amx');
  let pl = await lastPlan(pp);
  if (physOf(pl).length != 4 || !mixesOf(pl).length || mixesOf(pl).some(m => !m.mix.auto)) fail('panneau : mélanges de tes bobines', pl);
  const prow = await pp.evaluate(() => [...document.querySelectorAll('#map .m')].map(x => x.textContent).join('|'));
  if (!prow.includes(T.auto_tag)) fail('panneau : ressemblance affichée', prow);
  await pp.waitForTimeout(100);
  await pp.screenshot({ path: path.join(outDir, 'panneau_auto.png'), fullPage: true });
  await pp.click('#notes button.amu');
  pl = await lastPlan(pp);
  if (mixesOf(pl).length || physOf(pl).length != 7) fail('panneau : « Défaire »', pl);
  await pp.evaluate(m => window.__recv(m), Object.assign({}, pan, { replay: true, height_only: [].concat(...src) }));
  if (!(await pp.$('#pzOpt'))) fail('panneau : option des pauses');
  if (perr.length) fail('panneau : erreurs JavaScript', perr);
  await browser.close();
})().catch(e => fail(String(e && e.stack || e)));
