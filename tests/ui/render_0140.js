// Munch-3MF 0.14.0 dans Chrome : pastille d'etat, fenetre « Proposer une evolution » (onglet et panneau), polices de Bridge,
// pas de debordement de la barre. Usage : node render_0140.js <dossier avec page_xx.html et panel_xx.html> <dossier captures> <langues...>
const { chromium } = require('playwright-core');
const path = require('path'), fs = require('fs');
const [dir, out, ...langs] = process.argv.slice(2);
let fails = 0; const ok = (c, m) => { console.log((c ? '  ok  ' : '  FAIL') + ' ' + m); if (!c) fails++; };
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  for (const lang of langs) for (const kind of ['page', 'panel']) for (const width of (kind == 'page' ? [1600, 1100, 760] : [340])) {
    const page = await browser.newPage({ viewport: { width, height: kind == 'page' ? 860 : 760 }, deviceScaleFactor: 1.5 });
    const errors = []; page.on('pageerror', e => errors.push(String(e)));
    await page.addInitScript(() => { window.__sent = []; window.__h = [];
      window.orca = { postMessage: m => window.__sent.push(JSON.parse(JSON.stringify(m))), onMessage: f => window.__h.push(f), close: () => {} };
      window.__recv = m => window.__h.forEach(f => f(m)); });
    await page.goto('file://' + path.resolve(dir, kind + '_' + lang + '.html'));
    await page.evaluate(() => document.fonts.ready);
    const tag = `${kind} ${lang} ${width}px`;
    const fonts = await page.evaluate(() => [document.fonts.check("700 16px 'MB Display'"), document.fonts.check("400 13px 'MB Text'")]);
    ok(fonts[0] && fonts[1], `${tag} : polices MB Display et MB Text chargees`);
    if (kind == 'page') {
      const pill = await page.evaluate(() => { const r = {}; for (const v of ['home', 'busy', 'an', 'res']) { document.body.setAttribute('data-v', v);
        r[v] = [...document.querySelectorAll('.pill>span')].filter(e => getComputedStyle(e).display != 'none').map(e => e.textContent); }
        document.body.setAttribute('data-v', 'home'); return r; });
      ok(Object.values(pill).every(a => a.length == 1 && a[0]), `${tag} : pastille, un seul etat visible a la fois ${JSON.stringify(pill)}`);
      const ov = await page.evaluate(() => ({ doc: document.documentElement.scrollWidth, win: innerWidth,
        bar: document.querySelector('header.bar').scrollWidth, barw: document.querySelector('header.bar').clientWidth }));
      ok(ov.doc <= ov.win && ov.bar <= ov.barw + 1, `${tag} : rien ne deborde (${JSON.stringify(ov)})`);
      await page.click('#evoBtn');
    } else {
      await page.evaluate(() => { const p = document.getElementById('pmode'); p.classList.remove('hidden'); });
      ok(await page.isVisible('#evoP'), `${tag} : lien « Proposer une evolution » sous le choix du panneau`);
      await page.evaluate(() => document.getElementById('pmode').classList.add('hidden'));
      ok(!(await page.isVisible('#evoP')), `${tag} : cache avec le choix`);
      await page.evaluate(() => document.getElementById('pmode').classList.remove('hidden'));
      await page.click('#evoP');
    }
    ok(await page.isVisible('#evo .evod'), `${tag} : fenetre ouverte`);
    ok(await page.evaluate(() => document.activeElement && document.activeElement.id == 'evoT'), `${tag} : curseur dans le titre`);
    const txt = await page.evaluate(() => [...document.querySelectorAll('#evo [data-t]')].every(e => e.textContent && e.textContent != e.getAttribute('data-t')));
    ok(txt, `${tag} : tous les textes traduits`);
    await page.click('#evoGo');
    ok(await page.evaluate(() => document.getElementById('evoM').classList.contains('err') && !window.__sent.some(m => m.command == 'suggest')),
      `${tag} : rien envoye sans idee, message`);
    await page.fill('#evoT', 'Garder les noms des plaques'); await page.fill('#evoX', 'Pourquoi : plus clair');
    await page.click('#evoV');
    await page.click('#evoGo');
    const s = await page.evaluate(() => window.__sent.filter(m => m.command == 'suggest').slice(-1)[0]);
    ok(s && s.title == 'Garder les noms des plaques' && s.text == 'Pourquoi : plus clair' && s.versions === false, `${tag} : demande envoyee au plugin ${JSON.stringify(s)}`);
    const ev = (await page.evaluate(() => (typeof evoBack, 1))) ; void ev;
    await page.evaluate(() => window.__recv({ command: 'suggest_done', ok: false, url: 'https://github.com/Dragg30000/munch-3mf/issues/new?title=x' }));
    ok(await page.evaluate(() => document.querySelector('#evoM code') && document.querySelector('#evoM code').textContent.startsWith('https://github.com/')),
      `${tag} : navigateur pas ouvert -> lien a copier`);
    const box = await page.evaluate(() => { const r = document.querySelector('#evo .evod').getBoundingClientRect(); return [r.left >= 0, r.right <= innerWidth + .5, r.top >= 0]; });
    ok(box.every(Boolean), `${tag} : la fenetre tient dans la largeur`);
    if (width == 1100 || kind == 'panel') await page.screenshot({ path: path.join(out, `evo_${kind}_${lang}.png`) });
    await page.evaluate(() => window.__recv({ command: 'suggest_done', ok: true, url: 'https://github.com/' }));
    ok(await page.evaluate(() => document.getElementById('evoM').classList.contains('ok')), `${tag} : page ouverte -> message`);
    await page.keyboard.press('Escape');
    ok(!(await page.isVisible('#evo .evod')), `${tag} : Echap ferme`);
    ok(!errors.length, `${tag} : aucune erreur JavaScript ${errors.join(' | ')}`);
    await page.close();
  }
  await browser.close();
  console.log(fails ? `\n${fails} ECHEC(S)` : '\nTOUT OK'); process.exit(fails ? 1 : 0);
})();
