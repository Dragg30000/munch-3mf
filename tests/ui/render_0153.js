// 0.15.3 (issue #4) dans Chrome : Orca en theme clair. Orca met dans la page du plugin ses couleurs (#orca-host-theme-vars, au
// debut de <head>) et ses styles d'elements (#orca-plugin-defaults, a la fin de <head>) : texte, titres, champs, tableaux.
// On les injecte comme Orca (src/slic3r/GUI/Widgets/WebViewHostDialog.cpp), en clair puis en sombre, dans l'onglet et le panneau.
// Attendu : chaque texte visible reste lisible (contraste >= 3) ; check_0153.py compare ensuite les captures claires et sombres.
// Usage : node render_0153.js <page.html> <panel.html> <dossier_donnees> <dossier_captures>
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const [pageFile, panelFile, dataDir, outDir] = process.argv.slice(2);
const fail = (msg, x) => { console.error('ECHEC :', msg, x === undefined ? '' : JSON.stringify(x).slice(0, 2500)); process.exit(1); };
const load = n => JSON.parse(fs.readFileSync(path.join(dataDir, n)));
fs.mkdirSync(outDir, { recursive: true });
const THEMES = {
  light: { bg: '#FFFFFF', fg: '#363636', muted: '#6B6B6B', border: '#DBDBDB', accent: '#009688' },
  dark: { bg: '#2D2D31', fg: '#EFEFF0', muted: '#B3B3B5', border: '#36363B', accent: '#009688' },
};
const orcaCss = t => {
  const c = THEMES[t];
  const vars = `:root{--orca-bg:${c.bg};--orca-fg:${c.fg};--orca-muted:${c.muted};--orca-border:${c.border};--orca-accent:${c.accent};` +
    `--orca-accent-fg:#ffffff;--orca-font:'Segoe UI',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;}` +
    `:root[data-orca-theme="dark"]{color-scheme:dark;}:root[data-orca-theme="light"]{color-scheme:light;}`;
  const defs = 'html,body{background:var(--orca-bg);color:var(--orca-fg);font-family:var(--orca-font);font-size:13px;}body{margin:0;}' +
    'h1,h2,h3,h4,h5,h6{color:var(--orca-fg);font-weight:600;}a{color:var(--orca-accent);}hr{border:0;border-top:1px solid var(--orca-border);}' +
    'button{font:inherit;color:var(--orca-accent-fg);background:var(--orca-accent);border:1px solid var(--orca-accent);border-radius:4px;padding:5px 14px;cursor:pointer;}' +
    'button:hover{filter:brightness(1.1);}button:disabled{opacity:.5;cursor:default;}' +
    'input,select,textarea{font:inherit;color:var(--orca-fg);background:var(--orca-bg);border:1px solid var(--orca-border);border-radius:4px;padding:4px 8px;}' +
    'input:focus,select:focus,textarea:focus{outline:none;border-color:var(--orca-accent);}table{border-collapse:collapse;}' +
    'th,td{text-align:left;padding:6px 10px;border-bottom:1px solid var(--orca-border);}th{color:var(--orca-muted);font-weight:600;}' +
    '::-webkit-scrollbar{width:12px;height:12px;}::-webkit-scrollbar-thumb{background:var(--orca-border);border-radius:6px;}::-webkit-scrollbar-track{background:transparent;}';
  return { theme: t, vars, defs };
};
// comme document_start_injector d'Orca : les couleurs au debut de <head>, les styles d'elements a la fin
const inject = ({ theme, vars, defs }) => {
  const add = (id, css, pos) => {
    const root = document.head || document.documentElement; if (!root) return false;
    if (!document.getElementById(id)) root.insertAdjacentHTML(pos, '<style id="' + id + '">' + css + '</style>');
    return true;
  };
  const go = () => add('orca-host-theme-vars', vars, 'afterbegin') && (document.documentElement.setAttribute('data-orca-theme', theme), true);
  const go2 = () => add('orca-plugin-defaults', defs, 'beforeend');
  // Orca injecte des le debut du document : le <head> de la page n'est pas encore lu, d'ou l'observateur
  if (!go()) { const o = new MutationObserver(() => { if (go()) o.disconnect(); }); o.observe(document, { childList: true }); }
  document.addEventListener('DOMContentLoaded', go2);
};
const bridge = () => {
  window.__sent = []; window.__handlers = [];
  window.orca = { postMessage: m => window.__sent.push(JSON.parse(JSON.stringify(m))), onMessage: f => window.__handlers.push(f), close: () => {} };
  window.__recv = m => window.__handlers.forEach(f => f(JSON.parse(JSON.stringify(m))));
};
// contraste de chaque texte visible (texte direct d'un element) sur le fond reellement dessine derriere lui
const audit = () => {
  const rgb = s => { const m = s.match(/[\d.]+/g); return m ? m.map(Number) : [0, 0, 0, 0]; };
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const mix = (top, under) => { const a = top.length > 3 ? top[3] : 1; return [0, 1, 2].map(i => top[i] * a + under[i] * (1 - a)); };
  const bgOf = el => {
    const stack = [];
    for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e); if (s.backgroundImage !== 'none' && e !== el) return null; const c = rgb(s.backgroundColor); if (c.length < 4 || c[3] > 0) stack.push(c); if (c.length < 4 || c[3] >= 1) break; }
    const root = rgb(getComputedStyle(document.documentElement).backgroundColor);
    let base = (root.length < 4 || root[3] > 0) ? root.slice(0, 3) : [255, 255, 255];
    for (let i = stack.length - 1; i >= 0; i--) base = mix(stack[i], base);
    return base;
  };
  const bad = []; let n = 0;
  for (const el of document.querySelectorAll('body *')) {
    if (['SCRIPT', 'STYLE', 'svg', 'SVG'].includes(el.tagName) || el.closest('svg')) continue;
    const txt = [...el.childNodes].filter(x => x.nodeType === 3).map(x => x.textContent).join('').trim();
    if (!txt) continue;
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    if (r.width < 1 || r.height < 1 || s.visibility === 'hidden' || +s.opacity === 0 || el.closest('[hidden]')) continue;
    let op = 1; for (let e = el; e; e = e.parentElement) op *= +getComputedStyle(e).opacity; if (op < .2) continue;
    const bg = bgOf(el); if (!bg) continue;           // texte sur une image ou un degrade : non mesure
    const fg = mix(rgb(s.color), bg), L1 = lum(fg), L2 = lum(bg);
    const cr = (Math.max(L1, L2) + .05) / (Math.min(L1, L2) + .05); n++;
    if (cr < 3 * Math.max(op, .5)) bad.push([el.tagName + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : ''), txt.slice(0, 30), Math.round(cr * 100) / 100]);
  }
  return { n, bad };
};
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const state = load('state.json'), hello = load('hello.json'), an = load('analysis.json');
  const shots = {}, report = {};
  for (const t of ['light', 'dark']) {
    // ---- onglet : accueil, analyse, fenetre « Proposer une evolution »
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
    const errors = []; page.on('pageerror', e => errors.push(String(e)));
    await page.addInitScript(bridge); await page.addInitScript(inject, orcaCss(t));
    await page.goto('file://' + path.resolve(pageFile));
    await page.evaluate(() => document.fonts.ready);
    if ((await page.evaluate(() => document.documentElement.getAttribute('data-orca-theme'))) !== t) fail('thème d\'Orca non posé', t);
    if (!(await page.evaluate(() => !!document.getElementById('orca-plugin-defaults')))) fail('styles d\'Orca non injectés');
    const recv = m => page.evaluate(m => window.__recv(m), m);
    await recv(state);
    report['onglet accueil ' + t] = await page.evaluate(audit);
    shots['tab_home_' + t] = await page.screenshot({ animations: 'disabled', mask: [page.locator('.u1')], path: path.join(outDir, `onglet_accueil_${t}.png`), fullPage: true });
    await recv(an);
    report['onglet analyse ' + t] = await page.evaluate(audit);
    shots['tab_an_' + t] = await page.screenshot({ animations: 'disabled', mask: [page.locator('.u1')], path: path.join(outDir, `onglet_analyse_${t}.png`), fullPage: true });
    await page.click('#evoBtn');
    report['onglet évolution ' + t] = await page.evaluate(audit);
    shots['tab_evo_' + t] = await page.screenshot({ animations: 'disabled', mask: [page.locator('.u1')], path: path.join(outDir, `onglet_evolution_${t}.png`) });
    if (errors.length) fail('onglet : erreurs JavaScript', errors);
    await page.close();
    // ---- panneau
    const pan = await browser.newPage({ viewport: { width: 340, height: 900 }, deviceScaleFactor: 1 });
    const perr = []; pan.on('pageerror', e => perr.push(String(e)));
    await pan.addInitScript(bridge); await pan.addInitScript(inject, orcaCss(t));
    await pan.goto('file://' + path.resolve(panelFile));
    await pan.evaluate(() => document.fonts.ready);
    const precv = m => pan.evaluate(m => window.__recv(m), m);
    await precv(hello);
    report['panneau accueil ' + t] = await pan.evaluate(audit);
    shots['pan_home_' + t] = await pan.screenshot({ animations: 'disabled', mask: [pan.locator('.u1')], path: path.join(outDir, `panneau_accueil_${t}.png`), fullPage: true });
    await precv(Object.assign({}, an, { replay: true }));
    report['panneau analyse ' + t] = await pan.evaluate(audit);
    shots['pan_an_' + t] = await pan.screenshot({ animations: 'disabled', mask: [pan.locator('.u1')], path: path.join(outDir, `panneau_analyse_${t}.png`), fullPage: true });
    if (perr.length) fail('panneau : erreurs JavaScript', perr);
    await pan.close();
  }
  await browser.close();
  let worst = [];
  for (const [k, r] of Object.entries(report)) { console.log(`${k} : ${r.n} textes, ${r.bad.length} illisibles`); if (r.bad.length) worst.push([k, r.bad.slice(0, 12)]); }
  if (worst.length) fail('textes illisibles', worst);
  console.log('thème d\'Orca OK');
})().catch(e => fail(String(e && e.stack || e)));
