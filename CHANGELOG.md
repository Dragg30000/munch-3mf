# Historique des versions — Munch-3MF (anciennement Mange-3MF)

## 0.21.1 — 01/01/2027

- **Toutes tes bobines sont montrées** (ticket 12) : le dessin de l'imprimante s'arrêtait à 6 bobines et résumait les autres (« filaments 6 à 8 »), alors que la conversion les utilisait toutes. Elles s'affichent maintenant une par une, par rangées de 5 au plus : 8 bobines en 4 + 4. Pareil pour les têtes (Prusa INDX 8T) et pour les bobines de la U1 au-delà de 4 (multiACE).
- **Corrigé** : avec 10 bobines et autant de couleurs, le placement des couleurs prenait plusieurs secondes, et bien plus au-delà. Il est immédiat, et toujours le meilleur.
- Tests : `test_0211.py` (nouveau), `tests/ui/check_070.py` complété.

## 0.21.0 — 31/12/2026

- **Une bobine de plus dans Préparer (Windows)** : les boutons « + » et « − » d'Orca reviennent à côté de « Filament » pour les imprimantes à plusieurs têtes, comme la U1. Orca les cache pour ces imprimantes ; Munch-3MF les remontre, et c'est Orca qui ajoute ou retire le filament.
  - « − » n'apparaît qu'au-dessus du nombre de têtes. Au-delà de 4 filaments, la U1 a besoin de multiACE.
  - Rien ne change pour les imprimantes où Orca montre déjà ses boutons (Bambu Lab, une seule buse).
  - Case dans les Réglages, cochée d'office, visible seulement pour les imprimantes concernées.
  - Une notification d'Orca l'annonce une fois, la première fois que les boutons apparaissent (nouvelle installation ou mise à jour).
- **Fenêtre des nouveautés** : l'encadré de l'extension, avec son bouton « Télécharger l'extension », reste affiché à chaque nouvelle version, sous les nouveautés.
- Textes dans les 23 langues. Tests : `test_0210.py` (nouveau), `tests/ui/check_0200.py` complété.

## 0.20.0 — 31/12/2026

- **De MakerWorld à Orca en un clic (Windows)** : un 3MF envoyé par l'extension « Envoyer à Munch » (ou déposé dans `Téléchargements/Munch/Envoi`) est analysé, converti et ouvert dans Orca tout seul.
  - Les couleurs s'affichent 2 secondes avant la conversion : un clic, une touche ou la molette l'arrête, pour choisir soi-même.
  - Munch-3MF attend quand il y a un choix à faire : pas de réglages mémorisés, un fichier par plaque, plus de couleurs que l'imprimante n'en tient (sauf avec multiACE), ou une couleur dans une autre matière que son profil. Une notification le dit.
  - Case dans les Réglages : « Convertir et ouvrir tout seul les 3MF envoyés depuis MakerWorld », cochée d'office.
- **Extension 0.4.2** : « U1 » manquait dans le menu de MakerWorld pour les modèles trop grands pour l'A1 mini.
- Textes dans les 23 langues. Tests : `test_0200.py` et `tests/ui/check_0200.py` (nouveaux).

## 0.19.0 — 31/12/2026

- **Le projet converti s'ouvre tout seul dans Orca (Windows).** L'API des plugins n'a rien pour ouvrir un projet, mais Orca sait recevoir un fichier d'un autre Orca (`WM_COPYDATA`, `InstanceCheck.cpp`), même avec « une seule instance » décochée. Munch-3MF envoie ce message à la fenêtre de l'Orca où il tourne : les autres Orca ouverts ne bougent pas.
  - S'il y a déjà quelque chose sur le plateau, Orca demande quoi faire : choisir **« Ouvrir en tant que projet »** (Orca coche l'autre choix d'office). Munch-3MF le rappelle. Un projet pas enregistré : Orca pose sa question habituelle, rien n'est perdu.
  - **Secours** : le chemin à copier et les 3 gestes restent là, avec un bouton « Ouvrir dans Orca » pour recommencer. Si Orca ne répond pas, Munch-3MF le dit.
  - Un fichier par plaque : rien ne s'ouvre tout seul, chaque fichier a son bouton.
  - macOS et Linux : comme avant (3 gestes).
- Un projet que Munch-3MF vient d'écrire n'est plus jamais proposé à manger, même converti pour une autre imprimante que celle choisie.
- Textes dans les 23 langues, nouveauté affichée au premier lancement.
- Tests : `test_0190.py` et `tests/ui/check_0190.py` (nouveaux). Essayé dans le vrai OrcaSlicer 2.5.5 pour Windows, sous Wine.

## 0.18.3 — 28/12/2026

- **L'extension « Envoyer à Munch » est montrée après la mise à jour** : la fenêtre des nouveautés s'ouvre sur un encadré avec ce qu'elle fait, l'installation dans Chrome en trois étapes, et deux boutons (télécharger, aide à l'installation). Une seule fois, dans l'onglet ou dans le panneau de Préparer. Textes dans les 23 langues.
- **Corrigé** : dans le panneau de Préparer, la fenêtre des nouveautés montrait des noms internes (« news_0182_a ») à la place des textes, depuis la 0.16.0.
- `browser-extension/Send_to_Munch.zip` : le même zip sous un nom sans version, pour que le bouton du plugin reste bon.
- Tests : `test_0180.py` et `test_0160.py` complétés, `tests/ui/check_0183.py` (nouveau : la fenêtre dans Chrome, onglet et panneau, 23 langues).

## 0.18.2 — 28/12/2026

- **Un 3MF déposé dans `Téléchargements/Munch/Envoi` est analysé tout seul** (dossier à créer la première fois). Munch-3MF le range dans `Téléchargements/Munch`, montre son onglet et lance l'analyse, sans ouvrir le projet dans Orca. Si Orca était fermé, le fichier est pris au démarrage (s'il a moins de 15 minutes). Pendant une analyse ou une conversion, il attend la fin. Ces fichiers sont aussi dans la liste des 3MF récents.
  - **L'onglet passe devant (Windows)** : Orca ne donne aux plugins aucune fonction pour changer d'onglet, donc Munch-3MF fait le clic sur son propre bouton de la barre d'onglets, sans bouger la souris. Il ne clique pas si une fenêtre d'Orca attend une réponse. Bouton introuvable (barre trop étroite, onglet rangé dans le menu ▾), ou autre système que Windows : une notification demande d'ouvrir l'onglet.
  - **Plusieurs Orca ouverts** : un seul prend le fichier, le dernier utilisé (Windows). Les autres ne bougent pas.
  - Il sert aussi à l'extension de navigateur « Envoyer à Munch » (facultative, 0.4.1), qui ajoute un bouton aux pages de MakerWorld : voir [browser-extension](browser-extension/README.md). Ajoutée au dépôt juste après la sortie de la 0.18.2 ; le plugin ne change pas.
- **OrcaSlicer 2.5.4 et plus** : la liste `filament_dev_value_count` (séchage des filaments), que Munch-3MF recopiait avec l'ancien nombre de filaments, n'est plus dans le fichier converti. Orca la recalcule. Sans effet sur l'impression.
- La nouveauté de la 0.18.2 s'affiche au premier lancement. Textes dans les 23 langues.
- Tests : `test_0180.py` (nouveau), `test_template.py` et `test_0160.py` complétés. Pas de 0.18.0 ni de 0.18.1 publiées.

## 0.17.1 — 20/12/2026

- **Profils de filament d'un autre plugin (idée et code de Desterly, [PR #5](https://github.com/Dragg30000/munch-3mf/pull/5)).** Certains plugins (Spooler, gestion des bobines) installent leurs profils de filament en « lot » : Orca ne les compte pas comme les tiens, et Munch-3MF ne les proposait pas. Les Réglages ont maintenant une section « Lots de préréglages de filament », une case par lot installé (cachée s'il n'y en a pas). Les profils d'un lot coché sont proposés pour chaque couleur, seulement s'ils vont avec l'imprimante cible (imprimante, son parent ou sa condition de compatibilité), un seul par nom, et le 3MF converti garde l'identifiant de la bobine (`filament_id`, lu dans le fichier du profil si Orca ne le donne pas). Cocher ou décocher un lot refait l'analyse en cours en gardant tes choix.
- **Sans lot coché, rien ne change** : la liste des identifiants de filament du fichier converti n'est refaite comme avant que si elle a la bonne longueur ; elle n'est complétée dans les autres cas que lorsqu'un profil d'un lot coché est choisi.
- Les nouveautés de la 0.17.1 s'affichent au premier lancement, avec le nom de Desterly.
- Tests : `test_bundles.py` (nouveau, de Desterly, complété : rien de changé sans lot coché), `test_0160.py` (nouveautés de la 0.17.1). Textes dans les 23 langues.

## 0.17.0 — 18/12/2026

- **Reconstruire une pièce coupée.** Une pièce coupée en morceaux (souvent une couleur par morceau, pour l'imprimer en plusieurs fois) redevient un seul objet à plusieurs pièces : chaque morceau à sa place, avec sa couleur, à imprimer d'un bloc sur un changeur d'outils.
  - **Par la vue d'assemblage** : quand le 3MF (Bambu Studio, Orca) montre dans sa vue « Assemblage » des morceaux d'une même plaque qui se touchent mais sont posés autrement sur la plaque, « Avant de convertir » le propose : un clic sur « Reconstruire ».
  - **À la main, sur toutes les plaques** : « Une pièce coupée en morceaux ? Reconstruire… ». La fenêtre montre les morceaux de toutes les plaques (une figurine exportée en plusieurs STL a souvent un morceau par plaque), avec « Tout cocher / Tout décocher ». Le premier coché reste en place. Quand le 3MF garde la position d'origine de chaque morceau (Bambu Studio et Orca la gardent à l'import d'un STL) et que les morceaux se touchent, ils y sont remis exactement ; sinon Munch-3MF les emboîte par leurs faces de coupe (en dessous de 80 % de ressemblance, il refuse et le dit).
  - La pièce est posée sur la plaque à la place du premier morceau, et **l'aperçu est redessiné, même pour un très gros modèle** (jusqu'à 6 millions de triangles), pour pouvoir la colorier. « Défaire » annule la dernière étape.
  - **Trop grande pour l'imprimante ?** Munch-3MF le dit (taille de la pièce et de l'imprimante) et propose « Réduire à … % » : la pièce est réduite pour tenir, avec un peu de marge, toujours posée sur la plaque.
  - **Une barre qui avance** pendant la reconstruction, avec le pourcentage.
  - **Une petite fête** quand c'est fini : la U1 avale les morceaux aux couleurs du modèle, mâche, et rote des confettis : « Miam, tout recollé ! » (un clic la ferme ; immobile si les animations sont réduites dans le système).
- **Aperçus 3 fois plus rapides** sur les gros modèles : la lecture rapide des triangles n'était jamais utilisée (un comptage incluait la balise `<triangles>`).
- **Barre de progression pendant la conversion** : elle avance pendant l'écriture du fichier, avec le pourcentage (onglet et panneau).
- Les nouveautés de la 0.17.0 s'affichent au premier lancement.
- Tests : `test_0170.py` (nouveau), `tests/ui/check_0170.py` dans Chrome (onglet et panneau), captures `tests/ui/make_0170_captures.py` (une fusée en 5 morceaux faite par le test, pas un modèle d'auteur). 1257 vérifications.

## 0.16.2 — 16/12/2026

- **Le fichier converti garde son image** : avant, Munch-3MF retirait les vignettes de l'auteur (elles montrent ses couleurs) et le projet converti n'avait plus d'image (dans Munch-3MF, la plaque était redessinée en petit). Maintenant, « Convertir » envoie les vignettes repeintes avec tes couleurs (la plaque éclairée et la même sans lumière) et elles sont écrites dans le fichier converti (`Metadata/plate_N.png`, `plate_no_light_N.png`). Seulement les plaques dont l'aperçu est prêt.
- Tests : `tests/ui/check_0160.py` vérifie les vignettes envoyées et celles du fichier converti.

## 0.16.1 — 16/12/2026

- **Aperçu « Tes couleurs » repeint en entier** : certains 3MF de Bambu Studio ont une vignette « sans lumière » prise d'un autre point de vue que la vignette normale (vue de dessus contre vue de face). Munch-3MF les superposait : seules les zones qui se recouvraient changeaient de couleur (vu sur le Mystic Dragon V3, une couleur). Quand les deux silhouettes ne collent pas, la vignette sans lumière est maintenant ignorée et la couleur se lit sur l'ombrage.
- La fenêtre des nouveautés montre celles de toutes les versions pas encore vues (en passant de la 0.15.6 à la 0.16.1, celles de la 0.16.0).
- Tests : `tests/ui/check_0161.py` (nouveau, dans Chrome), `test_0160.py` complété.

## 0.16.0 — 16/12/2026

- **« Avec mes bobines » : le mélange automatique.** Quand le modèle a plus de couleurs que ton imprimante n'a de têtes, « Avant de convertir » le propose. Chaque tête reprend la bobine de tes réglages ; une couleur du modèle qui ressemble assez à une bobine va sur sa tête (deux couleurs sur la même bobine sont fusionnées) ; les autres deviennent des filaments mélangés d'OrcaSlicer 2.5, faits de tes bobines (le mélange le plus proche, 2 ou 3 filaments de la même matière). Chaque mélange dit sa ressemblance (bonne, moyenne, loin) ; un mélange « loin » est signalé une fois, avec le conseil de fusionner ou de mettre une bobine plus proche. « Défaire » remet le plan d'avant.
- **Recalculé quand une couleur change** : une bobine ou une couleur visée change, et les mélanges automatiques sont refaits. Un mélange retouché à la main (« modifier ») devient manuel et n'est plus touché ; « recalculer » le remet en automatique. Même chose dans l'onglet et dans le panneau de Préparer.
- **Pauses pour changer de bobine** (option, U1 ou autre changeur d'outils **sans multiACE**) : seulement quand les couleurs en trop ne servent qu'aux changements de couleur par hauteur. Elles passent sur tes têtes (le projet garde autant de filaments que de têtes) et une pause est ajoutée une couche avant chaque changement de bobine, avec le message « T1 : vert #2E7D32 ». L'option n'apparaît pas dans les autres cas (modèle peint, multiACE, assez de têtes). Idée reprise du convertisseur d'uncl3vikt0r (domaine public).
- **multiACE Bridge proposé**, une seule fois, après une conversion : si tes réglages de la U1 montrent multiACE (plus de filaments que de têtes, ou des commandes multiACE dans les G-codes de l'imprimante) et que ni multiACE+ (le plugin de decay71) ni multiACE Bridge ne sont installés. Bouton « Voir multiACE Bridge » (la page GitHub) et « Fermer ». Munch-3MF ne lit que les en-têtes des plugins installés dans le dossier d'Orca, rien sur le réseau.
- **Les nouveautés au premier lancement** : la première fois qu'une nouvelle version s'ouvre (onglet ou panneau), une fenêtre en fait le résumé ; « J'ai compris » (ou ✕, Échap) et elle ne revient plus. Rien à la toute première installation.
- Tests : `test_0160.py` (nouveau : multiACE reconnu, plugins lus, pauses, nouveautés), `tests/ui/check_0160.py` dans Chrome (onglet et panneau). Textes dans les 23 langues.

## 0.15.6 — 14/12/2026

- **« G-codes modifiés » encore affiché avec un profil sans parent** (exemple : « PolyTerra PLA @Snapmaker U1 », profil Snapmaker) : sans parent, la 0.15.5 n'avait rien à comparer et notait tous ses réglages comme écarts, G-codes compris. Orca n'a rien à remettre à un tel profil : Munch-3MF n'y note plus rien.
- Test : `test_0154.py` (profil sans parent : aucun écart noté).

## 0.15.5 — 13/12/2026

- **Plus de fenêtre « G-codes modifiés » à l'ouverture** (filament_start_gcode, filament_end_gcode) avec la 0.15.4. Orca donne parfois au plugin tous les réglages d'un profil, pas seulement ses écarts ; la 0.15.4 les notait tous comme écarts, G-codes compris, et Orca prévient dès qu'un G-code est noté. Munch-3MF ne note plus que les réglages qui diffèrent vraiment du parent du profil. Un G-code que tu as vraiment changé reste noté (et Orca prévient, comme pour ses propres projets).
- Test : `test_0154.py` (réglages égaux au parent pas notés, G-code modifié noté).

## 0.15.4 — 13/12/2026

- **Tes profils restent tes profils à l'ouverture dans Orca.** Un fichier converti s'ouvrait avec le filament 1 marqué modifié (« * Anycubic PLA ») et les autres en copies « Anycubic PLA(nom du projet) », avec les réglages du profil parent (« Snapmaker PLA SnapSpeed @U1 » : autre fabricant, autres températures, autre débit, Pressure Advance coupé…) au lieu des tiens. Cause : à l'ouverture d'un projet, Orca remet la valeur du parent à tout réglage d'un profil qui n'est pas dans sa liste d'écarts (`different_settings_to_system`). Munch-3MF laissait cette liste vide pour un profil choisi, croyant qu'Orca garderait alors les valeurs du projet. Il y note maintenant les réglages propres au profil : filament choisi (ou celui d'une case de tes réglages, relu dans Orca), traitement choisi dans la fenêtre des réglages, et réglages de l'auteur et supports gardés (avant, Orca pouvait aussi les remettre à ceux de ton traitement de base). C'est aussi, très probablement, la vraie cause de l'issue #3 (réglages du profil de filament qui ne passaient pas tous).
- Tests : `test_0154.py` (nouveau) ouvre le projet converti comme Orca l'ouvre et retrouve le profil choisi ; `test_presets.py` et `test_edit.py` mis à jour (ils vérifiaient la liste vide).

## 0.15.3 — 12/12/2026

- **Lisible avec OrcaSlicer en thème clair** (issue #4, user515 : avec Orca en clair, la plupart des textes de Munch-3MF étaient illisibles). Orca met dans la page d'un plugin ses couleurs de thème et ses propres styles pour le texte, les titres, les boutons, les champs et les tableaux ; en thème clair, ils donnaient du texte foncé sur les cartes sombres de Munch-3MF (et, en sombre aussi, des boutons et des cases à cocher qui n'étaient pas ceux de Munch-3MF). Munch-3MF garde maintenant ses couleurs et coupe ces styles : l'onglet et le panneau sont les mêmes quel que soit le thème d'Orca. Le sélecteur de couleur d'Orca suit toujours le thème d'Orca. Un vrai thème clair pour Munch-3MF viendra plus tard.
- Test dans Chrome : `check_0153.py` (nouveau) injecte les styles d'Orca comme Orca, en clair puis en sombre : chaque texte de l'onglet (accueil, analyse, « Proposer une évolution ») et du panneau garde un contraste lisible, et la page est la même dans les deux thèmes.

## 0.15.2 — 12/12/2026

- **Plus de message « La configuration peut être générée par une version plus récente d'Orca Slicer »** à l'ouverture d'un fichier converti depuis Bambu Studio. Quelques réglages de Bambu Studio s'écrivent avec des mots qu'OrcaSlicer 2.5 ne connaît pas ; Orca mettait alors sa valeur par défaut, parfois le contraire de celle de l'auteur. Munch-3MF les traduit maintenant, dans les réglages de l'auteur gardés, ses supports et les réglages de chaque objet ou pièce :
  - « Assurer l'épaisseur de la coque verticale » : Activé → Tous, Partiel → Modéré, Désactivé → Aucun (Orca mettait « Tous » à chaque fois) ;
  - style de support « Arbre organique » → Organique (Orca mettait « Défaut ») ;
  - motif de remplissage « Treillis 2D » → Treillis latéral ; surface « Ligne monotone globale » → Ligne monotone.
- Le lissage « Spirale d'Archimède » de Bambu Studio n'existe pas dans Orca : c'est ton réglage qui reste, et le compte rendu le dit.
- 1 texte de plus dans les 23 langues. Tests : 1176 vérifications OK (`test_0152.py` nouveau).

## 0.15.1 — 11/12/2026

- Publication de la 0.15.0 sur Orca Cloud refusée : la description dépassait 10 000 caractères une fois les liens des images complétés par Orca Cloud. Description raccourcie (langues, mélange, profils), même contenu ; rien ne change dans le plugin.
- Description Orca Cloud : image « Your filament numbers » (`docs/visuals/09_numbers.jpg`).
- Test : la description reste sous 9 800 caractères avec les liens complets (`test_0150.py`).

## 0.15.0 — 11/12/2026

- **Choisis le numéro de chaque filament** (issue #2, meowmix0315 : U1 + BMCU, où chaque numéro est un emplacement fixe). Clique le numéro d'une couleur (onglet ou panneau) : une petite grille des numéros s'ouvre, avec la couleur de chacun. Un numéro pris : les deux couleurs s'échangent. Un numéro plus loin : des cases libres sont ajoutées entre. La peinture, les pièces, les plaques et la purge suivent ; les filaments mélangés restent après les vrais, comme Orca le veut. Échap ou un clic à côté ferme la grille.
- **Tous les réglages du profil de filament choisi** (issue #3, meowmix0315 : seule une partie des réglages passait). Orca ne donne parfois au plugin que les réglages écrits dans le profil lui-même, pas ceux qu'il hérite de son profil parent : Munch-3MF complète maintenant chaque profil avec son parent, son grand-parent…, sans jamais remplacer une valeur du profil. Températures, ventilation, rétraction, plateau… viennent donc tous du profil choisi, et plus de la tête de tes réglages mémorisés.
- Boutons « Fusionner » et « Mélange » : leur texte ne déborde plus quand la fenêtre est large (bug du dessin 0.14).
- 1 texte de plus dans les 23 langues. Tests : `test_0150.py` (nouveau) ; dans Chrome, `check_0150.py` (nouveau : numéros dans l'onglet et le panneau, plans convertis pour de vrai).

## 0.14.1 — 09/12/2026

- **« À côté du 3MF d'origine » expliqué** (issue #1, signalée par jbat66 : le fichier converti arrivait toujours dans Téléchargements). Deux causes, maintenant dites clairement :
  - un 3MF **glissé** ou choisi avec **Parcourir** arrive sans son dossier (la page n'en connaît que le contenu) : l'analyse dit déjà « dans Téléchargements » avec la raison, et le résultat le redit, avec l'astuce : le glisser sur le plateau d'Orca (puis « Le manger » dans le panneau) ou coller son chemin ;
  - un dossier où **Orca ne laisse pas écrire** le plugin (pas d'accès complet) : avant, l'écriture échouait ; maintenant le fichier est enregistré dans Téléchargements et le message nomme le dossier refusé, avec la solution (accès complet au plugin dans Orca, ou un autre dossier dans les Réglages).
  - Dans la fenêtre Réglages, une note sous « à côté du 3MF d'origine » l'explique d'avance : ça marche depuis Orca (3MF ouvert, puis « Le manger ») ou avec un chemin collé, pas avec un fichier glissé sur Munch-3MF.
- Résultat : après « Copier le chemin », l'étape 1 reste en colonne (le chemin et un message ne se serrent plus côte à côte).
- 4 textes de plus dans les 23 langues. Tests : `test_0141.py` (nouveau).

## 0.14.0 — 09/12/2026

- **Refonte graphique, au style de multiACE Bridge (maquette 0.69 « une seule interface »)** (demandé par Dragg : « je suis en train de faire une refonte graphique sur le bridge, propose-moi quelque chose de similaire, simple et rapide ») : mêmes polices que Bridge (MB Display pour les titres, MB Text pour le texte : Hubot Sans et Mona Sans de GitHub, licence SIL OFL 1.1, voir `OFL.txt`), mêmes couleurs, chaque colonne de l'onglet dans une carte (coins de 12 px), lignes en tuiles, boutons de 34 px aux coins de 8 px, sélection en vert foncé bordé de teal, texte de 13 px et chiffres alignés, têtes en tuiles comme dans Bridge. La U1, ses animations et toutes les actions restent les mêmes. L'ancienne police des titres (Inter Display) est retirée.
- **État dans la barre**, comme « U1 ■ prête » dans Bridge : à côté du nom, un petit carré et un mot disent où on en est : *a faim* (orange), *mâche* (clignote pendant l'analyse ou la conversion), *tes couleurs*, *projet prêt*.
- **Proposer une évolution** (comme dans Bridge 0.67.11) : bouton (ampoule) en bas de l'onglet et en bas du panneau de Préparer. Une petite fenêtre (titre, idée, case « Joindre la version de Munch-3MF et la langue ») ouvre dans le navigateur la page « New issue » du dépôt GitHub, déjà remplie (étiquette *enhancement*) : la personne relit et valide elle-même sur GitHub. Munch-3MF n'envoie rien tout seul et n'ajoute aucune donnée personnelle. Si le navigateur ne s'ouvre pas, le lien s'affiche, à copier.
- 15 textes de plus dans les 23 langues.
- Captures (`docs/captures`) et visuels (`docs/visuals`, GitHub et Orca Cloud) refaits avec le nouveau dessin.
- Tests : `test_0140.py` (nouveau) : le lien pré-rempli (texte nettoyé, limites, pas de donnée personnelle, seuls les liens https), le message de l'onglet, et **une simulation de conversion de bout en bout sur toutes les imprimantes connues** : les 76 imprimantes d'OrcaSlicer 2.5.3 de `printers_orca.json`, les Bambu Lab H3C et P3C imitées, 4 imprimantes à une bobine, avec 4 projets (Pokéballs pour la U1, dragon MakerWorld peint, 7 couleurs sur 6 plaques, projet PrusaSlicer) : 83 machines × 4 projets = 332 conversions, chaque fichier vérifié (zip, listes de filaments, purge, nom, pièces, couleurs). Dans Chrome, `check_0140.py` (nouveau) : polices, état, barre sans débordement à 1600, 1100 et 760 px, fenêtre « Proposer une évolution » dans l'onglet et le panneau en français, anglais, allemand, japonais et russe.

## 0.13.1 — 06/12/2026

- **Variantes proposées** (demandé par Dragg : « il faut proposer des variantes ») : dans le sélecteur de couleur, les places libres des couleurs gardées proposent des variantes de la couleur en cours : 8 plus foncées et plus claires, puis moins ou plus saturées et des teintes voisines (pour un gris : d'autres gris). Elles sont rondes (tes couleurs gardées restent carrées) et suivent la couleur choisie ; un clic en prend une, comme une couleur de la liste. Une couleur gardée prend la place d'une variante.
- C'est le seul ajout de Munch-3MF au code du sélecteur d'Orca (fait au moment de mettre la page dans le plugin, `_CPK_VARIANTS_JS` ; les fichiers d'Orca restent tels quels).
- Tests : 1107 vérifications ; `check_0130.py` vérifie les variantes (rondes, différentes, un clic la prend, une place de moins après une couleur gardée).

## 0.13.0 — 06/12/2026

- **Le sélecteur de couleur d'OrcaSlicer** (demandé par Dragg avec une capture de celui d'Orca : « reprend ça ») : un clic sur la pastille de couleur d'un filament ouvre maintenant le même sélecteur que dans Orca, à la place de la palette de 24 couleurs : listes **Couleurs de base**, **Palette Orca** et **RAL Classic** (et **Dégradés**) avec recherche, spectre et curseur de saturation, hex, opacité, H / S / L et R / V / B, couleur d'origine, **couleurs gardées** (l'étoile : 16 places, retenues entre deux ouvertures), **pipette** (là où la page peut prendre une couleur de l'écran), OK / Annuler / Échap. Volet des listes et liste choisie retenus, comme dans Orca.
- C'est la page même du sélecteur d'OrcaSlicer 2.5.3 (ses fichiers tels quels, licence AGPL-3.0, combinés à Munch-3MF selon l'article 13 de la GPL-3.0), avec les textes de la traduction d'Orca dans les 23 langues (noms des couleurs compris). Elle suit le thème clair ou sombre d'Orca. Dans le panneau de Préparer, elle est réduite pour tenir dans sa largeur.
- **Uni / Dégradé, comme Orca** (choix de Dragg) : un filament peut être en dégradé de 2 à 7 couleurs (soie bicolore, arc-en-ciel…). La pastille montre le dégradé, et le projet converti l'écrit comme Orca (`filament_colour` = la première couleur, `filament_multi_colour` = toutes, `filament_colour_type` = 0) : Orca dessine la bobine en dégradé. Une couleur transparente (opacité) est gardée en `#RRGGBBAA`, comme Orca.
- Un filament en dégradé dans le 3MF de l'auteur (MakerWorld, Orca) reste en dégradé dans le projet converti, et sa pastille le montre. Aussi dans la fenêtre « Modifier » des réglages mémorisés.
- Tests : 1106 vérifications, dont `test_picker.py` (nouveau, remplace `test_palette.py`) ; dans Chrome, `check_0130.py` (nouveau, remplace `check_092.py`) ouvre le sélecteur dans l'onglet et le panneau ; `check_0110.py` choisit la couleur d'une tête avec le sélecteur ; les autres vérifications dans Chrome passent toujours. Capture `13_palette` refaite (le sélecteur).

## 0.12.0 — 06/12/2026

- **Réglages de l'auteur au choix** (demandé par Dragg : « voir l'option pour garder les réglages qualité, solidité et vitesse du 3MF ») : sous les couleurs, trois cases **« Garder la qualité de l'auteur »**, **« Garder la solidité de l'auteur »**, **« Garder la vitesse de l'auteur »**, une par onglet du profil d'impression d'Orca (Qualité, Solidité, Vitesse). Chaque case montre l'essentiel, chez l'auteur et chez toi : hauteur de couche ; parois et remplissage ; vitesse des parois et du remplissage. Décochées (par défaut), c'est ton profil d'impression, comme avant.
- Cochée, tous les réglages de cet onglet viennent du 3MF de l'auteur (ceux qu'Orca met dans l'onglet, de la version 2.5.3 et suivantes), sauf ce qui dépend de ton imprimante : compensation du pied d'éléphant et arcs (G2/G3) restent les tiens ; largeurs de ligne en mm reprises seulement si sa buse a le même diamètre que la tienne (les largeurs en % le sont toujours) ; hauteur de couche reprise seulement si elle est dans les limites de ta buse. Une alerte le dit.
- **Vitesse : jamais plus vite que ton profil** (choix de Dragg) : vitesses, accélérations, jerks et débits de l'auteur, mais plafonnés aux tiens. S'il imprime plus lentement (pièce fine), ça suit ; s'il va plus vite que ta machine, ce sont les tiennes ; une valeur à 0 (automatique) prend la tienne. L'alerte dit combien de réglages ont été ramenés aux tiens.
- **Projets PrusaSlicer (Printables)** : hauteur de couche, première couche, parois, couches du dessus et du dessous, remplissage et son motif, couture et lissage sont traduits pour Orca, donc les cases Qualité et Solidité sont proposées ; pas de case Vitesse (les vitesses de PrusaSlicer, souvent automatiques ou en %, ne se traduisent pas).
- Le choix est gardé pour les fichiers suivants, comme celui des supports de l'auteur. Changer une case refait l'analyse sans toucher à tes choix de profils et de couleurs. Dans l'onglet et dans le panneau de Préparer. Orca montre ensuite le profil d'impression comme modifié dans le projet converti.
- Correctif : les cases à cocher de l'onglet ne rétrécissent plus quand leur texte fait deux lignes.
- 12 textes de plus dans les 23 langues.
- Tests : 1086 vérifications, dont `test_author.py` (nouveau) ; dans Chrome, `check_0120.py` (nouveau) coche les cases dans l'onglet et le panneau avec les vrais messages du plugin ; les autres vérifications dans Chrome passent toujours. Capture `19_auteur` nouvelle.

## 0.11.0 — 04/12/2026

- **Réglages modifiés directement dans la fenêtre Réglages** (demandé par Dragg : « faudrait pouvoir faire les réglages directement ») : bouton **Modifier** à côté de « Réglages mémorisés », ou un clic sur une tête, une bobine, le profil ou la plaque. Sans repasser par Orca puis « Mémoriser les réglages actuels d'Orca », tu changes, pour chaque tête (ou chaque emplacement de ta boîte), le **profil de filament** (ceux de tes autres têtes, tes préréglages, les préréglages système qu'Orca montre pour ton imprimante, par marque) et la **couleur de la bobine** (palette), la **buse** (Standard / High flow, et les autres types que ton imprimante connaît, comme E3D High Flow sur une H2D), puis le **profil d'impression** (les tiens, ceux d'Orca pour ton imprimante rangés par hauteur de couche, ceux d'une autre imprimante à la fin) et la **plaque**. **Enregistrer** garde les changements ; **Annuler** ou Échap les oublie.
- Seuls les réglages mémorisés changent : la sélection d'Orca n'est pas touchée. Les valeurs sont écrites comme Orca les met dans un projet (profil de filament avec ses variantes de buse, son nom, son parent et son identifiant ; profil d'impression avec toutes ses valeurs, son parent et ses imprimantes ; type de buse de chaque tête, avec `filament_volume_map` qui suit), donc la conversion n'a rien de nouveau à savoir et Orca reconnaît tes profils à l'ouverture. Comme dans Orca, choisir un profil donne sa couleur à la bobine (tu peux la changer ensuite).
- La carte de l'imprimante dit « Modifiés le … » ; une analyse à l'écran est refaite avec les nouveaux réglages. Un profil disparu d'Orca entre-temps donne un message clair dans la fenêtre. « Mémoriser les réglages actuels d'Orca » remplace toujours tout. Rien à modifier pour « Réglages actuels d'Orca » (ce sont ceux d'Orca).
- 11 textes de plus dans les 23 langues.
- Tests : 1050 vérifications, dont `test_edit.py` (nouveau) ; dans Chrome, `check_0110.py` (nouveau) modifie les réglages d'une U1 (et d'une P1S) avec les vrais messages du plugin ; les autres vérifications dans Chrome passent toujours. Captures `17_modifier` et `18_modifies` nouvelles.

## 0.10.0 — 03/12/2026

- **Mélange de filaments** (demandé par Dragg : « juste avoir la possibilité de le rajouter si on n'a pas la couleur, un bouton mélange comme sur Orca avec les mêmes options ») : sur chaque couleur du modèle, le bouton **Mélange** (deux ronds, à côté de « Fusionner ») fait cette couleur avec 2 ou 3 de tes filaments, en couches qui alternent : les filaments mélangés d'OrcaSlicer 2.5 (`filament_is_mixed`, `filament_mixed_components`…), écrits dans le projet converti.
- La fenêtre reprend celle d'Orca : filaments de la même matière (sinon « Pas la même matière » et pas de bouton Mélanger), parts d'au moins 10 % (curseur pour deux, triangle pour trois), dégradé du bas vers le haut pour deux filaments (sens, courbe avec ses points, « Un dégradé par pièce »), mélanges conseillés. En plus : la couleur du modèle à côté de l'effet obtenu, et les mélanges conseillés rangés du plus proche au plus loin de cette couleur, chacun avec la part qui l'imite le mieux ; par défaut, le plus proche. Couleur calculée comme Orca (son polynôme de mélange de pigments, MIT, repris tel quel : mêmes valeurs exactement sur 7 000 essais).
- La couleur en mélange passe à la fin de la liste (Orca range les filaments mélangés après les vrais), avec son résumé, « modifier » et « défaire » ; sur une tête, sa place devient une case libre (qui peut servir au mélange). Profil : celui du premier filament, comme Orca. Les filaments d'un mélange (« sert au mélange 7 ») ne se fusionnent ni ne se retirent. L'aperçu des plaques montre la couleur du mélange. Mélanges gardés quand la langue change ou que l'analyse est refaite (supports). Dans l'onglet et dans le panneau de Préparer (plan partagé).
- Conversion : filaments mélangés après les vrais filaments, numéros, parts (`0.3000,0.7000`), dégradé (`0.9000,0.1000` ou l'inverse, courbe relue comme Orca), tête et buse comme Orca les donne à un mélange, couleur du mélange ; les règles d'Orca sont vérifiées (2 ou 3 filaments différents, de vrais filaments, même matière, dégradé à 2 filaments seulement, 16 filaments au plus), sinon un message. Rien ne change pour un projet sans mélange.
- Aussi sur les **couleurs en plus** (demandé par Dragg après un essai dans Orca : « quand on ajoute une couleur, on ne peut pas avoir le bouton ? », « on ne peut faire qu'un mélange ? ») : « + Ajouter une couleur », puis « Mélange » ; la fenêtre montre alors « Couleur voulue » (la couleur de la ligne). Autant de mélanges que tu veux, pour peindre dans Orca ; la croix retire une couleur en plus en mélange, « défaire » la remet avant les mélanges.
- Dans la fenêtre, les filaments sont des **pastilles de couleur numérotées** (demandé par Dragg : « il faut la couleur, pas les types ») ; la matière est dans l'infobulle et dans l'alerte ; cliquer un filament déjà pris par l'autre ligne les échange.
- 28 textes de plus dans les 23 langues.
- Tests : 989 vérifications, dont `test_mix.py` (nouveau) ; dans Chrome, `check_0100.py` (nouveau) fait des mélanges dans l'onglet et le panneau ; les autres vérifications dans Chrome passent toujours. Captures `14_melange` et `15_melange_ligne` nouvelles.

## 0.9.2 — 02/12/2026

- **Palette de couleurs** (demandée par Dragg : « peux-tu proposer une palette de couleurs normale ? et après un bouton personnalisé ? ») : un clic sur la pastille de couleur d'un filament ouvre d'abord une palette de 24 couleurs courantes de filament (blancs, gris, noir, marron, rouges, roses, orange, jaunes, verts, bleus, violet) au lieu du grand sélecteur du système. La couleur actuelle y est entourée ; un clic sur une couleur la donne au filament, comme avant (« couleur changée », aperçu repeint, plan envoyé à l'autre côté). Le bouton **« Personnalisé… »** ouvre le sélecteur complet, comme avant.
- Dans l'onglet et dans le panneau de Préparer. Au clavier : Entrée ou Espace sur la pastille l'ouvre, les flèches choisissent, Échap referme et revient à la pastille ; un clic à côté la referme sans rien changer. Elle s'ouvre sous la pastille, ou au-dessus quand il n'y a pas la place, et reste dans la fenêtre (panneau étroit compris).
- 1 texte de plus dans les 23 langues (« Personnalisé… »).
- Tests : 949 vérifications, dont `test_palette.py` (nouveau : même palette dans l'onglet et le panneau, couleurs, texte dans les 23 langues). Dans Chrome, `check_092.py` (nouveau) essaie la palette dans l'onglet et le panneau (souris, clavier, « Personnalisé… » avec et sans `showPicker`, page redessinée pendant que la palette est ouverte, bas de fenêtre) ; les autres vérifications dans Chrome passent toujours. Capture `13_palette` nouvelle.

## 0.9.1 — 02/12/2026

- **Aperçu dessiné à partir du modèle** (vu par Dragg avec sa Cardabelle, un 3MF fait par un script, qui ne dit pas les couleurs de ses filaments et dont la vignette n'est pas un rendu d'Orca : la 0.9.0 ne pouvait pas la repeindre). Quand la vignette du 3MF ne suffit pas, Munch-3MF dessine lui-même chaque plaque à partir des pièces du modèle. Ça arrive quand il n'y a pas de vignette sans lumière (projets PrusaSlicer, 3MF de CAO ou faits par un script, pas de vignette du tout) ou quand le 3MF ne donne pas la couleur d'un filament. Chaque pièce prend la couleur de son filament, la peinture est redécoupée comme dans Orca, avec ombres et reflets ; vue de dessus pour une pièce plate, de trois quarts sinon. Une couleur inconnue est montrée en gris.
- Le dessin arrive quelques secondes après l'analyse, sans la ralentir (8 s au plus pour tout le projet ; au-delà de 2,5 millions de triangles, pas de dessin). Ensuite tout marche comme en 0.9.0 : vignette repeinte avec tes couleurs, « Couleurs du modèle » / « Tes couleurs », en grand au clic. La note sous la grande vignette dit quand c'est un aperçu dessiné. 1 texte de plus dans les 23 langues.
- La 0.9.0 n'a pas été publiée seule : elle arrive avec la 0.9.1.
- Tests : 938 vérifications (`test_preview.py` : dragon peint dessiné, couleurs-repères, peinture redécoupée, temps limité) ; dans Chrome, `check_090.py` essaie aussi un 3MF sans vignette sans lumière, sans vignette et sans couleurs, dans l'onglet et le panneau.

## 0.9.0 — 01/12/2026

- **Aperçu des couleurs** (demandé par Dragg : « rajouter une visualisation quand on change les couleurs ») : la vignette de chaque plaque est **repeinte avec tes couleurs** dès que tu en changes une. Couleur choisie avec la pastille, fusion de deux couleurs, « Tout en une couleur », plan venu de l'autre côté : la pièce change de couleur sur la vignette, ombres et reflets gardés, et les couleurs qui ne changent pas restent telles quelles.
- Dans l'onglet, les vignettes des plaques sont plus grandes (toute la largeur pour une plaque) et leurs pastilles suivent tes couleurs. Dès qu'une couleur change, deux boutons **« Couleurs du modèle »** / **« Tes couleurs »** à côté de « Les plaques » comparent avant et après. **Un clic sur une vignette la montre en grand**, avec la liste des couleurs (celle du modèle → la tienne) ; Échap, ✕ ou un clic à côté la referme. La vignette de l'en-tête suit aussi.
- Dans le **panneau de Préparer**, la vignette de la plaque (ou une rangée de petites vignettes numérotées) s'affiche au-dessus des couleurs, avec les mêmes boutons ; un clic la montre en grand dans le panneau.
- Précis pour les projets Bambu Studio (MakerWorld), OrcaSlicer et Snapmaker Orca : leur vignette sans lumière dit quel filament est où. Pour un projet PrusaSlicer, le plugin devine le filament de chaque point à sa couleur (aperçu approché). Sans vignette (3MF de CAO), ce sont les pastilles de la plaque qui prennent tes couleurs. C'est un aperçu : proche de la vraie pièce, pas exact (une note le dit sous la grande vignette).
- Le plugin envoie à la page les vignettes du 3MF telles quelles (600 Ko au plus chacune, 4 Mo pour toutes les plaques) ; tout le dessin se fait dans la page, rien ne change dans le fichier converti. 4 textes de plus dans les 23 langues.
- Tests : 890 vérifications, dont `test_preview.py` (nouveau). Dans Chrome, `check_090.py` (nouveau) vérifie l'aperçu point par point dans l'onglet et le panneau (dragon de MakerWorld, sans vignette sans lumière, sans vignette, 6 plaques) ; les autres vérifications dans Chrome passent toujours. Captures refaites (vignettes des plaques dessinées éclairées et sans lumière), capture `12_apercu` nouvelle.

## 0.8.3 — 30/11/2026

- **Correction** : deux couleurs fusionnées restent fusionnées quand tu coches puis décoches « Un fichier par plaque ». Avant, deux couleurs fusionnées qui sont sur des plaques différentes revenaient séparées au retour à un seul fichier (aucun fichier d'une plaque ne les a ensemble). Les fusions du fichier unique sont retenues pour ce 3MF, dans l'onglet comme dans le panneau de Préparer ; « séparer » les oublie.
- Première version publiée sur Orca Cloud directement depuis la release GitHub (fichier, version et notes de version envoyés tout seuls).
- Tests : 879 vérifications ; `check_081.py` vérifie aussi l'aller-retour « Un fichier par plaque » (onglet et panneau).

## 0.8.2 — 29/11/2026

- **Bouton « Fusionner »** sur chaque couleur du modèle (demandé par Dragg : « rajoute un bouton ou détecte quand même couleur et demande fusionner », après avoir trouvé « Fusionner avec » tout en bas d'une longue liste de profils). À côté du profil, il ouvre sous la ligne les autres couleurs du fichier : un clic en choisit une, Annuler ou Échap referme. Dans l'onglet, le mot « Fusionner » s'affiche quand la fenêtre est assez large (sinon l'icône seule, pour laisser la place au profil) ; dans le panneau de Préparer, c'est l'icône à droite de chaque couleur. « Fusionner avec » reste aussi au bout de la liste des profils.
- **Proposé sur la couleur et la matière** : « Les fusionner » apparaît maintenant pour deux couleurs presque identiques de la même matière, même quand leurs profils sont différents (par exemple un blanc recoloré en noir à côté du noir). Deux couleurs de matières différentes (un noir en PLA et un noir en PETG pour les interfaces de support) ne sont pas proposées, et deux couleurs que tu viens de séparer non plus. Texte « (même couleur, même matière) » dans les 23 langues.
- 2 textes de plus dans les 23 langues (le bouton et son aide).
- Tests : 879 vérifications ; dans Chrome, `check_081.py` vérifie aussi le bouton et son choix, la proposition selon la matière et la paire séparée (onglet et panneau, 12 langues) ; les autres vérifications dans Chrome passent toujours. Capture `11_fusion` refaite.

## 0.8.1 — 29/11/2026

- **Fusionner des couleurs** (demandé par Dragg : « rajout possibilité de fusionner », en voyant un modèle dont deux couleurs allaient sur la même bobine) : plusieurs couleurs du modèle peuvent maintenant aller sur **un seul filament**. Au bout de la liste des profils de chaque couleur, **« Fusionner avec »** propose les autres couleurs du fichier : la couleur rejoint la ligne choisie, qui garde son profil et sa couleur et montre « + bleu (séparer) ». Sur une tête de la U1 (ou un emplacement de la boîte d'une imprimante à une buse), une case libre garde la place de la couleur partie, pour que les autres restent sur leur bobine ; au-delà, les lignes suivantes remontent. **« séparer »** la remet à sa place, avec le profil proposé par l'analyse.
- **Proposé tout seul** : quand deux couleurs ont le même profil et une couleur presque identique (par exemple après avoir donné à une ligne la couleur d'une autre), « Avant de convertir » dit « Les couleurs 5 et 6 sont pareilles (même couleur, même profil). » avec un bouton **« Les fusionner »**.
- Dans l'onglet et dans le panneau de Préparer, dans les 23 langues. Les fusions passent de l'un à l'autre et restent quand tu changes de langue, gardes ou non les supports de l'auteur ou choisis une autre imprimante ; avec « Un fichier par plaque », elles restent dans chaque fichier qui a les deux couleurs.
- Le fichier converti a un filament de moins par couleur fusionnée : pièces et peinture des couleurs fusionnées sur le même filament, de la couleur montrée par la ligne. L'alerte de matière (« le modèle veut du PETG, le profil choisi est du PLA ») vaut pour chaque couleur d'un filament.
- Tests : 879 vérifications, dont `test_merge.py` (nouveau). Dans Chrome, `check_081.py` vérifie la fusion dans l'onglet et le panneau (proposition, liste, séparer, plan échangé, nouvelle analyse, conversion du plan envoyé), dans 12 langues dont le russe, l'ukrainien, le chinois, le japonais, le coréen et le thaï. Les autres vérifications dans Chrome (onglet, panneau, 0.6.0, 0.7.0) passent toujours.

## 0.8.0 — 29/11/2026

- **Nouveau nom : Munch-3MF** (avant : Mange-3MF). En anglais, « mange » est le nom d'une maladie de peau des chiens (remarque d'un membre du forum Snapmaker) ; « munch » veut dire mâchouiller, et la U1 mâchouille toujours tes 3MF. Le fichier du plugin garde son nom, `mange_3mf_any.py` : Orca s'en sert pour ranger les réglages mémorisés, et un autre nom ferait un deuxième onglet chez ceux qui ont installé le plugin depuis GitHub. Le nom du panneau de la U1 change aussi : Orca peut le remettre une fois à sa place par défaut.
- **Projets avec un texte modifiable** (trouvé grâce à une réponse sur le forum Snapmaker) : un projet enregistré par OrcaSlicer, Snapmaker Orca ou PrusaSlicer qui contenait un texte de l'outil Texte, ou une forme SVG, perdait les couleurs de ses pièces et de ses objets, leurs noms et les modificateurs. Orca et PrusaSlicer écrivent ces textes en `<slic3rpe:text>` sans déclarer le préfixe, et le lecteur XML de Python refusait tout le fichier des réglages des objets. Ces fichiers sont maintenant lus (`_xml_root`), et le texte reste modifiable dans le fichier converti (projets OrcaSlicer et Snapmaker Orca ; dans un projet PrusaSlicer, le texte devient une pièce normale, avec sa couleur). Les textes des projets Bambu Studio (MakerWorld) ne changent pas : Orca 2.5 ne sait pas encore les relire comme du texte modifiable, ils arrivent comme une pièce normale avec sa couleur.
- Docs, logo, captures, visuels, vidéo et animation d'Orca Cloud refaits avec le nouveau nom ; liens vers le dépôt renommé `munch-3mf` (GitHub redirige les anciens liens).
- Tests : 849 vérifications, dont `test_text.py` (nouveau).

## 0.7.5 — 28/11/2026

- Même contenu que la 0.7.4, poussée sur GitHub le même soir sans release : elle prend le numéro 0.7.5.
- **Une icône en couleur dans l'onglet d'Orca** (demandé par Dragg : « tu peux aussi mettre une image ? », en voyant celle d'OrcaGen) : la U1 en couleur, avec ses 4 têtes (noir, jaune, rouge, blanc), ses gros yeux et un 3MF dans la bouche, à la place de la U1 au trait blanc. Dessinée exprès pour les 20 px de l'onglet (25, 30 ou 40 px quand Windows agrandit l'affichage) et vérifiée avec le moteur de dessin d'Orca 2.5.3, sur l'onglet choisi ou non. Rien d'autre ne change dans le plugin.
- Visuels 02, 03 et 04 refaits avec la nouvelle icône dans la barre d'onglets, 01 avec le numéro de version.
- Tests : 839 vérifications ; `test_plugin.py` vérifie que l'icône n'utilise que des formes qu'Orca sait dessiner et aucune des couleurs que son mode sombre remplace.

## 0.7.3 — 28/11/2026

- **OrcaSlicer 2.5.3** (demandé par Dragg : « vérifie si c'est compatible au nouvel Orca 2.5.3 ») : vérifié avec son code et ses profils. Rien ne change pour les plugins, les projets 3MF ni les réglages que le plugin écrit ; Orca 2.5.3 reconnaît même mieux tes préréglages de filament à l'ouverture d'un projet converti. Les profils des imprimantes des tests sont ceux d'Orca 2.5.3 : 76 imprimantes, avec la Prusa MK4S MMU3 HF, l'Anycubic Kobra 3 Max V2 et la Qidi X-Max 4 (une buse et une boîte à couleurs).
- **Les onglets et le menu d'Orca nommés comme dans Orca**, dans les 23 langues : en 0.7.2, onze langues les appelaient autrement qu'Orca (par exemple « Preparant » au lieu de « Preparació » en catalan, « Arkiv » au lieu de « Fil » en suédois, « Previsualizar » au lieu de « Previsualización » en espagnol). Corrigé en catalan, tchèque, basque, coréen, lituanien, russe, suédois, thaï, turc, vietnamien et espagnol ; en polonais et en ukrainien, l'onglet est maintenant cité tel quel.
- Tests : 835 vérifications ; `test_lang.py` compare les noms des onglets « Préparer » et « Aperçu » et du menu « Fichier › Ouvrir un projet » à ceux de la traduction d'Orca 2.5.3, dans chaque langue.

## 0.7.2 — 28/11/2026

- **Les 23 langues d'OrcaSlicer** (demandé par Dragg : « une version avec plusieurs langues ») : l'onglet, le panneau de Préparer, les notifications et les noms des fichiers par plaque existent maintenant aussi en chinois simplifié et traditionnel, japonais, coréen, russe, ukrainien, polonais, tchèque, portugais du Brésil, néerlandais, suédois, turc, hongrois, catalan, basque, lituanien, thaï et vietnamien, en plus du français, de l'anglais, de l'allemand, de l'espagnol et de l'italien. Traductions faites par Claude, avec les mots de l'interface d'Orca dans chaque langue (menu Fichier › Ouvrir un projet, onglets Préparer et Aperçu, plaques, préréglages) : les corrections sont bienvenues.
- **La langue d'Orca reconnue** : chinois traditionnel pour Taïwan, Hong Kong et Macao, simplifié sinon ; portugais du Brésil pour le portugais ; aussi les noms de langue de Windows (« Chinese (Simplified)_China »…). La liste en haut à droite de l'onglet montre chaque langue écrite dans sa langue.
- **Le bon pluriel** en russe, ukrainien, polonais, tchèque et lituanien : « 1 цвет, 3 цвета, 5 цветов ».
- La signature d'une conversion d'avant est retirée du nom du fichier, quelle que soit la langue du mot « plaque » (« … - U1-by-Dragg - столы 1-2.3mf »).
- Tests : 831 vérifications, dont `test_lang.py` (213 : les 23 langues complètes, mêmes valeurs `{0}`, balises et noms gardés, langue d'Orca et de Windows, noms des fichiers). Dans Chrome, `check_070.py` passe aussi en russe, japonais, chinois simplifié et traditionnel, thaï, lituanien et hongrois.

## 0.7.1 — 28/11/2026

- **Flashforge, et bien d'autres marques vérifiées** (demandé par Dragg : « flashforge aussi stp et trouve d'autres ») : les 71 marques d'Orca 2.5.1 passées en revue ; les imprimantes à plusieurs couleurs sont essayées avec leurs vrais profils d'Orca (73 imprimantes, 33 en 0.7.0) :
  - **Flashforge** : AD5X avec l'IFS (une buse, 4 bobines), Creator 5 et 5 Pro (changeur de 4 têtes, comme la U1 mais sans multiACE), Adventurer 5M et 5M Pro, Guider4 Pro, Adventurer A5 ; leurs préréglages système (« @FF AD5X », « @FF C5P »…) sont reconnus par leur liste d'imprimantes ;
  - **IDEX et doubles têtes** : Snapmaker J1, Artisan, A350 Dual, UltiMaker S5, RatRig V-Core 4 IDEX, Z-Bolt Dual, Vivedino Xplorer IDEX ; et **4 têtes** : Vivedino Xplorer IQEX, WonderMaker ZR Ultra. Une carte par tête, et l'alerte quand le modèle a plus de couleurs que de têtes ;
  - **boîtes à couleurs** : Creality Hi, K1 avec la CFS, K2 Pro ; Qidi X-Plus 4, Q2C ; Voron 2.4, Trident ; Co Print ChromaSet ; LH Stinger MMU ; Phrozen Arco ; Anker M5C ; Sovol SV08 ; Bambu Lab A2L ;
  - **plusieurs buses** : Raise3D Pro3, Bambu Lab H2D Pro.
- **Noms courts** : la marque reste quand le reste du nom commence par un chiffre (« Voron 2.4 350 », « UltiMaker 2+ », au lieu de « 2.4 350 », « 2+ ») ; marques d'Orca ajoutées (Voron, Phrozen, WonderMaker, Co Print, FLSun, FELIX, TwoTrees…). Le fichier converti est signé « AD5X-by-Dragg », « Creator 5 Pro-by-Dragg »…
- Tests : 691 vérifications, dont `test_printers.py` (155). Dans Chrome, `check_070.py` montre aussi les cartes de la Flashforge AD5X, de la Creator 5 Pro et de la Snapmaker J1.

## 0.7.0 — 27/11/2026

- **Toutes les imprimantes d'Orca** (demandé par Dragg : « pas uniquement U1 ? Bambu, Elegoo, Anycubic ? », puis « la H3C et la P3C de Bambu Lab, et toutes les Prusa ») : le projet converti est fait pour l'imprimante de tes réglages, quelle qu'elle soit. Quatre familles, lues dans ses réglages d'Orca (nombre de buses, `single_extruder_multi_material`) :
  - **changeur d'outils** (Snapmaker U1, Prusa XL 5T, Prusa CORE One INDX 4 ou 8 têtes) : une case par tête, comme sur la U1 ;
  - **une buse et une boîte à couleurs** (Bambu Lab A1, P1S, P2S, X1, H2S avec l'AMS ; Prusa MK4, MK4S, CORE One avec MMU3 ; Anycubic Kobra 3 V2, S1, X avec l'ACE Pro ; Elegoo Centauri Carbon ; Creality K1C, K2 ; Qidi Q2…) : les couleurs du modèle vont dans les emplacements dont la bobine leur ressemble le plus, les autres suivent ;
  - **plusieurs buses** (Bambu Lab H2D, H2C, X2D) : chaque emplacement garde la buse prévue dans tes réglages. La Bambu Lab H3C (changeur de 9 têtes) et la P3C ne sont pas encore dans Orca : le plugin est prêt (testé avec des profils imités, de 6 à 9 buses) ;
  - **une seule bobine** (Prusa MINI, MK4S, CORE One… sans boîte) : nouvelle case **« Tout en une couleur »**, toutes les pièces et la peinture sur ton filament (dans l'onglet et dans le panneau).
- **Tes réglages, par imprimante** : « Mémoriser les réglages actuels d'Orca » garde un jeu de réglages par imprimante (la U1 et la P1S, par exemple). Tu passes de l'une à l'autre d'un clic (« Pour : P1S · U1 », sur l'accueil et en haut de l'analyse) ou dans la fenêtre Réglages (une carte par imprimante, « Retirer » pour l'oublier). Une analyse en cours est refaite pour l'imprimante choisie. Les réglages mémorisés par la 0.6 sont repris tels quels, et une 0.6 relit encore ceux de l'imprimante choisie.
- **La carte de ton imprimante**, sur l'accueil et dans les Réglages : une colonne par tête sur un changeur d'outils (au-delà de 5 têtes, la dernière colonne les résume), sinon tes bobines reliées à ta buse, ou à tes buses (gauche et droite sur une H2D, numérotées au-delà).
- **Purge calculée comme Orca** sur une imprimante à une buse ou plusieurs : d'après les couleurs du projet converti (la formule d'Orca, avec la purge minimale de ta buse : son volume, moins la longue rétraction à la coupe), sauf entre deux de tes bobines restées à leur place (ta purge, telle que dans tes réglages). Vers un filament de support : 230 ; depuis : au moins 700, comme Orca. Changeurs d'outils : comme avant.
- **Alertes de capacité** selon ton imprimante : « 7 couleurs pour 4 emplacements : ta P1S a besoin de plus de bobines chargées », « 6 filaments pour 5 têtes : ta XL 5T ne peut en charger que 5 à la fois », « 3 couleurs pour une seule bobine : coche « Tout en une couleur » », et toujours « au-delà de 4, ta U1 a besoin de multiACE ».
- **Fichiers signés du nom de ton imprimante** : `… - P1S-by-Dragg.3mf`, `… - Kobra S1-by-Dragg.3mf` (`… - U1-by-Dragg.3mf` pour la U1, comme avant). La signature d'une conversion d'avant est retirée du nom.
- **« Déjà pour ta P1S »** : un projet OrcaSlicer (ou Bambu Studio pour une Bambu Lab) fait pour ton imprimante n'est plus « à convertir », et le panneau de Préparer dit « Ce 3MF n'est pas réglé pour ta P1S ». Sans imprimante mémorisée, un projet OrcaSlicer est pris tel quel.
- Les préréglages système d'Orca faits pour ton imprimante (« @BBL P1S », « @U1 »…) passent d'abord. Une imprimante résine est refusée à la mémorisation.
- La U1 reste la mascotte. Le nom du plugin dans Orca reste « Mange-3MF (Snapmaker U1) » pour que la mise à jour remplace bien l'ancienne version.
- Tests : 640 vérifications, dont `test_printers.py` (104) avec les vrais profils de 33 imprimantes d'Orca (Bambu Lab, Prusa, Anycubic, Elegoo, Creality, Qidi, Snapmaker ; H3C et P3C imitées). Dans Chrome, `check_070.py` vérifie la carte de chaque famille, le choix de l'imprimante, « Retirer », les alertes, « Tout en une couleur » et le panneau. Nouveau visuel `07_printers.jpg`.

## 0.6.1 — 27/11/2026

- **Préréglages système d'Orca dans la liste de chaque couleur**, en plus des tiens (demandé par Dragg : « peut-on avoir les filaments de base aussi de Orca système ? ») : après « Dans tes réglages » et « Tes préréglages », la liste propose tous les préréglages système qu'Orca te montre pour ta U1 (ceux cochés dans sa fenêtre de choix des filaments), un groupe par marque comme dans Orca : « Préréglages système · Generic », « · Polymaker », « · SUNLU »… Dans l'onglet et dans le panneau de Préparer.
- Le choix d'office reste un de tes profils. Un préréglage système n'est choisi d'office que si aucun de tes profils n'a la matière du modèle (PETG…), comme en 0.6.0, et alors le mieux adapté à la U1 (même s'il n'est pas coché dans Orca).
- Un préréglage système choisi est lu en entier dans Orca à la conversion, et la mémoire des choix le reprend la fois suivante pour la même couleur.
- Orca réglée sur une autre imprimante que tes réglages mémorisés : les préréglages faits pour toutes les imprimantes sont proposés aussi.
- Le groupe « Profils d'Orca » s'appelle maintenant « Préréglages système », comme dans Orca.

## 0.6.0 — 26/11/2026

- **Projets PrusaSlicer (Printables)** : ils sont maintenant convertis comme les autres. Le projet est relu comme un projet Orca : un sous-objet par volume (pièces, pièces négatives, modificateurs, bloqueurs et forceurs de supports), peinture des couleurs, des supports et de la couture, couleur de chaque extrudeur, instances en plus, changements de couleur et pauses par hauteur, plages de couches, hauteurs de couches variables, réglages par objet courants (parois, couches du dessus et du dessous, remplissage, supports, bordure, purge dans le remplissage ou l'objet). Les réglages par objet qui n'existent pas dans Orca sont nommés dans une alerte. Les projets pour imprimante résine (SLA) sont refusés, comme les fichiers déjà tranchés (`.gcode.3mf`, `.bgcode`). Dans la liste des Téléchargements, un projet PrusaSlicer est « à convertir ».
- **3MF bruts en couleurs** (Fusion, Onshape, 3D Builder…) : leurs couleurs (groupes de couleurs et matériaux du 3MF) deviennent des filaments : la couleur de chaque objet, de chaque pièce d'un assemblage, et des triangles d'une autre couleur (peints).
- **Profils d'Orca pour une matière qui te manque** : si le modèle veut du PETG (ou du TPU…) et qu'aucun de tes profils n'en est, la liste propose les profils d'Orca prévus pour ta U1 dans cette matière (groupe « Profils d'Orca »), le meilleur est choisi d'office et « Avant de convertir » le dit : « Aucun de tes profils n'est du PETG : je propose « Generic PETG @U1 0.4 nozzle »… ». Le profil est relu en entier dans Orca à la conversion.
- **Mémoire des choix** : un profil changé à la main pour une couleur est repris la fois suivante pour la même couleur (ou presque) et la même matière, avec « ton choix de la dernière fois » sous la couleur. Remettre le profil proposé d'office l'oublie ; **Oublier mes choix de profils**, en bas de la fenêtre Réglages, efface tout.
- **Supports de l'auteur, au choix** : case « Garder les supports de l'auteur » (dans l'onglet et dans le panneau de Préparer) quand le projet a des supports : son type de supports et ses filaments de support et d'interface (renumérotés) passent dans le projet converti ; décochée, ce sont tes réglages. Largeur de ligne, vitesses et ventilation restent les tiennes. Tes choix de profils, de couleurs et tes couleurs en plus restent quand tu la coches ou la décoches, et le choix est gardé pour les fichiers suivants.
- **Allemand, espagnol et italien** : l'onglet, le panneau, les notifications et les noms des fichiers par plaque existent maintenant en 5 langues. L'onglet suit la langue d'Orca, ou celle choisie en haut à droite.
- Tests : 531 vérifications, dont `test_formats.py` (PrusaSlicer, CAO, projet résine) et `test_choices.py` (mémoire, profils d'Orca, supports) ; un vrai projet PrusaSlicer de 727 000 triangles peints est converti. Dans Chrome, `check_060.py` vérifie les nouveautés dans l'onglet et le panneau. Nouvelle capture `7_nouveautes.png`, nouveau visuel `06_new.jpg`.

## 0.5.3 — 24/11/2026

- **La U1 à côté du plateau** : quand Orca ouvre un 3MF qui n'est pas réglé pour la U1, elle apparaît dans un panneau à droite du plateau, dans Préparer et Aperçu : « Miam ! Ce 3MF n'est pas réglé pour ta U1 ». **Le manger** lance l'analyse avec tes réglages, et le panneau montre une ligne par filament : pastille pour changer la couleur, profil au choix parmi tes réglages et tes préréglages, cases libres, « + Ajouter une couleur », alertes. **Convertir** écrit le fichier, puis « C'est prêt ! » avec **Copier le chemin**. **Pas maintenant** ou la croix la rangent ; elle revient au prochain 3MF pas réglé pour la U1.
- **Un 3MF glissé sur le panneau** (ou choisi en cliquant « Dépose un 3MF ici ») suit le même chemin, sans passer par l'onglet (500 Mo au plus, lu par morceaux).
- **Même travail que l'onglet** : l'analyse lancée dans le panneau s'affiche aussi dans l'onglet (plaques, « Un fichier par plaque »…), et un profil, une couleur ou une couleur en plus changés d'un côté se retrouvent de l'autre.
- **Réglage** en bas du panneau (« Quand un 3MF n'est pas réglé : je viens ici / une notification / rien ») ou dans la fenêtre Réglages (« Quand Orca ouvre un 3MF pas réglé pour ta U1 »), avec le bouton « Mettre la U1 dans Préparer ». « Une notification » garde le fonctionnement d'avant. Si la U1 mâche déjà un 3MF, ou si cet Orca ne sait pas afficher de panneau (il faut la 2.5.1), c'est aussi une notification.
- **Bobines redessinées** dans les cartes des têtes (accueil et fenêtre Réglages) : pleines, dessinées en SVG, nettes à toutes les tailles.
- **Annuler** pendant une analyse ne bloque plus l'analyse suivante : chaque analyse a un numéro, et la page ignore celle qui a été annulée.
- Tests : 437 vérifications, dont 74 pour le panneau (Miam, Pas maintenant, glisser, conversion, plan partagé avec l'onglet, réglage, langue, Orca sans panneaux) ; le panneau est rendu dans Chrome en français et en anglais. Nouvelle capture `6_panneau.png`, nouveau visuel `05_prepare.jpg`.

## 0.5.2 — 23/11/2026

- **Couleurs en plus** : bouton « + Ajouter une couleur » sous « Couleurs et filaments ». Chaque couleur en plus devient un filament du projet que le modèle n'utilise pas, prêt pour peindre ou changer la couleur d'une pièce dans Orca (Orca ne laisse pas ajouter de filament au projet). Couleur et profil au choix, croix pour la retirer ; par défaut, la prochaine bobine de tes réglages qui n'est pas encore dans le tableau. 16 filaments au plus par fichier. Elles restent quand la langue change ou quand tu coches « Un fichier par plaque ».
- **Cases libres modifiables** : les cases de la U1 que le modèle n'utilise pas (« case libre ») ont maintenant une pastille et une liste de profils, comme les autres lignes. Sans changement, elles gardent ta bobine, comme avant.
- Une couleur en plus ne sert à aucune pièce : les pièces, la peinture et le G-code ne changent pas tant que tu ne l'utilises pas.
- Tests : 357 vérifications (couleurs en plus dans le projet, pièces et peinture identiques, limite de 16, cases libres) ; la page vérifie l'ajout, la couleur, le retrait, la limite, la légende, le changement de langue et de plan.

## 0.5.1 — 22/11/2026

- **Gros fichiers en glisser-déposer et avec Parcourir** : jusqu'à 500 Mo au lieu de 80 Mo. La page lit le fichier par morceaux de 16 Mo et les envoie l'un après l'autre (« Lecture de … (3/7) »), le plugin les recolle puis analyse comme d'habitude. Orca ne se fige pas, et Annuler arrête la lecture. Les fichiers de Téléchargements et les chemins collés étaient déjà lus directement sur le disque, sans limite.
- Tests : 343 vérifications (morceaux dans le désordre, morceau manquant, Annuler, limite) ; la page vérifie l'envoi par morceaux, le texte de lecture, Annuler pendant l'envoi et le refus au-delà de la limite.

## 0.5.0 — 22/11/2026

- **Nouvelle interface**, dans le même style que multiACE Bridge : fond sombre, cartes T1 à T4 pour les têtes, bobines rondes pour les filaments, et une seule couleur turquoise, celle de l'action suivante. L'onglet a 4 vues :
  - **accueil** : à gauche la U1 qui a faim (glisse un 3MF sur elle, clique dessus ou colle un chemin) ; à droite les derniers 3MF de tes Téléchargements et tes réglages, montrés comme sur l'imprimante : une carte par tête avec sa buse (High flow ou Standard) et la couleur de sa bobine, les filaments en plus « via multiACE » ;
  - **analyse en cours** : la U1 mâche, la page dit où elle en est ;
  - **analyse** : le fichier avec ses couleurs en titre, les plaques en vignettes, « Avant de convertir » (ce qu'il faut savoir, case « Un fichier par plaque ») et le tableau « Couleurs et filaments ». **Convertir** reste en bas de l'onglet ;
  - **fichier prêt** : « L'ouvrir dans Orca : 3 gestes » (copier le chemin, Fichier › Ouvrir un projet, coller et valider), puis « Revenir aux couleurs » ou « Convertir un autre 3MF ». La U1 montre la pièce imprimée.
- **Fenêtre Réglages** (bouton en haut de l'onglet, ou « Modifier » sur l'accueil) : réglages mémorisés ou réglages actuels d'Orca, « Mémoriser les réglages actuels d'Orca », dossier des fichiers convertis. Échap ou Fermer la referme.
- Toutes les actions et animations de la 0.4 sont gardées : glisser-déposer, clic sur la U1, Parcourir, chemin collé, Analyser, profil ou couleur choisis pour chaque filament, un fichier par plaque, langue, Copier le lien Ko-fi ; la U1 avale, mâche, rote les couleurs et recrache ce qui n'est pas un 3MF.
- **Un même profil pour plusieurs couleurs**, plus clair à l'écran : la liste des profils n'affiche plus la couleur de tes bobines (« 1 · Elegoo PLA · PLA » au lieu de « … (noir) ») et la pastille du profil a disparu. Chaque filament garde la couleur du modèle (ou celle que tu choisis en cliquant sur sa pastille), quel que soit le profil, et un profil peut servir pour autant de couleurs que tu veux. C'était déjà le cas à la conversion, l'écran laissait croire le contraire.
- **Tous tes préréglages** dans « Tes préréglages », dans l'ordre alphabétique comme dans Orca : ceux qui sont aussi dans tes réglages (par exemple Anycubic PLA) n'en sont plus retirés. Les choisir dans un groupe ou dans l'autre donne le même profil.
- Bouton **Annuler** à côté de Convertir : retour à l'accueil sans rien écrire. Pendant l'analyse, il l'abandonne (le résultat qui arrive ensuite est ignoré). Grisé pendant la conversion.
- Buses nommées « High flow » et « Standard », comme dans multiACE Bridge.
- Titres en Inter Display (licence SIL Open Font License), seulement les caractères de l'onglet (22 Ko) : le plugin reste un seul fichier.
- Onglet lisible dans une petite fenêtre (une seule colonne sous 860 px de large).
- Tests : 335 vérifications, dont un même profil pour toutes les couleurs (chacune garde la sienne) ; la page rendue dans Chrome passe par les 4 vues, la fenêtre Réglages, le bouton Annuler et la liste complète de tes préréglages, en français et en anglais, et vérifie qu'une fenêtre étroite ne défile pas sur le côté. Nouvelle capture `5_reglages.png`.

## 0.4.2 — 22/11/2026

- **Numéro de version corrigé** : la 0.4.1 annonçait encore « 0.4.0 » à Orca (fenêtre Plugins, mises à jour d'Orca Cloud) alors que l'onglet affichait 0.4.1. L'en-tête du plugin et l'onglet disent maintenant tous les deux 0.4.2, et un test vérifie qu'ils restent pareils.
- **Nouveau logo** : la U1 en petit monstre gourmand qui croque un fichier 3MF, avec ses 4 têtes de couleur sur le dessus. Il remplace le cube croqué dans l'onglet d'Orca (version d'une seule couleur, au trait comme les icônes d'Orca) et sur les visuels du dépôt et d'Orca Cloud. Fichiers du logo dans `docs/visuals/logo/`.
- Tests : 329 vérifications.

## 0.4.1 — 21/11/2026

- **La U1 a faim** : dans « Le 3MF à manger », une U1 dessinée (sa vraie silhouette : haut ouvert, 4 têtes garées, porte vitrée, écran) attend ton 3MF. Glisse un fichier sur l'onglet : elle ouvre la bouche, l'avale, le mâche pendant l'analyse, puis rote les couleurs du modèle. Pas un 3MF : elle le recrache. Un clic sur elle ouvre le choix d'un fichier, un clic pendant le spectacle le coupe. Animations coupées si Windows est réglé pour réduire les animations. Dessin fait dans la page : le plugin reste un seul fichier.
- **Fichiers signés** : le fichier converti s'appelle « modèle - U1-by-Dragg.3mf » (par plaque : « modèle - U1-by-Dragg - plaque 2.3mf »). Un ancien suffixe « - U1 » ou « - U1-by-Dragg » est retiré du nom d'origine : il n'est jamais doublé.
- Tests : 327 vérifications, et la page rendue dans Chrome vérifie la U1 (bouche ouverte au survol d'un fichier, avale, mâche, rote les couleurs de l'analyse, recrache ce qui n'est pas un 3MF, clic = choix d'un fichier).

## 0.4.0 — 21/11/2026

- **Tes préréglages de filament** : la liste des profils propose aussi tous tes préréglages utilisateur d'Orca (groupe « Tes préréglages », ceux prévus pour une autre imprimante à part), avec leur « couleur par défaut » quand ils en ont une. Le choix automatique en tient compte : même matière d'abord, puis couleur la plus proche.
- **Profils reconnus par Orca** : chaque filament est écrit avec les valeurs à jour du préréglage d'Orca du même nom, variantes de buse comprises. À l'ouverture, Orca retrouve tes préréglages au lieu d'en faire des copies nommées « …(projet.3mf) ». Les noms déjà abîmés par ces copies sont nettoyés (« Anycubic PLA(un projet.3mf)(un autre.3mf) » redevient « Anycubic PLA »).
- **Couleur au choix** : un clic sur la pastille d'un filament change sa couleur (lien « remettre celle du modèle »).
- **Dossier des fichiers convertis** : à côté du 3MF d'origine, dans Téléchargements ou dans un dossier choisi (chemin collé). Le choix est gardé.
- Tests : 324 vérifications, dont `test_presets.py` (lecture des préréglages comme Orca les écrit, noms nettoyés, réglages du projet faits depuis un préréglage, couleur choisie, dossier).

## 0.3.0 — 21/11/2026

- **En anglais ou en français** : l'onglet, les messages, les alertes, les notifications et les noms des couleurs. Par défaut, la langue d'Orca (français si Orca est en français, anglais sinon) ; liste **Auto / Français / English** en haut à droite de l'onglet, choix gardé. Le changement s'applique tout de suite, y compris à l'analyse et aux fichiers prêts déjà affichés (les profils choisis à la main sont gardés).
- Tous les textes sont dans une seule table (`TEXTS`) : une autre langue s'ajoute en traduisant un bloc.
- Fichiers par plaque nommés « … - U1 - plate 2.3mf » en anglais.
- Lien **Ko-fi** en bas de l'onglet, avec « Copier le lien », pour soutenir Dragg.
- Accents rétablis dans les messages en français.
- Tests : 256 vérifications, dont `test_lang.py` (chaque langue complète, textes de la page, retraduction) ; captures de l'onglet en français et en anglais (`docs/captures/en`).
- Mode d'emploi complet en anglais (`GUIDE.md`).
- Visuels pour Orca Cloud et GitHub (`docs/visuals` : bannière, avant / après, captures mises en scène), refaits par `node tests/ui/make_visuals.js`.

## 0.2.1 — 21/11/2026

- **Correction** : « le projet de référence doit venir d'OrcaSlicer (trouvé : BambuStudio-02.08.01.55) ». OrcaSlicer 2.5.1 signe ses propres projets « BambuStudio-02.08.01.55 » et ajoute l'étiquette « OrcaSlicer 2.5.1 » : c'est maintenant cette étiquette qui compte, pour mémoriser les réglages comme pour reconnaître un projet d'Orca.
- Les projets enregistrés par OrcaSlicer s'affichent « OrcaSlicer » (et non plus « Bambu Studio ») ; ceux réglés pour la U1 ne sont plus marqués « à convertir » et ne déclenchent plus de notification.
- L'**analyse s'affiche en haut** de l'onglet, au-dessus des réglages et de la liste des 3MF, avec les fichiers prêts juste en dessous. Les messages de la conversion s'affichent sous le bouton « Convertir ».
- Tests : 197 vérifications, dont l'origine des fichiers (`test_origin.py`) ; le faux OrcaSlicer signe ses projets comme le vrai.

## 0.2.0 — 21/11/2026

- **Onglet « Mange-3MF »** dans la fenêtre principale d'Orca, à la place de la fenêtre lancée depuis la fenêtre Plugins. Les derniers résultats (analyse, fichiers prêts, conversion en cours) sont gardés et réaffichés quand l'onglet est rouvert ou reconstruit.
- **Exactement les couleurs du modèle** : un seul fichier avec toutes les plaques et un filament par couleur (7 couleurs → 7 filaments). Fin du découpage en plusieurs fichiers de 4 couleurs et des fusions de couleurs. Seuls deux filaments identiques (même couleur, même matière, même profil) sont réunis.
- Orca garde au moins un filament par tête (4 sur la U1) : avec moins de couleurs, les cases en trop restent les bobines actuelles et l'onglet le dit.
- **Profil de filament par couleur** : un de tes profils de la même matière, couleur la plus proche ; liste pour en choisir un autre ; alerte si la matière diffère.
- Réglages du projet refaits pour N filaments à partir des réglages mémorisés : chaque réglage de filament recopié depuis le profil choisi, y compris les **variantes Haut débit / Standard** (`filament_self_index`), têtes et buses prévues, profils de base, purge entre filaments (matrice N × N par buse), couleurs mélangées retirées, filaments par fonction du traitement limités au nombre de filaments.
- **Glisser-déposer** d'un 3MF dans l'onglet (jusqu'à 80 Mo, comme « Parcourir… »).
- Notification à l'ouverture d'un 3MF venu d'ailleurs : « Préparer la conversion dans l'onglet Mange-3MF », puis une deuxième notification quand l'analyse est prête.
- Un fichier par plaque : chaque fichier n'a que les couleurs de sa plaque.
- Alerte au-delà de 16 couleurs (Orca ne peint que 16 filaments).
- Mode d'emploi : correction (le plugin ne s'ajoutait pas au menu Plugins), mise à jour depuis la 0.1.0, plus de 4 couleurs et G-code `T4`, `T5`….
- Tests : 181 vérifications (`python tests/run_all.py`), dont des réglages façon Orca 2.5.1 avec variantes de buse ; rendu de l'onglet vérifié dans Chrome (choix d'un profil, glisser-déposer).

## 0.1.0 — 21/11/2026

Première version.

- Fenêtre « Mange-3MF : convertir un 3MF pour la U1 » (menu Plugins d'OrcaSlicer 2.5).
- Sources : projets Bambu Studio / MakerWorld, Snapmaker Orca, OrcaSlicer et variantes, 3MF sans réglages. Refus clair des fichiers PrusaSlicer et des fichiers déjà tranchés.
- Couleurs gardées : filament des objets et des pièces, peinture renumérotée (format OrcaSlicer, états jusqu'à 32), modificateurs, plages de couches, changements d'outil par couche, filaments par fonction (anciens noms Bambu compris).
- Plaques gardées (noms, pièces, verrouillage, ordre d'impression), replacées sur le plateau de la U1 : même position, ou même position par rapport au centre si le plateau d'origine est différent, ou centrées si ça déborde ; alerte si une plaque est trop grande.
- Réglages de l'utilisateur : mémorisés d'un clic (copie du projet ouvert exportée par Orca), ou réglages actuels d'Orca. Refus de convertir avec des réglages qui ne sont pas ceux d'une U1.
- Plus de 4 couleurs : regroupement des plaques en le moins de fichiers possible ; fusion des couleurs les plus proches si une plaque dépasse 4 couleurs (choix pondéré par la place de chaque couleur) ; cases modifiables à la main.
- Cases choisies au plus près des bobines actuelles, avec « mets du … en tête N ».
- Notification quand un 3MF venu d'un autre logiciel est ouvert dans Orca.
- Liste des derniers 3MF des Téléchargements, chemin collé ou « Parcourir… ».
- Fichiers écrits à côté de l'original, sans jamais écraser un fichier existant.
- Avertissements : matière attendue différente du profil de la case, couleurs fusionnées, couleurs mélangées, peinture illisible.
- Tests automatiques sans OrcaSlicer : 115 vérifications (`python tests/run_all.py`).
