"""0.20.0 : 3MF envoye depuis MakerWorld (Telechargements/Munch/Envoi) converti et ouvert tout seul, reglage pour le couper."""
import importlib, os, shutil, sys, tempfile, time
from common import ok, done, sample, fake_template
import fake_orca

tmp = tempfile.mkdtemp()
home = os.path.join(tmp, "home"); drop = os.path.join(home, "Downloads", "Munch", "Envoi"); os.makedirs(drop)
os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
orca, st, cur = fake_orca.install(os.path.join(tmp, "storage"), fake_template().config, dock=True)
sys.modules.pop("mange_3mf_any", None)
m = importlib.import_module("mange_3mf_any")
m.Inbox.EVERY = 0.05
sent = []
m.OPENER.available = lambda: True
m.OPENER.open = lambda p: sent.append(p) or True
m.OPENER.PAUSE = 0
st["plugin"]().register_capabilities()
tab = st["caps"][0](); tab.on_load(); tab.get_ui(); w = st["page"]
tab.on_message({"command": "init"}); tab.on_message({"command": "capture"})
def until(c, t=20):
    end = time.time() + t
    while time.time() < end:
        if c(): return True
        time.sleep(0.02)
    return False
def got(c): return [p for p in w.posts if p.get("command") == c]
def put(name):
    n = len(got("analysis")); k = len(got("inbox"))
    shutil.copy(sample("sample_pokeballs.3mf"), os.path.join(drop, name + ".tmp")); os.replace(os.path.join(drop, name + ".tmp"), os.path.join(drop, name))
    p = w.wait("inbox", k + 1)["path"]
    tab.on_message({"command": "analyze", "path": p, "template": "saved", "inbox": True})
    return w.wait("analysis", n + 1)

ok(got("state")[-1]["auto"] == "on", "actif d'office sous Windows")
an = put("Un.3mf"); w.wait("auto")
ok(got("auto")[0]["token"] == an["token"], "la page est prevenue une fois l'analyse finie, avec le bon travail")
time.sleep(0.2); ok(not st["notes"], "pas de notification quand tout se fait seul")
ok("auto" not in m.CONVERTER.replay["analysis"], "page redemarree : pas de deuxieme conversion")
tab.on_message({"command": "convert", "token": an["token"], "template": "saved"})
w.wait("built"); tab.on_message({"command": "write", "token": an["token"]}); r = w.wait("result")
ok(until(lambda: sent == [r["files"][0]["path"]]), "converti, puis donne a Orca")
tab.on_message({"command": "auto_wait", "name": "Un.3mf"})
ok("Un.3mf" in st["notes"][-1][1], "un choix a faire : notification")
tab.on_message({"command": "auto_open", "on": False})
tab.on_message({"command": "init"})
ok(got("state")[-1]["auto"] == "off", "case decochee, retenue")
k, a = len(st["notes"]), len(got("auto")); put("Deux.3mf")
ok(until(lambda: len(st["notes"]) == k + 1) and len(got("auto")) == a, "coupe : analyse seulement, comme avant")
p = os.path.join(home, "Downloads", "Main.3mf"); shutil.copy(sample("sample_pokeballs.3mf"), p)
tab.on_message({"command": "auto_open", "on": True})
n = len(got("analysis")); tab.on_message({"command": "analyze", "path": p, "template": "saved"}); w.wait("analysis", n + 1); time.sleep(0.2)
ok(len(got("auto")) == a, "3MF choisi a la main : jamais converti tout seul")
m.OPENER.available = lambda: False
ok(m.auto_open() == "none", "autre systeme : ni reglage, ni conversion toute seule")
K = ("au_opt", "au_run", "au_stop", "news_0200_a")
ok(all(m.TEXTS[l].get(x) for l in m.TEXTS for x in K) and m.NEWS["0.20.0"] == ["news_0200_a"], "textes dans les 23 langues, nouveaute annoncee")
ok(all(m.TEXTS[l]["convert"] in m.TEXTS[l]["au_stop"] for l in m.TEXTS), "le bouton cite porte son vrai nom")
tab.on_unload(); done()
