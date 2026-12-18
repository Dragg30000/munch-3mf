"""3MF de test pour la 0.17.0 : deux morceaux en L d'une piece coupee (tests/test_0170.py, tests/ui/check_0170.py)."""
import io, math, zipfile
from common import sample
import mange_3mf_any as m


def box(x0, y0, z0, x1, y1, z1):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5)]
    return v, f


def mesh_model(oid, boxes):
    vs, ts = [], []
    for b in boxes:
        v, f = box(*b)
        n = len(vs)
        vs += v
        ts += [(a + n, b_ + n, c + n) for a, b_, c in f]
    vx = "".join('<vertex x="%g" y="%g" z="%g"/>' % p for p in vs)
    tx = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % t for t in ts)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
            '<resources><object id="%s" type="model"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object></resources>'
            '<build/></model>' % (oid, vx, tx)).encode()


def T(rz=0.0, flip=False, t=(0, 0, 0)):
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    rot = (c, s, 0, -s, c, 0, 0, 0, 1, 0, 0, 0)
    if flip:   # 180 degres autour de X
        rot = m.mat_mul(rot, (1, 0, 0, 0, -1, 0, 0, 0, -1, 0, 0, 0))
    return rot[:9] + tuple(t)


L_LOW = [(0, 0, 0, 20, 6, 10), (0, 6, 0, 6, 14, 10)]       # morceau du bas, face de coupe en haut (z = 10)
L_HIGH = [(0, 0, 10, 20, 6, 25), (0, 6, 10, 6, 14, 25)]    # morceau du haut, face de coupe en bas


def split_project(path, with_assembly=True, high=None, offsets=False):
    z = zipfile.ZipFile(sample("sample_pokeballs.3mf"))
    files = {n: z.read(n) for n in z.namelist() if not n.startswith("3D/") and n not in (m.MODEL_CFG,) and not n.endswith(".png")}
    def centered(boxes):
        lo = [min(b[i] for b in boxes) for i in range(3)]
        hi = [max(b[i + 3] for b in boxes) for i in range(3)]
        c = [(lo[i] + hi[i]) / 2 for i in range(3)]
        return [tuple(b[i] - c[i % 3] for i in range(6)) for b in boxes], c
    low, high_ = L_LOW, high or L_HIGH
    src_off = {}
    if offsets:      # comme Bambu Studio : maillages recentres a l'import, position d'origine gardee a part
        low, src_off["1"] = centered(low)
        high_, src_off["2"] = centered(high_)
    files["3D/Objects/object_1.model"] = mesh_model("1", low)
    files["3D/Objects/object_2.model"] = mesh_model("2", high_)
    t_a = T(t=(60, 60, 0))
    t_b = T(rz=37, flip=True, t=(150, 140, 25))          # retourne (face de coupe sur la plaque) et tourne
    asm_a, asm_b = T(t=(100, 100, 0)), T(t=(100, 100, 0))
    items, objs = [], []
    for oid, sub, t in (("3", "1", t_a), ("4", "2", t_b)):
        objs.append('<object id="%s" type="model"><components><component p:path="/3D/Objects/object_%s.model" objectid="%s" '
                    'transform="1 0 0 0 1 0 0 0 1 0 0 0"/></components></object>' % (oid, sub, sub))
        items.append('<item objectid="%s" transform="%s" printable="1"/>' % (oid, m.format_transform(t)))
    files["3D/3dmodel.model"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06">'
        '<metadata name="Application">BambuStudio-02.03.01.51</metadata><resources>%s</resources><build>%s</build></model>'
        % ("".join(objs), "".join(items))).encode()
    def off_md(sub):
        if sub not in src_off:
            return ""
        return "".join('<metadata key="source_offset_%s" value="%g"/>' % (a, v) for a, v in zip("xyz", src_off[sub]))
    asm = ""
    if with_assembly:
        asm = ('<assemble><assemble_item object_id="3" instance_id="0" transform="%s" offset="0 0 0"/>'
               '<assemble_item object_id="4" instance_id="0" transform="%s" offset="0 0 0"/></assemble>'
               % (m.format_transform(asm_a), m.format_transform(asm_b)))
    files[m.MODEL_CFG] = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>'
        '<object id="3"><metadata key="name" value="Bas"/><metadata key="extruder" value="1"/>'
        '<part id="1" subtype="normal_part"><metadata key="name" value="Bas"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>%s</part></object>'
        '<object id="4"><metadata key="name" value="Haut"/><metadata key="extruder" value="2"/>'
        '<part id="2" subtype="normal_part"><metadata key="name" value="Haut"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>%s</part></object>'
        '<plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value=""/>'
        '<model_instance><metadata key="object_id" value="3"/><metadata key="instance_id" value="0"/></model_instance>'
        '<model_instance><metadata key="object_id" value="4"/><metadata key="instance_id" value="0"/></model_instance></plate>'
        '%s</config>' % (off_md("1"), off_md("2"), asm)).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zo:
        for n, d in files.items():
            zo.writestr(n, d)
    open(path, "wb").write(buf.getvalue())
    return path


