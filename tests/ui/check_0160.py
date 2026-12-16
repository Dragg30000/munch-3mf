"""Verifie dans Chrome les nouveautes de la 0.16.0 (onglet et panneau de Preparer), avec les vrais messages du plugin
(faux OrcaSlicer 2.5.1, 3MF a 7 couleurs pour les 4 tetes de la U1) : « Avec mes bobines » (couleurs sur les tetes ou en
melange de tes bobines, melanges recalcules quand une couleur change, « modifier » le rend manuel, « recalculer », « Defaire »),
ressemblance affichee ; option des pauses pour changer de bobine (absente sans couleurs par hauteur, presente sinon,
envoyee dans le plan) ; multiACE Bridge propose apres une conversion (bouton, Fermer).
Usage : python tests/ui/check_0160.py [dossier_captures] [langues...]   (Node, playwright-core installe ici, Chrome)."""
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
    tw = make_samples.twin_colors(os.path.join(dl, "Jumelles.3mf"))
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
    data = os.path.join(tmp, "data"); os.makedirs(data)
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
    out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="mange3mf_0160_")
    langs = sys.argv[2:] or ["fr", "en"]
    for lang in langs:
        tmp, data = prepare(lang)
        d = os.path.join(out, lang)
        subprocess.run(["node", os.path.join(UI, "render_0160.js"), os.path.join(tmp, "page.html"), os.path.join(tmp, "panel.html"),
                        data, d], check=True, cwd=UI)
        # 0.16.2 : le fichier converti garde des vignettes repeintes, qui servent a l'apercu quand on le rouvre
        mm = sys.modules["mange_3mf_any"]
        msg = json.load(open(os.path.join(d, "convert.json")))
        tw = os.path.join(tmp, "home", "Downloads", "Jumelles.3mf")
        src = mm.Source3MF(open(tw, "rb").read(), "Jumelles.3mf")
        res = mm.convert(src, mm.load_saved_template(), msg["files"], thumbs=msg["thumbs"])
        out_src = mm.Source3MF(res[0]["data"], "conv.3mf")
        names = out_src.nameset
        # plaques dont l'apercu etait pret (ici la 1re ; les autres attendent l'apercu dessine par le plugin)
        want = ["Metadata/plate_%d.png" % (j + 1) for j, i in enumerate(msg["files"][0]["plates"]) if str(i) in msg["thumbs"]]
        if not all(n in names and n.replace("plate_", "plate_no_light_") in names for n in want):
            sys.exit("ECHEC : vignettes repeintes absentes du fichier converti : %s" % sorted(n for n in names if n.endswith(".png")))
        if not want or any(mm.plate_needs_drawing(out_src, out_src.plates[int(n.split("_")[-1][:-4]) - 1]) for n in want):
            sys.exit("ECHEC : le fichier converti n'a pas les vignettes qu'il faut pour l'apercu")
        print("0.16.0 (%s) : melange automatique, pauses, multiACE Bridge, vignettes repeintes (0.16.2) OK, captures dans %s" % (lang, d))
