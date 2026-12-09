"""Munch-3MF 0.14.0 dans Chrome : refonte (polices, pastille, barre) et « Proposer une evolution ».
Usage : python tests/ui/check_0140.py [dossier captures] [langues...]  (fr en de ja ru par defaut)"""
import os, subprocess, sys, tempfile
UI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(UI)); sys.path.insert(0, os.path.dirname(os.path.dirname(UI)))
import mange_3mf_any as m
out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
langs = sys.argv[2:] or ["fr", "en", "de", "ja", "ru"]
d = tempfile.mkdtemp()
for l in langs:
    open(os.path.join(d, "page_%s.html" % l), "w", encoding="utf-8").write(m.page_html(l))
    open(os.path.join(d, "panel_%s.html" % l), "w", encoding="utf-8").write(m.panel_html(l))
sys.exit(subprocess.run(["node", os.path.join(UI, "render_0140.js"), d, out] + langs, cwd=UI).returncode)
