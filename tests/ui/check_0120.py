"""Verifie dans Chrome les reglages de l'auteur de la 0.12.0 (onglet et panneau de Preparer) avec les vrais
messages du plugin (faux OrcaSlicer 2.5.1) : trois cases Qualite / Solidite / Vitesse sous la carte, resume
« Auteur : … · toi : … », nouvelle analyse demandee avec les onglets coches, cases cochees apres la nouvelle
analyse, langues. Fait aussi 19_auteur.png (docs/captures et docs/captures/en).
Usage : python tests/ui/check_0120.py   (Node, playwright-core installe ici, Chrome)."""
import importlib, json, os, subprocess, sys, tempfile, zipfile
UI = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(UI)
ROOT = os.path.dirname(TESTS)
sys.path.insert(0, TESTS)
from common import fake_template
import fake_orca, make_samples


def with_config(path, **changes):
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n) for n in z.namelist()}
    cfg = json.loads(files["Metadata/project_settings.config"])
    cfg.update(changes)
    files["Metadata/project_settings.config"] = json.dumps(cfg).encode()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in files.items():
            z.writestr(n, d)


def prepare(lang):
    tmp = tempfile.mkdtemp()
    home = os.path.join(tmp, "home"); dl = os.path.join(home, "Downloads"); os.makedirs(dl)
    os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
    src = make_samples.bambu_multiplate(os.path.join(dl, {"fr": "Dragon articulé.3mf", "en": "Articulated dragon.3mf"}[lang]),
                                        plate_count=2, plate_label={"fr": "Plaque", "en": "Plate"}[lang])
    with_config(src, layer_height="0.16", wall_loops="4", sparse_infill_density="25%", sparse_infill_pattern="gyroid",
                outer_wall_speed="300", sparse_infill_speed="400", default_acceleration="20000")
    cfg = fake_template().config
    storage = os.path.join(tmp, "storage")
    orca, st, cur = fake_orca.install(storage, cfg, dock=True)
    st["language"] = {"fr": "fr_FR", "en": "en_US"}[lang]
    sys.modules.pop("mange_3mf_any", None)
    m = importlib.import_module("mange_3mf_any")
    st["plugin"]().register_capabilities()
    tab = st["caps"][0]()
    html = tab.get_ui()
    w = st["page"]
    tab.on_message({"command": "init"}); w.wait("recent")
    tab.on_message({"command": "capture"}); state = w.wait("state", 2)
    tab.on_message({"command": "analyze", "path": src, "template": "saved"})
    an = w.wait("analysis")
    tab.on_message({"command": "replan", "token": an["token"], "template": "saved", "one_per_plate": False,
                    "author": ["strength", "speed"]})
    kept = w.wait("analysis", 2)
    tab.on_lifecycle_event("ProjectOpened", type("C", (), {"name": src})())
    p = st["panels"][0]
    p.send({"command": "init"})
    hello = p.wait("hello"); p.wait("offer")
    p.send({"command": "eat"})
    pan = p.wait("analysis")
    p.send({"command": "replan", "token": pan["token"], "author": ["quality"]})
    pan2 = p.wait("analysis", 2)
    state["opened"] = None
    data = os.path.join(tmp, "data"); os.makedirs(data)
    for name, obj in (("state.json", state), ("analysis.json", an), ("kept.json", kept), ("hello.json", hello),
                      ("panel_analysis.json", pan), ("panel_kept.json", pan2),
                      ("options.json", json.load(open(os.path.join(storage, "options.json"))))):
        json.dump(obj, open(os.path.join(data, name), "w"))
    open(os.path.join(tmp, "page.html"), "w", encoding="utf-8").write(html)
    open(os.path.join(tmp, "panel.html"), "w", encoding="utf-8").write(p.k["html"])
    return tmp, data


if __name__ == "__main__":
    for lang, out in (("fr", os.path.join(ROOT, "docs", "captures")), ("en", os.path.join(ROOT, "docs", "captures", "en"))):
        tmp, data = prepare(lang)
        opts = json.load(open(os.path.join(data, "options.json")))
        if opts.get("author") != ["quality"]:
            sys.exit("ECHEC : panneau, choix retenu : %s" % opts)
        subprocess.run(["node", os.path.join(UI, "render_0120.js"), os.path.join(tmp, "page.html"), os.path.join(tmp, "panel.html"),
                        data, out] + sys.argv[1:], check=True, cwd=UI)
        print("0.12.0 (%s) : captures dans %s" % (lang, out))
