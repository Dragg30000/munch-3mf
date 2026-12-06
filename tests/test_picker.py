"""Selecteur de couleur d'Orca (0.13.0) : couleurs completes (degrade, transparence) comme Orca les ecrit, textes
d'Orca dans les 23 langues, page du selecteur dans l'onglet et le panneau, conversion d'un filament en degrade
(le comportement est verifie dans Chrome par tests/ui/check_0130.py)."""
import importlib, json, os, sys, tempfile, zipfile
from common import ok, done, fake_template
import fake_orca, make_samples

tmp = tempfile.mkdtemp()
home = os.path.join(tmp, "home"); dl = os.path.join(home, "Downloads"); os.makedirs(dl)
os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
storage = os.path.join(tmp, "storage")
tcfg = fake_template().config
orca, st, cur = fake_orca.install(storage, tcfg)
st["printer"] = tcfg["printer_settings_id"]
sys.modules.pop("mange_3mf_any", None)
m = importlib.import_module("mange_3mf_any")

print("== couleurs completes")
ok(m.full_color("#ff8000") == "#FF8000" and m.full_color("ff8000ff") == "#FF8000", "uni, FF retire")
ok(m.full_color("#FF800080") == "#FF800080", "transparente : #RRGGBBAA garde")
ok(m.full_color("#ff0000 #0000FF") == "#FF0000 #0000FF" and m.full_color("#FF0000,#00FF00,#0000FF") == "#FF0000 #00FF00 #0000FF",
   "degrade : espaces (comme Orca) ou virgules")
ok(m.full_color("#F00") is None and m.full_color("") is None and m.full_color(" ".join(["#FFFFFF"] * 8)) is None,
   "illisible ou plus de 7 couleurs : rien")
ok(m.color_parts("#FF0000 #0000FF") == ["#FF0000", "#0000FF"] and m.color_parts("x") == [], "couleurs d'un degrade")
cfg = {"filament_colour": ["#FF0000", "#00FF00"], "filament_multi_colour": ["#FF0000 #FFFF00", "#00FF00 #0000FF"],
       "filament_colour_type": ["0", "1"]}
ok(m.source_full_color(cfg, 0, "#FF0000") == "#FF0000 #FFFF00", "filament en degrade (type 0)")
ok(m.source_full_color(cfg, 1, "#00FF00") == "#00FF00", "plusieurs couleurs en type 1 (co-extrude) : la couleur seule")

print("== ecrit comme Orca (sync_colour_config)")
t = m.Template(json.loads(json.dumps(tcfg)), "OrcaSlicer 2.5.1", "") if False else fake_template()
out = m.build_project_config(t, [{"base": 0, "preset": None, "color": "#FF0000 #0000FF #00FF00"},
                                 {"base": 1, "preset": None, "color": "#336699"},
                                 {"base": 2, "preset": None, "color": "#33669980"},
                                 {"base": 3, "preset": None, "color": None}])
ok(out["filament_colour"][:3] == ["#FF0000", "#336699", "#33669980"], "premiere couleur dans filament_colour")
ok(out["filament_multi_colour"][:3] == ["#FF0000 #0000FF #00FF00", "#336699", "#33669980"], "toutes dans filament_multi_colour")
ok(out["filament_colour_type"][:3] == ["0", "1", "1"], "degrade 0, uni 1")
ok(out["filament_colour"][3] == tcfg["filament_colour"][3], "sans couleur : celle de la case")

print("== textes du selecteur : ceux d'Orca 2.5.3")
fr, ja, en = m.cpk_strings("fr"), m.cpk_strings("ja"), m.cpk_strings("en")
ok(len(fr) == 419 and fr["Basic Colors"] == "Couleurs de base" and fr["Lime"] == "Citron vert" and fr["OK"], "francais (%s)" % fr["Color Picker"])
ok(en["Basic Colors"] == "Basic Colors" and ja["Basic Colors"] != "Basic Colors", "anglais : les cles ; japonais traduit")
ok(all(len(m.cpk_strings(l)) == 419 for l in m.TEXTS), "les 23 langues")
p = m.cpk_payload()
ok(p["command"] == "cpk" and p["favorites"] == [] and p["ui"] == {"sidebar_open": False, "palette": "basic"}, "premiere ouverture")
fav = [{"type": "gradient", "colors": ["#FF0000FF", "#0000FFFF"]}, {"type": "solid", "colors": ["#123456FF"]}, {"type": "bad"}]
m.cpk_save({"command": "cpk_fav", "favorites": fav})
m.cpk_save({"command": "cpk_ui", "ui": {"sidebar_open": True, "palette": "ral"}})
p = m.cpk_payload()
ok(p["favorites"] == fav[:2] and p["ui"] == {"sidebar_open": True, "palette": "ral"}, "couleurs gardees et volet retenus")

print("== la page du selecteur dans l'onglet et le panneau")
doc = m.cpk_doc()
ok("<link rel" not in doc and "<script src=" not in doc and doc.count("<!--CPK-HEAD-->") == 1, "page d'Orca d'un seul morceau")
ok(doc.count("function munchVariants(") == 1 and doc.count("munchVariants(visible.length)") == 2 and ".saved-swatch.variant" in doc,
   "variantes de la couleur en cours dans les places libres (0.13.1)")
ok("ColorPickerModel" in doc and "ColorPickerPalettes" in doc and 'id="paletteCombo"' in doc and "RAL" in doc, "fichiers d'Orca tels quels")
page, panel = m.page_html("fr"), m.panel_html("fr")
for name, h in (("onglet", page), ("panneau", panel)):
    ok("__CPKDOC__" not in h and h.count("var CPK_DOC=") == 1 and "function cpkOpen(" in h, "%s : selecteur d'Orca" % name)
    ok("var PAL=" not in h and "pal_custom" not in h, "%s : plus de petite palette" % name)
a = page.index("/* ---- palette (0.9.2) : debut")
b = page.index("/* ---- palette : fin ---- */")
ok(page[a:b] in panel, "meme code dans le panneau")
ok("AGPL-3.0" in open(m.__file__, encoding="utf-8").read(), "licence des fichiers d'Orca dite")

print("== conversion d'un filament en degrade")
src_path = make_samples.bambu_multiplate(os.path.join(dl, "Degrade.3mf"))
with zipfile.ZipFile(src_path) as z:
    files = {n: z.read(n) for n in z.namelist()}
c = json.loads(files["Metadata/project_settings.config"])
n = len(c["filament_colour"])
c["filament_multi_colour"] = list(c["filament_colour"])
c["filament_colour_type"] = ["1"] * n
c["filament_multi_colour"][0] = c["filament_colour"][0] + " #FFD700"
c["filament_colour_type"][0] = "0"
files["Metadata/project_settings.config"] = json.dumps(c).encode()
with zipfile.ZipFile(src_path, "w", zipfile.ZIP_DEFLATED) as z:
    for k, d in files.items():
        z.writestr(k, d)
src = m.Source3MF(open(src_path, "rb").read(), "Degrade.3mf")
grad = m.norm_color(c["filament_colour"][0]) + " #FFD700"
ok(src.filament(1)["full"] == grad and src.filament(2)["full"] == src.filament(2)["color"], "filament 1 en degrade lu")
res = m.analyze(src, t, with_thumbs=False)
s1 = [s for f in res["files"] for s in f["slots"] if 1 in s["src"]][0]
ok(s1["full"] == grad and s1["color"] == m.norm_color(c["filament_colour"][0]), "analyse : couleur complete du modele")
ok([f for f in res["filaments"] if f["index"] == 1][0]["full"] == grad, "filaments de l'analyse (panneau)")
plan = [{"plates": f["plates"], "slots": [{"src": s["src"], "base": s["base"]} for s in f["slots"]]} for f in res["files"]]
fl = m.check_plan(src, t, plan)
f0 = fl[0]
data = m.build_output(src, t, f0["plates"], f0["slots"], {"warnings": []})
with zipfile.ZipFile(__import__("io").BytesIO(data)) as z:
    oc = json.loads(z.read("Metadata/project_settings.config"))
j = [k for k, s in enumerate(f0["slots"]) if 1 in s["src"]][0]
ok(oc["filament_multi_colour"][j] == grad and oc["filament_colour_type"][j] == "0", "projet converti : degrade garde")
f0["slots"][j]["pick"] = "#112233 #445566 #778899"
data = m.build_output(src, t, f0["plates"], f0["slots"], {"warnings": []})
with zipfile.ZipFile(__import__("io").BytesIO(data)) as z:
    oc = json.loads(z.read("Metadata/project_settings.config"))
ok(oc["filament_colour"][j] == "#112233" and oc["filament_multi_colour"][j] == "#112233 #445566 #778899"
   and oc["filament_colour_type"][j] == "0", "degrade choisi a 3 couleurs")
plan2 = json.loads(json.dumps(plan))
plan2[0]["slots"][0]["color"] = "#ff0000 #00ff00"
ok(m.check_plan(src, t, plan2)[0]["slots"][0]["pick"] == "#FF0000 #00FF00", "plan de la page : degrade accepte")
plan2[0]["slots"][0]["color"] = "<script>"
ok(m.check_plan(src, t, plan2)[0]["slots"][0]["pick"] is None, "couleur illisible : ignoree")
done()
