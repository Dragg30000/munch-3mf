// Envoyer à Munch : choix « U1 » et bouton sur MakerWorld, qui donne le modèle à l'onglet Munch-3MF d'OrcaSlicer.
//
// « U1 » s'ajoute au menu des imprimantes de MakerWorld. Quand elle est choisie, « Envoyer à Munch » apparaît
// sous le bouton vert ; avec une autre imprimante, la page reste celle de MakerWorld.
// Un clic sur « Envoyer à Munch » clique sur le bouton vert (« Télécharger en 3MF » ou « Ouvrir dans Bambu
// Studio »). Le fichier que MakerWorld donne alors est téléchargé, cette fois-là seulement, dans
// Téléchargements/Munch/Envoi (fond.js). Munch-3MF 0.18.2 le prend dans l'Orca déjà ouvert (le dernier
// utilisé) et l'analyse. Personne ne l'a pris : orcaslicer://munch ouvre Orca. Rien n'est envoyé ailleurs.
(function () {
  "use strict";
  if (window.top !== window) return;

  var FR = /^fr/i.test(navigator.language || "");
  var TXT = FR ? {
    send: "Envoyer à Munch",
    next: "Clique maintenant sur « Télécharger en 3MF » : le modèle ira à Munch.",
    wait: "Envoi du modèle à Munch…",
    sent: "C'est parti : le modèle est dans l'onglet Munch-3MF d'Orca.",
    open: "Orca s'ouvre : le modèle arrivera dans l'onglet Munch-3MF.",
    fail: "Le téléchargement n'a pas pu démarrer : ",
    late: "MakerWorld n'a pas donné le fichier. Es-tu connecté à ton compte ?",
    bad: "Lien de MakerWorld non reconnu : rien n'a été envoyé."
  } : {
    send: "Send to Munch",
    next: "Now click “Download 3MF”: the model will go to Munch.",
    wait: "Sending the model to Munch…",
    sent: "Done: the model is in the Munch-3MF tab in Orca.",
    open: "Orca is starting: the model will be in the Munch-3MF tab.",
    fail: "The download could not start: ",
    late: "MakerWorld did not provide the file. Are you signed in?",
    bad: "Unknown MakerWorld link: nothing was sent."
  };
  var BAMBU = /^bambustudio(open)?:\/\//i;
  var DOWNLOAD = /t[ée]l[ée]charger|download|herunterladen|descargar|scarica|baixar|transferir|pobierz|скачать|завантажити|下载|下載|ダウンロード|다운로드/i;
  var OTHER = /\.(zip|stl|step|stp|obj|pdf|xlsx|csv|png|jpe?g|webp|gcode)$/i;
  var WAIT = 60000;

  // ---- le fichier
  function safeName(name) {
    var n = String(name || "");
    try { n = decodeURIComponent(n); } catch (e) { /* nom déjà en clair */ }
    n = n.replace(/\.3mf$/i, "").replace(/[\u0000-\u001f\u007f\\/:*?"<>|~%]+/g, "_").replace(/^[.\s_]+|[.\s_]+$/g, "").slice(0, 100);
    if (!n) {
      var id = /\/models\/(\d+)/.exec(location.pathname);
      n = "makerworld" + (id ? "_" + id[1] : "");
    }
    return n + ".3mf";
  }

  // bambustudio://open?file=… (Windows, Linux) ou bambustudioopen://… (Mac) : l'adresse et le nom du fichier.
  function fromBambu(link) {
    var raw = String(link).replace(/^bambustudioopen:\/\//i, "").replace(/^bambustudio:\/\/open\/?\?file=/i, "");
    var file;
    try { file = decodeURIComponent(raw); } catch (e) { return null; }
    if (!/^https:\/\//i.test(file)) return null;
    var name = "", at = file.lastIndexOf("&name=");
    if (at > 0) { name = file.slice(at + 6); file = file.slice(0, at); }
    return { url: file, name: name || pageName() };
  }

  // Adresse https d'un 3MF (« …/fichier.3mf?… », ou le nom .3mf dans les paramètres du serveur de fichiers).
  function isFile(url) {
    var u;
    try { u = new URL(url, location.href); } catch (e) { return false; }
    if (u.protocol !== "https:") return false;
    return /\.3mf$/i.test(u.pathname) || (/(^|\.)(bblmw\.com|amazonaws\.com)$/i.test(u.hostname) && /\.3mf/i.test(u.search));
  }
  function pageName() { return (document.title || "").split(/\s[-–—|]\s/)[0]; }

  // ---- l'attente du lien
  var until = 0, timer = 0, fetched = "", trace = [];
  function arm(ms) {
    until = Date.now() + ms;
    fetched = "";
    trace = [];
    clearTimeout(timer);
    timer = setTimeout(function () { until = 0; toast(TXT.late + (trace.length ? " [" + trace.slice(-3).join(" ; ") + "]" : "")); }, ms);
  }
  function disarm() { until = 0; clearTimeout(timer); }

  var anchorClick = HTMLAnchorElement.prototype.click;
  function armed() { return until && Date.now() <= until; }
  // Vrai si le lien était pour nous (il ne doit alors ni partir vers Bambu Studio, ni se télécharger).
  function take(url, name) {
    if (!armed()) return false;
    url = String(url || "");
    var file;
    if (BAMBU.test(url)) file = fromBambu(url);
    else if (isFile(url) || (name && /^https:/i.test(url) && !OTHER.test(name))) file = { url: new URL(url, location.href).href, name: name || pageName() };
    else if (/^blob:/i.test(url) && fetched) file = { url: fetched, name: name || pageName() };
    else return false;
    disarm();
    if (!file) { toast(TXT.bad); return true; }
    window.postMessage({ munch: "envoi", url: file.url, name: safeName(file.name) }, location.origin);
    toast(TXT.wait, 200000);
    return true;
  }
  // Réponse de relais.js : un Orca ouvert a pris le fichier, ou il faut ouvrir Orca, ou une erreur.
  window.addEventListener("message", function (e) {
    if (e.source !== window || !e.data || e.data.munch !== "reponse") return;
    if (e.data.error) { toast(TXT.fail + e.data.error); return; }
    if (e.data.taken) { toast(TXT.sent); return; }
    var a = document.createElement("a");
    a.href = "orcaslicer://munch";
    anchorClick.call(a);
    toast(TXT.open);
  });

  // Les façons dont une page peut lancer un lien d'application.
  HTMLAnchorElement.prototype.click = function () {
    if (take(this.href, this.download)) return;
    return anchorClick.apply(this, arguments);
  };
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest && e.target.closest("a[href]");
    if (a && take(a.href, a.download)) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
  var open = window.open;
  window.open = function (url) {
    if (take(url)) return null;
    return open.apply(this, arguments);
  };
  var src = Object.getOwnPropertyDescriptor(HTMLIFrameElement.prototype, "src");
  Object.defineProperty(HTMLIFrameElement.prototype, "src", {
    configurable: true, enumerable: src.enumerable, get: src.get,
    set: function (v) { if (!take(v)) src.set.call(this, v); }
  });
  var setAttr = Element.prototype.setAttribute;
  Element.prototype.setAttribute = function (k, v) {
    if (this instanceof HTMLIFrameElement && String(k).toLowerCase() === "src" && take(v)) return;
    return setAttr.apply(this, arguments);
  };
  // Page qui charge d'abord le 3MF en mémoire (lien blob:) : on retient l'adresse d'origine. La trace
  // (sans les paramètres) s'affiche si l'envoi échoue, pour pouvoir corriger.
  function saw(url) {
    if (!armed()) return;
    try {
      var u = new URL(url, location.href);
      if (isFile(u.href)) fetched = u.href;
      if (/3mf|download/i.test(u.href)) trace.push(u.hostname + u.pathname.slice(-50));
    } catch (e) { /* adresse illisible : rien à retenir */ }
  }
  var pageFetch = window.fetch;
  window.fetch = function (req) {
    saw(req && req.url ? req.url : req);
    return pageFetch.apply(this, arguments);
  };
  var xhrOpen = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function (method, url) {
    saw(url);
    return xhrOpen.apply(this, arguments);
  };
  if (window.navigation) {
    navigation.addEventListener("navigate", function (e) {
      if (e.cancelable && take(e.destination.url)) e.preventDefault();
    });
  }

  // ---- le bouton
  function kind(text) {
    var t = (text || "").trim();
    if (!t || t.length > 60) return "";
    if (/3mf/i.test(t) && DOWNLOAD.test(t)) return "download";
    return /bambu\s*studio/i.test(t) && !/^bambu\s*studio$/i.test(t) ? "bambu" : "";
  }
  // Bouton de MakerWorld à utiliser : « Télécharger en 3MF », sinon « Ouvrir dans Bambu Studio ». Les liens
  // vers d'autres pages (« Bambu Studio » du menu ou du pied de page) ne comptent pas.
  // Recherche par le texte : le bouton n'est pas toujours un <button>.
  function findTarget() {
    var walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), n, found = null;
    while ((n = walk.nextNode())) {
      var k = kind(n.nodeValue);
      if (!k || (k === "bambu" && found)) continue;
      var p = n.parentElement;
      if (!p || p.closest("[data-munch],script,style,header,footer,nav") || !p.getClientRects().length) continue;
      var el = p.closest("button,a,[role=button]");
      if (!el && getComputedStyle(p).cursor === "pointer") el = p;
      if (!el || !kind(el.textContent)) continue;
      if (el.tagName === "A" && /^https?:/i.test(el.href) && !isFile(el.href) && el.pathname !== location.pathname) continue;
      if (k === "download") return el;
      found = el;
    }
    return found;
  }
  // La barre entière (bouton et sa flèche de menu), pour poser le nôtre dessous.
  function bar(el) {
    var h = el.getBoundingClientRect().height;
    // Le texte (21 px) est dans une barre de 44 à 48 px, elle-même dans un bloc plus haut.
    var max = Math.max(60, h * 1.4);
    while (el.parentElement && el.parentElement !== document.body
           && el.parentElement.getBoundingClientRect().height <= max) el = el.parentElement;
    return el;
  }

  // Un vrai clic sur le bouton de MakerWorld annule un envoi à Munch resté en attente.
  var used = null;
  document.addEventListener("click", function (e) {
    if (e.isTrusted && until && used && used.contains(e.target)) disarm();
  }, true);

  function send() {
    used = findTarget();
    arm(WAIT);
    if (used) used.click();
    else toast(TXT.next);
  }

  // ---- « U1 » dans le menu des imprimantes
  // Le menu n'existe que pendant le survol. Ses noms sont retenus pour retrouver, sur les pages suivantes, le
  // bouton qui l'ouvre, dans toutes les langues du site.
  var KEY = "munch_u1", mem = { on: false, all: "", names: [] };
  try { mem = Object.assign(mem, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) { /* rien de retenu */ }
  function remember() { try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch (e) { /* stockage refusé */ } }
  function label(b) { return (b.textContent || "").trim(); }

  // MakerWorld n'y met que les imprimantes assez grandes pour le modèle (souvent sans « A1 mini ») : le menu se
  // reconnaît à sa forme, « Toutes les imprimantes » puis seulement des noms d'imprimantes Bambu Lab.
  var MODEL = /^[APXH]\d[A-Z]?( (mini|Pro|Carbon|Combo|Max|Plus|Ultra))?$/i;
  function menus() {
    var out = [], seen = [];
    document.querySelectorAll("button:not([data-munch])").forEach(function (b) {
      var list = b.parentElement;
      if (!MODEL.test(label(b)) || seen.indexOf(list) >= 0) return;
      seen.push(list);
      var names = Array.prototype.map.call(list.querySelectorAll("button:not([data-munch])"), label);
      var models = names.filter(function (n) { return MODEL.test(n); }).length;
      if (names[0] && !MODEL.test(names[0]) && models && models >= (names.length - 1) * 0.6) out.push({ list: list, names: names });
    });
    return out;
  }
  function choose(on) {
    if (mem.on === on) return;
    mem.on = on;
    remember();
    tries = 0;
    if (!on) relabel();
    place();
  }
  function fillMenu(m) {
    var all = m.list.querySelector("button:not([data-munch])"), ours = m.list.querySelector("[data-munch=u1]");
    // Le menu change d'un modèle à l'autre : tous les noms vus sont gardés.
    var more = m.names.filter(function (n) { return n && mem.names.indexOf(n) < 0; });
    if (mem.all !== m.names[0] || more.length) { mem.all = m.names[0]; mem.names = mem.names.concat(more).slice(-80); remember(); }
    if (!ours) {
      ours = all.cloneNode(false);
      ours.classList.remove("selected");
      ours.setAttribute("data-munch", "u1");
      ours.textContent = "U1";
      ours.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        choose(true);
        all.click();        // tous les fichiers du modèle restent proposés
        mark();
      });
      all.insertAdjacentElement("afterend", ours);
      // Une autre imprimante choisie (vrai clic) : retour à la page normale.
      m.list.addEventListener("click", function (e) {
        var b = e.isTrusted && e.target.closest("button");
        if (b && b !== ours) { choose(false); mark(); }
      }, true);
    }
    function mark() {
      ours.classList.toggle("selected", mem.on);
      if (mem.on) m.list.querySelectorAll("button:not([data-munch])").forEach(function (b) { b.classList.remove("selected"); });
      else if (!m.list.querySelector(".selected") && triggers()[0]) {
        var now = label(triggers()[0]);
        m.list.querySelectorAll("button:not([data-munch])").forEach(function (b) { if (label(b) === now) b.classList.add("selected"); });
      }
    }
    mark();
  }

  // Le bouton du filtre (« Toutes les imprimantes ⌄ ») montre « U1 » quand elle est choisie.
  function triggers() {
    return Array.prototype.filter.call(document.querySelectorAll("button[aria-expanded]"), function (b) {
      return b.hasAttribute("data-munch-nom") || mem.names.indexOf(label(b)) >= 0;
    });
  }
  function textOf(b) { return document.createTreeWalker(b, NodeFilter.SHOW_TEXT).nextNode(); }
  function relabel() {
    triggers().forEach(function (b) {
      var t = textOf(b);
      if (!t) return;
      if (mem.on) {
        if (t.nodeValue !== "U1") { b.setAttribute("data-munch-nom", t.nodeValue); t.nodeValue = "U1"; }
      } else if (b.hasAttribute("data-munch-nom")) {
        if (t.nodeValue === "U1") t.nodeValue = b.getAttribute("data-munch-nom");
        b.removeAttribute("data-munch-nom");
      }
    });
  }
  // MakerWorld peut présélectionner une imprimante du compte : avec « U1 », on remet « Toutes les imprimantes »
  // pour ne cacher aucun fichier. Le menu s'ouvre au survol ; il reste invisible pendant ce temps.
  var tries = 0, busy = false;
  function showAll() {
    var b = triggers().filter(function (x) { return x.getClientRects().length; })[0];
    if (busy || tries > 2 || !b || !mem.all || b.getAttribute("data-munch-nom") === mem.all) return;
    if (menus().length) return;
    busy = true;
    tries++;
    var hide = document.createElement("style");
    hide.textContent = ".MuiPopper-root{visibility:hidden!important}";
    document.head.appendChild(hide);
    b.dispatchEvent(new MouseEvent("mouseover", { bubbles: true, relatedTarget: document.body }));
    setTimeout(function () {
      var m = menus()[0];
      if (m && mem.on) m.list.querySelector("button:not([data-munch])").click();
      b.dispatchEvent(new MouseEvent("mouseout", { bubbles: true, relatedTarget: document.body }));
      setTimeout(function () { hide.remove(); busy = false; }, 500);
    }, 300);
  }
  new MutationObserver(function (changes) {
    for (var i = 0; i < changes.length; i++) if (changes[i].addedNodes.length) { menus().forEach(fillMenu); return; }
  }).observe(document, { childList: true, subtree: true });

  function makeButton(floating) {
    var b = document.createElement("button");
    b.type = "button";
    b.setAttribute("data-munch", floating ? "coin" : "page");
    b.textContent = TXT.send;
    b.style.cssText = "all:initial;box-sizing:border-box;cursor:pointer;display:inline-flex;align-items:center;"
      + "justify-content:center;min-height:40px;padding:8px 18px;border-radius:20px;background:#0f766e;color:#fff;"
      + "font:600 14px/1.2 system-ui,sans-serif;white-space:nowrap;"
      + (floating ? "position:fixed;left:20px;bottom:20px;z-index:2147483000;box-shadow:0 2px 10px rgba(0,0,0,.3);"
        : "margin:12px 0 0;width:100%;min-height:48px;border-radius:8px;font-size:16px;");
    b.addEventListener("click", function (e) { e.preventDefault(); e.stopPropagation(); send(); });
    return b;
  }

  var toastTimer = 0;
  function toast(text, ms) {
    if (!document.body) return;
    var t = document.querySelector("[data-munch=avis]");
    if (!t) {
      t = document.createElement("div");
      t.setAttribute("data-munch", "avis");
      t.setAttribute("role", "status");
      t.style.cssText = "all:initial;position:fixed;left:20px;bottom:76px;z-index:2147483000;max-width:320px;"
        + "padding:12px 16px;border-radius:10px;background:#1f2937;color:#fff;font:14px/1.4 system-ui,sans-serif;";
      document.body.appendChild(t);
    }
    t.textContent = text;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.remove(); }, ms || 6000);
  }

  // MakerWorld change de page sans recharger : le bouton est reposé quand il manque.
  function place() {
    if (!document.body) return;
    var inPage = document.querySelector("[data-munch=page]"), corner = document.querySelector("[data-munch=coin]");
    var model = /\/models\/\d+/.test(location.pathname);
    if (model) { relabel(); if (mem.on) showAll(); }
    if (!model || !mem.on) {
      if (inPage) inPage.remove();
      if (corner) corner.remove();
      return;
    }
    var target = findTarget();
    if (target) {
      if (corner) corner.remove();
      target = bar(target);
      if (!inPage || inPage.previousElementSibling !== target) {
        if (inPage) inPage.remove();
        target.insertAdjacentElement("afterend", makeButton(false));
      }
    } else {
      // Bouton de MakerWorld introuvable : le nôtre reste en bas à gauche.
      if (inPage) inPage.remove();
      if (!corner) document.body.appendChild(makeButton(true));
    }
  }
  setInterval(place, 500);
})();
