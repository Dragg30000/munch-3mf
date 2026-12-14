"""Munch-3MF 0.15.4 : a l'ouverture d'un 3MF, Orca remet la valeur du parent a tout reglage d'un profil qui n'est
pas dans sa liste d'ecarts (different_settings_to_system ; PresetBundle::project_different_keys y ajoute toujours
« inherits » et les noms, donc une liste vide ne garde rien : Preset::load_external_config). Avant la 0.15.4,
Munch-3MF laissait la liste vide pour un prereglage choisi : ton profil de filament redevenait son parent
(un PLA perso redevenait « Snapmaker PLA SnapSpeed @U1 ») et Orca le montrait modifie ou en copie « (projet) ».
Ici : le projet converti, ouvert comme Orca l'ouvre, redonne exactement le profil choisi (filament et traitement),
et les reglages de l'auteur gardes restent."""
import os, tempfile
from common import ok, done, variant_template
import fake_orca
from fake_orca import FakePreset, preset_from, orca_serialize
import mange_3mf_any as m

tmp = tempfile.mkdtemp()
tpl = variant_template()
cfg = tpl.config
orca, st, cur = fake_orca.install(os.path.join(tmp, "storage"), cfg)
m.orca = orca
st["printer"] = cfg["printer_settings_id"]
ORCA_IGNORE = {"inherits", "print_settings_id", "filament_settings_id", "printer_settings_id"}


def diff_set(text):
    return {k for k in (text or "").split(";") if k} | ORCA_IGNORE


grand = preset_from(cfg, 2, "fdm_filament_pla", changes={"filament_type": ["PLA"], "hot_plate_temp": ["60", "60"],
                                                         "nozzle_temperature": ["220", "220"], "filament_flow_ratio": ["0.966", "0.966"],
                                                         "filament_vendor": ["Snapmaker"], "enable_pressure_advance": ["0", "0"]})
mine_raw = {"filament_type": orca_serialize(["PLA"], True), "filament_vendor": '"Anycubic"', "nozzle_temperature": "210,210",
            "filament_flow_ratio": "0.98,0.98", "enable_pressure_advance": "1,1", "inherits": "Snapmaker PLA SnapSpeed @U1",
            "filament_settings_id": '"Anycubic PLA"'}
st["presets"] = [FakePreset("Snapmaker PLA SnapSpeed @U1", grand, user=False, system=True),
                 FakePreset("Anycubic PLA", mine_raw, user=True)]
# Orca donne parfois tous les reglages du profil : ceux egaux au parent (G-codes compris) ne sont pas des ecarts
same = dict(mine_raw, filament_start_gcode=grand["filament_start_gcode"], filament_end_gcode=grand["filament_end_gcode"],
            hot_plate_temp=grand["hot_plate_temp"])
st["presets"][1] = FakePreset("Anycubic PLA", same, user=True)
full = next(p for p in m.read_filament_presets(tpl)["user"] if p.name == "Anycubic PLA")
ok("filament_start_gcode" not in full.own and "filament_end_gcode" not in full.own and "hot_plate_temp" not in full.own
   and "nozzle_temperature" in full.own, "0.15.5 : réglages égaux au parent pas notés (pas de « G-codes modifiés ») : %s" % full.own)
st["presets"][1] = FakePreset("Anycubic PLA", dict(mine_raw, filament_start_gcode='"; mon gcode\\n"'), user=True)
mod = next(p for p in m.read_filament_presets(tpl)["user"] if p.name == "Anycubic PLA")
ok("filament_start_gcode" in mod.own, "G-code vraiment modifié : noté")
# 0.15.6 : profil sans parent (« PolyTerra PLA @Snapmaker U1 ») : rien a noter, meme si Orca donne tous ses reglages
st["presets"][1] = FakePreset("PolyTerra PLA @Snapmaker U1", dict(grand, filament_settings_id='"PolyTerra PLA @Snapmaker U1"'), user=True)
root = next(p for p in m.read_filament_presets(tpl)["user"] if p.name == "PolyTerra PLA @Snapmaker U1")
ok(root.own == [], "0.15.6 : profil sans parent, aucun écart noté (pas de « G-codes modifiés ») : %s" % root.own[:5])
st["presets"][1] = FakePreset("Anycubic PLA", mine_raw, user=True)
pr = m.read_filament_presets(tpl)
mine = next(p for p in pr["user"] if p.name == "Anycubic PLA")
ok(set(mine.own) == {"filament_vendor", "nozzle_temperature", "filament_flow_ratio", "enable_pressure_advance"},   # PLA : comme le parent
   "écarts du profil à son parent : %s" % mine.own)
tpl.attach(pr)
j = [p.name for p in tpl.presets].index("Anycubic PLA")
k = len(tpl.slot_names)
out = m.build_project_config(tpl, [{"base": 0, "preset": None, "color": None},
                                   {"base": k + j, "preset": mine, "color": "#F55A74"}])
dst = out["different_settings_to_system"]
total = len(out["filament_colour"])
pos = 2 if len(dst) == total + 2 or len(dst) == total + 1 else 1
listed = diff_set(dst[pos])
ok(set(mine.own) <= listed, "liste d'écarts du filament 2 : %s" % dst[pos])
ok(dst[1] == m.json.loads(m.json.dumps(tpl.config))["different_settings_to_system"][1], "filament 1 (case gardée) : sa liste d'origine")
# ouverture comme Orca : chaque reglage non note reprend la valeur du parent
rows = [r for r, fi in enumerate(out["filament_self_index"]) if fi == "2"]
vals = lambda c, key: ([c[key][r] for r in rows] if len(c[key]) == len(out["filament_self_index"]) else [c[key][1]])
par = m.FilamentPreset.read(st["presets"][0])
bad = []
for key in ("nozzle_temperature", "filament_flow_ratio", "enable_pressure_advance", "filament_vendor", "hot_plate_temp"):
    got = vals(out, key) if key in listed else par.values(key)
    want = mine.values(key)
    if [str(x) for x in got][:1] != [str(x) for x in want][:1]:
        bad.append((key, got, want))
ok(not bad, "ouvert comme Orca, le filament 2 est ton profil (%s)" % (bad or "buse 210, débit 0,98, PA, Anycubic ; plateau du parent"))
# avant la 0.15.4 (liste vide) : le profil redevenait son parent
ok("nozzle_temperature" not in diff_set(""), "contrôle : une liste vide ne garde pas la buse du profil")
# traitement choisi
proc = m.ProcessPreset("0.20 Standard V2", {"layer_height": "0.2", "wall_loops": "3", "inherits": "0.20 Standard @Snapmaker U1",
                                             "compatible_printers_condition": '""'}, system=False)
c2 = m.json.loads(m.json.dumps(tpl.config))
m._apply_process(c2, proc)
ok({"layer_height", "wall_loops"} <= diff_set(c2["different_settings_to_system"][0]) and "inherits" not in c2["different_settings_to_system"][0],
   "traitement choisi : écarts %s" % c2["different_settings_to_system"][0])
sysproc = m.ProcessPreset("0.20 Standard @Snapmaker U1", {"layer_height": "0.2"}, system=True)
c3 = m.json.loads(m.json.dumps(tpl.config))
m._apply_process(c3, sysproc)
ok(c3["different_settings_to_system"][0] == "", "traitement système : rien à noter")
# reglages de l'auteur : ajoutes aux ecarts du traitement, sans doublon, sans les noms
c4 = {"different_settings_to_system": ["wall_loops;plugins", "", ""]}
m.note_diff(c4, ["sparse_infill_density", "wall_loops", "inherits", "print_settings_id"], 0)
ok(c4["different_settings_to_system"][0] == "wall_loops;plugins;sparse_infill_density", "auteur : %s" % c4["different_settings_to_system"][0])
ok(m.note_diff({"x": 1}, ["a"]) == {"x": 1}, "pas de liste : rien ne change")
src = open(m.__file__, encoding="utf-8").read()
ok("note_diff(cfg, [k for k in cfg if cfg[k] != mine.get(k)], 0)" in src, "conversion : réglages de l'auteur et supports notés")
done()
