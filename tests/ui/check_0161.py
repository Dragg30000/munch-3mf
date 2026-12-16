"""0.16.1 : vignette « sans lumiere » prise d'un autre point de vue que la vignette eclairee (Bambu Studio fait parfois
une vue de dessus) : avant, seules les zones qui se recouvraient etaient repeintes. Verifie dans Chrome que tout le
modele est repeint quand les silhouettes ne collent pas, et que le cas normal (memes silhouettes) ne change pas.
Usage : python tests/ui/check_0161.py   (Node, playwright-core installe ici, Chrome, Pillow)."""
import base64, io, json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import mange_3mf_any as m

ORANGE = (244, 169, 37)


def png(draw):
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw(ImageDraw.Draw(im))
    b = io.BytesIO()
    im.save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def lit(d):   # un modele ombre de gauche a droite
    for x in range(40, 200):
        v = 0.45 + 0.55 * (x - 40) / 160
        d.line([(x, 60), (x, 200)], fill=tuple(int(c * v) for c in ORANGE) + (255,))


same = png(lambda d: d.rectangle([40, 60, 199, 200], fill=ORANGE + (255,)))
other = png(lambda d: d.ellipse([120, 10, 250, 120], fill=ORANGE + (255,)))   # vue de dessus : ailleurs
js = m._page_part("/* ---- apercu des couleurs (0.9.0) : debut", "/* ---- apercu des couleurs : fin ---- */", True)
page = """<html><body><script>%s
function ld(u){return new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=u})}
async function run(lu,fu){const L=await ld(lu),F=await ld(fu);const w=L.naturalWidth,h=L.naturalHeight;
 const D=pvPrep(pvPix(L,w,h),pvPix(F,w,h),[{f:1,c:[244,169,37]}],null);const im=await ld(pvPaint(D,{1:[20,20,130]}));
 const c=document.createElement("canvas");c.width=im.width;c.height=im.height;const x=c.getContext("2d");x.drawImage(im,0,0);
 const p=x.getImageData(0,0,c.width,c.height).data;let or=0,bl=0;for(let i=0;i<p.length;i+=4){if(p[i+3]<200)continue;if(p[i]>p[i+2]+40)or++;else if(p[i+2]>p[i]+20)bl++}return{or,bl}}
(async()=>{window.res={same:await run(%s,%s),other:await run(%s,%s)}})()</script></body></html>""" % (
    js, json.dumps(png(lit)), json.dumps(same), json.dumps(png(lit)), json.dumps(other))
tmp = tempfile.mkdtemp(prefix="munch_0161_")
open(os.path.join(tmp, "t.html"), "w", encoding="utf-8").write(page)
node = """const { chromium } = require('playwright-core');
(async()=>{const b=await chromium.launch({executablePath:process.argv[3]||'/usr/bin/google-chrome',args:['--no-sandbox']});const p=await b.newPage();
const err=[];p.on('pageerror',e=>err.push(String(e)));await p.goto('file://'+process.argv[2]);await p.waitForFunction(()=>window.res,null,{timeout:30000});
console.log(JSON.stringify({res:await p.evaluate(()=>window.res),err}));await b.close()})();"""
open(os.path.join(HERE, "_0161.js"), "w").write(node)
try:
    out = subprocess.run(["node", os.path.join(HERE, "_0161.js"), os.path.join(tmp, "t.html")] + sys.argv[1:2],
                         cwd=HERE, capture_output=True, text=True)
    if out.returncode:
        print(out.stderr[:800]); sys.exit(1)
    out = out.stdout
finally:
    os.remove(os.path.join(HERE, "_0161.js"))
r = json.loads(out)
fails = []
if r["err"]:
    fails.append("erreurs JavaScript : %s" % r["err"])
for k in ("same", "other"):
    if r["res"][k]["or"] > 0 or r["res"][k]["bl"] < 20000:
        fails.append("%s : tout le modele doit etre repeint : %s" % (k, r["res"][k]))
if fails:
    print("ECHEC :", "; ".join(fails))
    sys.exit(1)
print("0.16.1 : apercu repeint en entier, vignette sans lumiere d'un autre point de vue ou non : OK (%s)" % r["res"])
