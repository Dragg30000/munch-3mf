"""0.21.1 : plus de 6 bobines (ticket 12) : toutes proposees, couleurs du modele posees sur les bonnes, sans attente."""
import importlib, io, itertools, json, os, random, sys, tempfile, time, zipfile
from common import ok, done, fake_template, plan_of, ORCA_APP
import fake_orca

tmp = tempfile.mkdtemp()
U1CFG = fake_template().config
fake_orca.install(os.path.join(tmp, "storage"), U1CFG)
m = importlib.import_module("mange_3mf_any")
import printer_configs
from make_samples import bambu_multiplate

PAL = ["#FFFFFF", "#000000", "#E53935", "#FFEB3B", "#1E5BD8", "#2E7D32", "#FF8800", "#8800CC", "#888888", "#00BCD4",
       "#795548", "#FF69B4", "#AACC00", "#102040", "#C0A060", "#550000"]


def p1s(k, pal=PAL):
    return m.Template(printer_configs.config_for(m, U1CFG, "Bambu Lab P1S 0.4 nozzle", colors=pal[:k]), ORCA_APP, "2.5.1")


def entries(cols):
    return [{"src": [i + 1], "color": c, "base": "PLA"} for i, c in enumerate(cols)]


print("== 8 a 16 bobines : chaque couleur sur la sienne")
for k in (8, 9, 12, 16):
    t = p1s(k)
    ok(len([p for p in t.profiles if p["group"] == "slot"]) == k == t.capacity == len(t.summary()["slots"]), "%d bobines proposees" % k)
    t0 = time.time()
    lay = m.order_entries(entries(reversed(PAL[:k])), t)
    ok([e["color"] for e in lay] == PAL[:k] and time.time() - t0 < 2, "%d couleurs sur %d bobines, tout de suite" % (k, k))

print("== meme prix que tous les placements essayes")
rnd = random.Random(12)
same = True
for _ in range(200):
    n = rnd.randint(1, 5); k = rnd.randint(n, 6)
    c = [[rnd.choice((0.0, 5.0, rnd.random() * 60)) for _j in range(k)] for _i in range(n)]
    a = m._assign(c)
    best = min(sum(c[i][s] for i, s in enumerate(p)) for p in itertools.permutations(range(k), n))
    same = same and len(set(a)) == n and abs(sum(c[i][s] for i, s in enumerate(a)) - best) < 1e-9
ok(same, "200 tirages : placement le moins cher")
lay = m.order_entries(entries(reversed(PAL)), p1s(8))
ok([e["color"] for e in lay[:8]] == PAL[:8] and len(lay) == 16, "16 couleurs pour 8 bobines : les 8 bonnes d'abord, les autres suivent")

print("== conversion : 7 couleurs, 9 bobines dans un autre ordre")
path = os.path.join(tmp, "sept.3mf")
bambu_multiplate(path)
src = m.Source3MF(open(path, "rb").read(), "sept.3mf")
cols = [f["color"] for f in m.analyze(src, p1s(8), with_thumbs=False)["filaments"]]
pal = ["#123456", "#654321"] + cols[::-1]
t = p1s(9, pal)
ana = m.analyze(src, t, with_thumbs=False)
ok(len(cols) == 7 and [s["color"] for s in ana["files"][0]["slots"] if not s["pad"]] == pal[2:], "couleurs sur les bobines 3 a 9")
res = m.convert(src, t, plan_of(ana))
cfg = json.loads(zipfile.ZipFile(io.BytesIO(res[0]["data"])).read(m.PROJECT_CFG))
ok([c[:7] for c in cfg["filament_colour"]][2:] == pal[2:] and len(cfg["filament_colour"]) == 9, "projet converti : 9 filaments, chacun a son numero")
done()
