"""Lance tous les tests de Munch-3MF : python tests/run_all.py  (Python 3.12 ou plus, sans OrcaSlicer)."""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = [
    ("test_core.py", "peinture, lecture d'un vrai 3MF MakerWorld, conversion simple"),
    ("test_multi.py", "7 couleurs sur 6 plaques : un fichier, 7 filaments, rien de fusionné"),
    ("test_template.py", "réglages Orca 2.5.1 : variantes de buse, purge, profils de base"),
    ("test_variants.py", "Snapmaker Orca, plateau plus grand, 3MF sans réglages, fichiers refusés, profil changé"),
    ("test_origin.py", "origine des fichiers : projets d'OrcaSlicer 2.5.1, Bambu Studio, Snapmaker Orca"),
    ("test_presets.py", "préréglages d'Orca, couleur choisie, dossier des fichiers convertis"),
    ("test_bundles.py", "lots de préréglages compatibles sans doublons, identifiants dans le 3MF"),
    ("test_lang.py", "langues : textes en 23 langues, page de l'onglet, retraduction"),
    ("test_plugin.py", "plugin dans un faux OrcaSlicer : onglet, messages, écriture, notifications, langue"),
    ("test_panel.py", "la U1 dans le panneau de Préparer : Miam, glisser, conversion, même travail que l'onglet"),
    ("test_formats.py", "projets PrusaSlicer (Printables), 3MF bruts en couleurs (CAO)"),
    ("test_text.py", "projets avec un texte modifiable (Orca, PrusaSlicer) : couleurs des pièces gardées, texte toujours modifiable"),
    ("test_choices.py", "mémoire des choix, préréglages système d'Orca, supports de l'auteur"),
    ("test_printers.py", "toutes les imprimantes (vrais profils d'Orca) : familles, emplacements, purge, réglages par imprimante"),
    ("test_merge.py", "fusion de couleurs : deux couleurs du modèle sur un filament, conversion, alertes, choix gardés"),
    ("test_preview.py", "aperçu des couleurs : vignettes de chaque plaque envoyées à la page, limites, PrusaSlicer"),
    ("test_picker.py", "sélecteur de couleur d'Orca : couleurs complètes (dégradé, transparence), textes d'Orca, page, conversion"),
    ("test_mix.py", "mélange de filaments : calcul d'Orca, plan, réglages écrits, règles d'Orca, refus, onglet et panneau"),
    ("test_edit.py", "réglages modifiés dans la fenêtre : buse, filament et couleur des têtes, profil d'impression, plaque"),
    ("test_0154.py", "0.15.4 : profils choisis gardes a l'ouverture dans Orca (ecarts a leur parent notes : filament, traitement, auteur)"),
    ("test_0152.py", "0.15.2 : mots de Bambu Studio traduits pour OrcaSlicer (coque verticale, supports organiques, motifs), sans equivalent : le tien"),
    ("test_0150.py", "0.15.0 : un prereglage de filament garde tous ses reglages (parent, grand-parent) dans le projet (issue #3)"),
    ("test_0141.py", "0.14.1 : « à côté du 3MF d'origine » : fichier glissé ou dossier refusé par Orca → Téléchargements, et c'est dit (issue #1)"),
    ("test_0140.py", "0.14.0 : « Proposer une évolution » (lien GitHub) et conversion de bout en bout sur toutes les imprimantes connues"),
    ("test_0170.py", "0.17.0 : reconstruire une piece coupee (vue d'assemblage, a la main par les faces de coupe)"),
    ("test_0180.py", "0.18.0 : 3MF envoye par le navigateur (Telechargements/Munch) analyse tout seul dans l'onglet qui passe devant, liste de sechage d'Orca 2.5.4+ retiree"),
    ("test_0190.py", "0.19.0 : projet converti ouvert tout seul dans Orca (faux Windows), secours, plusieurs Orca, plusieurs fichiers"),
    ("test_0200.py", "0.20.0 : 3MF envoyé depuis MakerWorld converti et ouvert tout seul, réglage, attentes"),
    ("test_0210.py", "0.21.0 : « + » et « - » à côté de « Filament », selon l'imprimante"),
    ("test_0211.py", "0.21.1 : plus de 6 bobines : toutes proposées, couleurs sur les bonnes, sans attente (ticket 12)"),
    ("test_0160.py", "0.16.0 : pauses pour changer de bobine (U1 sans multiACE, couleurs par hauteur), multiACE reconnu, plugins installes"),
    ("test_author.py", "réglages de l'auteur : Qualité, Solidité, Vitesse gardées au choix, vitesses plafonnées, PrusaSlicer"),
]

SAMPLES = os.path.join(HERE, "samples")
missing = [n for n in ("sample_dragon.3mf", "sample_pokeballs.3mf") if not os.path.isfile(os.path.join(SAMPLES, n))]
if missing:
    print("Il manque les 3MF d'exemple %s dans tests/samples (ils ne sont pas publiés, pour des raisons de licence)." % ", ".join(missing))
    print("Voir tests/samples/PROVENANCE.md pour les récupérer, puis relance les tests.")
    sys.exit(2)

total_ok = total_fail = 0
failed = []
for name, what in TESTS:
    t0 = time.time()
    p = subprocess.run([sys.executable, os.path.join(HERE, name)], capture_output=True, text=True, cwd=HERE)
    out = p.stdout + p.stderr
    n_ok = sum(1 for l in out.splitlines() if l.startswith("  ok  "))
    n_fail = sum(1 for l in out.splitlines() if l.startswith("  FAIL"))
    total_ok += n_ok
    total_fail += n_fail
    status = "OK " if p.returncode == 0 else "ECHEC"
    print("%s  %-17s %4d verifications  %5.1fs  (%s)" % (status, name, n_ok + n_fail, time.time() - t0, what))
    if p.returncode != 0:
        failed.append(name)
        print("\n".join("      " + l for l in out.splitlines() if l.startswith("  FAIL") or "Error" in l or "Traceback" in l))
print("\n%d verifications reussies, %d en echec." % (total_ok, total_fail))
sys.exit(1 if failed else 0)
