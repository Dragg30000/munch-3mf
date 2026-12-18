// Reconstruction d'une piece coupee (0.17.0) dans Chrome, onglet puis panneau (messages reels : check_0170.py).
// Usage : node render_0170.js <page.html> <panel.html> <dossier_donnees> <dossier_captures> [chemin_chrome]
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const [pageFile, panelFile, dataDir, outDir, chrome] = process.argv.slice(2);
const fail = (msg, x) => { console.error('ECHEC :', msg, x === undefined ? '' : JSON.stringify(x).slice(0, 1500)); process.exit(1); };
const load = n => JSON.parse(fs.readFileSync(path.join(dataDir, n)));
const texts = f => { const h = fs.readFileSync(f, 'utf-8'); return JSON.parse(h.slice(h.indexOf('var L=') + 6, h.indexOf(';\nvar nav'))); };
fs.mkdirSync(outDir, { recursive: true });
const pre = s => s.split('{0}')[0].trim();
const lastSent = (pg, c) => pg.evaluate(c => { const p = window.__sent.filter(m => m.command === c); return p.length ? p[p.length - 1] : null; }, c);

(async () => {
  const browser = await chromium.launch({ executablePath: chrome || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const bridge = () => {
    window.__sent = []; window.__handlers = [];
    window.orca = { postMessage: m => window.__sent.push(JSON.parse(JSON.stringify(m))), onMessage: f => window.__handlers.push(f), close: () => {} };
    window.__recv = m => window.__handlers.forEach(f => f(JSON.parse(JSON.stringify(m))));
  };
  const state = load('state.json'), hello = load('hello.json'), an = load('an.json'), pan = load('panel_an.json');
  const an2 = load('an2.json'), bad = load('an_bad.json'), an3 = load('an3.json');
  const L = texts(pageFile), T = L[state.lang];
  if (!an.assemblies || an.assemblies.length != 1 || !(an2.rebuilt || []).length || !bad.rebuild_error || (an3.rebuilt || []).length || an3.assemblies.length != 1)
    fail('messages du plugin : proposée, reconstruite, refusée, défaite', [an.assemblies, an2.rebuilt, bad.rebuild_error, an3.rebuilt]);
  if (an2.plates[0].filaments.join() != '1,2' && an2.files[0].slots.filter(s => s.src.length).length < 2) fail('reconstruite : les deux filaments restent', an2.files);

  const pg = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1.5 });
  const errors = []; pg.on('pageerror', e => errors.push(String(e)));
  await pg.addInitScript(bridge);
  await pg.goto('file://' + path.resolve(pageFile));
  await pg.evaluate(() => document.fonts.ready);
  await pg.evaluate(m => window.__recv(m), state);
  await pg.evaluate(m => window.__recv(m), an);
  let nt = await pg.evaluate(() => document.querySelector('#notes').textContent);
  if (!(await pg.$('#notes button.rba')) || !nt.includes(an.assemblies[0].names.join(', ')) || !(await pg.$('#notes button.rbm'))) fail('onglet : reconstruction proposée (assemblage, à la main)', nt);
  await pg.screenshot({ path: path.join(outDir, 'onglet_propose.png'), fullPage: true });
  await pg.click('#notes button.rba');
  let m = await lastSent(pg, 'replan');
  if (!m || !m.rebuild || m.rebuild.kind != 'auto' || m.rebuild.objects.join() != an.assemblies[0].objects.join() || m.token != an.token) fail('onglet : « Reconstruire » envoyé', m);
  await pg.evaluate(m => window.__recv(m), an2);
  nt = await pg.evaluate(() => document.querySelector('#notes').textContent);
  if (!nt.includes(pre(T.rb_done)) || !(await pg.$('#notes button.rbu')) || await pg.$('#notes button.rba')) fail('onglet : pièce reconstruite, « Défaire »', nt);
  await pg.screenshot({ path: path.join(outDir, 'onglet_reconstruite.png'), fullPage: true });
  await pg.click('#notes button.rbu');
  m = await lastSent(pg, 'replan');
  if (!m.rebuild_undo) fail('onglet : « Défaire » envoyé', m);
  await pg.evaluate(m => window.__recv(m), bad);
  nt = await pg.evaluate(() => document.querySelector('#notes').textContent);
  if (!nt.includes(bad.rebuild_error)) fail('onglet : refus dit', nt);
  // a la main : la fenetre, l'ordre des morceaux, « Emboiter »
  await pg.evaluate(m => window.__recv(m), an3);
  await pg.click('#notes button.rbm');
  if (!(await pg.$('#rbd')) || !(await pg.$eval('#rbGo', b => b.disabled))) fail('onglet : fenêtre « à la main », Emboîter grisé');
  const boxes = await pg.$$('#rbd .rbl input');
  if (boxes.length != 2) fail('onglet : deux morceaux proposés', boxes.length);
  // bouton « Tout cocher / Tout décocher »
  await pg.click('#rbAll');
  let nOn = await pg.$$eval('#rbd .rbl input', x => x.filter(i => i.checked).length);
  if (nOn != 2 || await pg.$eval('#rbGo', b => b.disabled)) fail('onglet : « Tout cocher » coche tout', nOn);
  await pg.click('#rbAll');
  nOn = await pg.$$eval('#rbd .rbl input', x => x.filter(i => i.checked).length);
  if (nOn != 0 || !(await pg.$eval('#rbGo', b => b.disabled))) fail('onglet : « Tout décocher » décoche tout', nOn);
  await (await pg.$$('#rbd .rbl input'))[1].click();
  await (await pg.$$('#rbd .rbl input'))[0].click();
  const order = await pg.$$eval('#rbd .rbl b', x => x.map(b => b.textContent));
  if (order.join() != '2,1') fail('onglet : ordre des morceaux affiché', order);
  await pg.screenshot({ path: path.join(outDir, 'onglet_a_la_main.png') });
  await pg.click('#rbGo');
  // barre qui avance pendant la reconstruction
  await pg.evaluate(t => window.__recv({ command: 'progress', text: 'Reconstruction', token: t, frac: 0.42 }), an3.token);
  const w = await pg.$eval('.bar2 i.det', i => i.style.width).catch(() => '');
  if (w != '42%') fail('onglet : barre de progression a 42 %', w);
  await pg.screenshot({ path: path.join(outDir, 'onglet_barre.png') });
  m = await lastSent(pg, 'replan');
  const ids = an3.pieces[0].objects.map(o => o.id);
  if (!m.rebuild || m.rebuild.kind != 'manual' || m.rebuild.objects.join() != [ids[1], ids[0]].join() || await pg.$('#rbd')) fail('onglet : « Emboîter » envoie les morceaux dans l\'ordre choisi', m);
  // la fete : U1 avale les morceaux et rote des confettis quand la piece est reconstruite
  await pg.evaluate(m => window.__recv(m), an2);
  await pg.waitForSelector('#rbParty', { timeout: 2000 }).catch(() => fail('onglet : animation de fin'));
  await pg.waitForTimeout(3400);
  if (!(await pg.$('#rbParty .tx'))) fail('onglet : « Miam, tout recollé ! »');
  await pg.screenshot({ path: path.join(outDir, 'onglet_fete.png') });
  // trop grande pour l'imprimante : bouton « Réduire à … % »
  const big = JSON.parse(JSON.stringify(an2)); Object.assign(big.rebuilt[big.rebuilt.length - 1], { size: [191.1, 289.5, 300], bed: [270, 270, 270], big: true, fit: 88 });
  await pg.click('#rbParty');
  await pg.waitForTimeout(500);
  await pg.evaluate(m => window.__recv(m), big);
  const sb = await pg.$('#notes button.rbs');
  if (!sb || !(await sb.textContent()).includes('88')) fail('onglet : bouton « Réduire à 88 % »');
  await pg.screenshot({ path: path.join(outDir, 'onglet_reduire.png') });
  await sb.click();
  m = await lastSent(pg, 'replan');
  if (!m.rebuild || m.rebuild.kind != 'scale' || Math.abs(m.rebuild.factor - 0.88) > 1e-9) fail('onglet : « Réduire » envoie le facteur', m);
  if (await pg.$('#rbParty')) fail('onglet : pas de fête pour une réduction');
  await pg.evaluate(m => window.__recv(m), an2);
  await pg.waitForTimeout(300);
  if (await pg.$('#rbParty')) fail('onglet : pas de fête pour une réduction');

  if (errors.length) fail('onglet : erreurs JavaScript', errors);

  // ---- panneau
  const pp = await browser.newPage({ viewport: { width: 340, height: 900 }, deviceScaleFactor: 2 });
  const perr = []; pp.on('pageerror', e => perr.push(String(e)));
  await pp.addInitScript(bridge);
  await pp.goto('file://' + path.resolve(panelFile));
  await pp.evaluate(() => document.fonts.ready);
  await pp.evaluate(m => window.__recv(m), hello);
  await pp.evaluate(m => window.__recv(m), Object.assign({}, pan, { replay: true }));
  if (!(await pp.$('#notes button.rba'))) fail('panneau : reconstruction proposée');
  await pp.screenshot({ path: path.join(outDir, 'panneau_propose.png'), fullPage: true });
  await pp.click('#notes button.rba');
  m = await lastSent(pp, 'replan');
  if (!m || !m.rebuild || m.rebuild.kind != 'auto') fail('panneau : « Reconstruire » envoyé', m);
  await pp.evaluate(m => window.__recv(m), Object.assign({}, an2, { token: pan.token, replay: true }));
  if (!(await pp.$('#notes button.rbu')) || await pp.$('#notes button.rbm')) fail('panneau : « Défaire », plus rien à emboîter');
  await pp.evaluate(m => window.__recv(m), Object.assign({}, an3, { token: pan.token, replay: true }));
  await pp.click('#notes button.rbm');
  if (!(await pp.$('#rbd .rbl input'))) fail('panneau : fenêtre « à la main »');
  if (perr.length) fail('panneau : erreurs JavaScript', perr);
  await browser.close();
})().catch(e => fail(String(e && e.stack || e)));
