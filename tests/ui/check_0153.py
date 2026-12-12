"""0.15.3 (issue #4) dans Chrome : Orca en theme clair (ses couleurs et ses styles injectes dans la page du plugin),
onglet et panneau : tout texte reste lisible et la page est la meme qu'avec Orca en theme sombre.
Usage : python tests/ui/check_0153.py [dossier_captures] [langues...]"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageChops
UI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, UI)
from check_081 import prepare

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="mange3mf_0153_")
    for lang in sys.argv[2:] or ["de", "en"]:
        cx = prepare(lang)
        subprocess.run(["node", os.path.join(UI, "render_0153.js"), os.path.join(cx["tmp"], "page.html"),
                        os.path.join(cx["tmp"], "panel.html"), cx["data"], os.path.join(out, lang)], check=True, cwd=UI)
        d = os.path.join(out, lang)
        for n in ("onglet_accueil", "onglet_analyse", "onglet_evolution", "panneau_accueil", "panneau_analyse"):
            a = Image.open(os.path.join(d, n + "_light.png")).convert("L")
            b = Image.open(os.path.join(d, n + "_dark.png")).convert("L")
            if a.size != b.size:
                sys.exit("ECHEC : %s : taille différente en clair et en sombre" % n)
            hist = ImageChops.difference(a, b).histogram()
            off = sum(hist[24:]) / float(a.size[0] * a.size[1])
            if off > 0.0005:
                sys.exit("ECHEC : %s change avec le thème d'Orca (%.2f %% des pixels)" % (n, off * 100))
        print("0.15.3 (%s) : thème clair d'Orca OK, captures dans %s" % (lang, os.path.join(out, lang)))
