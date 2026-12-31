"""0.21.0 : « + » et « - » d'Orca a cote de « Filament », montres pour les imprimantes a plusieurs tetes (fausses fenetres Windows)."""
import ctypes, os, sys, tempfile, types
from common import ok, done, fake_template
import fake_orca

tmp = tempfile.mkdtemp()
orca, st, cur = fake_orca.install(os.path.join(tmp, "storage"), fake_template().config, dock=True)
sys.modules.pop("mange_3mf_any", None)
import importlib
m = importlib.import_module("mange_3mf_any")

class Win:
    """La barre « Filament » d'OrcaSlicer 2.5.5, relevee dans le vrai Orca : 1 titre, 11..19 ses enfants."""
    def __init__(self):
        self.vis = {11: 1, 12: 1, 13: 0, 14: 0, 15: 0, 16: 0, 17: 0, 18: 1, 19: 1}
        self.pos = {h: [0, 0, 20, 20] for h in self.vis}
        self.pos.update({18: [332, 5, 348, 25], 19: [366, 5, 382, 25]})
        self.cls = {11: "Button", 12: "Static", 13: "Static", 14: "wxWindowNR", 15: "wxWindowNR", 16: "Button", 17: "Button", 18: "Button", 19: "Button"}
        self.count, self.moves = 4, 0
    def GetDlgCtrlID(self, h): return 5111 if h == 15 else -h
    def GetWindow(self, h, how): return (11 if h == 1 else None) if how == 5 else (h + 1 if h < 19 else None)
    def GetParent(self, h): return 1
    def IsWindow(self, h): return 1
    front = 0
    def IsWindowVisible(self, h): return self.front and self.vis[h]
    def GetClassNameW(self, h, buf, n): buf.value = self.cls[h]
    def GetWindowLongW(self, h, k): return 0x10000000 if self.vis[h] else 0
    def GetWindowRect(self, h, r):
        for i, v in enumerate(self.pos[h]): r._obj[i] = v
    def MapWindowPoints(self, *a): pass
    def SetWindowPos(self, h, _z, x, y, w, k, f): self.pos[h] = [x, y, x + w, y + k]; self.vis[h] = 1; self.moves += 1
    def ShowWindowAsync(self, h, how): self.vis[h] = 1 if how else 0
    def EnumWindows(self, cb, _l): cb(9, None)
    def EnumChildWindows(self, h, cb, _l):
        for x in sorted(self.vis):
            if not cb(x, None): break

def make():
    w = Win()
    tab = types.SimpleNamespace(user32=lambda: w, pid=lambda h: os.getpid(), proc=lambda f: f,
                                text=lambda h: {12: "Filament", 13: "(%d)" % w.count}.get(h, ""))
    b = m.SpoolButtons(tab); b.lib = w
    b.printer = (4, False); b.heads = lambda: b.printer
    return w, b

w, b = make(); n0 = len(st["notes"])
b.tick(); ok(len(st["notes"]) == n0 and not b.told, "Preparer pas a l'ecran : pas encore d'annonce")
ok(w.vis[16] and w.pos[16] == [298, 5, 314, 25] and not w.vis[17], "U1, 4 filaments : « + » a sa place, pas de « - »")
w.front = 1; b.tick(); b.tick(); ok(len(st["notes"]) == n0 + 1 and m.tr("news_0210_a").replace("\u2212", "-") in st["notes"][-1][1], "annonce une seule fois dans Orca")
ok(m.news_due() == [], "premiere installation : pas la liste de toutes les nouveautes")
w2, b2 = make(); w2.front = 1; b2.tick(); ok(len(st["notes"]) == n0 + 1, "jamais redite au demarrage suivant")
n = w.moves; b.tick(); ok(w.moves == n, "rien ne bouge si rien ne change")
w.count = 5; b.tick()
ok(w.vis[17] and w.pos[17] == [278, 5, 294, 25], "5 filaments : « - » a cote")
w.pos[18] = [432, 5, 448, 25]; b.tick()
ok(w.pos[16][0] == 398 and w.pos[17][0] == 378, "barre elargie : les boutons suivent")
w.count = 4; b.tick(); ok(w.vis[16] and not w.vis[17], "retour a 4 : « - » se cache, jamais moins de filaments que de tetes")
w.vis[18] = 0; b.tick(); ok(w.pos[16][0] == 332, "sans bouton de synchro : place a cote des reglages")
w.vis[18] = 1; w.count = 5; b.tick(); b.printer = (1, True); b.tick()
ok(w.vis[16] and not w.vis[17] and not b.mine, "P1S : Orca garde son « + », notre « - » est retire")
n = w.moves; w.vis[17] = 1; w.count = 3; b.tick(); ok(w.moves == n and w.vis[17], "P1S : on ne touche plus a rien")
w, b = make(); b.tick(); b.printer = (1, False); b.tick(); ok(not w.vis[16], "une seule tete, une seule bobine : pas de bouton")
w, b = make(); w.vis[16] = 1; b.tick(); ok(not w.moves, "Orca qui montre deja « + » : on ne touche a rien")
w, b = make(); w.cls[17] = "Static"; b.tick(); ok(not w.moves and b.row is None, "barre inconnue (autre version d'Orca) : on ne touche a rien")
w, b = make(); b.tick(); m.save_options(dict(m.load_options(), spools=False)); b.tick()
ok(not w.vis[16] and b.mode() == "off", "case decochee : bouton retire")
b.printer = (1, False); ok(b.mode() == "none", "imprimante pas concernee : pas de case")
m.save_options(dict(m.load_options(), spools=True)); b.printer = (4, False); b.tick(); w.vis[17] = 0
b.quit = types.SimpleNamespace(set=lambda: None); b.stop(); ok(not w.vis[16], "plugin arrete : bouton retire")
real = m.SpoolButtons(m.TAB_BUTTON)
preset = lambda **k: types.SimpleNamespace(preset_bundle=lambda: types.SimpleNamespace(current_printer_preset=lambda: types.SimpleNamespace(config_value=lambda x: k.get(x, ""))))
host = m.orca.host
b.heads = lambda: (0, False); b.printer = (4, False); b.learn(); ok(b.printer == (4, False), "Orca pas pret : l'imprimante connue reste")
seen = []; m.SPOOLS.learn = lambda: seen.append(1)
m.orca.host = preset(nozzle_diameter="0.4,0.4,0.4,0.4", single_extruder_multi_material="0", printer_model="Snapmaker U1"); ok(real.heads() == (4, False), "U1 lue dans Orca")
m.orca.host = preset(nozzle_diameter="0.4,0.4", single_extruder_multi_material="0", printer_model="Bambu Lab H2D"); ok(real.heads() == (2, True), "Bambu a deux buses : Orca gere")
m.orca.host = host
st["plugin"]().register_capabilities(); tab = st["caps"][0](); tab.on_load(); tab.get_ui(); p = st["page"]
tab.on_message({"command": "init"})
ok([x for x in p.posts if x.get("command") == "state"][-1]["spools"] == "none", "hors de Windows : ni case, ni bouton")
tab.on_message({"command": "spools_opt", "on": False}); ok(m.load_options()["spools"] is False, "case retenue")
ok(all(m.TEXTS[l].get(x) for l in m.TEXTS for x in ("sb_opt", "news_0210_a")) and m.NEWS["0.21.0"] == ["news_0210_a"], "textes dans les 23 langues, nouveaute annoncee")
seen.clear(); ev = m.orca.LifecycleEvent
tab.on_lifecycle_event(ev.NewProject, types.SimpleNamespace(name="")); ok(seen, "nouveau projet : imprimante relue")
seen.clear(); tab.get_icon(); ok(seen == [1], "lue des la creation de l'onglet, sans l'ouvrir")
tab.on_unload(); done()
