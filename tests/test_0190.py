"""0.19.0 : projet converti ouvert tout seul dans Orca (message WM_COPYDATA a sa fenetre, faux Windows), et les secours."""
import ctypes, importlib, os, shutil, sys, tempfile, time
from common import ok, done, sample, fake_template, plan_of
import fake_orca

tmp = tempfile.mkdtemp()
home = os.path.join(tmp, "home"); dl = os.path.join(home, "Downloads"); os.makedirs(dl)
os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
orca, st, cur = fake_orca.install(os.path.join(tmp, "storage"), fake_template().config, dock=True)
sys.modules.pop("mange_3mf_any", None)
m = importlib.import_module("mange_3mf_any")
m.Inbox.EVERY = 30
ME = os.getpid()


def unescape(line):
    """unescape_strings_cstyle d'Orca : elements entre guillemets, separes par « ; »."""
    out, i = [], 0
    while i < len(line):
        assert line[i] == '"'; i += 1; cur_ = ""
        while line[i] != '"':
            if line[i] == "\\": i += 1
            cur_ += line[i]; i += 1
        out.append(cur_); i += 1
        if i < len(line): assert line[i] == ";"; i += 1
    return out


class Data(ctypes.Structure):
    _fields_ = [("dwData", ctypes.c_size_t), ("cbData", ctypes.c_uint32), ("lpData", ctypes.c_void_p)]


class Win:
    """Fenetres : autre Orca d'abord, puis une fenetre secondaire de celui-ci, puis sa fenetre principale."""
    def __init__(self):
        self.w = {1: (ME + 1, True), 2: (ME, False), 3: (ME, True)}; self.got = []; self.answer = 1; self.on = None
    def EnumWindows(self, cb, _l):
        for h in self.w:
            if not cb(h, None): break
    def GetPropW(self, h, k): return 7 if self.w[h][1] and k.startswith("Instance_Hash_M") else None
    def SendMessageTimeoutW(self, h, msg, wp, lp, flags, wait, res):
        d = Data.from_address(lp)
        text = ctypes.string_at(d.lpData, d.cbData).decode("utf-32-le" if ctypes.sizeof(ctypes.c_wchar) == 4 else "utf-16-le")
        ok(text.endswith("\0") and d.dwData == 1 and msg == 0x4A, "message comme celui d'un autre Orca, texte termine par un zero")
        if self.answer:
            self.got.append((h, unescape(text[:-1])))
            if self.on: self.on(self.got[-1][1][1])
        return self.answer


win = Win()
b = m.TAB_BUTTON
def no_windows(): return None
b.pid, b.proc = (lambda h: win.w[h][0]), (lambda f: f)
m.OPENER.PAUSE = 0.05

def until(cond, t=20):
    end = time.time() + t
    while time.time() < end:
        if cond(): return True
        time.sleep(0.02)
    return False


print("== le message")
b.user32, m.OPENER.ready = (lambda: win), True
odd = os.path.join(dl, 'Éà; ポケ "x" \\ y.3mf' if os.name != "nt" else "Éà; ポケ.3mf")
shutil.copy(sample("sample_pokeballs.3mf"), odd)
ok(m.OPENER.open(odd) and win.got == [(3, ["orca-slicer", odd])], "fenetre principale de cet Orca seulement, chemin intact (accents, « ; », guillemets, japonais)")
ok(not m.OPENER.open(odd + "x") and len(win.got) == 1, "fichier absent : rien n'est envoye")
del win.w[3]
ok(not m.OPENER.open(odd) and len(win.got) == 1, "fenetre introuvable : echec, jamais l'autre Orca")
win.w[3] = (ME, True); win.got.clear()

print("== conversion dans l'onglet")
st["plugin"]().register_capabilities()
tab = st["caps"][0](); tab.on_load(); tab.get_ui(); w = st["page"]
tab.on_message({"command": "init"})
tab.on_message({"command": "capture"})
def opened(p): tab.on_lifecycle_event("ProjectOpened", type("C", (), {"name": p})())
def convert(name):
    p = os.path.join(dl, name); shutil.copy(sample("sample_pokeballs.3mf"), p)
    n = sum(1 for x in w.posts if x.get("command") == "analysis"); k = sum(1 for x in w.posts if x.get("command") == "result")
    tab.on_message({"command": "analyze", "path": p, "template": "saved"})
    an = w.wait("analysis", n + 1)
    b_ = sum(1 for x in w.posts if x.get("command") == "built")
    tab.on_message({"command": "convert", "token": an["token"], "template": "saved", "files": plan_of(an)})
    w.wait("built", b_ + 1); tab.on_message({"command": "write", "token": an["token"]})
    return w.wait("result", k + 1)
def states(tok): return [x["state"] for x in w.posts if x.get("command") == "opening" and x["token"] == tok]

win.on = opened
r = convert("Un.3mf")
ok(r["opener"] and r["files"][0]["open"] == "sent", "resultat : envoye a Orca")
ok(until(lambda: states(r["token"]) == ["ok"]) and [g[1][1] for g in win.got] == [r["files"][0]["path"]], "ouvert tout seul, une fois, puis confirme par Orca")
ok(m.CONVERTER.opened is None and not st["notes"], "le projet converti n'est pas pris pour un fichier a manger")

print("== Orca ne repond pas")
win.answer = 0; win.got.clear()
r = convert("Deux.3mf")
ok(until(lambda: states(r["token"]) == ["fail"]), "echec dit a la page : les 3 gestes restent")
ok(m.CONVERTER.replay["result"]["files"][0]["open"] == "fail", "retenu si la page redemarre")
win.answer = 1; win.on = None
tab.on_message({"command": "open_result", "token": r["token"], "i": 0})
ok(until(lambda: len(win.got) == 1) and states(r["token"])[-1] == "sent", "bouton « Ouvrir dans Orca » : renvoye")
for bad in ({"token": r["token"], "i": 5}, {"token": "x", "i": 0}, {"token": r["token"], "i": "0"}, {"token": r["token"], "i": -1}, {"path": odd}):
    tab.on_message(dict(bad, command="open_result"))
time.sleep(0.2)
ok(len(win.got) == 1, "seulement les fichiers que Munch-3MF vient d'ecrire")

print("== plusieurs fichiers")
c = m.CONVERTER
two = [r["files"][0]["path"], odd]
class R: pass
c.jobs["z"] = {"path": os.path.join(dl, "Un.3mf")}
c.built["z"] = [{"name": "p%d.3mf" % i, "data": b"x", "plates": [i], "filaments": 1, "colors": 1, "report": {"warnings": []}} for i in (1, 2)]
win.got.clear(); c.write_outputs("z"); time.sleep(0.3)
ok(not win.got, "un fichier par plaque : rien ne s'ouvre tout seul")
c.open_output("z", 1); until(lambda: win.got)
ok(win.got[0][1][1].endswith("p2.3mf"), "chacun a son bouton")
P = m.PANEL; hid = []
P.hide = lambda: hid.append(1); P.handle, P.view, P.token = st["panels"][0] if st["panels"] else m.orca.host.ui.create_dock_panel(html="", on_message=lambda x: 0), "done", "z"
opened(c.outputs["z"][1]["path"])
ok(not hid and [f.get("open") for f in c.outputs["z"]] == ["", "ok"], "le panneau reste, avec les autres fichiers")
P.token = r["token"]; opened(r["files"][0]["path"])
ok(hid, "un seul fichier ouvert : le panneau se range")

print("== autre systeme que Windows")
b.user32 = no_windows; win.got.clear()
r = convert("Trois.3mf"); time.sleep(0.2)
ok(not r["opener"] and "open" not in r["files"][0] and not win.got, "rien ne change : les 3 gestes")
K = ("op_btn", "op_sent", "op_ask", "op_ok", "op_sub", "op_fail", "news_0190_a")
ok(all(m.TEXTS[l].get(k) for l in m.TEXTS for k in K) and m.NEWS["0.19.0"] == ["news_0190_a"], "textes dans les 23 langues, nouveaute annoncee")
tab.on_unload()
done()
