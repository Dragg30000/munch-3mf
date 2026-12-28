// Passe à fond.js le fichier demandé par munch.js, et lui rend la réponse.
var RELOAD = chrome.i18n.getMessage("reload");
window.addEventListener("message", function (e) {
  if (e.source !== window || !e.data || e.data.munch !== "envoi") return;
  function answer(error, taken) { window.postMessage({ munch: "reponse", error: error || "", taken: !!taken }, location.origin); }
  try {
    chrome.runtime.sendMessage({ url: String(e.data.url), name: String(e.data.name) }, function (r) {
      answer(chrome.runtime.lastError ? chrome.runtime.lastError.message : r && r.error, r && r.taken);
    });
  } catch (err) {
    answer(RELOAD);      // extension mise à jour pendant que la page était ouverte
  }
});
