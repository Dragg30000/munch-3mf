"""Munch-3MF 0.14.1 (issue #1, jbat66) : « a cote du 3MF d'origine » dit clairement ou va le fichier converti.
Fichier glisse ou choisi avec Parcourir (pas de chemin) : Telechargements, dit avant et apres la conversion.
Dossier ou Orca ne laisse pas ecrire (pas d'acces complet) : Telechargements, et le message le dit."""
import base64, importlib, os, shutil, sys, tempfile
from common import ok, done, sample, fake_template
import fake_orca

tmp = tempfile.mkdtemp(dir="/var/tmp" if os.path.isdir("/var/tmp") else None)  # pas sous /tmp : Munch-3MF y voit un dossier temporaire
home = os.path.join(tmp, "home"); dl = os.path.join(home, "Downloads"); os.makedirs(dl)
os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
orca, st, cur = fake_orca.install(os.path.join(tmp, "storage"), fake_template().config)
sys.modules.pop("mange_3mf_any", None)
m = importlib.import_module("mange_3mf_any")
proj = os.path.join(tmp, "Projets", "Noel"); os.makedirs(proj)
src = os.path.join(proj, "christmas tree.3mf"); shutil.copy(sample("sample_pokeballs.3mf"), src)


def plan(an):
    return [{"plates": f["plates"], "slots": [{"src": s["src"], "base": s["base"]} for s in f["slots"]]} for f in an["files"]]


st["plugin"]().register_capabilities()
tab = st["caps"][0]()
html = tab.get_ui()
w = st["page"]
tab.on_message({"command": "init"}); w.wait("state")
tab.on_message({"command": "capture"}); w.wait("state", 2)
ok('data-t="out_note"' in html and m.TEXTS["fr"]["out_note"].startswith("Marche quand"), "Réglages : note sous « à côté du 3MF d'origine »")
ok(m.output_choice()[0] == "beside", "choix par défaut : à côté du 3MF d'origine")

print("== chemin connu, dossier où l'on peut écrire : à côté")
tab.on_message({"command": "analyze", "path": src, "template": "saved"})
an = w.wait("analysis")
ok("Noel" in an["dest_hint"], "analyse : %s" % an["dest_hint"])
tab.on_message({"command": "convert", "token": an["token"], "template": "saved", "files": plan(an)})
b = w.wait("built"); tab.on_message({"command": "write", "token": b["token"]})
r = w.wait("result")
ok(os.path.dirname(r["files"][0]["path"]) == proj and not any("Téléchargements" in x for x in r["files"][0]["warnings"]),
   "écrit à côté, sans message : %s" % r["files"][0]["path"])

print("== fichier glissé (pas de chemin) : Téléchargements, dit avant et après")
data = open(src, "rb").read()
tab.on_message({"command": "upload_part", "id": "u1", "i": 0, "n": 1, "data": base64.b64encode(data).decode()})
tab.on_message({"command": "analyze", "upload_id": "u1", "name": "christmas tree.3mf", "template": "saved"})
an = w.wait("analysis", 2)
ok(an["dest_hint"] == m.TEXTS["fr"]["dest_drop"], "analyse : « %s »" % an["dest_hint"])
tab.on_message({"command": "convert", "token": an["token"], "template": "saved", "files": plan(an)})
b = w.wait("built", 2); tab.on_message({"command": "write", "token": b["token"]})
r = w.wait("result", 2)
f = r["files"][0]
ok(os.path.dirname(f["path"]) == dl and f["warnings"][0] == m.TEXTS["fr"]["res_drop"], "résultat : Téléchargements, « %s »" % f["warnings"][0])

print("== Orca refuse le dossier (pas d'accès complet) : Téléchargements, et on le dit")
real_open = m.__builtins__["open"] if isinstance(m.__builtins__, dict) else m.__builtins__.open
def guarded(path, mode="r", *a, **k):
    if "w" in mode and os.path.abspath(str(path)).startswith(proj):
        raise PermissionError(13, "Access denied by Orca", str(path))
    return real_open(path, mode, *a, **k)
m.open = guarded
tab.on_message({"command": "analyze", "path": src, "template": "saved"})
an = w.wait("analysis", 3)
tab.on_message({"command": "convert", "token": an["token"], "template": "saved", "files": plan(an)})
b = w.wait("built", 3); tab.on_message({"command": "write", "token": b["token"]})
r = w.wait("result", 3)
f = r["files"][0]
ok(os.path.dirname(f["path"]) == dl and f["warnings"][0] == m.TEXTS["fr"]["res_denied"].format(proj),
   "résultat : Téléchargements, « %s »" % f["warnings"][0])
ok(os.path.isfile(f["path"]) and os.path.getsize(f["path"]) > 1000, "le fichier est bien écrit")
del m.open

print("== Téléchargements choisi : jamais de message")
m.save_options(dict(m.load_options(), out="downloads"))
ok(m.output_reason("") == "" and m.output_reason(src) == "", "pas de raison en mode Téléchargements")
ok(all(m.TEXTS[l].get(k) for l in m.TEXTS for k in ("out_note", "dest_drop", "res_drop", "res_denied")), "4 textes dans les %d langues" % len(m.TEXTS))
ok(all("{0}" in m.TEXTS[l]["res_denied"] for l in m.TEXTS), "le dossier refusé est nommé dans chaque langue")
done()
