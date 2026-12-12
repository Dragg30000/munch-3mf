"""Munch-3MF 0.15.2 : mots de Bambu Studio qu'OrcaSlicer 2.5 ne connait pas (« enabled » pour l'epaisseur de la coque
verticale, « tree_organic » pour les supports...). Orca mettait sa valeur par defaut, parfois le contraire de celle de
l'auteur, avec le message « La configuration peut etre generee par une version plus recente d'Orca Slicer ».
Traduits dans les reglages de l'auteur, les supports et les reglages des objets et des pieces ; sans equivalent :
ta valeur reste, une ligne au compte rendu. Dans un faux OrcaSlicer (onglet)."""
import importlib, json, os, re, sys, tempfile, zipfile
from common import ok, done, fake_template
import fake_orca, make_samples

# Valeurs permises par OrcaSlicer 2.5.3 (libslic3r/PrintConfig.cpp : s_keys_map_* de chaque reglage)
ORCA = {
    "ensure_vertical_shell_thickness": {"none", "ensure_critical_only", "ensure_moderate", "ensure_all"},
    "support_style": {"default", "grid", "snug", "organic", "tree_slim", "tree_strong", "tree_hybrid"},
    "sparse_infill_pattern": {"rectilinear", "alignedrectilinear", "zigzag", "crosszag", "lockedzag", "line", "grid",
                              "triangles", "tri-hexagon", "cubic", "adaptivecubic", "quartercubic", "supportcubic",
                              "lightning", "honeycomb", "3dhoneycomb", "lateral-honeycomb", "lateral-lattice",
                              "crosshatch", "tpmsd", "tpmsfk", "gyroid", "concentric", "hilbertcurve",
                              "archimedeanchords", "octagramspiral"},
    "top_surface_pattern": {"monotonic", "monotonicline", "rectilinear", "alignedrectilinear", "concentric",
                            "spiralinset", "hilbertcurve", "archimedeanchords", "octagramspiral"},
    "ironing_pattern": {"rectilinear", "concentric"},
}

tmp = tempfile.mkdtemp()
home = os.path.join(tmp, "home"); dl = os.path.join(home, "Downloads"); os.makedirs(dl)
os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
storage = os.path.join(tmp, "storage")
tcfg = fake_template().config
orca, st, cur = fake_orca.install(storage, tcfg)
st["printer"] = tcfg["printer_settings_id"]
sys.modules.pop("mange_3mf_any", None)
m = importlib.import_module("mange_3mf_any")

print("== la table : chaque traduction est un mot d'OrcaSlicer 2.5.3")
for key, words in m.BAMBU_WORDS.items():
    allowed = ORCA.get(key) or ORCA.get({"bottom_surface_pattern": "top_surface_pattern",
                                          "internal_solid_infill_pattern": "top_surface_pattern",
                                          "support_ironing_pattern": "ironing_pattern"}.get(key, ""), set())
    ok(allowed and all(v is None or v in allowed for v in words.values()) and not set(words) & allowed,
       "%s : %s" % (key, words))
ok(m.orca_word("ensure_vertical_shell_thickness", "enabled") == ("ensure_all", True), "Active -> Tous")
ok(m.orca_word("ensure_vertical_shell_thickness", "partial") == ("ensure_moderate", True), "Partiel -> Modere")
ok(m.orca_word("ensure_vertical_shell_thickness", "disabled") == ("none", True), "Desactive -> Aucun (pas Tous)")
ok(m.orca_word("ensure_vertical_shell_thickness", "ensure_critical_only") == ("ensure_critical_only", True), "mot d'Orca : inchange")
ok(m.orca_word("support_style", "tree_organic") == ("organic", True), "arbre organique -> organique")
ok(m.orca_word("sparse_infill_pattern", ["2dlattice", "gyroid"]) == (["lateral-lattice", "gyroid"], True), "liste : valeur par valeur")
ok(m.orca_word("ironing_pattern", "ironingarchimedeanspiral") == ("ironingarchimedeanspiral", False), "spirale : pas d'equivalent")
ok(m.orca_word("wall_loops", "enabled") == ("enabled", True), "autre reglage : jamais touche")
ok(m._pattern("2dlattice") == "Lateral Lattice", "resume : nom d'Orca pour le treillis 2D")


def bambu_source(name, **changes):
    """3MF de Bambu Studio avec des mots de Bambu dans ses reglages et dans les reglages de deux objets."""
    path = make_samples.bambu_multiplate(os.path.join(dl, name))
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n) for n in z.namelist()}
    cfg = json.loads(files["Metadata/project_settings.config"])
    cfg.update(changes)
    files["Metadata/project_settings.config"] = json.dumps(cfg).encode()
    ms = files["Metadata/model_settings.config"].decode()
    n = [0]
    def obj(mo):
        n[0] += 1
        extra = {1: '<metadata key="ensure_vertical_shell_thickness" value="disabled"/>\n    '
                    '<metadata key="ironing_pattern" value="ironingarchimedeanspiral"/>\n    ',
                 2: '<metadata key="support_style" value="tree_organic"/>\n    '}.get(n[0], "")
        return mo.group(0) + "\n    " + extra if extra else mo.group(0)
    ms = re.sub(r'<object id="\d+">', obj, ms)
    files["Metadata/model_settings.config"] = ms.encode()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for k, d in files.items():
            z.writestr(k, d)
    return path


src_path = bambu_source("Yoshi.3mf", ensure_vertical_shell_thickness="partial", sparse_infill_pattern="2dlattice",
                        top_surface_pattern="globalmonotonicline", ironing_pattern="ironingarchimedeanspiral",
                        enable_support="1", support_type="tree(auto)", support_style="tree_organic",
                        support_ironing_pattern="ironingarchimedeanspiral")
st["plugin"]().register_capabilities()
tab = st["caps"][0]()
w = st["page"]
count = lambda cmd: len([p for p in w.posts if p["command"] == cmd])


def analyze():
    n = count("analysis")
    tab.on_message({"command": "analyze", "path": src_path, "template": "saved"})
    return w.wait("analysis", n + 1)


def replan(an, groups, supports):
    n = count("analysis")
    tab.on_message({"command": "replan", "token": an["token"], "template": "saved", "one_per_plate": False,
                    "author": groups, "supports": supports})
    return w.wait("analysis", n + 1)


def convert(an):
    n_b, n_r = count("built"), count("result")
    plan = [{"plates": f["plates"], "slots": [{"src": s["src"], "base": s["base"]} for s in f["slots"]]} for f in an["files"]]
    tab.on_message({"command": "convert", "token": an["token"], "template": "saved", "files": plan})
    b = w.wait("built", n_b + 1)
    tab.on_message({"command": "write", "token": b["token"]})
    r = w.wait("result", n_r + 1)
    outs = [zipfile.ZipFile(f["path"]) for f in r["files"]]
    warns = [str(x) for f in r["files"] for x in f.get("warnings") or []]
    return outs, warns


def bambu_words_left(z):
    """Mots de Bambu Studio restes dans les reglages du projet ou des objets."""
    cfg = json.loads(z.read("Metadata/project_settings.config"))
    left = [(k, v) for k, v in cfg.items() if k in m.BAMBU_WORDS
            and any(str(x).strip() in m.BAMBU_WORDS[k] for x in (v if isinstance(v, list) else [v]))]
    ms = z.read("Metadata/model_settings.config").decode()
    for k, words in m.BAMBU_WORDS.items():
        for word in words:
            if 'key="%s" value="%s"' % (k, word) in ms:
                left.append((k, word))
    return left


tab.on_message({"command": "init"})
w.wait("state")
tab.on_message({"command": "capture"})
w.wait("state", 2)

print("== rien de l'auteur garde : tes reglages, objets traduits")
an = analyze()
outs, warns = convert(replan(an, [], False))
z = outs[0]
cfg = json.loads(z.read("Metadata/project_settings.config"))
ms = z.read("Metadata/model_settings.config").decode()
ok(cfg["ensure_vertical_shell_thickness"] == "ensure_all" and cfg["support_style"] == "default"
   and cfg["sparse_infill_pattern"] == tcfg["sparse_infill_pattern"], "projet : tes reglages")
ok('key="ensure_vertical_shell_thickness" value="none"' in ms, "objet 1 : Desactive -> Aucun")
ok('key="support_style" value="organic"' in ms, "objet 2 : arbre organique -> organique")
ok('key="ironing_pattern"' not in ms, "objet 1 : spirale retiree, l'objet suit le projet")
ok(not bambu_words_left(z), "aucun mot de Bambu Studio dans le fichier converti : %s" % bambu_words_left(z))
ok(any("ironing_pattern" in x and "OrcaSlicer" in x for x in warns), "compte rendu : %s" % warns)

print("== tout garde : Qualite, Solidite, Vitesse et supports de l'auteur")
an2 = replan(an, ["quality", "strength", "speed"], True)
outs, warns = convert(an2)
z = outs[0]
cfg = json.loads(z.read("Metadata/project_settings.config"))
ok(cfg["ensure_vertical_shell_thickness"] == "ensure_moderate", "Partiel -> Modere (Orca aurait mis Tous)")
ok(cfg["sparse_infill_pattern"] == "lateral-lattice", "treillis 2D -> treillis lateral")
ok(cfg["top_surface_pattern"] == "monotonicline", "ligne monotone globale -> ligne monotone")
ok(cfg["ironing_pattern"] == tcfg["ironing_pattern"], "lissage en spirale : le tien (%s)" % cfg["ironing_pattern"])
ok(cfg["enable_support"] == "1" and cfg["support_style"] == "organic", "supports de l'auteur : organiques (Orca aurait mis Defaut)")
ok(cfg["support_ironing_pattern"] == tcfg["support_ironing_pattern"], "lissage des supports en spirale : le tien")
ok(not bambu_words_left(z), "aucun mot de Bambu Studio dans le fichier converti : %s" % bambu_words_left(z))
wl = [x for x in warns if "OrcaSlicer" in x and "ironing_pattern" in x]
ok(len(wl) == 1 and "support_ironing_pattern" in wl[0] and wl[0].count("ironing_pattern") == 2,
   "une seule ligne, sans doublon : %s" % wl)
ok(all(isinstance(v, str) for k, v in cfg.items() if k in m.BAMBU_WORDS), "forme des reglages gardee")

print("== 3MF d'OrcaSlicer : rien a traduire, rien au compte rendu")
src_path = make_samples.bambu_multiplate(os.path.join(dl, "Orca.3mf"))
outs, warns = convert(replan(analyze(), ["quality", "strength", "speed"], True))
ok(not any("OrcaSlicer :" in x or "equivalent" in x for x in warns), "pas de ligne en trop : %s" % warns)
done()
