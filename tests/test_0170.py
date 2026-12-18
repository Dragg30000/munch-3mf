"""0.17.0 : reconstruire une piece coupee. Un 3MF fait ici (deux morceaux en L, l'un retourne et tourne sur la plaque,
la vue d'assemblage les remonte) : morceaux reperes, reconstruction par la vue d'assemblage et a la main (faces de coupe),
piece remise d'un bloc (memes places relatives que l'assemblage), filaments gardes, conversion."""
import io, json, math, os, re, zipfile
from common import ok, done, sample, fake_template, OUT
import mange_3mf_any as m


from test_0170_data import split_project, L_LOW, L_HIGH


def pieces(src):
    """Boites des morceaux du seul objet reconstruit, dans le repere de l'objet."""
    o = [x for x in src.objects.values() if x.instances][0]
    return o, [m.transform_bbox(ct, src.mesh((p, s)).bbox) for p, s, ct in o.components]


def check_rebuilt(src, label):
    live = [x for x in src.objects.values() if x.instances]
    ok(len(live) == 1, "%s : un seul objet" % label)
    o, bbs = pieces(src)
    ok(len(o.components) == 2 and len(o.parts) == 2, "%s : deux pieces" % label)
    low, high = bbs
    # le haut pose sur le bas : meme empreinte, z qui se suivent
    same = all(abs(low[i] - high[i]) < 0.15 for i in (0, 1, 3, 4)) and abs(low[5] - high[2]) < 0.15
    ok(same, "%s : morceaux remis l'un sur l'autre, a leur place : %s %s" % (label, [round(x, 2) for x in low], [round(x, 2) for x in high]))
    ib = o.instances[0].bbox
    ok(abs(ib[2]) < 0.05, "%s : posee sur la plaque (z min %.3f)" % (label, ib[2]))
    ok([p.extruder for p in o.parts] == [None, 2] or [p.extruder for p in o.parts] == [1, 2],
       "%s : chaque morceau garde son filament : %s" % (label, [p.extruder for p in o.parts]))
    used = src.plates[0].filaments
    ok(set(used) == {1, 2}, "%s : filaments 1 et 2 utilises : %s" % (label, used))


t = fake_template()
print("== vue d'assemblage")
path = split_project(os.path.join(OUT, "coupe.3mf"))
src = m.Source3MF(open(path, "rb").read(), "coupe.3mf")
found = m.find_assemblies(src)
ok(found == [{"plate": 0, "objects": ["3", "4"], "names": ["Bas", "Haut"]}], "morceaux reperes : %s" % found)
ana = m.analyze(src, t)
ok(ana["assemblies"] == found, "analyse : assemblies")
new = m.rebuild_source(src, [(["3", "4"], m.assembly_transforms(src))])
check_rebuilt(new, "assemblage")
ok(m.find_assemblies(new) == [], "plus rien a reconstruire ensuite")
an2 = m.analyze(new, t)
res = m.convert(new, t, [{"plates": f["plates"], "slots": [{"src": x["src"], "base": x["base"]} for x in f["slots"]]} for f in an2["files"]])
zf = zipfile.ZipFile(io.BytesIO(res[0]["data"]))
ok(zf.read("3D/3dmodel.model").count(b"<item ") == 1, "converti : une seule piece sur la plaque")

print("== a la main (faces de coupe)")
src2 = m.Source3MF(open(split_project(os.path.join(OUT, "coupe2.3mf"), with_assembly=False), "rb").read(), "coupe2.3mf")
ok(m.find_assemblies(src2) == [], "sans vue d'assemblage : rien propose d'office")
place, score = m.fit_pieces(src2, ["3", "4"])
ok(place is not None and score > 0.9, "faces de coupe trouvees, ressemblance %.2f" % score)
check_rebuilt(m.rebuild_source(src2, [(["3", "4"], place)]), "a la main")
print("== a la main, positions d'origine (pieces exportees ensemble, comme une figurine)")
src4 = m.Source3MF(open(split_project(os.path.join(OUT, "coupe4.3mf"), with_assembly=False, offsets=True), "rb").read(), "coupe4.3mf")
ok(set(m.source_places(src4)) == {"3", "4"}, "positions d'origine lues")
new4 = m.rebuild_apply(src4, [{"kind": "manual", "objects": ["3", "4"]}])
ok(new4.rebuilt[-1]["kind"] == "source" and new4.rebuilt[-1]["score"] is None, "positions d'origine utilisees (pas les faces) : %s" % new4.rebuilt)
check_rebuilt(new4, "positions d'origine")
info = m._rebuilt_info(new4, t)[0]
ok(info["size"] == [20.0, 14.0, 25.0] and info["big"] is False, "taille de la piece, tient dans la U1 : %s" % info)

print("== reduire la piece reconstruite")
new5 = m.rebuild_apply(src4, [{"kind": "manual", "objects": ["3", "4"]}, {"kind": "scale", "factor": 0.5}])
i5 = m._rebuilt_info(new5, t)[0]
ok(i5["size"] == [10.0, 7.0, 12.5] and i5.get("scale") == 50 and len(new5.rebuilt) == 1, "reduite a 50 %% : %s" % i5)
bb5 = new5.objects["3"].instances[0].bbox
ok(abs(bb5[2]) < 1e-6, "toujours posee sur la plaque : %s" % (bb5,))
ok(m._fit_factor([191.1, 289.5, 300], [270, 270, 270]) == 88, "facteur pour la figurine Luffy : 88 %%")
ok(m._fit_factor([100, 100, 100], [270, 270, 270]) >= 100, "piece qui tient deja")
undo = m.rebuild_apply(src4, [{"kind": "manual", "objects": ["3", "4"]}])
ok(m._rebuilt_info(undo, t)[0]["size"] == [20.0, 14.0, 25.0], "defaire la reduction remet la taille")

print("== morceaux qui ne vont pas ensemble")
src3 = m.Source3MF(open(split_project(os.path.join(OUT, "coupe3.3mf"), with_assembly=False, high=[(0, 0, 10, 31, 9, 18)]), "rb").read(), "coupe3.3mf")
try:
    m.rebuild_apply(src3, [{"kind": "manual", "objects": ["3", "4"]}])
    ok(False, "refuse si les faces ne collent pas")
except m.ConvertError as e:
    ok(re.search(r"\d+ %", str(e)) is not None, "refuse, avec la ressemblance : %s" % e)
try:
    m.rebuild_apply(src3, [{"kind": "auto", "objects": ["3", "4"]}])
    ok(False, "pas de vue d'assemblage : refuse")
except m.ConvertError as e:
    ok(True, "sans vue d'assemblage, « auto » refuse : %s" % e)
done()
