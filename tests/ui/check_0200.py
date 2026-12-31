"""Verifie dans Chrome la conversion toute seule de la 0.20.0 : lancee apres 2 s, arretee par un clic, attente s'il y a un choix,
case des Reglages. Usage : python tests/ui/check_0200.py [dossier_captures]   (Node, playwright-core installe ici, Chrome)."""
import os, subprocess, sys, tempfile
UI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, UI)
from check_0160 import prepare

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
    tmp, data = prepare("fr")
    sys.exit(subprocess.call(["node", os.path.join(UI, "render_0200.js"), os.path.join(tmp, "page.html"), data, out], cwd=UI))
