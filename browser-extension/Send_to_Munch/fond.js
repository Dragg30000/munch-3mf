// Télécharge le 3MF dans Téléchargements/Munch/Envoi. Munch-3MF (0.18.2) y prend le fichier en le déplaçant :
// s'il a disparu après TAKE ms, un Orca ouvert s'en occupe ; sinon, aucun Orca ne tourne avec Munch.
var DOWNLOAD = 180000, TAKE = 3000, CHECK = 11500;
var states = {}, gone = {}, checked = 0;

chrome.downloads.onChanged.addListener(function (d) {
  if (d.state) states[d.id] = d.state.current === "interrupted" ? (d.error && d.error.current) || chrome.i18n.getMessage("interrupted") : d.state.current;
  if (d.exists && d.exists.current === false) gone[d.id] = true;
});

function wait(ms) { return new Promise(function (done) { setTimeout(done, ms); }); }

// Le navigateur ne regarde si les fichiers existent encore qu'à l'appel de search(), et au plus une fois toutes
// les 10 s : un seul appel, au bon moment. La réponse arrive par onChanged.
async function taken(id) {
  await wait(Math.max(TAKE, checked + CHECK - Date.now()));
  if (gone[id]) return true;
  checked = Date.now();
  await chrome.downloads.search({ id: id });
  for (var i = 0; i < 10 && !gone[id]; i++) await wait(100);
  return !!gone[id];
}

async function deliver(url, name) {
  var id = await chrome.downloads.download({ url: url, filename: "Munch/Envoi/" + name, conflictAction: "uniquify", saveAs: false });
  var end = Date.now() + DOWNLOAD;
  while (!states[id] || states[id] === "in_progress") {
    if (Date.now() > end) return { taken: false };      // très gros fichier : Orca s'ouvre et le prendra à la fin
    await wait(100);
  }
  if (states[id] !== "complete") return { error: states[id] };
  return { taken: await taken(id) };
}

chrome.runtime.onMessage.addListener(function (m, from, answer) {
  var name = String(m && m.name || "").replace(/[\\/]/g, "_");
  var page = from.id === chrome.runtime.id && /^https:\/\/(www\.)?makerworld\.com\//.test(from.url || "");
  if (!page || !/^https:\/\//.test(m.url) || !/^[^.].*\.3mf$/i.test(name)) { answer({ error: chrome.i18n.getMessage("refused") }); return; }
  deliver(m.url, name).then(answer, function (e) { answer({ error: String(e && e.message || e) }); });
  return true;
});
