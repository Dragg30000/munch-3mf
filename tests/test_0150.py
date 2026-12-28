"""Munch-3MF 0.15.0 (issue #3, meowmix0315) : un prereglage de filament garde tous ses reglages dans le projet converti,
meme quand Orca ne donne au plugin que ceux ecrits dans le prereglage lui-meme (config_keys : « keys set on this
preset's own configuration ») : Munch-3MF complete avec le parent (« inherits »), le grand-parent..., sans jamais
remplacer une valeur du prereglage. (Le numero du filament au choix, issue #2, est verifie dans Chrome :
tests/ui/check_0150.py.)"""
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
grand = preset_from(cfg, 2, "fdm_filament_petg", changes={"filament_type": ["PETG"], "hot_plate_temp": ["78", "78"],
                                                          "fan_max_speed": ["35", "35"], "slow_down_layer_time": ["11", "11"]})
parent = {"filament_type": orca_serialize(["PETG"], True), "fan_max_speed": "40,40", "nozzle_temperature": "255,260",
          "inherits": "fdm_filament_petg", "filament_settings_id": '"Generic PETG @System"'}
child = {"filament_type": orca_serialize(["PETG"], True), "default_filament_colour": '"#1E88E5"', "nozzle_temperature": "248,252",
         "inherits": "Generic PETG @System", "filament_settings_id": '"Mon PETG bleu"'}
st["presets"] = [FakePreset("fdm_filament_petg", grand, user=False, system=True),
                 FakePreset("Generic PETG @System", parent, user=False, system=True),
                 FakePreset("Mon PETG bleu", child, user=True)]
pr = m.read_filament_presets(tpl)
mine = next(p for p in pr["user"] if p.name == "Mon PETG bleu")
ok(mine.values("nozzle_temperature") == ["248", "252"], "valeur du prereglage gardee : %s" % mine.values("nozzle_temperature"))
ok(mine.values("fan_max_speed") == ["40", "40"], "parent : ventilateur %s" % mine.values("fan_max_speed"))
ok(mine.values("hot_plate_temp") == ["78", "78"] and mine.values("slow_down_layer_time") == ["11", "11"],
   "grand-parent : plateau %s, ralentissement %s" % (mine.values("hot_plate_temp"), mine.values("slow_down_layer_time")))
ok(mine.scalar("inherits") == "Generic PETG @System", "le parent nomme reste celui du prereglage")
ok(len(mine.raw) > 40, "%d reglages au lieu de %d" % (len(mine.raw), len(child)))
tpl.attach(pr)
j = [p.name for p in tpl.presets].index("Mon PETG bleu")
out = m.build_project_config(tpl, [{"base": 0, "preset": None, "color": None},
                                   {"base": len(tpl.slot_names) + j, "preset": mine, "color": "#1E88E5"}])
vals = lambda k: [out[k][r] for r, fi in enumerate(out["filament_self_index"]) if fi == "2"] if len(out[k]) == len(out["filament_self_index"]) else [out[k][1]]
ok(vals("hot_plate_temp")[0] == "78" and vals("fan_max_speed")[0] == "40" and vals("nozzle_temperature")[0] == "248",
   "projet converti : plateau %s, ventilateur %s, buse %s" % (vals("hot_plate_temp")[0], vals("fan_max_speed")[0], vals("nozzle_temperature")[0]))
loop = {"filament_type": '"PLA"', "inherits": "Boucle"}
st["presets"] = [FakePreset("Boucle", loop, user=True)]
ok(any(p.name == "Boucle" for p in m.read_filament_presets(tpl)["user"]), "parent qui se nomme lui-meme : pas de boucle")
st["presets"] = [FakePreset("Orphelin", {"filament_type": '"PLA"', "inherits": "Disparu"}, user=True)]
ok(m.read_filament_presets(tpl)["user"][0].raw.get("filament_type") == '"PLA"', "parent introuvable : le prereglage tel quel")
import re
desc = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "orca-cloud.md"), encoding="utf-8").read()
full = re.sub(r"\]\(visuals/", "](https://raw.githubusercontent.com/Dragg30000/munch-3mf/" + "0" * 40 + "/docs/visuals/", desc)
size = len(full.encode("utf-16-le")) // 2      # un emoji compte pour 2
ok(size <= 9850, "description Orca Cloud : %d caractères avec les liens complets (Orca Cloud refuse au-delà de 10 000)" % size)
done()
