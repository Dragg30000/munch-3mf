"""Munch-3MF 0.14.0 : « Proposer une evolution » (lien GitHub pre-rempli, rien d'envoye tout seul), et simulation de
conversion de bout en bout sur TOUTES les imprimantes connues (76 vrais profils d'Orca 2.5.3 + Bambu Lab H3C et P3C
imitees), avec plusieurs projets (MakerWorld 4 couleurs, 7 couleurs sur 6 plaques, PrusaSlicer, Snapmaker U1)."""
import importlib, io, json, os, re, sys, tempfile, time, urllib.parse, zipfile
from common import ok, done, sample, fake_template, plan_of, ORCA_APP
import fake_orca, make_samples

tmp = tempfile.mkdtemp()
home = os.path.join(tmp, "home"); dl = os.path.join(home, "Downloads"); os.makedirs(dl)
os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
U1CFG = fake_template().config
orca, st, cur = fake_orca.install(os.path.join(tmp, "storage"), U1CFG)
sys.modules.pop("mange_3mf_any", None)
m = importlib.import_module("mange_3mf_any")
from printer_configs import PRINTERS, imitation
import printer_configs

opened = []
import webbrowser
webbrowser.open = lambda url, new=0: (opened.append(url), True)[1]

print("== Proposer une evolution : lien « New issue » pre-rempli")
u = m.suggest_url("Garder les noms des plaques", "Ce serait bien\r\nde garder\x07 les noms.", True)
q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
ok(u.startswith("https://github.com/Dragg30000/munch-3mf/issues/new?") and q["labels"] == ["enhancement"]
   and q["title"] == ["Garder les noms des plaques"], "depot munch-3mf, etiquette enhancement, titre")
body = q["body"][0]
ok("Ce serait bien\nde garder les noms." in body and "\x07" not in body and "\r" not in body, "texte nettoye (retours, caracteres de controle)")
ok(("Munch-3MF %s" % m.VERSION) in body, "version jointe : %s" % body.splitlines()[-2])
u2 = m.suggest_url("x", "y", False)
ok("Munch-3MF %s" % m.VERSION not in urllib.parse.unquote_plus(u2), "version pas jointe si la case est decochee")
ok(all(w not in body for w in ("Tommy", "Users", home, "Downloads")), "aucune donnee personnelle (nom, chemin)")
long = m.suggest_url("t" * 500, "mot " * 3000, True)
q = urllib.parse.parse_qs(urllib.parse.urlparse(long).query)
ok(len(long) <= 7000 and len(q["title"][0]) == 120, "lien limite a 7000 caracteres (%d), titre 120" % len(long))
ok(m.suggest_url("", "", True).count("title=Idea+for+Munch-3MF") == 1, "titre par defaut")
ok(m.open_browser("javascript:alert(1)") is False and m.open_browser("file:///c:/x") is False, "seuls les liens https s'ouvrent")
r = m.suggest({"title": "Idee", "text": "Texte", "versions": True})
ok(r["command"] == "suggest_done" and r["ok"] and opened and opened[-1] == r["url"], "le navigateur ouvre le lien, renvoye a la page")
real = webbrowser.open
webbrowser.open = lambda url, new=0: False
r = m.suggest({"title": "Idee", "text": "Texte"})
ok(r["ok"] is False and r["url"].startswith("https://github.com/"), "navigateur qui ne s'ouvre pas : le lien est renvoye a copier")
webbrowser.open = lambda url, new=0: (opened.append(url), True)[1]

st["plugin"]().register_capabilities()
tab = st["caps"][0]()
html = tab.get_ui()
w = st["page"]
tab.on_message({"command": "init"}); w.wait("recent")
n0 = len(opened)
tab.on_message({"command": "suggest", "title": "Depuis l'onglet", "text": "idee", "versions": True})
r = w.wait("suggest_done")
ok(r["ok"] and len(opened) == n0 + 1 and "Depuis+l%27onglet" in opened[-1], "onglet : message « suggest » -> navigateur et « suggest_done »")
ok('id="evoBtn"' in html and "evoOpen" in html and 'data-t="st_home"' in html and "MB Display" in html and "M3D\"" not in html,
   "onglet : bouton, fenetre, pastille d'etat, polices de Bridge (plus l'ancienne police)")
ph = m.panel_html("fr")
ok('id="evoP"' in ph and "evoOpen" in ph and "suggest_done" in ph and ph.count("@font-face") == 2, "panneau : bouton, fenetre et polices")
keys = ["st_home", "st_busy", "st_an", "st_res", "evo_btn", "evo_info", "evo_title", "evo_title_ph", "evo_idea", "evo_idea_ph",
        "evo_attach", "evo_open", "evo_empty", "evo_opened", "evo_fail"]
ok(all(all(m.TEXTS[l].get(k) for k in keys) for l in m.TEXTS), "15 nouveaux textes dans les %d langues" % len(m.TEXTS))
ok(all(m.TEXTS[l]["evo_btn"] != m.TEXTS["en"]["evo_btn"] for l in m.TEXTS if l != "en"), "« Proposer une evolution » traduit partout")

print("== simulation : toutes les imprimantes, plusieurs projets, conversion de bout en bout")
make_samples.bambu_multiplate(os.path.join(tmp, "seven.3mf"))
make_samples.prusa_3mf(os.path.join(tmp, "prusa.3mf"))
SOURCES = [("pokeballs (U1, 4 couleurs)", open(sample("sample_pokeballs.3mf"), "rb").read()),
           ("dragon MakerWorld (4 couleurs peintes)", open(sample("sample_dragon.3mf"), "rb").read()),
           ("7 couleurs, 6 plaques (Bambu X1C)", open(os.path.join(tmp, "seven.3mf"), "rb").read()),
           ("PrusaSlicer (Printables)", open(os.path.join(tmp, "prusa.3mf"), "rb").read())]
machines = [(n, printer_configs.config_for(m, U1CFG, n)) for n in PRINTERS]
cols = tuple("#%02X%02X%02X" % (25 * i, 230 - 20 * i, 90) for i in range(9))
for model, n, semm in (("Bambu Lab H3C", 9, "1"), ("Bambu Lab P3C", 6, "1"), ("Bambu Lab H3C", 9, "0")):
    machines.append(("%s (imitee, %d buses%s)" % (model, n, ", outils" if semm == "0" else ""),
                     printer_configs.config_for(m, U1CFG, model, colors=cols, extra=imitation(model, n, semm),
                                                maps=[str(i % n + 1) for i in range(9)])))
for n in ("Prusa MINI 0.4 nozzle", "Prusa MK4S 0.4 nozzle", "Prusa CORE One 0.4 nozzle", "Bambu Lab A1 mini 0.4 nozzle"):
    machines.append((n + " (une bobine)", printer_configs.config_for(m, U1CFG, n, colors=("#FFFFFF",))))
FKEYS = ("filament_colour", "filament_type", "filament_settings_id")
bad, count, t0, kinds = [], 0, time.time(), {}
for name, cfg in machines:
    t = m.Template(cfg, ORCA_APP, "2.5.1")
    kinds[t.kind] = kinds.get(t.kind, 0) + 1
    for sname, data in SOURCES:
        why = None
        try:
            src = m.Source3MF(data, sname.split()[0] + ".3mf")
            ana = m.analyze(src, t, with_thumbs=False, one_color=(t.kind == "single"))
            res = m.convert(src, t, plan_of(ana))
            for r in res:
                z = zipfile.ZipFile(io.BytesIO(r["data"]))
                if z.testzip() is not None:
                    why = "zip abime"; break
                pc = json.loads(z.read(m.PROJECT_CFG))
                nf = len(pc["filament_colour"])
                nn = len(pc.get("nozzle_diameter") or ["0.4"])
                if any(len(pc.get(k) or []) != nf for k in FKEYS):
                    why = "listes de filaments de longueurs differentes"; break
                if len(pc.get("flush_volumes_matrix") or []) not in (nf * nf, nn * nf * nf):
                    why = "purge %d valeurs pour %d filaments, %d buses" % (len(pc["flush_volumes_matrix"]), nf, nn); break
                if not re.search(r"-by-Dragg( - [^/\\]+)?\.3mf$", r["name"]) or t.short not in r["name"]:
                    why = "nom %r" % r["name"]; break
                models = [x for x in z.namelist() if x.endswith(".model")]
                if not models or any(not z.read(x).strip() for x in models):
                    why = "pieces manquantes"; break
                if t.kind == "single" and nf != 1:
                    why = "une bobine mais %d filaments" % nf; break
                if t.kind == "tools" and nf < t.head_count:
                    why = "moins de filaments (%d) que de tetes (%d)" % (nf, t.head_count); break
                if any(not re.match(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$", c) for c in pc["filament_colour"]):
                    why = "couleur illisible"; break
        except Exception as e:
            why = "%s: %s" % (type(e).__name__, e)
        count += 1
        if why:
            bad.append("%s / %s : %s" % (name, sname, why))
for b in bad[:20]:
    print("     " + b)
ok(not bad, "%d imprimantes x %d projets = %d conversions de bout en bout (%s), %.0f s, %d en echec"
   % (len(machines), len(SOURCES), count, ", ".join("%s %d" % kv for kv in sorted(kinds.items())), time.time() - t0, len(bad)))
done()
