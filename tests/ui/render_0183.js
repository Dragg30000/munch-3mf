// Encadre de l'extension dans les nouveautes de la 0.18.3 (messages reels du plugin, check_0183.py).
// Usage : node render_0183.js <page.html> <panel.html> <dossier_donnees> <dossier_captures> [langues...]
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const [pageFile, panelFile, dataDir, outDir, ...only] = process.argv.slice(2);
const fail = (msg, x) => { console.error('ECHEC :', msg, x === undefined ? '' : JSON.stringify(x)); process.exit(1); };
const load = n => JSON.parse(fs.readFileSync(path.join(dataDir, n)));
fs.mkdirSync(outDir, { recursive: true });
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const views = [['onglet', pageFile, load('state.json'), 1280, 900], ['panneau', panelFile, load('hello.json'), 340, 760]];
  for (const [name, file, msg, width, height] of views) {
    // la page demarre dans sa langue (var lang) : une copie de la page par langue
    const html = fs.readFileSync(file, 'utf-8'), at = html.indexOf('var L=') + 6;
    const L = JSON.parse(html.slice(at, html.indexOf(';\nvar nav')));
    const pg = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1.5 });
    const errors = []; pg.on('pageerror', e => errors.push(String(e)));
    await pg.addInitScript(() => {
      window.__sent = []; window.__h = [];
      window.orca = { postMessage: m => window.__sent.push(m), onMessage: f => window.__h.push(f), close: () => {} };
    });
    const show = async (l, news) => {
      const copy = file + '.' + l + '.html';
      fs.writeFileSync(copy, html.replace(/var lang="[^"]*"/, `var lang="${l}"`));
      await pg.goto('file://' + path.resolve(copy));
      await pg.evaluate(() => document.fonts.ready);
      await pg.evaluate(m => window.__h.forEach(f => f(m)), Object.assign({}, msg, { lang: l, mode: '', news }));
    };
    const langs = only.length ? only : Object.keys(L);
    for (const l of langs) {
      await show(l, ['news_0171_a', 'news_0182_a', 'news_0183_a']);
      await pg.waitForTimeout(50);
      const r = await pg.evaluate(() => {
        const d = document.querySelector('#news .evod'), c = d.querySelector('.extc');
        const over = [d, ...d.querySelectorAll('*')].filter(e => e.clientWidth && e.scrollWidth > e.clientWidth + 1).map(e => e.className || e.tagName);
        c.querySelectorAll('[data-ext]').forEach(b => b.click());
        return { title: c.querySelector('b').textContent, steps: c.querySelectorAll('ol li').length, first: c.previousElementSibling.className,
          others: [...d.querySelectorAll('.newsl li')].filter(x => !/^news_/.test(x.textContent)).length, over, top: d.scrollTop, open: !!document.getElementById('news'),
          sent: window.__sent.filter(x => x.command == 'ext_link').map(x => x.what).join() };
      });
      if (r.title != L[l].ext_title || r.steps != 3 || r.first != 'newsl' || r.others != 2 || r.over.length || r.top || !r.open || r.sent != 'get,how') fail(name + ' ' + l, r);
      if (['fr', 'en', 'de', 'ja'].includes(l)) await pg.screenshot({ path: path.join(outDir, `${name}_${l}.png`) });
    }
    await show('fr', ['news_0200_a', 'news_0210_a']);      // 0.21.0 : l'encadre reste a chaque version
    if (!(await pg.isVisible('.newsl')) || !(await pg.$('.extc [data-ext=get]'))) fail(name + ' : bouton gardé');
    await pg.screenshot({ path: path.join(outDir, `${name}_0210.png`) });
    await show('fr', ['news_0183_a']);
    if (await pg.$('.newsl') || !(await pg.$('.extc'))) fail(name + ' : extension seule');
    await pg.click('#newsOk');
    if (await pg.$('#news') || !(await pg.evaluate(() => window.__sent.some(x => x.command == 'news_seen')))) fail(name + ' : fermée, vue');
    if (errors.length) fail(name + ' : erreurs de page', errors);
    console.log('ok', name, langs.length, 'langues');
  }
  await browser.close();
})();
