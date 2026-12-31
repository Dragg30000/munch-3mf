"""0.16.0 : pauses pour changer de bobine (U1 sans multiACE, couleurs par hauteur), multiACE reconnu dans les reglages,
plugins installes lus dans Orca, textes ; le melange automatique et l'encadre multiACE Bridge sont verifies dans Chrome
(tests/ui/check_0160.py)."""
import io, json, os, re, zipfile
import xml.etree.ElementTree as ET
from common import ok, done, sample, fake_template, OUT
import mange_3mf_any as m

COLS6 = ["#FF0000", "#0080FF", "#FFFFFF", "#000000", "#2E7D32", "#FFC107"]


def height_project(path, changes=((2.0, 5), (4.0, 1), (6.0, 6), (8.0, 2), (10.0, 5))):
    """Les pokeballs (4 couleurs) + 2 filaments servis seulement par des changements d'outil par hauteur."""
    z = zipfile.ZipFile(sample("sample_pokeballs.3mf"))
    files = {n: z.read(n) for n in z.namelist()}
    cfg = json.loads(files[m.PROJECT_CFG])
    for k in ("filament_colour", "filament_type", "filament_settings_id"):
        v = list(cfg[k])
        cfg[k] = (v + [v[0], v[0]])[:6]
    cfg["filament_colour"] = list(COLS6)
    files[m.PROJECT_CFG] = json.dumps(cfg).encode()
    xml = ['<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer>\n<plate>\n<plate_info id="1"/>\n']
    for z_, e in changes:
        xml.append('<layer top_z="%g" type="2" extruder="%d" color="%s" extra="" gcode="tool_change"/>\n' % (z_, e, COLS6[e - 1]))
    xml.append('<mode value="MultiAsSingle"/>\n</plate>\n</custom_gcodes_per_layer>\n')
    files[m.CUSTOM_GCODE] = "".join(xml).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zo:
        for n, d in files.items():
            zo.writestr(n, d)
    open(path, "wb").write(buf.getvalue())
    return path


print("== multiACE dans les reglages")
t = fake_template()
ok(not m.uses_multiace(t.config, t.slot_count, t.nozzle_count), "U1 a 4 filaments, G-codes de Snapmaker : pas de multiACE")
ok(m.uses_multiace(t.config, 6, 4), "6 filaments pour 4 tetes : multiACE")
cfg = dict(t.config, machine_start_gcode="PRINT_START\nACE_ENABLE_FEED_ASSIST INDEX=0")
ok(m.uses_multiace(cfg, 4, 4), "commande ACE_ dans le G-code de demarrage : multiACE")

print("== plugins installes")
root = os.path.join(OUT, "data", "orca_plugins")
own = os.path.join(root, "plugin_data", "abc")
os.makedirs(own)
os.makedirs(os.path.join(root, "munch"))
open(os.path.join(root, "munch", "mange_3mf_any.py"), "w").write('# /// script\n# [tool.orcaslicer.plugin]\n# name = "Munch-3MF"\n# ///\n')
names = m.installed_plugin_names(own)
ok(names == ["Munch-3MF"], "plugins lus dans orca_plugins (pas plugin_data) : %s" % names)
os.makedirs(os.path.join(root, "x", "y"))
open(os.path.join(root, "x", "y", "multiace_orca.py"), "w").write('# /// script\n# [tool.orcaslicer.plugin]\n# name = "multiACE+"\n# ///\n')
ok("multiACE+" in m.installed_plugin_names(own), "multiACE+ de decay71 trouve")
ok(m.installed_plugin_names(os.path.join(OUT, "ailleurs")) is None, "pas de dossier orca_plugins : on ne sait pas (rien propose)")

print("== pauses pour changer de bobine")
path = height_project(os.path.join(OUT, "hauteur.3mf"))
src = m.Source3MF(open(path, "rb").read(), "hauteur.3mf")
ho = src.height_only_filaments()
ok({5, 6} <= ho and not ho & {1, 3, 4}, "5 et 6 (et le bleu 2, qu'aucune piece n'utilise) servis seulement par hauteur : %s" % ho)
ana = m.analyze(src, t)
ok(ana["height_only"] == sorted(ho) and ana["multiace"] is False, "analyse : height_only, multiace")
# plan : les 6 couleurs dans l'ordre, 5 et 6 apres les tetes (et un ordre ou 5 est sur une tete)
# 2e ordre : le 1 (qui sert aux pieces) passe sur une tete a la place du 2 ; le vert est deja sur la tete 1 au depart
for order, want in (([1, 2, 3, 4, 5, 6], [1.8, 3.8, 5.8, 7.8, 9.8]), ([5, 2, 3, 4, 1, 6], [5.8, 7.8, 9.8])):
    plan = [{"plates": ana["files"][0]["plates"], "pauses": True,
             "slots": [{"src": [i], "base": (i - 1) % 4} for i in order]}]
    res = m.convert(src, t, plan)
    zf = zipfile.ZipFile(io.BytesIO(res[0]["data"]))
    pcfg = json.loads(zf.read(m.PROJECT_CFG))
    ok(len(pcfg["filament_colour"]) == 4, "%s : 4 filaments dans le projet converti" % order)
    root_ = ET.fromstring(zf.read(m.CUSTOM_GCODE))
    lay = [(float(l.get("top_z")), l.get("type"), l.get("extruder"), l.get("extra")) for l in root_.iter("layer")]
    tcs = [x for x in lay if x[1] == "2"]
    pauses = [x for x in lay if x[1] == "1"]
    ok(all(1 <= int(x[2]) <= 4 for x in tcs), "%s : changements d'outil sur les 4 tetes : %s" % (order, tcs))
    # filament 5 (vert) part sur la tete 1 (avec le 1), 6 (ambre) sur la tete 2 (avec le 2) :
    # 5 a 2 mm (pause), 1 a 4 mm (pause), 6 a 6 mm (pause), 2 a 8 mm (pause), 5 a 10 mm (pause)
    ok([p[0] for p in pauses] == want, "%s : une pause une couche avant chaque changement de bobine : %s" % (order, pauses))
    ok(all(re.match(r"T[1-4] : ", p[3]) for p in pauses) and "#2E7D32" in pauses[-1][3], "  le message dit quelle bobine sur quelle tete")
    ok(any(m.tr("w_pauses", len(want)) == w for w in res[0]["report"]["warnings"]), "  dit dans le compte rendu")
# sans l'option, ou avec multiACE : rien ne change
res = m.convert(src, t, [{"plates": ana["files"][0]["plates"], "slots": [{"src": [i], "base": (i - 1) % 4} for i in range(1, 7)]}])
zf = zipfile.ZipFile(io.BytesIO(res[0]["data"]))
ok(len(json.loads(zf.read(m.PROJECT_CFG))["filament_colour"]) == 6 and b'type="1"' not in zf.read(m.CUSTOM_GCODE), "sans l'option : 6 filaments, pas de pause")
t6 = m.Template(dict(t.config, machine_start_gcode="ACE_START"), "BambuStudio-02.08.01.55", "2.5.1")
res = m.convert(src, t6, [{"plates": ana["files"][0]["plates"], "pauses": True, "slots": [{"src": [i], "base": (i - 1) % 4} for i in range(1, 7)]}])
ok(len(json.loads(zipfile.ZipFile(io.BytesIO(res[0]["data"])).read(m.PROJECT_CFG))["filament_colour"]) == 6, "avec multiACE : option ignoree")
# un filament de plus qui sert a un objet : impossible
path2 = height_project(os.path.join(OUT, "hauteur2.3mf"), changes=((2.0, 5),))
src2 = m.Source3MF(open(path2, "rb").read(), "hauteur2.3mf")
ok(src2.height_only_filaments() == {5}, "seul le 5 sert par hauteur ; le 6 ne sert a rien")

print("== nouveautes au premier lancement")
_lo, _st = m.load_options, m.load_saved_template
_mem = {}
m.load_options = lambda: dict(_mem)
m.save_options = (lambda so: lambda o: (_mem.clear(), _mem.update(o)))(m.save_options)
m.load_saved_template = lambda: None
ok(m.news_due() == [] and _mem.get("news_seen") == m.VERSION, "premiere installation : rien a montrer, version notee vue")
_mem.clear(); _mem["lang"] = "fr"
ok(m.news_due() == m.NEWS["0.16.0"] + m.NEWS.get("0.17.0", []) + m.NEWS.get("0.17.1", []) + m.NEWS.get("0.18.2", []) + m.NEWS.get("0.18.3", []) + m.NEWS.get("0.19.0", []) + m.NEWS.get("0.20.0", []) + m.NEWS.get("0.21.0", []), "deja installe (options), version jamais vue : les nouveautes depuis la 0.16.0")
m.news_seen()
ok(m.news_due() == [] and _mem["news_seen"] == m.VERSION, "vue une fois : plus montree")
_mem["news_seen"] = "0.15.6"
ok(m.news_due() == m.NEWS["0.16.0"] + m.NEWS.get("0.17.0", []) + m.NEWS.get("0.17.1", []) + m.NEWS.get("0.18.2", []) + m.NEWS.get("0.18.3", []) + m.NEWS.get("0.19.0", []) + m.NEWS.get("0.20.0", []) + m.NEWS.get("0.21.0", []), "mise a jour depuis la 0.15.6 vers la %s : toutes les nouveautes depuis" % m.VERSION)
_mem["news_seen"] = "0.16.0"
ok(m.news_due() == m.NEWS.get("0.17.0", []) + m.NEWS.get("0.17.1", []) + m.NEWS.get("0.18.2", []) + m.NEWS.get("0.18.3", []) + m.NEWS.get("0.19.0", []) + m.NEWS.get("0.20.0", []) + m.NEWS.get("0.21.0", []), "0.16.0 deja vue : seulement les nouveautes d'apres")
ok(all(k in m.TEXTS[l] for v in m.NEWS for k in m.NEWS[v] + ["news_title", "news_ok"] for l in m.TEXTS), "textes des nouveautes dans les 23 langues")
m.load_options, m.load_saved_template = _lo, _st

print("== textes")
for k in ("auto_offer", "auto_done", "pz_hint", "w_pauses", "bridge_hint"):
    ok(all(k in m.TEXTS[l] for l in m.TEXTS), "%s dans les 23 langues" % k)
ok(all("multiACE Bridge" in m.TEXTS[l]["bridge_hint"] for l in m.TEXTS), "multiACE Bridge nomme dans chaque langue")
done()
