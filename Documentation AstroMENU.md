# Documentation de menu\_astro (version 16)

Frontend de lancement de jeux d’arcade pour borne CRT 320×240, avec volets coulissants, pilotable à la manette ou au clavier.

## 1. Présentation

menu\_astro affiche la liste des jeux de l’émulateur choisi (MAME, GroovyMAME…), avec le titre et la capture d’écran (snap) du jeu en surbrillance. Quatre volets coulissent par-dessus l’écran (gauche, droite, haut, bas) pour filtrer, trier, régler et administrer la borne. Un seul volet est ouvert à la fois.

Fonctions principales :

- liste des jeux filtrée selon l’orientation (YOKO horizontal / TATE vertical) ;
- une seule ligne par famille de clones, avec un cadre pour choisir le clone à lancer ;
- arborescence Types / Sous-types, tri, choix de la police et de sa taille ;
- plusieurs émulateurs, avec un fichier CSV de jeux par émulateur ;
- filtre par état d’émulation (good / imperfect / preliminary) ;
- ajout de roms depuis une clé USB, effacement de roms, effacement des hiscores, récupération des enregistrements INP ;
- réglage de l’overscan, écran de veille (noir ou slideshow), reboot de la borne ;
- majuscules colorées et nombreux réglages d’affichage modifiables dans le code.

## 2. Installation et lancement

### 2.1 Fichiers attendus

Par défaut, tout est cherché à côté du script :

| Élément | Emplacement par défaut | Rôle |
| --- | --- | --- |
| CSV des jeux | dossier du script (`--csv-dir`) | un CSV par émulateur, nommé dans la table `EMULATORS` |
| Snaps | `./snap/<nom>.png` (`--snaps`) | image affichée pour le jeu |
| Titles | `./titles/<nom>.png` (`--titles`) | écran-titre du jeu |
| Polices | `./ttfonts/` (`--fonts`) | fichiers `.ttf` / `.otf` |
| Police de l’interface | `ttfonts/Px437_IBM_CGA.ttf` | police fixe des volets, en-tête et pied de page |
| Scripts | `./scripts/` (`--scripts`) | scripts des actions de type « script » |
| Son de lancement | `./start.wav` (`--start-sound`) | joué avant le lancement d’un jeu |
| Préférences | `~/.config/crtmenu/state.json` (`--state`) | réglages mémorisés |
| Générateur de CSV | `gen_csv.py` dans le dossier des CSV | régénération depuis le menu |
| Catégories | `catver.ini` dans le dossier des CSV | types et sous-types |
| Export XML | `<nom du binaire>.xml` dans le dossier des CSV | par exemple `mame64_0217.xml` |

Au démarrage, le menu affiche dans le terminal des avertissements pour tout élément manquant (CSV, binaire d’émulateur, dossiers, polices, son). Il s’arrête seulement si aucun CSV n’est trouvé.

### 2.2 Options de la ligne de commande

| Option | Effet |
| --- | --- |
| `--csv-dir DOSSIER` | dossier des CSV (et de `gen_csv.py`, `catver.ini`, XML) |
| `--snaps DOSSIER` | dossier des snaps |
| `--titles DOSSIER` | dossier des titles |
| `--fonts DOSSIER` | dossier des polices |
| `--scripts DOSSIER` | dossier des scripts d’actions |
| `--start-sound FICHIER` | son joué au lancement d’un jeu |
| `--state FICHIER` | fichier des préférences |
| `--windowed` | affiche le menu dans une fenêtre (pour tester) |
| `--debug-joy` | affiche dans le terminal les événements manette (numéros de boutons et d’axes) |

Exemple : `python3 menu_astro16.py --windowed` pour tester sur un ordinateur.

### 2.3 Configuration de base dans le code

Les réglages se trouvent en haut du script. Les plus importants :

- `EMULATORS` : liste des émulateurs, chacun avec un libellé, le chemin du binaire, des paramètres supplémentaires et le nom du CSV. Dans les paramètres, `%s` est remplacé par le nom du jeu (exemple : `-record %s.inp`). Pour ajouter un émulateur, ajouter une ligne.
- `ACTIONS` : les entrées du volet droit. Pour ajouter une action, ajouter une ligne.
- `BTN_VOLET_*` et `BTN_LAUNCH` : numéros des boutons de la manette (tels qu’affichés par `jstest`).
- `USB_MOUNT`, `USB_DEVICE`, `ROMS_DIRS_DEFAULT`, `HI_*`, `INP_*` : chemins utilisés par les fonctions USB, roms, hiscores et INP.

## 3. Organisation de l’écran

- **En-tête** (haut) : titre de la liste affichée (par exemple « Tous les jeux (123) »).
- **Liste des jeux** (à gauche) : noms simplifiés, c’est-à-dire sans le texte entre parenthèses.
- **Images** (à droite) : title et snap du jeu en surbrillance. En mode TATE, elles sont côte à côte en bas.
- **Pied de page** : informations sur le jeu en surbrillance (année, éditeur) et mode de tri en cours (« Tri : Nom »).
- **Quatre volets** coulissants : gauche, droit, haut, bas.
- **Ascenseur** : un fin curseur vert sur le bord de la liste.

Les lignes de la liste affichent des titres de section (types, éditeurs, années, résolutions) selon le tri choisi.

## 4. Commandes

### 4.1 Manette

Les numéros de boutons sont modifiables dans le code (valeurs par défaut ci-dessous).

| Commande | Effet |
| --- | --- |
| Haut / Bas | ligne par ligne (liste, arborescence, actions ou choix selon le contexte) |
| Gauche / Droite | page par page dans la liste ; dans le volet haut : choix du tri ; dans le volet bas : choix du bouton |
| Bouton 1 | ouvre / ferme le volet gauche |
| Bouton 4 | ouvre / ferme le volet droit |
| Bouton 5 | ouvre / ferme le volet haut |
| Bouton 0 | ouvre / ferme le volet bas |
| Bouton 3 | valide (voir ci-dessous) |

La croix directionnelle (hat) et l’axe du joystick sont tous deux gérés, avec répétition automatique quand on maintient la direction.

### 4.2 Clavier

| Touche | Effet |
| --- | --- |
| Flèches | comme la manette |
| PageUp / PageDown | page par page |
| F1 / F2 / F3 / F4 | volets gauche / droit / haut / bas |
| Entrée ou Espace | comme le bouton 3 |
| Échap | ferme le cadre ou le volet ouvert ; s’il n’y en a pas, quitte le menu |

### 4.3 Rôle du bouton 3

Le bouton 3 agit selon ce qui est ouvert, dans cet ordre :

1. un assistant ou un pop-up (ajout de roms, hiscores, état des roms, reboot…) : valide l’étape ou le choix en cours ;
2. le réglage de l’overscan : déplace un bord ou enregistre ;
3. le réglage de l’écran de veille : applique le choix ;
4. la liste des émulateurs : choisit l’émulateur ;
5. le cadre des clones : lance l’entrée choisie, ou ferme le cadre sur « Annuler » ;
6. le volet gauche, droit ou bas : valide l’élément choisi ;
7. sinon, sur la liste : si le jeu a des clones, ouvre le cadre des clones ; sinon lance le jeu.

Pour ranger un volet, un cadre ou un pop-up, on rappuie sur le bouton du volet (ou sur Échap).

## 5. La liste des jeux

### 5.1 Navigation

Haut/Bas déplace d’une ligne, Gauche/Droite (ou PageUp/PageDown) d’une page. Le snap et le title changent en direct.

### 5.2 Familles de clones

Une famille (un jeu parent et ses clones) n’apparaît qu’une fois dans la liste, représentée par le parent s’il est présent, sinon par le premier jeu par titre. Quand le jeu en surbrillance a des clones, le bouton 3 ouvre le **cadre des clones** :

- chaque ligne est le nom du zip suivi des précisions de la description (par exemple `3wondersu (USA 910520)`) ;
- les images suivent la ligne en surbrillance ;
- la dernière ligne, « Annuler », ferme le cadre ;
- un second appui sur le bouton 3 lance l’entrée choisie.

### 5.3 Lancement d’un jeu

Quand un jeu est lancé : le son `start.wav` est joué en entier, l’écran du menu est libéré pour l’émulateur, puis la commande est exécutée. Elle est construite à partir de la colonne `cmd` du CSV (par défaut `{mame} {name}`) et des paramètres de l’émulateur. Au retour du jeu, le menu se réaffiche, volets fermés.

## 6. Volet gauche : arborescence

Il liste « Tous les jeux », puis les types avec le nombre de jeux de chacun. Le volet s’adapte à la largeur de son contenu.

- **Haut / Bas** : déplacent le curseur ; **Gauche / Droite** : page par page.
- **Bouton 3 sur un type replié** : le déplie et affiche ses sous-types.
- **Bouton 3 sur un type déjà déplié** : charge tous les jeux du type et range le volet.
- **Bouton 3 sur un sous-type** : charge ses jeux et range le volet.
- **Bouton 3 sur « Tous les jeux »** : supprime le filtre.

Une petite flèche pixel indique l’état du type : vers la droite s’il est replié, vers le bas s’il est déplié.

## 7. Volet haut : tri

Gauche / Droite choisit le tri, appliqué en direct :

| Tri | Résultat |
| --- | --- |
| Nom | ordre alphabétique des titres |
| Type | par sous-catégorie, avec des titres de section ; proposé seulement quand la liste montre tous les jeux ou un type entier |
| Éditeur | groupé par éditeur |
| Année | groupé par année |
| Résolution | groupé par résolution (numérique, puis Vector, puis « Inconnu ») |

Le tri en cours est rappelé en bas à droite de l’écran.

## 8. Volet bas : police

Trois boutons, choisis avec Gauche / Droite et validés avec le bouton 3 :

- **Changer font** : passe à la police suivante du dossier des polices ;
- **Plus** / **Moins** : taille du texte de la liste (de 6 à 28 pixels).

Ces réglages ne concernent que la liste des jeux et le volet gauche. La police de l’interface (volets, en-tête, pied de page) est fixe. Le choix est mémorisé.

## 9. Volet droit : actions

Haut / Bas choisit l’action, le bouton 3 la lance. Les actions, dans l’ordre :

### 9.1 Passer en TATE / Passer en YOKO

Bascule l’orientation du menu (en TATE, l’image est tournée de 90° pour un écran vertical). La liste suit : seuls les jeux dont la colonne `mode` est celle de l’orientation (ou vide) sont affichés. Si `TATE_SCRIPT` ou `YOKO_SCRIPT` est défini dans le code, ce script bash est exécuté après le changement (il reçoit « tate » ou « yoko »). L’orientation est mémorisée.

### 9.2 Changer d’émulateur

Ouvre une petite liste des émulateurs de la table `EMULATORS`. Le bouton 3 choisit l’émulateur : son CSV est chargé, la liste reconstruite, et le nombre de jeux affiché. Le choix est mémorisé. Si le CSV est introuvable, l’émulateur actuel est conservé et un message l’indique.

### 9.3 État des roms

Pop-up à trois cases : `good`, `imperfect`, `preliminary` (colonne `status` du CSV). Le bouton 3 coche ou décoche la case sous le curseur, et la liste se met aussitôt à jour pour masquer les jeux des états décochés. « Valider » ferme le pop-up. Au moins un état doit rester coché. Le choix est mémorisé. Les jeux sans statut (ancien CSV) sont toujours affichés. Si un parent est masqué mais qu’un de ses clones est affiché, le clone représente la famille.

### 9.4 Ajouter des roms

Assistant d’ajout de roms depuis une clé USB :

1. **Insertion** : le menu demande d’insérer la clé ; « Monter la clé » la monte (en lecture seule) sur `USB_MOUNT`.
2. **Navigateur** : on parcourt la clé. `..` remonte, un dossier s’ouvre avec le bouton 3, et le bouton 3 sur un `.zip` le coche ou le décoche. La barre de boutons s’atteint en dépassant le début ou la fin de la liste : **Valider (n)**, **Transférer (n)** et **Annuler**.
3. **Valider** : demande « Copier pour… » TATE ou YOKO et mémorise le lot. On peut préparer plusieurs lots.
4. **Transférer** : copie tous les lots dans les dossiers de roms, avec une jauge de progression. Les erreurs éventuelles sont listées.
5. **Régénération du CSV** : le menu demande si le romset est **split** ou **merged**, puis pour quels émulateurs régénérer le CSV (cases à cocher, puis « Lancer la génération »).
6. **Fin** : la clé est démontée, un message invite à la débrancher, et la liste est rafraîchie en gardant si possible le jeu et le filtre.

Si on quitte l’assistant alors qu’une sélection ou des lots sont en attente, une confirmation « Abandonner ? » est demandée.

### 9.5 Récupérer les INP

Copie sur une clé USB tout le dossier `inp` (sous-dossiers compris), situé dans le dossier parent des dossiers de roms. Déroulement : insertion de la clé, montage en écriture, copie dans `<clé>/inp` avec une jauge, démontage, puis message « La clé est démontée. Vous pouvez la retirer. » Les fichiers déjà présents sur la clé sont écrasés. Le menu vérifie la place disponible avant de copier. Les erreurs sont listées.

### 9.6 Effacer les HISCORES

Cherche dans le dossier `hi` (à côté des dossiers de roms) les fichiers `.hi` du jeu en surbrillance et de ses clones. Le pop-up les propose avec une case chacun (celui du jeu en surbrillance est pré-coché) ; « Effacer la sélection » supprime les fichiers cochés, « Annuler » ferme sans rien faire. Des messages signalent un dossier `hi` introuvable ou l’absence de fichier `.hi` pour ce jeu.

### 9.7 Effacer la ROM

Supprime du disque tous les zip du jeu en surbrillance et de ses clones. Le pop-up de confirmation liste les fichiers concernés (jusqu’à cinq) avec les boutons « Annuler » et « Effacer ». Après un effacement réussi, le menu propose de régénérer le CSV (split ou merged, puis choix des émulateurs).

### 9.8 Écran de veille

Ouvre le cadre de réglage (voir la section 10).

### 9.9 Régler l’overscan

Pour les CRT dont les bords sont coupés ou déformés. Un cadre au milieu de l’écran montre les quatre bords (haut, bas, gauche, droite), chacun avec deux flèches : celle de l’intérieur rétrécit la zone affichée, celle de l’extérieur l’agrandit.

- Les flèches Haut / Bas / Gauche / Droite de la manette choisissent l’élément le plus proche dans la direction donnée ; le bord choisi est surligné.
- Le bouton 3 sur une flèche déplace le bord d’un pixel, en direct.
- Le bouton 3 sur « OK » enregistre. Il y a un réglage par orientation (YOKO et TATE).
- Fermer autrement (bouton de volet ou Échap) annule les modifications.

### 9.10 Rebooter la Borne

Ouvre le pop-up « Rebooter la borne ? » avec deux boutons, Oui et Non (Non par défaut ; Gauche / Droite pour choisir). Oui envoie la commande `sudo reboot` (réglable avec `REBOOT_CMD`). Il faut que l’utilisateur du menu ait le droit d’exécuter `reboot` par sudo sans mot de passe. En cas d’échec, un message d’erreur s’affiche.

### 9.11 Ajouter ses propres actions

Une ligne de la table `ACTIONS` associe un libellé, un type, un argument et une confirmation. Le type « script » exécute `scripts/<argument>` avec le nom du jeu en premier paramètre. Le script dispose des variables d’environnement `CRTMENU_ROM`, `CRTMENU_TITLE`, `CRTMENU_MAME`, `CRTMENU_EMULATOR` et `CRTMENU_MODE`. Le menu affiche « en cours… » puis OK ou ECHEC avec le code de retour. Avec la confirmation à `True`, l’action demande un second appui sur le bouton 3.

## 10. Écran de veille

Après 1, 2 ou 5 minutes sans action sur la manette ou le clavier, l’écran passe en veille :

- **Noir** : écran entièrement noir ;
- **Slideshow** : défilement aléatoire des snaps des jeux du mode et de l’émulateur en cours, chaque image restant 6 secondes. Les images sont étirées sur tout l’écran. Le titre du jeu s’affiche en bas, avec un contour noir (couleur réglable avec `SAVER_TITLE_COLOR`).

Pendant le slideshow, le bouton 3 (ou Entrée / Espace) lance le jeu du snap affiché. Toute autre action réveille simplement le menu et n’est pas exécutée.

**Réglage** (volet droit, « Écran de veille ») : trois lignes, **Délai** (1, 2 ou 5 minutes), **Mode** (Noir ou Slideshow) et **OK**. Gauche / Droite choisit, le bouton 3 applique et enregistre immédiatement. « OK » ferme le cadre.

## 11. Fichiers CSV et gen\_csv.py

### 11.1 Colonnes du CSV

Séparateur `;`, un fichier par émulateur :

| Colonne | Rôle |
| --- | --- |
| `name` | nom court du jeu (sert aux fichiers snap et title) |
| `title` | titre complet |
| `year` | année |
| `manufacturer` | éditeur |
| `category` | catégorie au format catver.ini, par exemple « Shooter / Flying Vertical » |
| `resolution` | par exemple « 320x240 » ou « Vector » |
| `cloneof` | nom du parent, si le jeu est un clone |
| `mode` | `yoko`, `tate` ou vide (affiché dans les deux modes) |
| `romdir` | dossier où la rom a été trouvée |
| `cmd` | commande de lancement, par exemple `{mame} {name}` |
| `status` | `good`, `imperfect` ou `preliminary` |

### 11.2 Générer le CSV

Le script `gen_csv.py` crée le CSV à partir de l’export XML de l’émulateur (`mame -listxml > mame.xml`), de `catver.ini` et des dossiers de roms. Principales options :

- `--roms-yoko DOSSIER` et `--roms-tate DOSSIER` : roms affichées dans un seul mode ;
- `--roms DOSSIER` : roms affichées dans les deux modes ;
- `--merged` : romset merged (un clone est présent si le zip de son parent l’est) ;
- `--out FICHIER` : fichier produit.

Le menu l’appelle lui-même après un ajout ou un effacement de roms, avec les dossiers de roms repris du CSV actuel. **Pour disposer de la colonne `status`**, il faut utiliser la version à jour du script, copiée sous le nom `gen_csv.py` dans le dossier des CSV, puis régénérer les CSV. Le CSV n’est remplacé que si la génération réussit : un échec ne détruit jamais l’ancien.

## 12. Préférences mémorisées

Le fichier d’état (`~/.config/crtmenu/state.json` par défaut) conserve : la police et sa taille, l’orientation, l’émulateur, l’overscan de chaque orientation, le délai et le mode de l’écran de veille, le romset (split ou merged) et les états de roms affichés.

## 13. Personnalisation dans le code

| Réglage | Effet |
| --- | --- |
| `UPPER_COLOR`, `UPPER_COLOR_SELECTED` | couleur des majuscules (`None` pour désactiver) |
| `UPPER_ZONES` | active ou non les majuscules colorées zone par zone : volets, en-tête, pied de page, titre du slideshow, sous-menus, liste, titres de section de la liste |
| `SAVER_TITLE_COLOR`, `SAVER_TITLE_OUTLINE_COLOR`, `SAVER_TITLE_OUTLINE_W`, `SAVER_TITLE_BOTTOM` | aspect du titre du slideshow |
| `SAVER_DELAYS`, `SAVER_SLIDE_MS` | délais proposés et durée de chaque snap |
| `TREE_PAD_X`, `TREE_INDENT` | position horizontale de l’arborescence |
| `TREE_ARROW_X`, `TREE_ARROW_Y`, `TREE_ARROW_COLOR` | position et couleur des flèches de l’arborescence |
| `LIST_PAD_X`, `LIST_PAD_Y` | décalage du texte de la liste |
| `HEADER_TEXT_DY`, `FOOTER_TEXT_DY` | décalage vertical du texte de l’en-tête et du pied de page |
| `OVERSCAN_*` | marges par défaut (avant tout réglage enregistré) |
| `IMG_W`, `IMG_H`, `IMG_BORDER_*` | taille et cadre des images |
| `LIST_W`, `PANEL_H`, `ANIM_MS` | dimensions de la liste, des volets et vitesse d’animation |
| `UI_FONT_FILE`, `UI_FONT_SIZE` | police fixe de l’interface |
| `USB_MOUNT`, `USB_DEVICE`, `USB_USE_SUDO` | clé USB (point de montage, périphérique imposé, usage de sudo) |
| `HI_DIR`, `INP_DIR`, `HI_PRECHECK_SELECTED` | dossiers hi et inp imposés, pré-cochage du hiscore du jeu |
| `STATUS_VALUES` | états proposés dans « État des roms » |
| `REBOOT_CMD` | commande de reboot |
| `TATE_SCRIPT`, `YOKO_SCRIPT` | scripts exécutés après un changement d’orientation |

## 14. Dépannage

| Problème | Piste |
| --- | --- |
| « Aucun CSV de jeux trouvé » au démarrage | vérifier `--csv-dir` et les noms de CSV de la table `EMULATORS` |
| Pas d’image pour un jeu | vérifier `snap/<nom>.png` et `titles/<nom>.png` |
| Les boutons de la manette ne correspondent pas | lancer avec `--debug-joy` et reporter les numéros dans `BTN_*` |
| La clé USB n’est pas détectée | vérifier `lsblk`, imposer `USB_DEVICE`, et configurer sudo sans mot de passe pour `mount` et `umount` |
| La copie des INP échoue sur la clé | système de fichiers ext4 : le dossier de la clé peut appartenir à root ; utiliser une clé FAT / exFAT |
| Le reboot échoue | autoriser `reboot` sans mot de passe dans sudoers pour l’utilisateur du menu |
| « État des roms » ne masque rien | le CSV n’a pas de colonne `status` : régénérer avec le `gen_csv.py` à jour |
| La régénération du CSV échoue | vérifier la présence de `gen_csv.py`, `catver.ini` et du fichier `<binaire>.xml` dans le dossier des CSV |
| Le menu reste noir après un moment | écran de veille actif : appuyer sur un bouton pour le réveiller |
