"""0.15.0 (issue #2) dans Chrome : numero du filament au choix (onglet et panneau), puis les plans envoyes par la page
convertis pour de vrai : la couleur choisie est bien au numero voulu (couleur du filament et peinture).
Usage : python tests/ui/check_0150.py [dossier_captures] [langues...]"""
import json, os, subprocess, sys, tempfile, zipfile
UI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, UI)
from check_081 import prepare, converted

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="mange3mf_0150_")
    for lang in sys.argv[2:] or ["fr", "en"]:
        cx = prepare(lang)
        tmp, data = cx["tmp"], cx["data"]
        subprocess.run(["node", os.path.join(UI, "render_0150.js"), os.path.join(tmp, "page.html"), os.path.join(tmp, "panel.html"),
                        data, os.path.join(out, lang)], check=True, cwd=UI)
        sent = json.load(open(os.path.join(data, "sent.json")))
        an = json.load(open(os.path.join(data, "analysis.json")))
        cols = [s["color"] for s in an["files"][0]["slots"]]
        pink = cols.index("#FF2DD4")
        f, pc = converted(cx, "tab", sent["tab"])
        fc = [c[:7].upper() for c in pc["filament_colour"]]
        if fc[0] != "#FF2DD4" or len(fc) != 10 or fc[9] != cols[1].upper():
            sys.exit("ECHEC : onglet converti : %s" % fc)
        f, pc = converted(cx, "panel", sent["panel"])
        fc = [c[:7].upper() for c in pc["filament_colour"]]
        if fc[1] != "#FF2DD4" or fc[pink] != cols[1].upper():
            sys.exit("ECHEC : panneau converti : %s" % fc)
        if any(x["command"] == "error" for x in cx["w"].posts + cx["p"].posts):
            sys.exit("ECHEC : erreur du plugin")
        print("0.15.0 (%s) : numéro du filament OK, captures dans %s" % (lang, os.path.join(out, lang)))
