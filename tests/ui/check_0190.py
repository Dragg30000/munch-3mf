"""Verifie dans Chrome le resultat de la 0.19.0 (onglet et panneau de Preparer) : projet envoye a Orca, ouvert, refuse ;
plusieurs fichiers ; autre systeme que Windows. Rien ne deborde, dans chaque langue.
Usage : python tests/ui/check_0190.py [dossier_captures] [langues...]   (Node, playwright-core installe ici, Chrome)."""
import os, subprocess, sys, tempfile
UI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, UI)
from check_0160 import prepare

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
    tmp, data = prepare("fr")
    sys.exit(subprocess.call(["node", os.path.join(UI, "render_0190.js"), os.path.join(tmp, "page.html"),
                              os.path.join(tmp, "panel.html"), data, out] + sys.argv[2:], cwd=UI))
