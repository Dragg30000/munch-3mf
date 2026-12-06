"""Reglages de l'auteur (0.12.0) : onglets Qualite, Solidite et Vitesse du 3MF gardes au choix, vitesses
jamais plus rapides que ton profil, dans un faux OrcaSlicer (onglet et panneau)."""
import importlib, json, os, sys, tempfile, zipfile
from common import ok, done, fake_template
import fake_orca, make_samples

tmp = tempfile.mkdtemp()
home = os.path.join(tmp, "home"); dl = os.path.join(home, "Downloads"); os.makedirs(dl)
os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
storage = os.path.join(tmp, "storage")


def with_config(path, **changes):
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n) for n in z.namelist()}
    cfg = json.loads(files["Metadata/project_settings.config"])
    cfg.update(changes)
    files["Metadata/project_settings.config"] = json.dumps(cfg).encode()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in files.items():
            z.writestr(n, d)
    return path


# le 3MF de l'auteur : couches de 0,16, 4 parois, 25 % gyroide, une Bambu tres rapide, buse 0.4
AUTHOR = dict(layer_height="0.16", initial_layer_print_height="0.2", seam_position="back", ironing_type="top",
              wall_loops="4", top_shell_layers="6", sparse_infill_density="25%", sparse_infill_pattern="gyroid",
              outer_wall_speed="300", inner_wall_speed="120", sparse_infill_speed="0", small_perimeter_speed="40%",
              default_acceleration="20000", outer_wall_acceleration="3000", line_width="0.45", outer_wall_line_width="105%",
              elefant_foot_compensation="0.3", enable_arc_fitting="1", slow_down_layers="3", nozzle_diameter=["0.4"])
src_path = with_config(make_samples.bambu_multiplate(os.path.join(dl, "Dragon.3mf")), **AUTHOR)
tcfg = fake_template().config
orca, st, cur = fake_orca.install(storage, tcfg)
st["printer"] = tcfg["printer_settings_id"]
sys.modules.pop("mange_3mf_any", None)
m = importlib.import_module("mange_3mf_any")
st["plugin"]().register_capabilities()
tab = st["caps"][0]()
w = st["page"]


def count(cmd):
    return len([p for p in w.posts if p["command"] == cmd])


def plan(an):
    return [{"plates": f["plates"], "slots": [{"src": s["src"], "base": s["base"]} for s in f["slots"]]} for f in an["files"]]


def convert(an):
    n_b, n_r = count("built"), count("result")
    tab.on_message({"command": "convert", "token": an["token"], "template": "saved", "files": plan(an)})
    b = w.wait("built", n_b + 1)
    tab.on_message({"command": "write", "token": b["token"]})
    r = w.wait("result", n_r + 1)
    return r, [m.Source3MF(open(f["path"], "rb").read(), f["name"]) for f in r["files"]]


def analyze():
    n = count("analysis")
    tab.on_message({"command": "analyze", "path": src_path, "template": "saved"})
    return w.wait("analysis", n + 1)


def replan(an, groups):
    n = count("analysis")
    tab.on_message({"command": "replan", "token": an["token"], "template": "saved", "one_per_plate": False, "author": groups})
    return w.wait("analysis", n + 1)


def options():
    return json.load(open(os.path.join(storage, "options.json")))


print("== listes : les onglets Qualite, Solidite et Vitesse d'Orca")
ok("layer_height" in m.AUTHOR_KEYS["quality"] and "seam_position" in m.AUTHOR_KEYS["quality"]
   and "ironing_type" in m.AUTHOR_KEYS["quality"], "Qualite : couche, couture, lissage")
ok("wall_loops" in m.AUTHOR_KEYS["strength"] and "sparse_infill_density" in m.AUTHOR_KEYS["strength"]
   and "top_shell_layers" in m.AUTHOR_KEYS["strength"], "Solidite : parois, remplissage, coques")
ok("outer_wall_speed" in m.AUTHOR_KEYS["speed"] and "default_acceleration" in m.AUTHOR_KEYS["speed"]
   and "travel_speed" in m.AUTHOR_KEYS["speed"], "Vitesse : vitesses, accelerations, deplacements")
allk = [k for g in m.AUTHOR_GROUPS for k in m.AUTHOR_KEYS[g]]
ok(len(allk) == len(set(allk)) and not any(k.startswith(("support_filament", "wipe_tower", "nozzle_", "filament_")) for k in allk),
   "aucun reglage en double, rien du filament ni de l'imprimante (%d reglages)" % len(allk))
ok(not any("#" in k or "_settings_" in k for k in allk), "pas d'ancres du wiki d'Orca dans les listes")
ok(m.author_choice(["speed", "x", "quality"]) == ["quality", "speed"] and m.author_choice(None) == []
   and m.author_choice("strength") == ["strength"], "choix nettoye et range")

print("== plafond des vitesses")
ok(m._capped("outer_wall_speed", "300", "200") == ("200", True), "plus rapide que toi : la tienne")
ok(m._capped("inner_wall_speed", "120", "300") == ("120", False), "plus lent : celle de l'auteur")
ok(m._capped("sparse_infill_speed", "0", "270") == ("270", True), "0 (automatique) : la tienne")
ok(m._capped("small_perimeter_speed", "40%", "50%") == ("40%", False), "pourcentage : celui de l'auteur")
ok(m._capped("outer_wall_acceleration", ["3000", "9000"], ["5000", "5000"]) == (["3000", "5000"], True), "liste : valeur par valeur")
ok(m._capped("wall_loops", "9", "2") == ("9", False), "pas une vitesse : rien a plafonner")

tab.on_message({"command": "init"})
w.wait("state")
tab.on_message({"command": "capture"})
w.wait("state", 2)

print("== proposes, pas gardes d'office")
an = analyze()
au = an["author"]
ok(au and au["keep"] == [] and [g["id"] for g in au["groups"]] == ["quality", "strength", "speed"], "trois cases, decochees : %s" % au)
txt = {g["id"]: g["text"] for g in au["groups"]}
ok(txt["quality"] == "Auteur : couche 0.16 mm · toi : couche 0.2 mm.", "Qualite : %s" % txt["quality"])
ok(txt["strength"] == "Auteur : 4 parois, remplissage 25% Gyroid · toi : 2 parois, remplissage 15% Grid.", "Solidite : %s" % txt["strength"])
ok(txt["speed"].startswith("Auteur : parois 300, remplissage 0 mm/s · toi : parois 200, remplissage 270 mm/s.")
   and txt["speed"].endswith("Jamais plus vite que ton profil."), "Vitesse : %s" % txt["speed"])
r, outs = convert(an)
cfg = outs[0].config
ok(cfg["layer_height"] == "0.2" and cfg["wall_loops"] == "2" and cfg["outer_wall_speed"] == "200", "decochees : tes reglages, comme avant")

print("== Solidite seule")
an2 = replan(an, ["strength"])
ok(an2["author"]["keep"] == ["strength"] and an2.get("kept"), "coche : nouvelle analyse, tes choix restent")
ok(options().get("author") == ["strength"], "choix retenu pour les fois suivantes")
r, outs = convert(an2)
cfg = outs[0].config
ok(cfg["wall_loops"] == "4" and cfg["top_shell_layers"] == "6" and cfg["sparse_infill_density"] == "25%"
   and cfg["sparse_infill_pattern"] == "gyroid", "parois, coques et remplissage de l'auteur")
ok(cfg["layer_height"] == "0.2" and cfg["outer_wall_speed"] == "200" and cfg["seam_position"] == "aligned",
   "qualite et vitesse : les tiennes")

print("== les trois")
an3 = replan(an2, ["quality", "strength", "speed"])
r, outs = convert(an3)
cfg = outs[0].config
warns = [str(x) for f in r["files"] for x in f.get("warnings") or []]
ok(cfg["layer_height"] == "0.16" and cfg["initial_layer_print_height"] == "0.2" and cfg["seam_position"] == "back"
   and cfg["ironing_type"] == "top", "Qualite de l'auteur : couche, couture, lissage")
ok(cfg["line_width"] == "0.45" and cfg["outer_wall_line_width"] == "105%", "meme buse : largeurs de ligne de l'auteur")
ok(cfg["elefant_foot_compensation"] == "0.15" and cfg["enable_arc_fitting"] == tcfg["enable_arc_fitting"],
   "pied d'elephant et arcs : ceux de ton imprimante")
ok(cfg["outer_wall_speed"] == "200" and cfg["inner_wall_speed"] == "120" and cfg["sparse_infill_speed"] == "270"
   and cfg["small_perimeter_speed"] == "40%", "vitesses plafonnees aux tiennes")
ok(cfg["default_acceleration"] == "10000" and cfg["outer_wall_acceleration"] == "3000" and cfg["slow_down_layers"] == "3",
   "accelerations plafonnees, le reste de l'auteur")
ok(any("plus rapides que ton profil" in x for x in warns), "alerte : vitesses ramenees aux tiennes (%s)" % warns)
an4 = analyze()
ok(an4["author"]["keep"] == ["quality", "strength", "speed"], "fichier suivant : le dernier choix")

print("== autre buse, couche hors limites")
c = dict(tcfg)
rep = {"warnings": []}
m.copy_author_settings(dict(AUTHOR, nozzle_diameter=["0.6"], layer_height="0.4"), c, ["quality"], rep)
ok(c["line_width"] == "0.42" and c["outer_wall_line_width"] == "105%", "buse 0.6 : largeurs en mm pas reprises, % oui")
ok(c["layer_height"] == "0.2" and c["seam_position"] == "back", "couche de 0.4 > 0.32 : la tienne, le reste de l'auteur")
ok(len(rep["warnings"]) == 2 and any("buse fait 0.6 mm" in x for x in rep["warnings"])
   and any("(0.4 mm)" in x for x in rep["warnings"]), "deux alertes : %s" % rep["warnings"])

print("== projet PrusaSlicer (Printables) : qualite et solidite traduites, pas de vitesse")
pp = make_samples.prusa_3mf(os.path.join(tmp, "p.3mf"))
with zipfile.ZipFile(pp) as z:
    files = {n: z.read(n) for n in z.namelist()}
files["Metadata/Slic3r_PE.config"] += (b"; layer_height = 0.15\n; first_layer_height = 0.2\n; perimeters = 3\n; top_solid_layers = 7\n"
                                       b"; fill_density = 20%\n; fill_pattern = rectilinear\n; seam_position = rear\n"
                                       b"; ironing = 0\n; perimeter_speed = 45\n")
with zipfile.ZipFile(pp, "w") as z:
    for n, d in files.items():
        z.writestr(n, d)
src = m.Source3MF(open(pp, "rb").read(), "p.3mf")
info = m.author_info(src, m.load_saved_template())
ok(info and [g["id"] for g in info["groups"]] == ["quality", "strength"], "cases Qualite et Solidite (%s)" % (info and info["groups"]))
c = dict(tcfg)
m.copy_author_settings(src.config, c, ["quality", "strength"])
ok(c["layer_height"] == "0.15" and c["initial_layer_print_height"] == "0.2" and c["seam_position"] == "back"
   and c["wall_loops"] == "3" and c["top_shell_layers"] == "7" and c["sparse_infill_density"] == "20%"
   and c["sparse_infill_pattern"] == "zig-zag", "reglages de PrusaSlicer traduits pour Orca")

print("== 3MF sans reglages (brut)")
plain = type("S", (), {"config": {}, "keep_author": []})()
ok(m.author_info(plain, m.load_saved_template()) is None, "pas de reglages : pas de case")

print("== panneau")
ok("authHtml(a,\"sup\")" in m.PANEL_PAGE or "authHtml(a,\"sup\")" in m.panel_html(), "la page du panneau montre les cases")
for lang in m.TEXTS:
    miss = [k for k in ("auth_quality", "auth_strength", "auth_speed", "auth_vs", "auth_same", "auth_layer", "auth_walls",
                        "auth_speeds", "auth_speed_hint", "w_auth_width", "w_auth_layer", "w_auth_capped")
            if k not in m.TEXTS[lang]]
    if miss:
        ok(False, "%s : il manque %s" % (lang, miss))
ok(True, "textes dans les %d langues" % len(m.TEXTS))
done()
