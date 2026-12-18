"""Captures de la 0.17.0 (reconstruire une piece coupee) pour la doc et Orca Cloud : une fusee en 5 morceaux,
un par plaque, comme un modele exporte en plusieurs STL (positions d'origine gardees par Bambu Studio).
Le modele est fait ici (formes simples), pas de modele d'un auteur.
Usage : python tests/ui/make_0170_captures.py [dossier_captures] [langues...]   (Node, playwright-core, Chrome).
Sorties : <dossier>/<langue>/22_fenetre.png, 23_reconstruite.png, 24_fete.png."""
import importlib, io, json, math, os, subprocess, sys, tempfile, time, zipfile
UI = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(UI)
sys.path.insert(0, TESTS)
from common import fake_template, sample
import fake_orca

N = 48


def ring(r, z, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(2 * math.pi * k / N), cy + r * math.sin(2 * math.pi * k / N), z) for k in range(N)]


def lathe(profile):
    """Solide de revolution autour de Z : profile = [(rayon, z)] de bas en haut, ferme en haut et en bas."""
    v, f = [], []
    for r, z in profile:
        v += ring(max(r, 1e-3), z)
    for i in range(len(profile) - 1):
        a, b = i * N, (i + 1) * N
        for k in range(N):
            k2 = (k + 1) % N
            f += [(a + k, a + k2, b + k2), (a + k, b + k2, b + k)]
    bot, top = len(v), len(v) + 1
    v += [(0, 0, profile[0][1]), (0, 0, profile[-1][1])]
    last = (len(profile) - 1) * N
    for k in range(N):
        k2 = (k + 1) % N
        f += [(bot, k2, k), (top, last + k, last + k2)]
    return v, f


def fin(angle, z0, z1, r0, r1, th=4.0):
    """Aileron : trapeze epais, du corps (r0) vers l'exterieur (r1), tourne de angle degres."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    pts = [(r0, z0 - 10), (r1, z0), (r1, z0 + 25), (r0, z1)]
    v = []
    for d in (-th / 2, th / 2):
        for x, z in pts:
            v.append((x * c - d * s, x * s + d * c, z))
    f = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)]
    for k in range(4):
        k2 = (k + 1) % 4
        f += [(k, k + 4, k2 + 4), (k, k2 + 4, k2)]
    return v, f


def window(z, r_body, r=13.0, depth=6.0):
    """Hublot : disque qui sort du corps sur +Y (retourne vers -Y, devant, dans PIECES)."""
    v, f = [], []
    for y in (r_body - 4, r_body + depth):
        v += [(r * math.cos(2 * math.pi * k / N), y, z + r * math.sin(2 * math.pi * k / N)) for k in range(N)]
    for k in range(N):
        k2 = (k + 1) % N
        f += [(k, k2, N + k2), (k, N + k2, N + k)]
    a, b = len(v), len(v) + 1
    v += [(0, r_body - 4, z), (0, r_body + depth, z)]
    for k in range(N):
        k2 = (k + 1) % N
        f += [(a, k2, k), (b, N + k, N + k2)]
    return v, f


def join(*meshes):
    v, f = [], []
    for mv, mf in meshes:
        n = len(v)
        v += mv
        f += [(a + n, b + n, c + n) for a, b, c in mf]
    return v, f


R = 32.0
PIECES = [   # (nom, filament, maillage a sa place dans la fusee entiere, 320 mm de haut)
    ("Body.stl", 3, lathe([(R, 60), (R, 235)])),
    ("Nose.stl", 1, lathe([(R, 235), (R * .93, 255), (R * .75, 280), (R * .45, 305), (2, 320)])),
    ("Window.stl", 2, (lambda vf: ([(x, -y, z) for x, y, z in vf[0]], [(a, c, b) for a, b, c in vf[1]]))(window(185, R))),   # devant
    ("Fins.stl", 1, join(*[fin(a, 30, 110, R - 2, R + 34) for a in (90, 210, 330)])),
    ("Engine.stl", 4, lathe([(R * .55, 0), (R * .7, 20), (R * .9, 45), (R, 62)])),
]


def mesh_model(oid, v, f):
    vx = "".join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % p for p in v)
    tx = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % t for t in f)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
            '<resources><object id="%s" type="model"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object></resources>'
            '<build/></model>' % (oid, vx, tx)).encode()


def rocket(path):
    import mange_3mf_any as m
    z = zipfile.ZipFile(sample("sample_pokeballs.3mf"))
    files = {n: z.read(n) for n in z.namelist() if not n.startswith("3D/") and n != m.MODEL_CFG and not n.endswith(".png")}
    cfg = json.loads(files["Metadata/project_settings.config"])
    cfg["filament_colour"] = ["#E53935", "#1E88E5", "#F4F4F4", "#26292E"]
    files["Metadata/project_settings.config"] = json.dumps(cfg, indent=4).encode()
    cols = m.compute_column_count(len(PIECES))
    objs, items, cfg_objs, plates = [], [], [], []
    for k, (name, ext, (v, f)) in enumerate(PIECES):
        sub, oid = str(k + 1), str(k + 10)
        lo = [min(p[i] for p in v) for i in range(3)]
        hi = [max(p[i] for p in v) for i in range(3)]
        c = [(lo[i] + hi[i]) / 2 for i in range(3)]
        files["3D/Objects/object_%s.model" % sub] = mesh_model(sub, [(x - c[0], y - c[1], zz - c[2]) for x, y, zz in v], f)
        ox, oy = m.plate_origin(k, cols, 270, 270)
        t = (1, 0, 0, 0, 1, 0, 0, 0, 1, ox + 135, oy + 135, (hi[2] - lo[2]) / 2)
        objs.append('<object id="%s" type="model"><components><component p:path="/3D/Objects/object_%s.model" objectid="%s" '
                    'transform="1 0 0 0 1 0 0 0 1 0 0 0"/></components></object>' % (oid, sub, sub))
        items.append('<item objectid="%s" transform="%s" printable="1"/>' % (oid, m.format_transform(t)))
        off = "".join('<metadata key="source_offset_%s" value="%g"/>' % (a, x) for a, x in zip("xyz", c))
        cfg_objs.append('<object id="%s"><metadata key="name" value="%s"/><metadata key="extruder" value="%d"/>'
                        '<part id="%s" subtype="normal_part"><metadata key="name" value="%s"/>'
                        '<metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>%s</part></object>' % (oid, name, ext, sub, name, off))
        plates.append('<plate><metadata key="plater_id" value="%d"/><metadata key="plater_name" value="%s"/>'
                      '<model_instance><metadata key="object_id" value="%s"/><metadata key="instance_id" value="0"/></model_instance></plate>'
                      % (k + 1, name[:-4], oid))
    files["3D/3dmodel.model"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06">'
        '<metadata name="Application">BambuStudio-02.03.01.51</metadata><metadata name="Title">Rocket</metadata>'
        '<resources>%s</resources><build>%s</build></model>' % ("".join(objs), "".join(items))).encode()
    files[m.MODEL_CFG] = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>%s%s</config>' % ("".join(cfg_objs), "".join(plates))).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zo:
        for n, d in files.items():
            zo.writestr(n, d)
    open(path, "wb").write(buf.getvalue())
    return path


def previews(posts, token, after=0):
    pv = {}
    for x in posts[after:]:
        if x.get("command") == "preview" and x.get("token") == token:
            pv.update(x.get("plates") or {})
    return pv


def prepare(lang):
    tmp = tempfile.mkdtemp()
    home = os.path.join(tmp, "home"); dl = os.path.join(home, "Downloads"); os.makedirs(dl)
    os.environ["HOME"] = home; os.environ["USERPROFILE"] = home
    orca, st, cur = fake_orca.install(os.path.join(tmp, "storage"), fake_template().config, dock=True)
    st["language"] = {"fr": "fr_FR", "en": "en_US"}.get(lang) or lang
    sys.modules.pop("mange_3mf_any", None)
    importlib.import_module("mange_3mf_any")
    tw = rocket(os.path.join(dl, "Rocket.3mf"))
    st["plugin"]().register_capabilities()
    tab = st["caps"][0]()
    html = tab.get_ui()
    w = st["page"]
    tab.on_message({"command": "init"}); w.wait("recent")
    tab.on_message({"command": "capture"}); state = w.wait("state", 2)
    tab.on_message({"command": "analyze", "path": tw, "template": "saved"})
    an = w.wait("analysis", 1)
    time.sleep(6)
    pv1 = previews(w.posts, an["token"])
    n0, p0 = len([x for x in w.posts if x.get("command") == "analysis"]), len(w.posts)
    ids = [o["id"] for g in an["pieces"] for o in g["objects"]]
    tab.on_message({"command": "replan", "token": an["token"], "template": "saved", "rebuild": {"kind": "manual", "objects": ids}})
    an2 = w.wait("analysis", n0 + 1)
    t0 = time.time()
    while not previews(w.posts, an["token"], p0) and time.time() - t0 < 60:
        time.sleep(.3)
    pv2 = previews(w.posts, an["token"], p0)
    errors = [x for x in w.posts if x["command"] == "error"]
    if errors or not an2.get("rebuilt") or not pv2:
        sys.exit("ECHEC : %s %s %s" % (errors, an2.get("rebuilt"), list(pv2)))
    data = os.path.join(tmp, "data"); os.makedirs(data)
    state["opened"] = None
    for name, obj in (("state.json", state), ("an.json", an), ("an2.json", an2), ("pv1.json", pv1), ("pv2.json", pv2)):
        json.dump(obj, open(os.path.join(data, name), "w"))
    open(os.path.join(tmp, "page.html"), "w", encoding="utf-8").write(html)
    return tmp, data


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(TESTS, "..", "docs", "captures")
    for lang in sys.argv[2:] or ["fr", "en"]:
        tmp, data = prepare(lang)
        d = out if lang == "fr" else os.path.join(out, lang)
        subprocess.run(["node", os.path.join(UI, "render_0170_captures.js"), os.path.join(tmp, "page.html"), data, d], check=True, cwd=UI)
        print("captures 0.17.0 (%s) : %s" % (lang, d))
