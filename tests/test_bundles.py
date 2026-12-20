"""Lots de prereglages pour l'imprimante cible, sans doublons, avec leur identifiant dans le 3MF."""
import io
import json
from pathlib import Path
from types import SimpleNamespace
import zipfile

from common import OUT, done, ok, plan_of
from fake_orca import FakePreset, install, orca_serialize
import make_samples
import mange_3mf_any as m


root = Path(OUT)
storage = root / "orca_plugins" / "plugin_data" / "munch"
template = m.default_u1_template()
u1 = template.config["printer_settings_id"]
ender = "Creality Ender-5 Plus 0.4 nozzle"
loaded = "_local/workshop/PLA rouge @Snapmaker U1"
extra = "_local/workshop/PLA bleu @Snapmaker U1"
white_name = "_local/workshop/PLA blanc @Snapmaker U1"
cfg = template.config
cfg.update(printer_settings_id=u1 + " - Copy", inherits_group=["", "", "", "", "", u1],
           filament_settings_id=[loaded + "(test.3mf)", "PLA personnel", "", ""],
           filament_ids=["ancien", "ID2", "ID3", "ID4"])
m.orca, state, _ = install(str(storage), dict(cfg, inherits=u1))
state["printer"] = ender  # le projet source peut etre ouvert pendant une conversion vers la U1 memorisee


def bundled_preset(name, printers, bundle="workshop", filament_id=None, condition="", **flags):
    preset = FakePreset(name, {"compatible_printers": orca_serialize(printers, True), "filament_type": "PLA",
                               "compatible_printers_condition": condition,
                               "default_filament_colour": "#0000FF"}, user=False, **flags)
    preset.bundle_id = bundle
    path = root / "user" / "_local" / bundle / "filament" / (name.rsplit("/", 1)[-1] + ".json")
    preset.file = str(path)
    if filament_id:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"filament_id": filament_id}), encoding="utf-8")
    return preset


white = bundled_preset(white_name, [u1], filament_id="BUNDLEWHITE")
blue = bundled_preset(extra, [u1], filament_id="BUNDLEBLUE", compatible=False)
bundle_folder = Path(white.file).parent.parent
(bundle_folder / "bundle_metadata.json").write_text(json.dumps({"name": "Atelier PLA"}), encoding="utf-8")
other = bundled_preset("Autre lot PLA", [], bundle="other", filament_id="BUNDLEPLA")
state["presets"] = [bundled_preset(loaded, [u1], filament_id="BUNDLERED"), blue, bundled_preset(extra, [u1]), white,
                    bundled_preset("_local/workshop/PLA bleu @Ender-5 Plus", [ender], filament_id="BUNDLEENDER"),
                    bundled_preset("Lot avec condition", [], filament_id="BUNDLECOND", condition='printer_model=="Snapmaker U1"'),
                    other, bundled_preset("Autre lot Ender", [ender], bundle="other", filament_id="OTHERENDER"),
                    bundled_preset("Profil sans identifiant", [u1]),
                    FakePreset("PLA personnel", {"filament_type": "PLA"}),
                    FakePreset("PLA systeme", {}, user=False, system=True)]

m.save_template(template)
converter = m.Converter()
page = state["page"]
converter.attach(SimpleNamespace(post_message=page.post))
converter.on_message({"command": "bundle_list"})
bundles = {b["id"]: b for b in page.wait("bundle_list")["bundles"]}
ok(set(bundles) == {"workshop", "other"} and not any(b["enabled"] for b in bundles.values()),
   "aucun lot active par defaut")
ok(bundles["workshop"]["name"] == "Atelier PLA" and bundles["other"]["name"] == "other",
   "nom du lot pris dans les metadonnees, identifiant a defaut")
ok(not converter.template_for("saved").presets, "aucun profil de lot en plus avant de le choisir")
converter.on_message({"command": "bundle_select", "id": "workshop", "enabled": True})
target = converter.template_for("saved")
names = [p.name for p in target.presets]
ok(names == [white_name, extra], "imprimante cible et parent, un seul profil par nom, cases et autres lots exclus")
ok(target.slot_presets[0].scalar("filament_id") == "BUNDLERED", "identifiant de la case deja enregistree")
ok(target.presets[names.index(white_name)].scalar("filament_id") == "BUNDLEWHITE",
   "identifiant du fichier du prereglage")
ok([p.name for p in target.system] == ["PLA systeme"], "profil systeme garde dans son groupe")

state["printer"] = cfg["printer_settings_id"]
ok({extra, "Lot avec condition"} <= {p.name for p in converter.template_for("current").presets},
   "reglages actuels : parent du profil d'imprimante et condition de compatibilite lus dans Orca")
state["printer"] = ender

source_path = Path(make_samples.prusa_3mf(root / "source.3mf"))
src = m.Source3MF(source_path.read_bytes(), source_path.name)
analysis = m.analyze(src, target, with_thumbs=False)
plan = plan_of(analysis)
slot_index = next(i for i, s in enumerate(plan[0]["slots"]) if s["src"])
plan[0]["slots"][slot_index]["base"] = target.slot_count + names.index(extra)

for old_ids in (cfg["filament_ids"], None):
    if old_ids is None:
        target.config.pop("filament_ids")
    output = m.convert(src, target, plan)[0]["data"]
    with zipfile.ZipFile(io.BytesIO(output)) as archive:
        exported = json.loads(archive.read(m.PROJECT_CFG))
    ok(exported["filament_settings_id"][slot_index] == extra and exported["filament_ids"][slot_index] == "BUNDLEBLUE",
       "le 3MF porte le nom et l'identifiant exacts du choix (%s)" % ("sans anciens identifiants" if old_ids is None else "avec anciens identifiants"))

Path(blue.file).write_text("{", encoding="utf-8")
ok([p.name for p in converter.template_for("saved").presets] == [white_name],
   "prereglage illisible : seul le prereglage dont l'identifiant est connu est ajoute")
converter.on_message({"command": "bundle_select", "id": "other", "enabled": True})
ok({p.name for p in converter.template_for("saved").presets} == {white_name, other.name},
   "plusieurs lots peuvent etre actives en meme temps")
converter.jobs["test"] = {"src": src, "name": source_path.name, "path": str(source_path), "template": "saved",
                          "profiles": [(p["name"], p["group"]) for p in analysis["profiles"]], "plan": plan}
converter.on_message({"command": "bundle_select", "id": "workshop", "enabled": False, "token": "test"})
updated = page.wait("analysis")
ok(updated["kept"] and extra not in [p["name"] for p in updated["profiles"]],
   "le lot desactive disparait aussi du plan courant")
target = m.Converter().template_for("saved")
ok([(p.name, p.scalar("filament_id")) for p in target.presets] == [("Autre lot PLA", "BUNDLEPLA")],
   "choix memorises par lot, seuls les profils compatibles du lot active sont ajoutes")
converter.on_message({"command": "bundle_select", "id": "other", "enabled": False})
state["presets"].append(FakePreset("PLA perso avec identifiant", {"filament_type": "PLA", "filament_id": "PERSO"}))
plain = m.Converter().template_for("saved")
names = [p.name for p in plain.presets]
ok(names == ["PLA perso avec identifiant"], "plus aucun lot coche : plus aucun profil de lot")
plain.config["filament_ids"] = ["ancien"]   # mauvaise longueur : laissee telle quelle sans lot coche (0.17.1)
plan = plan_of(m.analyze(src, plain, with_thumbs=False))
plan[0]["slots"][slot_index]["base"] = plain.slot_count + names.index("PLA perso avec identifiant")
output = m.convert(src, plain, plan)[0]["data"]
with zipfile.ZipFile(io.BytesIO(output)) as archive:
    exported = json.loads(archive.read(m.PROJECT_CFG))
ok(exported.get("filament_ids") == ["ancien"], "sans lot coche, la liste des identifiants ne change pas (comme avant)")
done()
