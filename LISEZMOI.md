<p align="center"><img src="docs/visuals/github_banner.png" alt="Munch-3MF : mange n'importe quel 3MF et le recrache en projet pour ton imprimante" width="100%"></p>

<p align="center">
  <a href="https://github.com/Dragg30000/munch-3mf/releases/latest"><img alt="Dernière version" src="https://img.shields.io/github/v/release/Dragg30000/munch-3mf?label=version&color=22b3a5"></a>
  <img alt="OrcaSlicer 2.5" src="https://img.shields.io/badge/OrcaSlicer-2.5-22b3a5">
  <img alt="Imprimantes : Snapmaker U1, Bambu Lab, Prusa, Flashforge, Creality, Anycubic…" src="https://img.shields.io/badge/imprimantes-U1%20%7C%20Bambu%20Lab%20%7C%20Prusa%20%7C%20Flashforge%20%7C%20Creality%20%7C%20Anycubic%20%7C%20%E2%80%A6-1E5BD8">
  <img alt="23 langues, toutes celles d'Orca" src="https://img.shields.io/badge/langues-23%2C%20toutes%20celles%20d%E2%80%99Orca-6A1B9A">
  <a href="LICENSE"><img alt="Licence GPL-3.0" src="https://img.shields.io/badge/licence-GPL--3.0-8b919b"></a>
  <a href="https://ko-fi.com/dragg"><img alt="Offre un café à Dragg sur Ko-fi" src="https://img.shields.io/badge/Ko--fi-offre%20un%20caf%C3%A9%20%C3%A0%20Dragg-FF5E5B?logo=ko-fi&logoColor=white"></a>
</p>

# Munch-3MF — plugin OrcaSlicer

> 🇬🇧 English: [user guide](GUIDE.md) · [overview](README.md)

**Mange n'importe quel 3MF et le recrache en projet OrcaSlicer prêt pour ton imprimante** : Snapmaker U1, Bambu Lab, Prusa, Flashforge, Creality, Qidi, Anycubic, Elegoo… toutes les imprimantes à filament d'Orca.
Projets MakerWorld / Bambu Studio, Printables / PrusaSlicer, Snapmaker Orca, OrcaSlicer et ses variantes, 3MF de logiciels de CAO : exactement les couleurs du modèle (un filament par couleur), la peinture et les plaques sont gardées, et ce sont **tes** réglages qui sont utilisés.

- Version : **0.21.0** (31/12/2026) — voir [CHANGELOG.md](CHANGELOG.md). Il s'appelait Mange-3MF avant la 0.8.0.
- Pour : OrcaSlicer 2.5 (plugins Python), toutes ses imprimantes à filament : changeurs d'outils, une buse avec une boîte à couleurs, plusieurs buses, une seule bobine ([§ 5](#5-toutes-les-imprimantes))
- Langues : les 23 langues d'Orca, du français au japonais (la langue d'Orca par défaut, au choix dans l'onglet : [§ 4.5](#45-langue-de-longlet))
- Auteur : Dragg avec son ami Claude — licence GPL-3.0 ([LICENSE](LICENSE))
- Plugin communautaire, non officiel, sans lien avec Snapmaker, Bambu Lab, Prusa, Flashforge, Creality, Anycubic, Elegoo ou OrcaSlicer. **À utiliser à tes risques et périls** : vérifie toujours le projet converti avant d'imprimer.
- Code, versions et bugs : [github.com/Dragg30000/munch-3mf](https://github.com/Dragg30000/munch-3mf)
- Le plugin te plaît ? [Offre un café à Dragg sur Ko-fi](https://ko-fi.com/dragg) ☕

🎬 **Toutes les fonctionnalités en 2 min 30** (vidéo en anglais, avec musique) :

https://github.com/user-attachments/assets/5a6d2d16-0f6b-48fa-9376-32d3bfab96b2

---

## Sommaire

1. [Le problème](#1-le-problème)
2. [Ce que fait le plugin](#2-ce-que-fait-le-plugin)
3. [Installation et mise à jour](#3-installation-et-mise-à-jour)
4. [Utilisation](#4-utilisation)
5. [Toutes les imprimantes](#5-toutes-les-imprimantes)
6. [Ce qui est gardé, remplacé, retiré](#6-ce-qui-est-gardé-remplacé-retiré)
7. [Limites connues](#7-limites-connues)
8. [Dépannage](#8-dépannage)
9. [Contenu du dossier](#9-contenu-du-dossier)
10. [Soutenir le projet](#10-soutenir-le-projet)

---

## 1. Le problème

Quand on ouvre dans OrcaSlicer un 3MF fait avec un autre logiciel ou pour une autre imprimante (Bambu Studio pour MakerWorld, PrusaSlicer pour Printables, Snapmaker Orca…), les pièces arrivent mais **pas les couleurs ni tes réglages**. Sur la U1, par exemple :

- les filaments de l'auteur sont remplacés par les valeurs par défaut d'Orca : 4 cases (une par tête de la U1), par exemple 4 × « Generic ABS » de la même couleur turquoise. Tout s'affiche de la même couleur ;
- un projet à 7 couleurs perd la peinture des couleurs 5 à 7, parce qu'Orca ne garde que ces 4 cases ;
- l'imprimante, la buse et la plaque changent aussi (par exemple U1 en buse 0.2, profil 0.10, Cool Plate, d'où l'erreur « ABS sur Cool Plate ») ;
- des pièces peuvent changer de plaque ou sortir du plateau.

Sur une Bambu Lab, une Prusa, une Flashforge, une Anycubic ou une Elegoo, l'imprimante, le profil et les filaments de l'auteur arrivent avec le modèle : il faut tout remettre à la main, couleur par couleur.

Pourquoi : Orca ne reconnaît comme « ses » projets que les 3MF signés Bambu Studio ou OrcaSlicer (Snapmaker Orca signe « Snapmaker_Orca »), et les réglages de l'auteur (imprimante Bambu, profils Snapmaker) ne correspondent pas à ton imprimante. Il prend alors ses propres valeurs par défaut.

## 2. Ce que fait le plugin

Munch-3MF ajoute à OrcaSlicer un **onglet « Munch-3MF »**, et un **panneau à côté du plateau** (Préparer et Aperçu) où la U1, la mascotte, réclame les 3MF pas réglés pour ton imprimante ([§ 4.6](#46-la-u1-à-côté-du-plateau)). Il lit le 3MF d'origine **sans passer par l'ouverture d'Orca** et fabrique un vrai projet OrcaSlicer :

- **toutes les imprimantes d'Orca** : changeur d'outils et IDEX (U1, Prusa XL, CORE One INDX, Flashforge Creator 5, Snapmaker J1…), une buse et une boîte à couleurs (Bambu Lab AMS, Prusa MMU3, Flashforge AD5X avec l'IFS, Creality CFS, Anycubic ACE Pro, Qidi Box, Elegoo…), plusieurs buses (Bambu Lab H2D…), une seule bobine ; tes réglages sont mémorisés par imprimante ([§ 5](#5-toutes-les-imprimantes)) ;
- **exactement les couleurs du modèle** : un seul fichier avec toutes les plaques et **un filament par couleur** (7 couleurs donnent 7 filaments). Rien n'est découpé en plusieurs fichiers, aucune couleur n'est fusionnée d'office ;
- **couleurs** : filament de chaque objet et de chaque pièce, peinture (renumérotée filament par filament), modificateurs, plages de couches, changements de couleur ou d'outil par couche, filaments par fonction (parois, remplissage, supports…) ;
- **plaques** : mêmes plaques, mêmes noms, mêmes pièces dessus, replacées sur ton plateau (même position si le plateau est le même, sinon même position par rapport au centre, ou centrées si ça déborde) ;
- **réglages** : les tiens (imprimante, buses, profil de traitement, type de plaque), mémorisés d'un clic dans Orca, un jeu par imprimante. Rien n'est repris des réglages de l'auteur ;
- **profils de filament** : chaque couleur prend un de tes profils, de la même matière, celui dont la couleur est la plus proche, avec ses réglages pour chaque variante de buse (High flow, Standard…). Tu peux en choisir un autre dans l'onglet : ceux de tes réglages mémorisés ou **n'importe lequel de tes préréglages de filament** d'Orca. Les valeurs écrites sont celles, à jour, du préréglage d'Orca du même nom : à l'ouverture, Orca reconnaît tes préréglages ;
- **couleurs** : celles du modèle, ou celle que tu choisis pour un filament ;
- **aperçu des couleurs** : la vignette de chaque plaque est repeinte avec tes couleurs dès que tu en changes une (couleur choisie, fusion, « Tout en une couleur »), dans l'onglet et à côté du plateau ; un clic la montre en grand, avec « Couleurs du modèle » / « Tes couleurs » pour comparer ([§ 4.3](#43-analyser)) ;
- **fusion** : deux couleurs à imprimer avec la même bobine (deux bleus presque pareils…) peuvent aller sur un seul filament, avec le bouton **Fusionner** de leur ligne ; l'onglet le propose de lui-même quand deux couleurs ont la même couleur et la même matière ([§ 4.3](#43-analyser)) ;
- **projets PrusaSlicer** (Printables) : pièces, pièces négatives, modificateurs, peinture, changements de couleur par couche, plages de couches et réglages par objet courants (parois, remplissage…) sont repris ; les **3MF bruts** des logiciels de CAO (Fusion, Onshape…) gardent leurs couleurs (une couleur = un filament) ;
- **préréglages système d'Orca** : en plus de tes profils, la liste de chaque couleur propose ceux qu'Orca te montre pour ton imprimante, rangés par marque ; si le modèle veut du PETG et qu'aucun de tes profils n'en est, le meilleur est choisi d'office, avec une alerte pour le vérifier ;
- **mémoire des choix** : un profil changé à la main pour une couleur revient la fois suivante pour la même couleur et la même matière ;
- **supports de l'auteur** : au choix, une case garde ses supports (type, filament de support), sinon ce sont tes réglages ;
- **qualité, solidité et vitesse de l'auteur** (0.12.0) : au choix, une case par onglet du profil d'impression d'Orca, sinon c'est ton profil ;
- **ordre des filaments** : les couleurs qui ressemblent le plus à tes bobines actuelles prennent leurs cases (les têtes d'un changeur d'outils, les emplacements de ta boîte), les autres suivent ;
- **purge** (imprimante à une buse) : calculée d'après les couleurs du projet converti, comme Orca quand tu changes une couleur ;
- **une seule bobine** : « Tout en une couleur » met toutes les pièces et la peinture sur ton filament ;
- **pièce coupée** (0.17.0) : des morceaux, sur une ou plusieurs plaques, redeviennent une seule pièce, chacun avec sa couleur ; trop grande, elle se réduit d'un clic ([§ 4.9](#49-reconstruire-une-pièce-coupée)).
- **profils d'un autre plugin** (0.17.1, idée de Desterly) : les profils de filament installés par un plugin comme Spooler peuvent être proposés, en cochant leur lot dans les Réglages.
- **dossier d'arrivée** (0.18.2) : un 3MF déposé dans `Téléchargements/Munch/Envoi` (crée le dossier la première fois) est analysé tout seul, puis rangé dans `Téléchargements/Munch`. Sous Windows, l'onglet Munch-3MF passe devant et (0.20) le 3MF est converti puis ouvert dans Orca tout seul après 2 secondes (un clic l'arrête ; s'il y a un choix à faire, Munch-3MF t'attend ; à couper dans les **Réglages**) ; ailleurs, une notification te le dit. Avec plusieurs Orca ouverts, seul le dernier utilisé le prend.
- **une bobine de plus** (0.21, Windows) : Orca cache ses boutons « + » et « − » à côté de **Filament** pour les imprimantes à plusieurs têtes ; Munch-3MF les remontre. Au-delà de 4 filaments, la U1 a besoin de multiACE. À couper dans les **Réglages**.
- **extension de navigateur** (facultative) : [Envoyer à Munch](browser-extension/README.md#-en-français) ajoute aux pages de MakerWorld un bouton qui envoie le modèle directement dans l'onglet (Snapmaker U1, Windows, Chrome / Brave / Edge).

![Ouvert tel quel dans Orca : 4 × Generic ABS. Converti par Munch-3MF : 7 couleurs, 7 filaments](docs/visuals/before_after.jpg)

Le fichier converti est écrit à côté de l'original (ou dans le dossier de ton choix), signé du nom de ton imprimante, par exemple `Mon modèle - U1-by-Dragg.3mf` ou `Mon modèle - P1S-by-Dragg.3mf`. Sous Windows, il s'ouvre ensuite tout seul dans Orca (0.19) ; ailleurs, ouvre-le avec **Fichier › Ouvrir un projet (Ctrl+O)**.

## 3. Installation et mise à jour

**Depuis Orca Cloud** (le plus simple, avec les mises à jour) : dans la fenêtre **Plugins** d'Orca, cherche « Munch-3MF » parmi les plugins d'Orca Cloud et abonne-toi.

**À la main** :

1. Télécharge `mange_3mf_any.py` (dernière version sur [GitHub › Releases](https://github.com/Dragg30000/munch-3mf/releases/latest)). Dans OrcaSlicer, ouvre le menu **Plugins**. Dans la fenêtre Plugins : **Installer un plugin › Installer un plugin local**, puis choisis `mange_3mf_any.py`.
2. Orca affiche les droits demandés par le plugin, accepte-les :
   - lire et écrire dans ton dossier **Téléchargements**, pour lister les 3MF téléchargés et y écrire les fichiers convertis ;
   - lancer des **fils d'exécution** : l'analyse et la conversion tournent en arrière-plan pour ne pas figer Orca.
3. L'onglet **« Munch-3MF »** apparaît au bout de la barre d'onglets, après Préparer, Aperçu, Appareil…

**Mise à jour** (par exemple depuis la 0.1.0) : installe le nouveau fichier de la même façon. Orca prévient que le plugin est déjà installé : choisis d'écraser l'ancien. La 0.1.0 se lançait depuis la fenêtre Plugins (bouton ▶) ; depuis la 0.2.0, c'est un onglet.

Pour un 3MF rangé ailleurs que dans Téléchargements, Orca te demandera l'autorisation au moment de le lire (et d'écrire le fichier converti à côté).

## 4. Utilisation

### 4.1 Mémoriser tes réglages (une seule fois)

Mets Orca sur ton imprimante et tes réglages habituels : imprimante (buse, High flow / Standard), profil de traitement, type de plaque et tes profils de filament (ceux de tes bobines, dans l'ordre de ta boîte : ce sont les profils proposés pour les couleurs des modèles). Le plus simple : ouvre un de tes projets. Puis, dans l'onglet Munch-3MF, clique **Réglages** en haut de l'onglet (ou **Modifier** à côté de tes réglages), puis **« Mémoriser les réglages actuels d'Orca »**. Le plugin enregistre une copie de ces réglages et s'en sert à chaque conversion.

L'accueil de l'onglet les montre comme sur l'imprimante : sur un changeur d'outils, une carte par tête (T1 à T4 sur la U1) avec sa buse et la couleur de sa bobine, les filaments en plus « via multiACE » ; sinon tes bobines reliées à ta buse, ou à tes buses (gauche et droite sur une H2D). Puis l'imprimante, le profil et la plaque.

Plusieurs imprimantes : mémorise les réglages de chacune, voir [§ 4.7](#47-plusieurs-imprimantes).

À refaire quand tu changes de réglages habituels, ou modifie-les directement dans la fenêtre (ci-dessous). Dans la même fenêtre, tu peux aussi choisir **« Réglages actuels d'Orca »** au lieu des réglages mémorisés.

**Modifier sans repasser par Orca** (0.11.0) : dans la fenêtre Réglages, **Modifier** (à côté de « Réglages mémorisés »), ou un clic sur une tête, une bobine, le profil ou la plaque, ouvre une ligne par tête (ou par emplacement de ta boîte) : couleur de la bobine, profil de filament, buse (Standard / High flow) ; puis le profil d'impression et la plaque. Les listes sont celles d'Orca : tes préréglages, ceux d'Orca pour ton imprimante. **Enregistrer** garde les changements dans les réglages mémorisés de cette imprimante (« Modifiés le … ») ; Orca n'est pas touché. Pratique quand tu changes la bobine d'une tête ou que tu passes une tête en High flow.

![« Modifier » dans la fenêtre Réglages : une ligne par tête (couleur, profil de filament, buse), puis le profil et la plaque](docs/captures/17_modifier.png)

Toujours dans la fenêtre Réglages, **« Fichiers convertis »** choisit où les écrire : **à côté du 3MF d'origine** (par défaut), **dans Téléchargements**, ou **dans ce dossier** : colle le chemin d'un dossier (dans l'Explorateur : clic droit sur le dossier › « Copier en tant que chemin d'accès ») puis **OK**. Le choix est gardé et rappelé en bas de l'accueil. Orca peut demander l'autorisation d'écrire dans un dossier hors de Téléchargements. **Fermer** (ou Échap) referme la fenêtre.

**« Lots de préréglages de filament »** (0.17.1, idée de Desterly) : certains plugins (Spooler…) installent leurs profils de filament en « lot », qu'Orca ne compte pas comme les tiens. Cette section, sous « Fichiers convertis », donne une case par lot installé ; coche un lot et ses profils qui vont avec l'imprimante cible sont proposés pour chaque couleur (le fichier converti garde l'identifiant de la bobine). Sans lot installé, la section n'apparaît pas ; sans lot coché, rien ne change.

> Fais-le **avant** d'ouvrir dans Orca un 3MF venu d'ailleurs : à ce moment-là, les réglages actuels d'Orca sont ceux du projet de l'auteur ou ses valeurs par défaut. La fenêtre Réglages l'indique (« viennent du projet ouvert »).

![La fenêtre Réglages](docs/captures/5_reglages.png)

### 4.2 Choisir le 3MF

![L'accueil de l'onglet](docs/captures/1_reglages_et_fichiers.png)

- l'accueil liste les **derniers 3MF de tes Téléchargements**, avec leur origine (Bambu Studio, Snapmaker Orca, OrcaSlicer…), leur imprimante et leur nombre de couleurs (« à convertir » ou « déjà pour ta U1 », « déjà pour ta P1S »…) : clique **Analyser** sur la ligne ;
- ou **glisse un 3MF** sur l'onglet : la U1 dessinée dans « Le 3MF à manger » ouvre la bouche, l'avale, le mâche pendant l'analyse, puis rote les couleurs du modèle (un fichier qui n'est pas un 3MF, elle le recrache). Un clic sur elle ouvre le choix d'un fichier. Un clic pendant le spectacle le coupe ; les animations s'arrêtent si Windows est réglé pour réduire les animations ;
- ou colle le chemin d'un 3MF sous la U1 (dans l'Explorateur : clic droit sur le fichier › « Copier en tant que chemin d'accès »), puis **Analyser** ;
- ou **Parcourir…** (glisser-déposer et Parcourir : fichiers jusqu'à 500 Mo ; un gros fichier est lu par morceaux, la page affiche « Lecture de … (3/7) ») ;
- ou **ouvre-le directement dans Orca** : la U1 apparaît à côté du plateau et propose de le manger ([§ 4.6](#46-la-u1-à-côté-du-plateau)). Si tu as choisi « une notification », c'est une **notification** qui propose « Préparer la conversion dans l'onglet Munch-3MF » : un clic lance l'analyse, et une deuxième notification te dit quand elle est prête. Il ne reste qu'à ouvrir l'onglet (un plugin ne peut pas l'afficher tout seul).

![La U1 a faim : « Miam ! Lâche-le… »](docs/captures/4_glouton.png)

### 4.3 Analyser

Pendant l'analyse, la U1 mâche et la page dit où elle en est. Puis l'analyse remplace l'accueil :

- en titre, le fichier, son nombre de couleurs et de plaques, son origine (logiciel, imprimante, buse, taille du plateau) et ses couleurs numérotées ;
- **Les plaques** : leur vignette (ou leurs couleurs) et leurs couleurs. Depuis la 0.9.0, la vignette est **repeinte avec tes couleurs** : change une couleur, fusionne deux couleurs ou coche « Tout en une couleur », et la pièce change de couleur sur la vignette, ombres et reflets gardés. Les deux boutons **« Couleurs du modèle »** / **« Tes couleurs »**, à côté du titre, comparent avant et après. **Un clic sur la vignette la montre en grand**, avec la liste des couleurs (celle du modèle → la tienne) ; Échap ou ✕ la referme. C'est un aperçu fait sur la vignette du 3MF : proche de la vraie pièce, pas exact. Il est précis pour les projets Bambu Studio (MakerWorld), OrcaSlicer et Snapmaker Orca, qui ont une vignette sans lumière disant quel filament est où. Quand la vignette ne suffit pas (projet PrusaSlicer, 3MF de CAO ou fait par un script, couleurs des filaments inconnues, pas de vignette du tout), Munch-3MF **dessine la plaque lui-même à partir des pièces du modèle** (0.9.1), quelques secondes après l'analyse : chaque pièce dans la couleur de son filament, la peinture comprise, vue de dessus pour une pièce plate, de trois quarts sinon. Une couleur inconnue y est grise. En attendant le dessin, les pastilles de la plaque prennent tes couleurs ;
- **Avant de convertir** : les points à savoir (plus de couleurs que ton imprimante n'en tient, couleurs mélangées, peinture illisible…) ;
- **Couleurs et filaments** : pour chaque filament, la couleur du modèle, les plaques où elle sert, et **le profil de filament** utilisé. La liste a deux parties : **Dans tes réglages** (les cases de tes réglages mémorisés) et **Tes préréglages** (tous tes préréglages de filament d'Orca, dans l'ordre alphabétique comme dans Orca, y compris ceux qui sont aussi dans tes réglages ; ceux prévus pour une autre imprimante sont à part). Une alerte s'affiche si la matière du profil n'est pas celle du modèle ;
- un **même profil peut servir pour plusieurs couleurs** : chaque filament garde la couleur du modèle, quel que soit le profil choisi ;
- **fusionner des couleurs** : deux couleurs du modèle à imprimer avec la même bobine ? Le bouton **Fusionner**, à côté du profil (l'icône seule quand la fenêtre est étroite), ouvre sous la ligne les autres couleurs du fichier ; on les trouve aussi au bout de la liste des profils (**« Fusionner avec »**). La couleur rejoint celle que tu choisis, qui garde son profil et sa couleur (un seul filament pour les deux) et montre « + bleu (séparer) ». Sur une tête (ou un emplacement de ta boîte), une case libre garde sa place, pour que les autres couleurs restent sur leur bobine ; au-delà, les lignes suivantes remontent. **« séparer »** la remet comme l'analyse l'avait proposée. Quand deux couleurs ont la même matière et une couleur presque identique (même avec deux profils différents, par exemple après avoir donné à une ligne la couleur d'une autre), « Avant de convertir » le dit, avec un bouton **« Les fusionner »** ; deux couleurs que tu viens de séparer ne sont plus proposées ;
- **mélanger des filaments** (0.10.0) : tu n'as pas la couleur d'une couleur du modèle ? Le bouton **Mélange** (deux ronds, à côté de « Fusionner ») ouvre la même fenêtre que celle d'OrcaSlicer 2.5 : 2 ou 3 de tes filaments de la même matière (des pastilles de couleur numérotées ; la matière dans l'infobulle ; cliquer un filament déjà pris par l'autre ligne les échange), leurs parts (au moins 10 % chacun ; un curseur pour deux, un triangle pour trois), un **dégradé** du bas vers le haut pour deux filaments (sens, courbe : clic pour ajouter un point, glisser, clic droit pour le retirer ; « Un dégradé par pièce »), et des **mélanges conseillés**, du plus proche au plus loin de la couleur du modèle, que la fenêtre montre à côté de l'**effet obtenu** (calculé comme Orca). La couleur passe à la fin de la liste (Orca range les filaments mélangés après les vrais), avec « mélange de 3 + 1, 30 % / 70 % », **modifier** et **défaire** ; sa place sur une tête devient une case libre, où tu peux mettre une de tes bobines pour le mélange. Les filaments d'un mélange disent « sert au mélange 7 » et ne peuvent plus être fusionnés ni retirés. Le bouton est aussi sur les **couleurs en plus** (**+ Ajouter une couleur**, puis **Mélange**, avec « Couleur voulue » : celle de la ligne) : autant de mélanges que tu veux, prêts pour peindre dans Orca (16 filaments au plus). Dans Orca, c'est un vrai filament mélangé (couches qui alternent, à imprimer avec les filaments choisis) : la couleur se voit surtout sur les côtés ; avec une seule buse (AMS), chaque changement purge ;
- les **cases libres** (les têtes, ou les emplacements de ta boîte, que le modèle n'utilise pas) : leur couleur et leur profil sont au choix, comme pour les autres lignes ;
- **+ Ajouter une couleur** : un filament en plus dans le projet, que le modèle n'utilise pas, pour peindre ou changer la couleur d'une pièce dans Orca ensuite (pratique, Orca ne laisse pas ajouter de filament au projet). Par défaut, la prochaine bobine de tes réglages qui n'est pas encore dans le tableau ; couleur et profil au choix, croix pour le retirer, 16 filaments au plus par fichier. Une couleur en plus ne change pas le G-code tant qu'aucune pièce ne l'utilise ;
- la **pastille de couleur** de chaque filament : clique dessus pour ouvrir le **sélecteur de couleur d'Orca** (0.13.0, le même que dans Orca) : couleurs de base, palette Orca et RAL avec recherche, spectre, hex, opacité, H / S / L et R / V / B, couleurs gardées (l'étoile ; les places libres proposent des **variantes** de ta couleur, rondes : plus foncées, plus claires, teintes voisines), pipette, et **Uni / Dégradé** (un filament en dégradé de 2 à 7 couleurs, écrit comme Orca : il dessine la bobine en dégradé). « Couleur changée », avec un lien pour remettre celle du modèle. Au clavier : Entrée ou Espace sur la pastille, Échap pour refermer ;
- les cases qui ne servent pas, quand le modèle a moins de couleurs que tes têtes (sur un changeur d'outils, Orca garde au moins une case par tête) ;
- la case **« Un fichier par plaque »** (sous « Avant de convertir ») si tu préfères un fichier par plaque, chacun avec les seules couleurs de sa plaque ;
- la case **« Garder les supports de l'auteur »** (si le projet a des supports) : son type de supports, ses filaments de support et d'interface (renumérotés). Décochée, ce sont tes réglages de supports. Tes choix de profils et de couleurs restent quand tu la coches ou la décoches, et le choix est gardé pour les fichiers suivants ;
- les cases **« Garder la qualité / la solidité / la vitesse de l'auteur »** (0.12.0, si le 3MF a ses réglages) : une par onglet du profil d'impression d'Orca, avec l'essentiel chez l'auteur et chez toi (hauteur de couche ; parois et remplissage ; vitesses des parois et du remplissage). Cochée, tout l'onglet vient de l'auteur, sauf ce qui dépend de ton imprimante (pied d'éléphant, arcs, largeurs de ligne en mm avec une autre buse, hauteur de couche hors des limites de ta buse). Les vitesses, accélérations et débits de l'auteur ne dépassent jamais les tiens. Projet PrusaSlicer : Qualité et Solidité seulement. Choix gardé pour les fichiers suivants ;

![Les cases « Garder la qualité / la solidité / la vitesse de l'auteur »](docs/captures/19_auteur.png)

- les **préréglages système d'Orca** : après **« Dans tes réglages »** et **« Tes préréglages »**, la liste propose ceux qu'Orca te montre pour ton imprimante (ceux cochés dans sa fenêtre de choix des filaments), un groupe par marque : **« Préréglages système · Generic »**, **« · Polymaker »**… Le choix d'office reste un de tes profils ; si aucun de tes profils n'a la matière d'une couleur (PETG, TPU…), le meilleur préréglage système de cette matière est choisi d'office (même s'il n'est pas coché dans Orca) et « Avant de convertir » le signale. Un préréglage système choisi est lu en entier dans Orca à la conversion ; vérifie ses températures avant d'imprimer ;
- **« ton choix de la dernière fois »** sous une couleur : le profil que tu avais choisi à la main pour cette couleur (même matière, couleur identique ou presque) lors d'une conversion précédente. Remettre le profil proposé d'office l'oublie ; **Réglages** › **« Oublier mes choix de profils »** les efface tous.

![Analyse d'un projet à 7 couleurs](docs/captures/2_analyse.png)

![« Les fusionner » dans « Avant de convertir », deux bleus sur une seule ligne (« + bleu (séparer) ») et le bouton Fusionner ouvert sur la dernière couleur](docs/captures/11_fusion.png)

![Aperçu des couleurs : l'orange du dragon passé en bleu, sur la vignette et en grand](docs/captures/12_apercu.png)

![Le sélecteur de couleur d'Orca ouvert sur une pastille : couleurs de base, spectre, Uni / Dégradé, couleurs gardées](docs/captures/13_palette.png)

![Fenêtre « Mélange » : la couleur du modèle, l'effet obtenu, les filaments, leurs parts et les mélanges conseillés](docs/captures/14_melange.png)

![Deux couleurs faites en mélange, à la fin de la liste ; leurs filaments disent « sert au mélange »](docs/captures/15_melange_ligne.png)

### 4.4 Convertir et ouvrir

**Convertir** (en bas de l'onglet, le message de suivi s'affiche à côté) écrit le fichier dans le dossier choisi ([§ 4.1](#41-mémoriser-tes-réglages-une-seule-fois)) : par défaut à côté du 3MF d'origine (ou dans Téléchargements s'il venait d'un dossier temporaire ou d'un glisser-déposer). Un nom déjà pris n'est jamais écrasé : `(2)`, `(3)`… sont ajoutés. **Annuler**, à côté de Convertir, ramène à l'accueil sans rien écrire (il marche aussi pendant l'analyse).

Sous Windows (0.19), le projet **s'ouvre tout seul dans Orca**. S'il y a déjà quelque chose sur le plateau, Orca demande quoi faire : choisis **« Ouvrir en tant que projet »** (Orca coche l'autre choix d'office, qui laisserait tes réglages de côté). Un fichier par plaque : chacun a son bouton **Ouvrir dans Orca**. Si rien ne s'ouvre, sers-toi de ce bouton ou des 3 gestes. Sous macOS et Linux, l'onglet affiche **« L'ouvrir dans Orca : 3 gestes »** : **Copier le chemin**, puis dans Orca **Fichier › Ouvrir un projet (Ctrl+O)**, colle le chemin (Ctrl+V) et valide. Tes réglages et les couleurs sont déjà dans le projet. En bas, **Revenir aux couleurs** rouvre l'analyse (pour changer un profil et reconvertir), **Convertir un autre 3MF** ramène à l'accueil.

![Fichier prêt](docs/captures/3_resultat.png)

Avant d'imprimer, vérifie dans Orca :

- les **profils de filament** si un avertissement « le modèle veut du PETG… » est affiché ;
- la **tour d'essuyage**, posée à la place choisie par l'auteur (déplacée comme les pièces) ;
- la position des pièces si un avertissement « trop grande pour ton plateau » est affiché ;
- la **purge** sur une imprimante à une buse : calculée d'après les couleurs, comme Orca (Orca la recalcule si tu changes une couleur).

### 4.5 Langue de l'onglet

L'onglet suit la langue d'Orca, dans ses 23 langues : français, anglais, allemand, espagnol, italien, chinois (simplifié, ou traditionnel pour Taïwan, Hong Kong et Macao), japonais, coréen, russe, ukrainien, polonais, tchèque, portugais du Brésil, néerlandais, suédois, turc, hongrois, catalan, basque, lituanien, thaï et vietnamien (en anglais pour une autre langue). La liste en haut à droite de l'onglet (**Auto**, puis chaque langue écrite dans sa langue : Français, English, Deutsch, 日本語, Русский…) permet d'en choisir une autre ; le choix est gardé. Tout passe dans la nouvelle langue tout de suite, même l'analyse affichée (les profils que tu as choisis à la main sont gardés). Les notifications d'Orca et les noms des fichiers par plaque (`… - U1-by-Dragg - plaque 2.3mf`, `… - U1-by-Dragg - plate 2.3mf`, `… - Platte 2.3mf`…) suivent aussi. L'allemand, l'espagnol, l'italien et les 18 langues ajoutées en 0.7.2 sont traduits par Claude, avec les mots de l'interface d'Orca dans chaque langue : les corrections sont bienvenues.

### 4.6 La U1 à côté du plateau

Quand Orca ouvre un 3MF qui n'est pas réglé pour ton imprimante (celle choisie dans l'onglet ; un projet MakerWorld, Bambu Studio, Snapmaker Orca…), la U1 apparaît dans un **panneau à droite du plateau**, dans Préparer et Aperçu (Orca n'affiche les panneaux des plugins que là) :

1. **« Miam ! »** : elle montre le fichier, son origine et son imprimante. **Le manger** lance l'analyse, avec tes réglages mémorisés (sinon les réglages actuels d'Orca). **Pas maintenant** la range.
2. **« Burp ! »** : une ligne par filament, comme dans l'onglet. Clique la pastille pour changer la couleur (le sélecteur de couleur d'Orca, réduit pour tenir dans le panneau), et choisis le profil de filament parmi tes réglages et tes préréglages. La ligne des **cases libres** s'ouvre pour choisir leur filament ; **+ Ajouter une couleur** ajoute une couleur en plus (la croix la retire). Le bouton **Fusionner** (l'icône à droite de chaque couleur), **« séparer »** et **« Les fusionner »** marchent comme dans l'onglet, et le bouton **Mélange** (deux ronds) aussi (0.10.0 ; la fenêtre prend la largeur du panneau). Au-dessus des couleurs, la **vignette de la plaque repeinte avec tes couleurs** (0.9.0), avec « Couleurs du modèle » / « Tes couleurs » dès qu'une couleur change ; un clic la montre en grand dans le panneau. Les alertes (matière, plus de couleurs que ton imprimante n'en tient…) s'affichent dessous, et « Tout en une couleur » si tu n'as qu'une bobine. **Convertir** écrit le fichier dans le dossier choisi dans les Réglages.
3. Le projet s'ouvre tout seul dans Orca (Windows ; si Orca pose la question, choisis **« Ouvrir en tant que projet »**). Sinon, **« C'est prêt ! »** : le chemin du fichier et **Copier le chemin**, puis **Fichier › Ouvrir un projet (Ctrl+O)**, colle le chemin et valide.

![La U1 dans Préparer : elle réclame le 3MF, tu choisis couleurs et profils, le projet est prêt](docs/captures/6_panneau.png)

Le panneau et l'onglet font le même travail : l'analyse lancée dans le panneau s'affiche aussi dans l'onglet, avec ce qu'il a en plus (vignettes des plaques, « Un fichier par plaque »…), et ce que tu changes d'un côté se retrouve de l'autre.

Tu peux aussi **glisser un 3MF sur le panneau** (ou cliquer « Dépose un 3MF ici » pour le choisir) : même chemin, sans passer par l'onglet. Orca garde la place et la taille du panneau. La croix le ferme ; il revient au prochain 3MF pas réglé pour ton imprimante.

Tu préfères qu'elle reste dans l'onglet ? En bas du panneau, **« Quand un 3MF n'est pas réglé »** : **je viens ici** (par défaut), **une notification** (comme avant la 0.5.3) ou **rien**. Le même choix est dans la fenêtre **Réglages** de l'onglet, avec le bouton **« Mettre la U1 dans Préparer »** pour la faire venir tout de suite. Le panneau demande OrcaSlicer 2.5.1 ou plus.

### 4.7 Plusieurs imprimantes

Tu as plusieurs imprimantes (une U1 et une P1S, par exemple) ? Mémorise les réglages de chacune ([§ 4.1](#41-mémoriser-tes-réglages-une-seule-fois)) : mets Orca sur l'une, **« Mémoriser les réglages actuels d'Orca »**, puis sur l'autre, et recommence. Le plugin garde **un jeu de réglages par imprimante** (le mémoriser à nouveau remplace celui de cette imprimante).

- Sur l'accueil et en haut de l'analyse, **« Pour : P1S · U1 »** choisit l'imprimante pour qui convertir. Une analyse en cours est refaite tout de suite avec ses réglages.
- Dans la fenêtre **Réglages**, une carte par imprimante (date, têtes ou buse et filaments) : coche celle pour qui convertir ; **Retirer** oublie ses réglages.
- La liste des Téléchargements et le panneau de Préparer suivent l'imprimante choisie : « déjà pour ta P1S », « Ce 3MF n'est pas réglé pour ta P1S ».

![Deux imprimantes mémorisées : « Pour : P1S · U1 », et la carte de la P1S, quatre bobines reliées à sa buse](docs/captures/8_imprimantes.png)

![La fenêtre Réglages : une carte par imprimante](docs/captures/9_reglages_imprimantes.png)

### 4.8 Une seule bobine : « Tout en une couleur »

Si tes réglages n'ont qu'un filament (une imprimante sans boîte à couleurs), un modèle à plusieurs couleurs propose la case **« Tout en une couleur »** (sous « Avant de convertir », et dans le panneau) : une seule ligne, **toutes les couleurs**, et toutes les pièces et la peinture passent sur ton filament, avec sa couleur (ou celle que tu choisis). Décochée, chaque couleur garde son filament : il faudra changer de bobine pendant l'impression.

![« Tout en une couleur » : une seule ligne pour les trois couleurs du modèle](docs/captures/10_une_couleur.png)

### 4.9 Reconstruire une pièce coupée

Un modèle coupé en morceaux (souvent une couleur par morceau, pour les imprimer l'un après l'autre) peut redevenir **une seule pièce**, chaque morceau à sa place avec sa couleur, à imprimer d'un bloc sur un changeur d'outils.

- **Par la vue d'assemblage** : quand le 3MF (Bambu Studio, Orca) montre dans sa vue « Assemblage » des morceaux d'une même plaque qui se touchent mais sont posés autrement sur la plaque, « Avant de convertir » le propose : clique sur **« Reconstruire »**.
- **À la main, sur toutes les plaques** : « Une pièce coupée en morceaux ? **Reconstruire…** ». La fenêtre montre les morceaux de toutes les plaques (une figurine exportée en plusieurs STL a souvent un morceau par plaque), avec **« Tout cocher / Tout décocher »**. Le premier coché reste en place. Quand le 3MF garde la position d'origine de chaque morceau (Bambu Studio et Orca la gardent à l'import d'un STL) et que les morceaux se touchent, ils y sont remis exactement ; sinon Munch-3MF les emboîte par leurs faces de coupe, et le dit quand elles ne collent pas (moins de 80 %).
- La pièce est posée sur la plaque à la place du premier morceau et son aperçu est redessiné, même pour un modèle très détaillé, pour pouvoir la colorier. Une barre montre l'avancement ; la U1 fait la fête quand c'est fini.
- **Trop grande pour ton imprimante ?** « Avant de convertir » donne sa taille et celle de ton imprimante, avec un bouton **« Réduire à … % »** : la pièce est réduite pour tenir, toujours posée sur la plaque.
- **« Défaire »** annule la dernière étape. Une pièce reconstruite s'imprime d'un bloc : vérifie l'aperçu et les supports.

![Reconstruire une pièce coupée : les morceaux de toutes les plaques](docs/captures/22_fenetre.png)

![La pièce reconstruite, son aperçu et « Réduire à … % »](docs/captures/23_reconstruite.png)

## 5. Toutes les imprimantes

Le projet converti est fait pour **l'imprimante de tes réglages**, quelle qu'elle soit : toutes les imprimantes à filament d'Orca. Le plugin reconnaît quatre familles dans ses réglages d'Orca :

| Famille | Exemples | Ce que fait le plugin |
|---|---|---|
| **Changeur d'outils** (une tête par filament) | Snapmaker U1, Prusa XL 5T, Prusa CORE One INDX 4T et 8T, Flashforge Creator 5 et 5 Pro, WonderMaker ZR Ultra ; IDEX et doubles têtes : Snapmaker J1, Artisan, A350 Dual, UltiMaker S5, RatRig V-Core 4 IDEX, Z-Bolt Dual… | Une carte par tête ; les couleurs vont aux têtes dont la bobine leur ressemble le plus ; Orca garde au moins une case par tête. |
| **Une buse et une boîte à couleurs** | Bambu Lab A1, P1S, P2S, X1, H2S (AMS) ; Prusa MK4, MK4S, CORE One avec MMU3 ; Anycubic Kobra 3 V2, S1, X (ACE Pro) ; Elegoo Centauri Carbon ; Flashforge AD5X (IFS) ; Creality K1C, K2, Hi (CFS) ; Qidi Q2, X-Plus 4 (Qidi Box) ; Voron et autres Klipper avec ERCF ou Box Turtle ; Co Print ChromaSet… | Tes bobines (dans l'ordre de tes réglages, celui de ta boîte) reliées à ta buse ; les couleurs vont dans les emplacements dont la bobine leur ressemble le plus ; la purge entre couleurs est calculée comme Orca. |
| **Plusieurs buses** | Bambu Lab H2D, H2C, X2D ; Raise3D Pro3 | Chaque emplacement garde la buse prévue dans tes réglages ; purge calculée pour chaque buse. |
| **Une seule bobine** | Prusa MINI, MK4S ou CORE One sans boîte, Flashforge Adventurer 5M, ou tes réglages avec un seul filament | Case **« Tout en une couleur »** ([§ 4.8](#48-une-seule-bobine--tout-en-une-couleur)). |

La **Bambu Lab H3C** (9 têtes) et la **P3C** ne sont pas encore dans Orca 2.5.3 : le plugin est prêt pour le jour où Orca aura leurs profils (testé avec des profils imités). Le fichier converti est signé du nom de ton imprimante : `Mon modèle - P1S-by-Dragg.3mf`. Depuis la 0.7.1, Flashforge et une quarantaine d'autres imprimantes (Creality avec la CFS, Qidi avec la Box, IDEX, Voron, UltiMaker, Raise3D, Sovol…) sont vérifiées avec leurs vrais profils d'Orca, 76 en tout depuis la 0.7.3 (profils d'Orca 2.5.3, avec la Prusa MK4S MMU3 HF, l'Anycubic Kobra 3 Max V2 et la Qidi X-Max 4).

### Plus de couleurs que ton imprimante n'en tient

Le projet converti a toujours **un filament par couleur**. Si ton imprimante en tient moins à la fois, « Avant de convertir » le dit :

- **Snapmaker U1** : Orca accepte plus de filaments que de têtes et **attribue les têtes** au tranchage. Au-delà de 4 filaments, le G-code utilise aussi `T4`, `T5`… : l'imprimante doit savoir les traiter, par exemple avec les têtes virtuelles de **multiACE**, dont le Preflight va chercher les bobines dans les ACE. Sans ça, coche **« Un fichier par plaque »** : chaque fichier n'a que les couleurs de sa plaque (4 au plus pour la plupart des modèles) ;
- **autres changeurs d'outils** : « 6 filaments pour 5 têtes » ; coche **« Un fichier par plaque »** si chaque plaque tient sur tes têtes ;
- **une buse et une boîte** : « 7 couleurs pour 4 emplacements » (le nombre de filaments de tes réglages) : charge plus de bobines (une boîte de plus), ou un fichier par plaque ;
- **une seule bobine** : coche **« Tout en une couleur »**, ou change de bobine pendant l'impression.

**« Avec mes bobines »** (0.16.0) : quand le modèle a plus de couleurs que tes têtes, « Avant de convertir » le propose. Chaque tête garde la bobine de tes réglages ; une couleur proche d'une bobine va sur sa tête (deux couleurs sur la même bobine sont fusionnées) ; les autres deviennent des **mélanges de tes bobines** (filaments mélangés d'OrcaSlicer 2.5), avec leur ressemblance : bonne, moyenne ou loin. Change une couleur et les mélanges sont refaits ; un mélange retouché (« modifier ») reste le tien, « recalculer » le remet en automatique. **« Défaire »** remet le plan d'avant.

**Pauses pour changer de bobine** (0.16.0, U1 ou autre changeur d'outils **sans multiACE**) : quand les couleurs en trop ne viennent que de changements de couleur par hauteur, coche l'option : elles passent sur tes têtes et l'impression fait une pause une couche avant chaque changement de bobine, avec le message « T1 : vert ». L'option n'apparaît que dans ce cas.

Exemple : des Pokéballs en 7 couleurs sur 6 plaques (noir ; blanc ; rouge ; blanc + violet + rose ; jaune + noir ; bleu + rouge) donnent **un fichier de 7 filaments** et 6 plaques.

Deux limites d'Orca :

- sur un changeur d'outils, il garde **au moins un filament par tête** (4 sur la U1). Un modèle à 2 couleurs a donc 4 cases, dont 2 inutilisées : elles restent tes bobines actuelles ;
- il ne sait **peindre que 16 filaments** : au-delà, la peinture des couleurs 17 et plus est perdue (l'analyse le signale).

Les couleurs mélangées (Full Spectrum de Snapmaker Orca, filaments mixtes d'Orca) deviennent des couleurs pleines, chacune avec son filament.

## 6. Ce qui est gardé, remplacé, retiré

| | |
|---|---|
| **Gardé** | Géométrie, objets et pièces, pièces négatives, modificateurs, bloqueurs / forceurs de supports, peinture de couleur (renumérotée), peinture des supports, de la couture et de la peau floue, plages de couches et hauteurs de couches variables, changements de couleur / d'outil par couche, réglages par objet ou par pièce (parois, remplissage…), noms des plaques, verrouillage, ordre d'impression par plaque, mode vase par plaque, découpes, oreilles de bordure, images et description du modèle (MakerWorld), position de la tour d'essuyage, supports de l'auteur si tu coches la case, sa qualité, sa solidité et sa vitesse si tu coches les cases. |
| **Remplacé par tes réglages** | Imprimante, buses, profil de traitement, type de plaque. Filaments : un par couleur du modèle, avec un de tes profils (même matière, couleur la plus proche, ton choix de la dernière fois, ou celui que tu choisis) ou, s'il n'y en a aucun de cette matière, un profil d'Orca pour ton imprimante ; variantes de buse comprises. |
| **Retiré** | Vignettes et G-code de l'auteur (Orca les refait), profils embarqués de l'auteur, répartition filaments / buses de l'auteur (la tienne est gardée), type de plaque par plaque, ordre des filaments par plaque, couleurs mélangées de tes réglages. |

## 7. Limites connues

- **Version 0.15.6** : plus de fenêtre « G-codes modifiés » non plus avec un profil sans parent (profil Snapmaker, par exemple).
- **Version 0.15.5** : plus de fenêtre « G-codes modifiés » à l'ouverture d'un fichier converti.
- **Version 0.15.4** : tes profils de filament et de traitement restent les tiens à l'ouverture du fichier converti dans Orca (avant, Orca pouvait les remettre à leur profil parent : profil marqué modifié ou copie « (projet) »).
- **Version 0.15.3** : lisible quand OrcaSlicer est en thème clair (Munch-3MF garde ses couleurs sombres au lieu de les mélanger à celles d'Orca). Un thème clair pour Munch-3MF viendra plus tard.
- **Version 0.15.2** : plus de message « La configuration peut être générée par une version plus récente d'Orca Slicer » à l'ouverture d'un fichier converti depuis Bambu Studio : les mots de Bambu Studio qu'Orca ne connaît pas sont traduits (épaisseur de la coque verticale, supports arbre organique, treillis 2D…), donc tu as les vrais réglages de l'auteur et pas ceux qu'Orca mettait par défaut.
- **Version 0.15.0** : choisis le **numéro de chaque filament** (clic sur le numéro d'une couleur, pour suivre tes emplacements, un BMCU par exemple) ; le profil de filament choisi apporte **tous** ses réglages, ceux hérités de son parent compris.
- **Version 0.14.1** : l'endroit où va le fichier converti est toujours dit : un fichier glissé arrive sans son dossier (il va dans Téléchargements, colle son chemin pour l'avoir à côté) ; un dossier où Orca ne laisse pas écrire le plugin renvoie aussi vers Téléchargements, avec la raison.
- **Version 0.14.0** : nouveau dessin, le même que multiACE Bridge (polices, cartes, couleurs), l'état à côté du nom (*a faim*, *mâche*, *tes couleurs*, *projet prêt*) et un bouton **Proposer une évolution** (il ouvre une issue GitHub déjà remplie, tu l'envoies toi-même) ; 332 conversions de bout en bout testées sur 83 imprimantes.
- **Version 0.13.1** : vérifiée avec le code et les profils d'OrcaSlicer 2.5.3 ; testée hors d'OrcaSlicer, avec les vrais profils de 76 imprimantes d'Orca 2.5.3 (Bambu Lab, Prusa, Flashforge, Creality, Qidi, Anycubic, Elegoo, Snapmaker, UltiMaker, Raise3D, Voron, RatRig, Sovol…) (vrai 3MF MakerWorld, vrai projet PrusaSlicer, projets Bambu Studio, PrusaSlicer, Snapmaker Orca et CAO fabriqués pour les tests, réglages et préréglages façon Orca 2.5.1 avec variantes de buse, faux OrcaSlicer, onglet et panneau rendus dans Chrome en français et en anglais, l'onglet aussi en russe, japonais, chinois, thaï, lituanien et hongrois). Les traductions de la 0.7.2 n'ont pas encore été relues par des gens qui parlent ces langues (les noms des onglets et du menu d'Orca sont ceux de sa traduction depuis la 0.7.3). La 0.4.0 a tourné dans un vrai Orca 2.5.1 (onglet, analyse, noms de profils propres) ; la 0.5.0 aussi (nouvelle interface, analyse, choix des profils), puis le panneau de Préparer. La conversion à plus de 4 filaments, et pour les imprimantes autres que la U1, restent à essayer sur une vraie imprimante : les retours sont bienvenus. Bambu Lab H3C et P3C : prêtes quand Orca aura leurs profils.
- Projets **PrusaSlicer** : les réglages par objet peu courants (peau floue…) ne sont pas repris, une alerte les nomme ; les projets pour imprimante résine (SLA) sont refusés. La conversion PrusaSlicer reste à essayer dans un vrai Orca.
- Fichiers **déjà tranchés** (`.gcode.3mf`, `.bgcode`) : refusés, ils ne contiennent pas le modèle.
- **Matières** : si ni tes profils ni ceux d'Orca pour ton imprimante n'ont la matière du modèle, le plugin te prévient mais ne crée pas de profil.
- Les **supports de l'auteur** ne sont repris que si tu coches la case ; leur largeur de ligne, leurs vitesses et leur ventilation restent les tiennes.
- Sous macOS et Linux, Munch-3MF ne peut ni ouvrir le projet converti tout seul (Ctrl+O), ni afficher son onglet. Sous Windows, si la préférence « Comportement du chargement » d'Orca est sur la géométrie seulement, ouvre le projet avec Ctrl+O.
- Le **panneau** n'existe que dans Préparer et Aperçu, et Orca le montre dans les deux : il ne peut pas se limiter à l'un des deux.

## 8. Dépannage

| Message ou souci | Que faire |
|---|---|
| « Il me faut tes réglages… » | Choisis ton imprimante et tes profils dans Orca (ou ouvre un de tes projets), puis **Réglages** › « Mémoriser les réglages actuels d'Orca ». |
| « le projet ouvert n'a pas d'imprimante à filament » | Orca est sur une imprimante résine : choisis ton imprimante à filament avant de mémoriser. |
| Le fichier converti n'est pas pour la bonne imprimante | Choisis-la à côté de **« Pour : »** (accueil ou analyse) ou dans **Réglages**, puis convertis à nouveau. Elle n'y est pas ? Mémorise ses réglages ([§ 4.7](#47-plusieurs-imprimantes)). |
| « le projet de référence doit venir d'OrcaSlicer » | Version 0.2.0 ou plus ancienne : passe à la 0.2.1 (OrcaSlicer 2.5.1 signe ses projets « BambuStudio-02.08.01.55 »). |
| « Accès refusé par Orca : … » | Le fichier est hors de Téléchargements et l'autorisation a été refusée. Mets le fichier dans Téléchargements, glisse-le dans l'onglet, accepte la demande d'Orca, ou gère les droits dans la fenêtre **Plugins** (fiche du plugin). |
| Le fichier converti va dans Téléchargements, pas à côté du 3MF d'origine | Un fichier glissé sur l'onglet ou le panneau, ou choisi avec **Parcourir**, arrive sans son dossier : glisse-le plutôt sur le **plateau d'Orca** (ou Fichier › Ouvrir) et clique **Le manger**, ou colle son chemin. Ou choisis **Dans ce dossier** dans les Réglages pour tout avoir au même endroit. Hors de Téléchargements, Orca doit aussi donner l'accès complet au plugin (fenêtre **Plugins**, fiche du plugin) ; sans lui, le fichier est enregistré dans Téléchargements et le message nomme le dossier refusé. |
| « Fichier trop gros pour être lu ici » | Fichier de plus de 500 Mo glissé ou choisi avec Parcourir : mets-le dans Téléchargements ou colle son chemin (pas de limite dans ces deux cas). |
| « Le fichier n'est pas arrivé en entier » | La lecture d'un fichier glissé a été interrompue : glisse-le à nouveau. |
| L'onglet n'est pas dans la bonne langue | Choisis-la dans la liste en haut à droite de l'onglet (**Auto** suit la langue d'Orca). |
| La U1 n'apparaît pas dans Préparer | Elle ne vient que pour un 3MF pas réglé pour ton imprimante (celle choisie dans l'onglet), et si **Réglages** › « Quand Orca ouvre un 3MF pas réglé pour ton imprimante » est sur « la U1 apparaît à côté du plateau ». Si elle mâche déjà un autre 3MF, c'est une notification. **« Mettre la U1 dans Préparer »** (dans les Réglages) la fait venir. |
| « cet OrcaSlicer ne sait pas afficher le panneau » | Il faut OrcaSlicer 2.5.1 ou plus. En attendant, choisis « une notification seulement » dans les **Réglages**. |
| Le panneau prend trop de place | Change sa taille ou sa place : Orca les garde. Ou choisis **une notification** ou **rien** en bas du panneau. |
| « projet PrusaSlicer pour une imprimante résine », « déjà tranché » | Voir [§ 7](#7-limites-connues). |
| Un profil revient tout seul pour une couleur | C'est la mémoire des choix (« ton choix de la dernière fois ») : choisis le bon profil, il sera retenu à la place, ou **Réglages** › « Oublier mes choix de profils ». |
| L'onglet n'apparaît pas | Vérifie dans la fenêtre Plugins que Munch-3MF est chargé et activé. S'il y a beaucoup d'onglets de plugins, les derniers passent dans le menu ▾ au bout de la barre (le nombre visible se règle dans les préférences d'Orca). |
| Noms de profils à rallonge « …(un projet.3mf) » | Ce sont des copies qu'Orca crée quand les réglages d'un projet diffèrent de tes préréglages. Depuis la 0.4.0, le plugin écrit les valeurs de tes préréglages d'Orca : Orca les reconnaît. Pour nettoyer tes réglages mémorisés, ouvre un de tes projets propres (ou choisis tes préréglages dans Orca), puis **Réglages** › « Mémoriser les réglages actuels d'Orca ». |
| « Dossier introuvable » | Le chemin collé dans **Réglages** › « Fichiers convertis » n'existe pas : vérifie-le (sans guillemets ni nom de fichier au bout). |
| Couleurs ou pièces bizarres dans le projet converti | Ouvre une [issue sur GitHub](https://github.com/Dragg30000/munch-3mf/issues) avec le lien du modèle (MakerWorld…) et une capture de l'onglet. Le plugin note les erreurs dans `erreurs.log`, dans son dossier de stockage (sous `%APPDATA%\OrcaSlicer\orca_plugins\`). |

## 9. Contenu du dossier

| Fichier | Rôle |
|---|---|
| `mange_3mf_any.py` | Le plugin (le seul fichier à installer dans Orca). |
| `LISEZMOI.md` | Ce mode d'emploi (en français). |
| `README.md` | Présentation en anglais (page d'accueil du dépôt GitHub). |
| `GUIDE.md` | Ce mode d'emploi en anglais. |
| `CHANGELOG.md` | Historique des versions. |
| `docs/FONCTIONNEMENT.md` | Fonctionnement détaillé (formats 3MF, peinture, plaques, plan des couleurs, réglages du projet) pour reprendre le code. |
| `docs/captures/` | Captures de l'onglet (accueil, analyse, fichier prêt, U1 gourmande, fenêtre Réglages, deux imprimantes, « Tout en une couleur », fusion de couleurs) et du panneau de Préparer, en anglais dans `docs/captures/en/`. |
| `docs/visuals/` | Visuels pour Orca Cloud et GitHub (bannière, avant / après, captures mises en scène, la U1 gourmande en GIF). |
| `docs/visuals/logo/` | Le logo : icône (SVG, PNG 512), mascotte sans fond, logo en largeur pour fond sombre ou clair, icône de l'onglet. |
| `browser-extension/` | L'extension facultative « Envoyer à Munch » : zip à télécharger, source et mode d'emploi. |
| `tests/` | Tests automatiques (sans Orca) : `python tests/run_all.py`. Voir [tests/README.md](tests/README.md). |
| `LICENSE` | Licence GPL-3.0. |
| `OFL.txt` | Licence des polices de l'interface (Hubot Sans et Mona Sans de GitHub, SIL OFL 1.1). |

## 10. Soutenir le projet

Munch-3MF est gratuit. S'il te fait gagner du temps, tu peux offrir un café à Dragg sur **[Ko-fi](https://ko-fi.com/dragg)** ☕ (« Copier le lien » en haut de l'onglet). Les retours aident tout autant : une [issue](https://github.com/Dragg30000/munch-3mf/issues) avec le lien d'un modèle qui se convertit mal, une capture, une idée.
