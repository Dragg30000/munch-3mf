"""Verifie dans Chrome le selecteur de couleur d'Orca de la 0.13.0 (onglet et panneau de Preparer) avec les vrais
messages du plugin (faux OrcaSlicer 2.5.1, le dragon MakerWorld) : un clic sur une pastille demande les textes au
plugin puis ouvre la page du selecteur d'OrcaSlicer 2.5.3 dans un cadre ; textes d'Orca dans la langue ; une couleur
de la liste puis OK change le filament comme avant (couleur changee, plan envoye) ; Degrade : la pastille montre le
degrade et la couleur complete part au plugin ; Annuler, Echap, clic a cote ; couleur gardee (message au plugin) ;
fenetre etroite du panneau. Fait aussi 13_palette.png (pour docs/captures, la page du selecteur).
Usage : python tests/ui/check_0130.py [dossier_captures] [langues...]   (Node, playwright-core installe ici, Chrome)."""
import importlib, json, os, shutil, subprocess, sys, tempfile
UI = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(UI)
sys.path.insert(0, TESTS)
from common import fake_template, sample
import fake_orca


def prepare(lang):
    tmp = tempfile.mkdtemp()
    home = os.path.join(tmp, "home"); dl = os.path.join(home, "Downloads"); os.makedirs(dl)
    os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
    dragon = os.path.join(dl, "Dragon.3mf"); shutil.copy(sample("sample_dragon.3mf"), dragon)
    orca, st, cur = fake_orca.install(os.path.join(tmp, "storage"), fake_template().config, dock=True)
    st["language"] = {"fr": "fr_FR", "en": "en_US", "de": "de_DE", "es": "es_ES", "it": "it_IT"}.get(lang) or lang
    sys.modules.pop("mange_3mf_any", None)
    importlib.import_module("mange_3mf_any")
    st["plugin"]().register_capabilities()
    tab = st["caps"][0]()
    html = tab.get_ui()
    w = st["page"]
    tab.on_message({"command": "init"}); w.wait("recent")
    tab.on_message({"command": "capture"}); state = w.wait("state", 2)
    tab.on_message({"command": "analyze", "path": dragon, "template": "saved"})
    an = w.wait("analysis", 1)
    tab.on_lifecycle_event("ProjectOpened", type("C", (), {"name": dragon})())
    p = st["panels"][0]
    p.send({"command": "init"})
    hello = p.wait("hello"); p.wait("offer")
    p.send({"command": "eat"})
    pan = p.wait("analysis")
    data = os.path.join(tmp, "data"); os.makedirs(data)
    state["opened"] = None
    for name, obj in (("state.json", state), ("hello.json", hello), ("an_dragon.json", an), ("panel_an.json", pan)):
        json.dump(obj, open(os.path.join(data, name), "w"))
    open(os.path.join(tmp, "page.html"), "w", encoding="utf-8").write(html)
    open(os.path.join(tmp, "panel.html"), "w", encoding="utf-8").write(p.k["html"])
    errors = [x for x in w.posts + p.posts if x["command"] == "error"]
    if errors:
        sys.exit("ECHEC : erreur du plugin : %s" % errors)
    return tmp, data



if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="munch_0130_")
    langs = sys.argv[2:] or ["fr", "en"]
    for lang in langs:
        tmp, data = prepare(lang)
        m = sys.modules["mange_3mf_any"]
        json.dump(m.cpk_payload(), open(os.path.join(data, "cpk.json"), "w"))
        d = os.path.join(out, lang)
        subprocess.run(["node", os.path.join(UI, "render_0130.js"), os.path.join(tmp, "page.html"), os.path.join(tmp, "panel.html"),
                        data, d], check=True, cwd=UI)
        print("0.13.0 (%s) : captures dans %s" % (lang, d))
