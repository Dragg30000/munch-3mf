// Resultat de la 0.19.0 : ouverture dans Orca (messages reels du plugin, check_0190.py).
// Usage : node render_0190.js <page.html> <panel.html> <dossier_donnees> <dossier_captures> [langues...]
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const [pageFile, panelFile, dataDir, outDir, ...only] = process.argv.slice(2);
const fail = (msg, x) => { console.error('ECHEC :', msg, x === undefined ? '' : JSON.stringify(x)); process.exitCode = 1; };
const load = n => JSON.parse(fs.readFileSync(path.join(dataDir, n)));
fs.mkdirSync(outDir, { recursive: true });
const file = (n, open) => Object.assign({ name: n + ' - U1-by-Dragg.3mf', path: 'C:\\Users\\Dragg\\Downloads\\Munch\\' + n + ' - U1-by-Dragg.3mf', plates: [1], filaments: 4, colors: 4, warnings: [] }, open === undefined ? {} : { open });
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const views = [['onglet', pageFile, load('state.json'), 'an.json', 1280, 900], ['panneau', panelFile, load('hello.json'), 'panel_an.json', 340, 760]];
  for (const [name, src, first, anFile, width, height] of views) {
    const an = load(anFile);
    const html = fs.readFileSync(src, 'utf-8'), at = html.indexOf('var L=') + 6;
    const L = JSON.parse(html.slice(at, html.indexOf(';\nvar nav')));
    const pg = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1.5 });
    const errors = []; pg.on('pageerror', e => errors.push(String(e)));
    await pg.addInitScript(() => { window.__sent = []; window.__h = []; window.orca = { postMessage: m => window.__sent.push(m), onMessage: f => window.__h.push(f), close: () => {} }; });
    const msg = m => pg.evaluate(m => window.__h.forEach(f => f(m)), m);
    const panel = name == 'panneau', tok = an.token;
    const res = (files, opener) => msg({ command: 'result', token: tok, bridge: false, opener, files });
    const look = () => pg.evaluate(p => {
      const vis = e => !!e && e.offsetParent !== null, q = s => document.querySelector(s);
      const root = p ? document.body : q('#s4');
      return { text: root.innerText, open: [...document.querySelectorAll(p ? '#openO,#paths [data-o]' : '#result [data-o]')].filter(vis).length,
        copy: [...document.querySelectorAll(p ? '#copy,#paths [data-c]' : '#result [data-c]')].filter(vis).length,
        go: [...root.querySelectorAll('button.go')].filter(vis).map(b => b.textContent),
        over: [...root.querySelectorAll('*')].filter(e => vis(e) && e.clientWidth && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow == 'visible').map(e => e.className || e.tagName) };
    }, panel);
    const shot = async (l, n) => { if (['fr', 'en', 'de', 'ja'].includes(l)) await pg.screenshot({ path: path.join(outDir, `${name}_${n}_${l}.png`) }); };
    const langs = only.length ? only : Object.keys(L);
    for (const l of langs) {
      const T = L[l], copy = src + '.' + l + '.html';
      fs.writeFileSync(copy, html.replace(/var lang="[^"]*"/, `var lang="${l}"`));
      await pg.goto('file://' + path.resolve(copy));
      await pg.evaluate(() => document.fonts.ready);
      await msg(Object.assign({}, first, { lang: l, news: [] }));
      await msg(Object.assign({}, an, { replay: true }));
      const has = (r, k) => r.text.replace(/\s+/g, ' ').includes(T[k].replace(/\s+/g, ' '));
      await res([file('Dragon', 'sent')], true); let r = await look(); await shot(l, 'envoye');
      if (!has(r, 'op_sent') || !has(r, 'op_ask') || r.open != 1 || r.copy != 1 || r.go.length || r.over.length) fail(name + ' envoyé ' + l, r);
      await msg({ command: 'opening', token: tok, i: 0, state: 'ok' }); r = await look(); await shot(l, 'ouvert');
      if (!has(r, 'op_ok') || has(r, 'op_ask') || r.go.length || r.over.length) fail(name + ' ouvert ' + l, r);
      await msg({ command: 'opening', token: tok, i: 0, state: 'fail' }); r = await look(); await shot(l, 'refuse');
      if (!has(r, 'op_fail') || r.go.join() != T.copy_path || r.over.length) fail(name + ' refusé ' + l, r);
      await pg.click(panel ? '#openO' : '#result [data-o]');
      if (!(await pg.evaluate(t => window.__sent.some(x => x.command == 'open_result' && x.token == t && x.i === 0), tok))) fail(name + ' : bouton');
      await res([file('Plaque 1'), file('Plaque 2')], true); r = await look(); await shot(l, 'plusieurs');
      if (r.open != 2 || r.copy != 2 || has(r, 'op_sent') || r.over.length) fail(name + ' plusieurs ' + l, r);
      await pg.click('[data-o="1"]');
      if (!(await pg.evaluate(() => window.__sent.some(x => x.command == 'open_result' && x.i === 1)))) fail(name + ' : bouton du deuxième');
      await res([file('Dragon')], false); r = await look(); await shot(l, 'sans');
      if (r.open || r.copy != 1 || r.go.join() != T.copy_path || r.over.length || (!panel && !has(r, 'h_open'))) fail(name + ' autre système ' + l, r);
    }
    if (errors.length) fail(name + ' : erreurs de page', errors);
    console.log(process.exitCode ? 'ECHEC' : 'ok', name, langs.length, 'langues');
  }
  await browser.close();
})();
