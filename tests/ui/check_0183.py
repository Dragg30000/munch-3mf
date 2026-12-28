"""Verifie dans Chrome la fenetre des nouveautes de la 0.18.3 (onglet et panneau de Preparer) : encadre de l'extension
« Envoyer a Munch » en tete, etapes, deux boutons, les autres nouveautes dessous, rien qui deborde, dans chaque langue.
Usage : python tests/ui/check_0183.py [dossier_captures] [langues...]   (Node, playwright-core installe ici, Chrome)."""
import json, os, subprocess, sys, tempfile
UI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, UI)
from check_0160 import prepare

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
    tmp, data = prepare("en")
    sys.exit(subprocess.call(["node", os.path.join(UI, "render_0183.js"), os.path.join(tmp, "page.html"),
                              os.path.join(tmp, "panel.html"), data, out] + sys.argv[2:], cwd=UI))
