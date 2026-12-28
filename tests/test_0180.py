"""0.18.0 : 3MF envoye par l'extension de navigateur « Envoyer a Munch » (Telechargements/Munch) analyse tout seul
dans l'onglet, et liste de sechage d'OrcaSlicer 2.5.4+ retiree du projet converti."""
import importlib, io, json, os, shutil, sys, tempfile, time, zipfile
from common import ok, done, sample, fake_template, plan_of
import fake_orca

tmp = tempfile.mkdtemp()
home = os.path.join(tmp, "home")
box = os.path.join(home, "Downloads", "Munch")
os.makedirs(os.path.dirname(box))
os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
storage = os.path.join(tmp, "storage")
orca, st, cur = fake_orca.install(storage, fake_template().config)
sys.modules.pop("mange_3mf_any", None)
m = importlib.import_module("mange_3mf_any")
m.Inbox.EVERY = 0.05
drop = os.path.join(box, "Envoi")


def put(name, age=0.0, src="sample_pokeballs.3mf"):
    """Comme le navigateur : ecriture sous un nom provisoire, puis le nom definitif."""
    os.makedirs(drop, exist_ok=True)
    p = os.path.join(drop, name)
    shutil.copyfile(sample(src), p + ".crdownload")
    os.replace(p + ".crdownload", p)
    t = time.time() - age
    if age:
        os.utime(p, (t, t))
    return os.path.join(box, name)      # la ou Munch le range en le prenant


def asked(w):
    return [os.path.basename(p["path"]) for p in w.posts if p.get("command") == "inbox"]


def until(cond, timeout=20):
    end = time.time() + timeout
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.02)
    return False


print("== onglet jamais ouvert")
st["plugin"]().register_capabilities()
tab = st["caps"][0]()
tab.on_load()
w = st["page"]
time.sleep(0.2)
ok(not asked(w) and not st["notes"], "dossier absent : rien ne se passe, pas d'erreur")
first = put("Dragon.3mf")
ok(until(lambda: st["notes"]), "notification a l'arrivee")
ok("Dragon.3mf" in st["notes"][-1][1] and "Munch-3MF" in st["notes"][-1][1], "elle nomme le fichier et l'onglet : %s" % st["notes"][-1][1])
ok(not asked(w), "rien n'est envoye a une page qui n'existe pas")
html = tab.get_ui()
ok("function inbox(" in html and 'm.command=="inbox"' in html, "la page sait recevoir un fichier")
tab.on_message({"command": "init"})
w.wait("inbox")
ok(asked(w) == ["Dragon.3mf"], "onglet ouvert : le fichier en attente est demande")

print("== analyse demandee par la page")
tab.on_message({"command": "analyze", "path": first, "inbox": True})
an = w.wait("analysis")
ok(an["files"], "fichier analyse, comme un clic sur « Analyser »")
ok(until(lambda: len(st["notes"]) == 2), "notification « pret »")
tab.on_message({"command": "recent"})
rec = [p for p in w.posts if p.get("command") == "recent"][-1]
ok("Dragon.3mf" in json.dumps(rec), "le fichier est dans la liste des 3MF recents")

print("== onglet ouvert")
put("Goten.3mf")
ok(until(lambda: "Goten.3mf" in asked(w)), "demande directement a la page")
with open(os.path.join(drop, "Autre.3mf.crdownload"), "wb") as f:
    f.write(b"x")
shutil.copyfile(sample("sample_pokeballs.3mf"), os.path.join(box, "Goten - U1.3mf"))
time.sleep(0.4)
ok(asked(w) == ["Dragon.3mf", "Goten.3mf"], "telechargement en cours et fichiers deja ranges ignores : %s" % asked(w))
ok(os.listdir(drop) == ["Autre.3mf.crdownload"] and os.path.isfile(os.path.join(box, "Goten.3mf")), "fichiers pris : sortis de Envoi, ranges dans Munch")
put("Goten.3mf")
ok(until(lambda: "Goten (2).3mf" in asked(w)), "meme modele renvoye : l'ancien n'est pas ecrase")

print("== Orca ferme puis relance")
tab.on_unload()
time.sleep(0.15)
put("Pendant.3mf")
time.sleep(0.3)
ok("Pendant.3mf" not in asked(w), "surveillance arretee avec le plugin")
tab.on_load()
ok(until(lambda: "Pendant.3mf" in asked(w)), "fichier recu pendant l'ouverture d'Orca : pris au demarrage")
tab.on_unload(); time.sleep(0.15); tab.on_load(); time.sleep(0.4)
ok(asked(w).count("Pendant.3mf") == 1, "deja pris : pas repris au demarrage suivant")
tab.on_unload(); time.sleep(0.15)
put("Vieux.3mf")
one, two = m.Inbox(m.CONVERTER), m.Inbox(m.CONVERTER)
one.FRESH = -5
ok(one.scan() == [] and m.Inbox.FRESH == 900, "fichier depose depuis plus de 15 minutes : laisse")

print("== plusieurs Orca ouverts")
one = m.Inbox(m.CONVERTER)
got = []
class Conv:
    def __init__(self, n): self.n = n
    def receive(self, path): got.append((self.n, os.path.basename(path)))
one.conv, two.conv = Conv(1), Conv(2)
old_rank = m.TAB_BUTTON.rank
now = {"one": 1, "two": 0}
def turn(box, name):
    m.TAB_BUTTON.rank = lambda: now[name]
    box.step()
one.TURN = two.TURN = 0.4
for _ in range(12):
    turn(one, "one"); turn(two, "two"); time.sleep(0.03)
ok(got == [(2, "Vieux.3mf")], "le dernier Orca utilise prend le modele, lui seul : %s" % got)
put("Encore.3mf"); got.clear()
end = time.time() + 1.2
while time.time() < end:
    turn(one, "one"); time.sleep(0.03)
ok(got == [(1, "Encore.3mf")], "s'il ne le prend pas, l'autre s'en charge")
for i in range(20):
    put("Course %d.3mf" % i)
got.clear(); now["one"] = 0
import threading
def race(b):
    for _ in range(40):
        b.step(); time.sleep(0.01)
m.TAB_BUTTON.rank = lambda: 0
th = [threading.Thread(target=race, args=(b,)) for b in (one, two)]
[t.start() for t in th]; [t.join() for t in th]
names = [n for n in os.listdir(box) if n.startswith("Course")]
ok(len(names) == 20 and not [n for n in os.listdir(drop) if n.startswith("Course")], "20 fichiers, deux Orca en meme temps : chacun pris une seule fois")
m.TAB_BUTTON.rank = old_rank

print("== l'onglet passe devant (0.18.1, faux Windows)")


class Win:
    """Fausses fenetres de Windows : fenetre -> texte, parent, visible, active, hauteur, processus."""

    def __init__(self):
        me = os.getpid()
        self.w = {1: ("OrcaSlicer", 0, 1, 1, 900, me), 2: ("", 1, 1, 1, 40, me), 3: ("Prepare", 2, 1, 1, 36, me),
                  4: ("Munch-3MF", 2, 1, 1, 36, me), 5: ("Munch-3MF", 1, 1, 1, 700, me),
                  6: ("Munch-3MF", 1, 0, 1, 36, me), 9: ("Munch-3MF", 0, 1, 1, 36, me + 1)}
        self.sent = []

    def put(self, h, i, v):
        t = list(self.w[h]); t[i] = v; self.w[h] = tuple(t)

    def EnumWindows(self, cb, l):
        for h in [h for h, v in self.w.items() if v[1] == 0]:
            if not cb(h, l): break

    def EnumChildWindows(self, top, cb, l):
        for h in [h for h, v in self.w.items() if v[1]]:
            if top == 1 and not cb(h, l): break

    def GetParent(self, h): return self.w[h][1]
    def GetAncestor(self, h, k): return 1
    def IsWindow(self, h): return h in self.w
    def IsWindowVisible(self, h): return self.w[h][2]
    def IsWindowEnabled(self, h): return self.w[h][3]
    def PostMessageW(self, *a): self.sent.append(a); return 1


def button(win):
    b = m.TabButton()
    b.lib, b.proc = win, lambda f: f
    b.pid, b.text, b.height = (lambda h: win.w[h][5]), (lambda h: win.w[h][0]), (lambda h: win.w[h][4])
    b.WAIT, b.PAUSE, b.AGAIN = 0.6, 0.01, 0.2
    return b


win = Win(); b = button(win)
ok(b.show(lambda: True) and [a[:2] for a in win.sent] == [(4, 0x201), (4, 0x202)], "un clic, sur le bouton de l'onglet seulement")
win.put(4, 0, "")
ok(b.show(lambda: True) and win.sent[-1][0] == 4, "barre etroite, texte retire par Orca : bouton deja repere")
ok(button(win).show(lambda: True) is False, "jamais vu avec son texte : pas de clic au hasard")
win.put(4, 0, "Munch-3MF"); win.put(1, 3, 0); win.sent.clear()
ok(b.show(lambda: True) is False and not win.sent, "une fenetre d'Orca attend une reponse : pas de clic")
win.put(1, 3, 1)
ok(b.show(lambda: len(win.sent) >= 4, first=True) and len(win.sent) == 4, "premiere fois : reclique jusqu'a ce que la page demarre")
win.sent.clear()
ok(b.show(lambda: False, first=True) is False and win.sent, "page jamais demarree : on le sait (notification)")
if os.name != "nt":
    ok(m.TabButton().show(lambda: True) is False, "ailleurs que sous Windows : rien, tout de suite")
old, notes = m.TAB_BUTTON, len(st["notes"])
win.sent.clear(); m.TAB_BUTTON = button(win); m.CONVERTER.tab_ready = False
m.TAB_BUTTON.show = lambda built, first=False: first
m.TAB_BUTTON.front = lambda: None
m.CONVERTER.receive(os.path.join(box, "Vieux.3mf"))
ok(len(st["notes"]) == notes and m.CONVERTER.pending, "onglet montre : pas de notification, analyse en attente de la page")
m.TAB_BUTTON = old

print("== liste de sechage (OrcaSlicer 2.5.4 et plus)")
cfg = fake_template().config
KEY = "filament_dev_value_count"
cfg[KEY] = ["filament_dev_ams_drying_temperature:1,1,1,1"]
t = m.Template(cfg, "BambuStudio-02.08.01.55", "2.5.5")
src = m.Source3MF(open(sample("sample_dragon.3mf"), "rb").read(), "dragon.3mf")
res = m.convert(src, t, plan_of(m.analyze(src, t)))
out = json.loads(zipfile.ZipFile(io.BytesIO(res[0]["data"])).read(m.PROJECT_CFG))
ok(KEY not in out, "retiree du projet converti")
ok(KEY in t.config, "tes reglages ne sont pas touches")
ok(KEY not in m.build_project_config(t, []), "retiree aussi sans filament")

print("== extension « Envoyer a Munch » dans les nouveautes (0.18.3)")
EXT = ("ext_title", "news_0183_a", "ext_1", "ext_2", "ext_3", "ext_get", "ext_how")
ok(m.NEWS["0.18.3"] == ["news_0183_a"] and all(m.TEXTS[l].get(k) for l in m.TEXTS for k in EXT), "annoncee, textes dans les 23 langues")
ok(all("chrome://extensions" in m.TEXTS[l]["ext_2"] and "Send_to_Munch" in m.TEXTS[l]["ext_3"] and "U1" in m.TEXTS[l]["ext_3"]
       for l in m.TEXTS), "adresse, dossier et « U1 » cites dans chaque langue")
opened, keep = [], m.open_browser
m.open_browser = opened.append
for what in ("get", "how", "https://ailleurs.example"):
    tab.on_message({"command": "ext_link", "what": what})
m.open_browser = keep
ok(opened == [m.EXT_LINKS["get"], m.EXT_LINKS["how"], m.EXT_LINKS["how"]], "les deux liens, jamais une autre adresse")
ok(all(k in m.panel_html("fr") for v in m.NEWS.values() for k in v), "panneau : textes de toutes les nouveautes, pas leurs cles")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for n in ("get", "how"):
    ok(os.path.isfile(os.path.join(REPO, m.EXT_LINKS[n].split("/main/")[1])), "« %s » : le fichier est dans le depot" % n)
z = zipfile.ZipFile(os.path.join(REPO, "browser-extension", "Send_to_Munch.zip"))
SRC = os.path.join(REPO, "browser-extension", "Send_to_Munch")
files = sorted(os.path.relpath(os.path.join(d, f), os.path.dirname(SRC)).replace(os.sep, "/") for d, _, fs in os.walk(SRC) for f in fs)
ok(sorted(z.namelist()) == files and all(z.read(f) == open(os.path.join(os.path.dirname(SRC), f), "rb").read() for f in files),
   "zip identique aux sources de l'extension")
done()
