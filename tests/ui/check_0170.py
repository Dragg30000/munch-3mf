"""Verifie dans Chrome la reconstruction d'une piece coupee (0.17.0), onglet et panneau, avec les vrais messages du
plugin (faux OrcaSlicer, 3MF a deux morceaux en L fait par tests/test_0170_data.py) : proposition par la vue d'assemblage,
« Reconstruire », piece reconstruite et « Defaire », fenetre « Reconstruire une piece coupee » (a la main : ordre des
morceaux, « Emboiter »).
Usage : python tests/ui/check_0170.py [dossier_captures] [langues...]   (Node, playwright-core installe ici, Chrome)."""
import importlib, json, os, subprocess, sys, tempfile
from PIL import Image
UI = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(UI)
sys.path.insert(0, TESTS)
from common import fake_template
import fake_orca, make_samples


def prepare(lang):
    tmp = tempfile.mkdtemp()
    home = os.path.join(tmp, "home"); dl = os.path.join(home, "Downloads"); os.makedirs(dl)
    os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
    sys.path.insert(0, os.path.join(UI, ".."))
    import test_0170_data as td
    tw = td.split_project(os.path.join(dl, "Coupe.3mf"))
    orca, st, cur = fake_orca.install(os.path.join(tmp, "storage"), fake_template().config, dock=True)
    st["language"] = {"fr": "fr_FR", "en": "en_US", "de": "de_DE"}.get(lang) or lang
    sys.modules.pop("mange_3mf_any", None)
    importlib.import_module("mange_3mf_any")
    st["plugin"]().register_capabilities()
    tab = st["caps"][0]()
    html = tab.get_ui()
    w = st["page"]
    tab.on_message({"command": "init"}); w.wait("recent")
    tab.on_message({"command": "capture"}); state = w.wait("state", 2)
    tab.on_message({"command": "analyze", "path": tw, "template": "saved"})
    an = w.wait("analysis", 1)
    tab.on_lifecycle_event("ProjectOpened", type("C", (), {"name": tw})())
    p = st["panels"][0]
    p.send({"command": "init"})
    hello = p.wait("hello"); p.wait("offer")
    p.send({"command": "eat"})
    pan = p.wait("analysis")
    # reconstruction par la vue d'assemblage, refus, puis defaite, avec les vrais messages du plugin
    def replan(**kw):
        n = len([x for x in w.posts if x.get("command") == "analysis"])
        tab.on_message(dict({"command": "replan", "token": an["token"], "template": "saved"}, **kw))
        return w.wait("analysis", n + 1)
    an2 = replan(rebuild={"kind": "auto", "objects": an["assemblies"][0]["objects"]})
    an_bad = replan(rebuild={"kind": "manual", "objects": ["3", "4"]})
    an3 = replan(rebuild_undo=True)
    data = os.path.join(tmp, "data"); os.makedirs(data)
    for name, obj in (("an2.json", an2), ("an_bad.json", an_bad), ("an3.json", an3)):
        json.dump(obj, open(os.path.join(data, name), "w"))
    state["opened"] = None
    for name, obj in (("state.json", state), ("hello.json", hello), ("an.json", an), ("panel_an.json", pan)):
        json.dump(obj, open(os.path.join(data, name), "w"))
    open(os.path.join(tmp, "page.html"), "w", encoding="utf-8").write(html)
    open(os.path.join(tmp, "panel.html"), "w", encoding="utf-8").write(p.k["html"])
    errors = [x for x in w.posts + p.posts if x["command"] == "error"]
    if errors:
        sys.exit("ECHEC : erreur du plugin : %s" % errors)
    return tmp, data


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="mange3mf_0170_")
    langs = sys.argv[2:] or ["fr", "en"]
    for lang in langs:
        tmp, data = prepare(lang)
        d = os.path.join(out, lang)
        subprocess.run(["node", os.path.join(UI, "render_0170.js"), os.path.join(tmp, "page.html"), os.path.join(tmp, "panel.html"),
                        data, d], check=True, cwd=UI)
        print("0.17.0 (%s) : reconstruction (assemblage, a la main, defaire) OK, captures dans %s" % (lang, d))
