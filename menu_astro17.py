#!/usr/bin/env python3
"""
menu_astro17 : frontend 320x240 pour CRT, avec volets coulissants.
(Version 17 : chaque évolution est enregistrée sous le numéro suivant, menu_astro18.py...)

Source de données : games.csv (séparateur ';') avec les colonnes :
    name;title;year;manufacturer;category;resolution;cloneof;mode;romdir;cmd
  - name       : nom court (sert à trouver <snaps>/<name>.png et <titles>/<name>.png)
  - category   : au format catver.ini, ex. "Shooter / Flying Vertical"
  - resolution : ex. "320x240" ou "Vector" (colonne facultative, produite par gen_csv.py)
  - cloneof    : nom du jeu parent si c'est un clone (facultative, idem) ; sert au
                 cadre des clones ; une famille de clones n'apparaît qu'une fois dans la liste
  - mode       : "yoko", "tate" ou vide (= les deux) : la liste affichée suit l'orientation
  - romdir     : dossier de la ROM (colonne facultative, utilisable dans cmd : {romdir})
  Un CSV par émulateur (voir EMULATORS), produit avec gen_csv.py.
  - cmd        : commande de lancement, ex. "{mame} {name}"
                 ({mame} = binaire donné par --mame, {name} = nom du jeu)

Cadre des clones : la dernière ligne « Annuler » ferme le cadre et revient au menu.

Réglage de l'overscan (volet droit > « Régler l'overscan ») : un cadre au milieu de l'écran
montre les 4 bords, chacun avec 2 flèches (celle de l'intérieur rétrécit, celle de
l'extérieur agrandit) ; le bord choisi est surligné, dans le cadre et sur l'écran. Bouton 3
sur une flèche = déplacement d'1 pixel en direct ; sur « OK » = enregistrer (fichier d'état,
un réglage par orientation). Fermer autrement (bouton de volet, Echap) annule.

Écran de veille (volet droit > « Écran de veille ») : après 1, 2 ou 5 minutes sans action
sur la manette (ou le clavier), l'écran devient soit entièrement noir, soit un slideshow
des snaps des jeux du mode en cours (YOKO ou TATE). Le titre du jeu s'affiche en jaune,
sans fond, par-dessus l'image, à 10 px du bas de l'écran, dans la police de la liste.
Pendant le slideshow, le bouton 3 (ou Entrée / Espace) lance le jeu du snap affiché ; toute
autre action réveille simplement le menu (et n'est pas exécutée).
Réglages : bouton 3 sur un choix = l'appliquer et l'enregistrer ; « OK » ferme le cadre.

Ajouter des roms (volet droit > « Ajouter des roms ») : le menu demande d'insérer une clé
USB, la monte (lecture seule) dans /home/arcade/usb, puis affiche son contenu : on navigue
dans les dossiers, on coche des .zip (bouton 3), « Valider » demande TATE ou YOKO et
mémorise le lot ; on peut faire plusieurs lots, puis « Transférer » copie tout (jauge).
Ensuite : romset split ou merged ? pour quels émulateurs régénérer le CSV ? (gen_csv.py,
avec les dossiers de roms repris du CSV actuel, jauge). Enfin la clé est démontée, le menu
invite à la débrancher et la liste est rafraîchie.
Effacer la rom sélectionnée : supprime du disque tous les .zip du jeu en surbrillance (et de
ses clones), après confirmation, puis régénère le CSV de la même façon.

Effacer les HISCORES (volet droit) : cherche, dans le dossier « hi » situé à côté des dossiers de
roms, les fichiers .hi du jeu en surbrillance et de ses clones (ex. ddragon.hi). On les coche
(bouton 3) puis « Effacer la sélection » les supprime.
Récupérer les INP (volet droit) : monte la clé USB en écriture, y copie tout le dossier « inp »
(situé à côté des dossiers de roms) sous <clé>/inp, démonte la clé et invite à la retirer.
État des roms (volet droit) : pop-up à 3 cases (good / imperfect / preliminary, colonne « status »
du CSV). Décocher une case masque aussitôt les jeux concernés ; le choix est mémorisé.
Majuscules : dans tout le logiciel, les caractères en majuscules s'affichent dans une autre
couleur (réglages : UPPER_COLOR, UPPER_COLOR_SELECTED et, zone par zone, UPPER_ZONES).

Dans la liste, les noms sont simplifiés : tout le texte entre parenthèses est retiré.

Principe : la partie gauche liste les jeux (tous, par défaut, par ordre
alphabétique), la partie droite montre le title et le snap du jeu sélectionné.
Quatre volets coulissent par-dessus (un seul ouvert à la fois) :
  - gauche : arborescence Types > Sous-types (filtre la liste des jeux). Valider un type
             le déplie ; le valider une 2e fois charge tous les jeux de ce type
             (les volets gauche et droit s'adaptent à la largeur de leur contenu)
  - haut   : choix du tri (Nom / Type / Éditeur / Année / Résolution ; « Type » seulement
             quand la liste montre tous les jeux ou un type entier), appliqué en direct
  - bas    : police de caractères (changer, + , -)
  - droite : actions (TATE/YOKO, émulateur, overscan, écran de veille, ajout / suppression
             de roms, scripts du dossier scripts/)

Manette (numéros jstest, modifiables en haut du script) :
  Haut/Bas        : ligne par ligne (liste, arborescence ou actions selon le volet)
  Gauche/Droite   : page par page (volet haut : choix du tri ; volet bas : choix du bouton)
  Boutons 1 / 4 / 5 / 0 : volet gauche / droit / haut / bas (bascule ouvert/fermé)
  Bouton 3        : valider. Dans un volet ouvert (gauche, droit, bas) ou dans la liste
                    des émulateurs : valide l'élément choisi. Sinon, agit sur la liste des
                    jeux : lance le jeu sélectionné (joue start.wav avant) ; s'il a des
                    clones, ouvre d'abord le cadre des clones : un 2e appui lance l'entrée
                    choisie
  (pour ranger un volet ou le cadre des clones : rappuyer sur le bouton du volet)

Clavier :
  Haut/Bas, Gauche/Droite, PageUp/PageDown : comme la manette
  F1 / F2 / F3 / F4 : volets gauche / droit / haut / bas
  Entrée / Espace : comme le bouton 3
  Echap           : ranger le cadre / le volet ; sinon, quitte le menu
"""
import argparse
import csv
import json
import os
import random
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
import types
from bisect import bisect_left, bisect_right

import pygame

VERSION = "17"

# ---------------------------------------------------------------------------
# Écran
# ---------------------------------------------------------------------------
PHYS_W, PHYS_H = 320, 240       # image réellement envoyée au CRT (jamais modifiée)
TATE_SIZE = (240, 320)          # taille du menu en mode TATE (avant rotation)
TATE_ANGLE = -90                # -90 = 90° vers la droite ; 90 = vers la gauche
# Zone d'OVERSCAN : marge (en pixels) laissée vide sur chaque bord de l'image, pour les
# CRT dont les bords sont déformés ou coupés. TOUS les éléments (lignes jaunes, liste,
# images, volets, cadres, messages) restent à l'intérieur. Mettre 0 pour la supprimer.
# (En mode TATE, les marges s'appliquent au menu tel que le voit le joueur.)
# Ces valeurs sont les réglages PAR DÉFAUT : une fois un réglage enregistré avec
# « Régler l'overscan » (volet droit), il est mémorisé dans le fichier d'état (--state),
# séparément pour YOKO et TATE, et remplace ces valeurs.
OVERSCAN = 0                    # valeur commune : à modifier ici...
OVERSCAN_LEFT = OVERSCAN        # ... ou bord par bord
OVERSCAN_RIGHT = OVERSCAN
OVERSCAN_TOP = OVERSCAN
OVERSCAN_BOTTOM = OVERSCAN

LIST_W = 174                    # largeur de la liste des jeux (mode YOKO)
HEADER_H = 12
FOOTER_H = 12
IMG_W, IMG_H = 144, 108         # taille MAXIMALE des images title/snap en mode YOKO
                                # (réduites automatiquement si la place manque)
TATE_IMG_W, TATE_IMG_H = 114, 152   # idem en mode TATE (côte à côte, en bas)
IMG_BORDER_W = 1                # épaisseur (px) du cadre autour des images title/snap (0 = aucun)
IMG_BORDER_COLOR = (120, 150, 255)  # couleur (R, G, B) de ce cadre
PANEL_H = 30                    # épaisseur des volets haut et bas
MIN_PANEL_W = 60                # largeur minimale des volets gauche/droit
SCREEN_MARGIN = 10              # ces volets laissent au moins 10 px libres à l'écran
PANEL_RESIZE_SPEED = 0.5        # px/ms : vitesse d'adaptation de la largeur au contenu
ANIM_MS = 280                   # durée d'ouverture/fermeture d'un volet
LIST_PAD_X = 2                    # décalage horizontal du texte de la liste (en px, + = vers la droite)
LIST_PAD_Y = 1                  # décalage vertical vers le bas de la liste (en px)
CELL_H = 12                     # hauteur des boutons dans les volets haut et bas (en px)
HEADER_TEXT_DY = 0              # décalage vertical (px, + = vers le bas) du texte de l'en-tête
FOOTER_TEXT_DY = -1              # idem pour le texte du pied de page
SCROLL_W = 1                    # largeur (px) du curseur vert de l'ascenseur
BASE = os.path.dirname(os.path.abspath(__file__))

# Police FIXE de l'interface : volets haut, droite et bas, en-tête, pied de page,
# titre du cadre des clones et messages. Le fichier est cherché dans le dossier
# des polices (--fonts, "ttfonts" par défaut). Le bouton « Changer font » ne
# la modifie pas : il ne change que la police de la liste des jeux et du volet gauche.
UI_FONT_FILE = "Px437_IBM_CGA.ttf"
UI_FONT_SIZE = 8                # <<< taille éditable ici
# Repli (si le fichier ci-dessus est introuvable) : police par défaut de pygame,
# ajustée pour que le texte ne dépasse pas ces hauteurs (en pixels).
UI_MAX_H = 12
UI_SMALL_MAX_H = 10
LIST_SIZE_DEFAULT = 12
LIST_SIZE_MIN, LIST_SIZE_MAX = 6, 28

# ---------------------------------------------------------------------------
# Manette : numéros tels qu'affichés par jstest
# ---------------------------------------------------------------------------
BTN_VOLET_GAUCHE = 7
BTN_VOLET_DROIT = 10
BTN_VOLET_HAUT = 5
BTN_VOLET_BAS = 8
BTN_LAUNCH = 0    # valide dans le volet ouvert ; sinon lance le jeu sélectionné
BUTTON_PANELS = {BTN_VOLET_GAUCHE: "left", BTN_VOLET_DROIT: "right",
                 BTN_VOLET_HAUT: "top", BTN_VOLET_BAS: "bottom"}
KEY_PANELS = {pygame.K_F1: "left", pygame.K_F2: "right",
              pygame.K_F3: "top", pygame.K_F4: "bottom"}
PANELS = ("left", "right", "top", "bottom")

AXIS_H = 0        # axe horizontal
AXIS_V = 1        # axe vertical (l'axe 2 est ignoré)
AXIS_THRESHOLD = 0.5
# (délai avant répétition, cadence de répétition) en ms, joystick maintenu
REPEAT = {AXIS_V: (300, 70), AXIS_H: (400, 220)}

# ---------------------------------------------------------------------------
# Écran de veille (réglable dans le volet droit > « Écran de veille »)
# ---------------------------------------------------------------------------
SAVER_DELAYS = (1, 2, 5)                    # délais d'inaction proposés, en minutes
SAVER_DELAY_DEFAULT = 5                     # réglage par défaut (avant tout enregistrement)
SAVER_MODES = (("black", "Noir"), ("slides", "Slideshow"))
SAVER_MODE_DEFAULT = "slides"
SAVER_SLIDE_MS = 6000                       # durée d'affichage de chaque snap
#SAVER_TITLE_COLOR = (255, 200, 0)               # couleur du titre du jeu (slideshow) JAUNE
SAVER_TITLE_COLOR = (0, 255, 0)               # couleur du titre du jeu (slideshow) VERT
SAVER_TITLE_OUTLINE_COLOR = (0, 0, 0)       # contour du titre du jeu
SAVER_TITLE_OUTLINE_W = 1                   # épaisseur du contour en pixels (0 = aucun)
SAVER_TITLE_BOTTOM = 30                     # distance (px) entre le titre et le bas de l'écran
WAKE_IGNORE_MS = 300                        # après un réveil, les actions sont ignorées ce temps

# ---------------------------------------------------------------------------
# Ajout / suppression de roms (volet droit > « Ajouter des roms », « EFFACER la ROM »)
# ---------------------------------------------------------------------------
USB_MOUNT = "/home/arcade/usb"      # point de montage de la clé (montée par le menu, en lecture seule)
USB_DEVICE = ""                     # ex. "/dev/sda1" pour imposer le périphérique ; vide = détection
USB_USE_SUDO = True                 # hors root : « sudo -n mount / umount » (sudoers sans mot de passe)
# Dossiers de roms de repli, si le CSV ne les indique pas (colonne romdir) :
ROMS_DIRS_DEFAULT = {"yoko": "/home/arcade/.advance/romsYOKO",
                     "tate": "/home/arcade/.advance/romsTATE"}
# Hiscores (.hi) et enregistrements (.inp) : ces dossiers sont cherchés dans le dossier PARENT
# des dossiers de roms (ex. /home/arcade/.advance/hi pour /home/arcade/.advance/romsYOKO).
HI_DIR_NAME = "hi"                  # nom du dossier des hiscores
HI_EXT = ".hi"                      # extension des fichiers de hiscores
HI_DIR = ""                         # chemin complet imposé (vide = détection à côté des roms)
HI_PRECHECK_SELECTED = True         # pré-coche le .hi du jeu en surbrillance
INP_DIR_NAME = "inp"                # nom du dossier des enregistrements (copié sur la clé)
INP_DIR = ""                        # chemin complet imposé (vide = détection à côté des roms)
# Génération du CSV (tout est cherché dans --csv-dir) :
GEN_CSV_SCRIPT = "gen_csv.py"       # <binaire>.xml = nom du binaire de l'émulateur + ".xml"
CATVER_INI = "catver.ini"           # CSV produit = nom du binaire + "_games.csv" (table EMULATORS)
GEN_CSV_FLAGS = {"merged": ["--merged"], "split": []}   # option(s) de gen_csv.py selon le romset

# ---------------------------------------------------------------------------
# Émulateurs  (volet droit > « Changer d'émulateur »)
#
#   (libellé, chemin du binaire, paramètres supplémentaires, fichier CSV des jeux,
#    paramètres en mode TATE, paramètres en mode YOKO)
#
#   - paramètres : ajoutés à la fin de la commande ; %s est remplacé par le nom du jeu.
#       exemple :  "/home/arcade/.advance/mame64_0217", "-record %s.inp"
#                  lance  mame64_0217 ddpdoj -record ddpdoj.inp
#   - paramètres TATE / YOKO : ajoutés APRÈS les paramètres ci-dessus, selon l'orientation du
#       menu au moment du lancement (« » = rien). Ils dépendent de l'émulateur, ex. :
#       GroovyMame : "-orientation rotate_r"      Mame : "-ror"      (%s y est aussi remplacé)
#       Les deux derniers éléments sont facultatifs.
#   - fichier CSV : cherché dans --csv-dir (dossier du script par défaut). Un CSV par
#       émulateur, produit avec gen_csv.py. Pour en ajouter un : ajouter une ligne ici.
# ---------------------------------------------------------------------------
EMULATORS = [
    ("GroovyMame 0217", "/home/arcade/.advance/groovymame_0217_switchrez", "-record %s.inp",
     "groovymame_0217_switchrez_games.csv", "-orientation rotate_r", ""),
    ("Mame 0217", "/home/arcade/.advance/mame64_0217", "-record %s.inp",
     "mame64_0217_games.csv", "-ror", ""),
]


def emu_orientation_args(entry, tate):
    """Paramètres supplémentaires de l'émulateur selon l'orientation (TATE ou YOKO)."""
    i = 4 if tate else 5
    return (entry[i] if len(entry) > i else "") or ""

# Scripts bash facultatifs exécutés APRÈS un changement d'orientation (vide = aucun).
# Ils reçoivent "tate" ou "yoko" en $1 (aussi dans $CRTMENU_MODE).
TATE_SCRIPT = ""        # ex. "/home/arcade/scripts/passe_en_tate.sh"
YOKO_SCRIPT = ""        # ex. "/home/arcade/scripts/passe_en_yoko.sh"

# ---------------------------------------------------------------------------
# Actions du volet de droite  >>> POUR AJOUTER UNE ACTION : AJOUTER UNE LIGNE ICI <<<
#
#   (libellé affiché, type, argument, confirmation)
#
#   type "script" : exécute scripts/<argument>. Le script reçoit le nom du jeu
#                   sélectionné en $1 (et dans $CRTMENU_ROM ; le titre dans
#                   $CRTMENU_TITLE, le binaire mame dans $CRTMENU_MAME).
#   type "tate" / "yoko" : bascule l'orientation du menu (argument ignoré) ; la liste
#                   de jeux suit, et TATE_SCRIPT / YOKO_SCRIPT est exécuté s'il est défini.
#   type "emulator" : ouvre la petite liste de choix de l'émulateur (EMULATORS).
#   type "overscan" : ouvre le cadre de réglage interactif de l'overscan.
#   type "saver"    : ouvre le cadre de réglage de l'écran de veille (délai, mode).
#   type "addroms"  : assistant d'ajout de roms depuis une clé USB (puis régénère le CSV).
#   type "delrom"   : efface les zip du jeu sélectionné, après confirmation (puis régénère le CSV).
#   type "delhi"    : propose les fichiers .hi du jeu sélectionné (et de ses clones) à effacer.
#   type "status"   : pop-up de choix des états de roms affichés (colonne status du CSV).
#   type "reboot"   : pop-up « Rebooter la borne ? Oui / Non » (Non par défaut), puis REBOOT_CMD.
#   type "getinp"   : copie le dossier « inp » sur une clé USB, puis démonte la clé.
#   confirmation True : demande une 2e validation (actions destructrices).
# ---------------------------------------------------------------------------
ACTIONS = [
    ("Passer en TATE",                    "tate",   None,           False),
    ("Passer en YOKO",                    "yoko",   None,           False),
    ("Changer d'émulateur",               "emulator", None,         False),
    ("État des roms",                     "status",   None,         False),
    ("Ajouter des roms",                  "addroms",  None,         False),
    ("Récupérer les INP",                 "getinp",   None,         False),
    ("Effacer les HISCORES",              "delhi",    None,         False),
    ("Effacer la ROM",        "delrom",   None,         False),
    ("Écran de veille",                   "saver",    None,         False),
    ("Régler l'overscan",                 "overscan", None,         False),
    ("Rebooter la Borne",                 "reboot",   None,         False),
]

# États du driver (colonne « status » du CSV) proposés dans « État des roms ». Un jeu dont le
# statut est vide ou inconnu (ancien CSV sans cette colonne) est toujours affiché.
STATUS_VALUES = ("good", "imperfect", "preliminary")

REBOOT_CMD = ["sudo", "reboot"]          # commande de l'item « Rebooter la Borne »

# Retrait des lignes de l'arborescence (volet gauche)
TREE_INDENT = {"all": 4, "type": 12, "sub": 20}
TREE_PAD_X = 2          # décalage horizontal de toute l'arborescence, flèches comprises (px, + = vers la droite)

# Boutons du volet du bas (libellé, identifiant)
FONT_BUTTONS = [("Changer font", "font"), ("Plus", "plus"), ("Moins", "minus")]

SORTS = [("title", "Nom"), ("type", "Type"), ("manufacturer", "Éditeur"),
         ("year", "Année"), ("resolution", "Résolution")]
# « Type » (tri par sous-catégorie) n'est proposé que si la liste contient plusieurs
# sous-types (tous les jeux, ou un type entier) : voir Menu.sorts().

BG = (0, 0, 24)
PANEL_BG = (6, 6, 52)
FG = (200, 200, 200)
DIM = (140, 140, 175)
SEL_BG = (0, 90, 200)
SEL_FG = (255, 255, 255)
ACCENT = (255, 200, 0)
GREEN = (120, 220, 120)
SCROLL_COLOR = (60, 200, 60)    # curseur vert discret de l'ascenseur
GLYPH_SAMPLE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"   # sert à centrer le texte verticalement
ORANGE = (255, 140, 0)
# Couleur des CARACTÈRES EN MAJUSCULES, dans tout le logiciel (None = désactivé).
# UPPER_COLOR_SELECTED sert quand le texte est en blanc sur la surbrillance bleue.
UPPER_COLOR = (90, 220, 255)
UPPER_COLOR_SELECTED = (255, 230, 100)
# Où les majuscules colorées sont actives (True = colorées, False = couleur normale du texte) :
UPPER_ZONES = {
    "left":         True,       # texte du volet gauche (arborescence)
    "right":        True,       # texte du volet droit (actions)
    "top":          True,       # texte du volet haut (tri)
    "bottom":       True,       # texte du volet bas (police)
    "header":       False,       # texte de l'en-tête
    "footer":       True,       # texte du pied de page
    "saver_title":  False,       # titre des jeux dans le slideshow
    "submenus":     True,       # sous-menus : clones, émulateurs, assistants, réglages, messages...
    "list":         True,       # liste des jeux
    "list_headers": False,       # liste en mode filtré : types et éditeurs (lignes de titre)
}
# Petites flèches de l'arborescence (volet gauche), dessinées pixel par pixel ('#' = pixel).
# TREE_ARROW_COLOR : None = couleur du texte de la ligne ; sinon (R, G, B), ex. (0, 255, 0).
TREE_ARROW_RIGHT = ["##.....",
                    "#.##...",
                    "#...##.",
                    "#.....#",
                    "#...##.",
                    "#.##...",
                    "##....."]          # type replié (flèche vers la droite)
#TREE_ARROW_RIGHT = ["##.....",
#                    "####...",
#                    "######.",
#                    "#######",
#                    "######.",
#                    "####...",
#                    "##....."]          # type replié (flèche vers la droite)
TREE_ARROW_DOWN = ["#######",
                   "#######",
                   ".#####.",
                   ".#####.",
                   "..###..",
                   "..###..",
                   "...#..."]           # type déplié (flèche vers le bas)
TREE_ARROW_COLOR = None
TREE_ARROW_X = 2                        # décalage horizontal de la flèche dans la ligne
TREE_ARROW_Y = -1                       # décalage vertical de la flèche (+ = vers le bas, - = vers le haut)

# Cadre de réglage de l'overscan : 9 éléments, « OK » puis, pour chaque bord, la flèche
# extérieure (agrandit) et la flèche intérieure (rétrécit).
OV_EDGES = ("top", "bottom", "left", "right")
OV_ITEMS = [("ok", "ok")] + [(e, k) for e in OV_EDGES for k in ("out", "in")]
OV_NORMALS = {"top": (0, -1), "bottom": (0, 1), "left": (-1, 0), "right": (1, 0)}


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def wrap_text(text, font, maxw):
    """Découpe un texte en lignes qui tiennent dans maxw pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if cur and font.size(trial)[0] > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines or [""]


def short_title(title):
    """Nom simplifié pour la liste : supprime tout texte entre parenthèses.
        "Three Wonders (World 910520)"  ->  "Three Wonders" """
    s = title or ""
    while True:
        n = re.sub(r"\s*\([^()]*\)", "", s)
        if n == s:
            break
        s = n
    s = " ".join(s.split())
    return s or (title or "").strip()


def res_order(v):
    """Clé de tri des résolutions : numérique (largeur, hauteur), puis Vector, puis vide."""
    if not v:
        return (2, 0, 0, "")
    try:
        w, h = v.lower().split("x")
        return (0, int(w), int(h), "")
    except ValueError:
        return (1, 0, 0, v.lower())


def load_games(path):
    games = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter=";"):
            cat = row.get("category") or "Divers / Inconnu"
            t, _, s = cat.partition(" / ")
            row["type"] = t.strip() or "Divers"
            row["subtype"] = s.strip() or "-"
            games.append(row)
    return games


def clone_label(game):
    """Libellé d'une ligne du cadre des clones : le nom du fichier zip suivi des précisions
    de la description (tout ce qui suit le premier " ("), ex. :
        "Three Wonders (USA 910520)"  ->  "3wondersu (USA 910520)" """
    title = game.get("title", "")
    i = title.find(" (")
    return game["name"] + (title[i:] if i >= 0 else "")


def build_tree(games):
    tree = {}
    for g in games:
        tree.setdefault(g["type"], {}).setdefault(g["subtype"], []).append(g)
    return tree


def find_fonts(folder):
    if not os.path.isdir(folder):
        return []
    files = [os.path.join(folder, f) for f in os.listdir(folder)
             if f.lower().endswith((".ttf", ".otf"))]
    return sorted(files, key=lambda p: os.path.basename(p).lower())


def load_state(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


# ---------------------------------------------------------------------------
# Ajout / suppression de roms : outils sans interface
# ---------------------------------------------------------------------------
PCT_RE = re.compile(rb"(\d{1,3})\s*%")


def last_line(text, n=90):
    lines = [x.strip() for x in (text or "").splitlines() if x.strip()]
    return (lines[-1] if lines else "erreur inconnue")[:n]


def run_priv(cmd, timeout=40):
    """Commande système qui demande les droits root (mount, umount) : directe si le menu
    tourne en root, sinon via « sudo -n » (sans mot de passe), sinon directe (entrée
    /etc/fstab avec l'option « user »). Renvoie (code, sortie)."""
    attempts = []
    if os.geteuid() != 0 and USB_USE_SUDO and shutil.which("sudo"):
        attempts.append(["sudo", "-n"] + list(cmd))
    attempts.append(list(cmd))
    rc, out = 1, ""
    for c in attempts:
        try:
            p = subprocess.run(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               universal_newlines=True, timeout=timeout)
            rc, out = p.returncode, (p.stdout or "").strip()
        except (OSError, subprocess.TimeoutExpired) as err:
            rc, out = 1, str(err)
        if rc == 0 or not out.startswith("sudo:"):
            break       # réussi, ou vraie erreur de la commande : inutile d'insister
    # (sinon sudo lui-même a refusé : on tente la commande directe, ex. entrée fstab « user »)
    return rc, out


def parse_lsblk(text):
    """Sortie de « lsblk -P » -> liste de dictionnaires {NAME, TYPE, RM, ...}."""
    rows = []
    for line in (text or "").splitlines():
        try:
            d = dict(tok.split("=", 1) for tok in shlex.split(line) if "=" in tok)
        except ValueError:
            continue
        if d.get("NAME"):
            rows.append(d)
    return rows


def pick_usb_device(rows):
    """Choisit la clé USB parmi les périphériques lsblk : (périphérique, système de
    fichiers) ou (None, message). Les disques montés ailleurs (système) sont exclus."""
    disks = {d["NAME"]: d for d in rows if d.get("TYPE") == "disk"}
    system = set()
    for d in rows:
        mp = d.get("MOUNTPOINT", "")
        if mp and os.path.realpath(mp) != os.path.realpath(USB_MOUNT):
            system.add(d.get("PKNAME") or d["NAME"])
    parts, whole = [], []
    for d in rows:
        t = d.get("TYPE")
        fs = d.get("FSTYPE", "")
        if t not in ("part", "disk") or not fs:
            continue
        if fs in ("swap", "LVM2_member", "crypto_LUKS", "linux_raid_member"):
            continue
        disk = disks.get(d.get("PKNAME") if t == "part" else d["NAME"])
        if disk is None or disk["NAME"] in system or d["NAME"] in system:
            continue
        if "1" in (disk.get("RM"), disk.get("HOTPLUG")) or disk.get("TRAN") == "usb":
            (parts if t == "part" else whole).append(d)
    pool = parts or whole
    if not pool:
        return None, "Aucune clé USB détectée"
    pool.sort(key=lambda d: d["NAME"])
    return "/dev/" + pool[0]["NAME"], pool[0]["FSTYPE"]


def find_usb_device():
    if USB_DEVICE:
        return USB_DEVICE, ""
    out = None
    for cols in ("NAME,PKNAME,TYPE,RM,HOTPLUG,TRAN,FSTYPE,MOUNTPOINT",
                 "NAME,PKNAME,TYPE,RM,TRAN,FSTYPE,MOUNTPOINT"):
        try:
            p = subprocess.run(["lsblk", "-P", "-o", cols], stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, universal_newlines=True, timeout=15)
        except (OSError, subprocess.TimeoutExpired):
            return None, "lsblk introuvable"
        if p.returncode == 0:
            out = p.stdout
            break
    if out is None:
        return None, "lsblk a échoué"
    return pick_usb_device(parse_lsblk(out))


def is_mounted(path):
    path = os.path.realpath(path)
    try:
        with open("/proc/mounts") as f:
            for line in f:
                parts = line.split()
                if len(parts) > 1 and parts[1].replace("\\040", " ") == path:
                    return True
    except OSError:
        pass
    return False


def is_mounted_rw(path):
    """True si path est monté en lecture/écriture."""
    path = os.path.realpath(path)
    try:
        with open("/proc/mounts") as f:
            for line in f:
                parts = line.split()
                if len(parts) > 3 and parts[1].replace("\\040", " ") == path:
                    return "rw" in parts[3].split(",")
    except OSError:
        pass
    return False


def mount_usb(readonly=True):
    """Monte la clé sur USB_MOUNT (lecture seule par défaut ; readonly=False : en écriture,
    avec le propriétaire du menu sur les systèmes de fichiers FAT / exFAT / NTFS).
    Renvoie None si OK, sinon un message."""
    if is_mounted(USB_MOUNT):
        if readonly or is_mounted_rw(USB_MOUNT):
            return None
        err = umount_usb()              # monté en lecture seule : on le remonte en écriture
        if err:
            return err
    dev, fstype = find_usb_device()
    if not dev:
        return fstype
    try:
        os.makedirs(USB_MOUNT, exist_ok=True)
    except OSError:
        rc, _out = run_priv(["mkdir", "-p", USB_MOUNT])
        if rc != 0:
            return "Impossible de créer " + USB_MOUNT
    opts = ["ro" if readonly else "rw"]
    if fstype in ("vfat", "msdos"):
        opts.append("iocharset=utf8")
    if not readonly and fstype in ("vfat", "msdos", "exfat", "ntfs", "ntfs3", "ntfs-3g"):
        opts += ["uid=%d" % os.getuid(), "gid=%d" % os.getgid()]
    rc, out = run_priv(["mount", "-o", ",".join(opts), dev, USB_MOUNT])
    if rc != 0:
        return "Montage de %s impossible : %s" % (dev, last_line(out))
    return None


def umount_usb():
    """Démonte la clé. Renvoie None si OK, sinon un message d'erreur."""
    if not is_mounted(USB_MOUNT):
        return None
    rc, out = run_priv(["umount", USB_MOUNT])
    if rc != 0:
        time.sleep(1.0)
        rc, out = run_priv(["umount", USB_MOUNT])
    return None if rc == 0 else "Démontage impossible : " + last_line(out)


def list_usb_dir(path):
    """(dossiers, fichiers .zip) d'un dossier de la clé, triés sans tenir compte de la casse."""
    dirs, zips = [], []
    try:
        names = os.listdir(path)
    except OSError:
        return dirs, zips
    for n in names:
        if n.startswith((".", "$")) or n == "System Volume Information":
            continue
        full = os.path.join(path, n)
        if os.path.isdir(full):
            dirs.append(n)
        elif n.lower().endswith(".zip") and os.path.isfile(full):
            zips.append(n)
    return sorted(dirs, key=str.lower), sorted(zips, key=str.lower)


def fmt_size(n):
    return "%.1fM" % (n / 1048576.0) if n >= 1048576 else "%dK" % max(1, n // 1024)


def romdirs_from_rows(rows):
    """Dossiers de roms {yoko, tate} d'après la colonne romdir du CSV (le plus fréquent,
    d'abord parmi les lignes du mode, puis parmi celles sans mode) ; à défaut les
    valeurs de ROMS_DIRS_DEFAULT."""
    explicit = {"yoko": {}, "tate": {}}
    both = {}
    for g in rows:
        rd = (g.get("romdir") or "").strip()
        if not rd:
            continue
        mode = (g.get("mode") or "").strip().lower()
        if mode in explicit:
            explicit[mode][rd] = explicit[mode].get(rd, 0) + 1
        else:
            both[rd] = both.get(rd, 0) + 1
    out = {}
    for m in ("yoko", "tate"):
        c = explicit[m] or both
        out[m] = os.path.expanduser(max(c, key=c.get)) if c else ROMS_DIRS_DEFAULT[m]
    return out


def find_game_zips(members, dirs):
    """Zip existants des jeux members (parent + clones) : <romdir>/<nom>.zip, dans le
    dossier de chaque ligne du CSV et dans les dossiers de roms YOKO/TATE."""
    found, seen = [], set()
    for g in members:
        for d in [g.get("romdir")] + list(dirs.values()):
            d = os.path.expanduser((d or "").strip())
            if not d:
                continue
            path = os.path.join(d, g["name"] + ".zip")
            real = os.path.realpath(path)
            if real not in seen and os.path.isfile(path):
                seen.add(real)
                found.append(path)
    return found


def find_sibling_dirs(name, members, dirs, override=""):
    """Dossiers « name » situés dans le dossier PARENT des dossiers de roms (ceux des jeux
    members d'abord, puis les dossiers YOKO / TATE). Renvoie la liste de ceux qui existent."""
    override = os.path.expanduser((override or "").strip())
    if override:
        return [override] if os.path.isdir(override) else []
    found, seen = [], set()
    for d in [g.get("romdir") for g in members] + list(dirs.values()):
        d = os.path.expanduser((d or "").strip())
        if not d:
            continue
        path = os.path.join(os.path.dirname(os.path.normpath(d)), name)
        real = os.path.realpath(path)
        if real not in seen and os.path.isdir(path):
            seen.add(real)
            found.append(path)
    return found


def find_hi_files(members, hi_dirs):
    """Fichiers .hi des jeux members (dans l'ordre de members) présents dans hi_dirs ;
    la casse des noms de fichiers n'a pas d'importance."""
    index = {}
    for d in hi_dirs:
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in sorted(names, key=str.lower):
            full = os.path.join(d, n)
            if n.lower().endswith(HI_EXT) and os.path.isfile(full):
                index.setdefault(n.lower(), []).append(full)
    out = []
    for g in members:
        out += index.pop(g["name"].lower() + HI_EXT, [])
    return out


def inp_jobs(src_dir, dest_root):
    """Tous les fichiers de src_dir (sous-dossiers compris) -> [(source, destination)],
    la destination étant <dest_root>/<INP_DIR_NAME>/<chemin relatif>."""
    jobs = []
    for root, dirnames, files in os.walk(src_dir):
        dirnames.sort()
        for f in sorted(files):
            src = os.path.join(root, f)
            jobs.append((src, os.path.join(dest_root, INP_DIR_NAME, os.path.relpath(src, src_dir))))
    return jobs


class TaskWorker(threading.Thread):
    """Exécute func() en tâche de fond : .done passe à True, .result garde sa valeur."""
    def __init__(self, func):
        threading.Thread.__init__(self)
        self.daemon = True
        self.func = func
        self.done = False
        self.result = None

    def run(self):
        try:
            self.result = self.func()
        except Exception as err:        # tâche de fond : on remonte le message à l'écran
            self.result = "Erreur : %s" % err
        self.done = True


class CopyWorker(threading.Thread):
    """Copie des fichiers (source, destination) avec progression ; écriture dans un
    fichier .part renommé à la fin, pour ne jamais laisser un zip tronqué."""
    CHUNK = 1024 * 1024

    def __init__(self, jobs):
        threading.Thread.__init__(self)
        self.daemon = True
        self.jobs = jobs
        self.total = 0
        for src, _dst in jobs:
            try:
                self.total += os.path.getsize(src)
            except OSError:
                pass
        self.done_bytes = 0
        self.index = 0
        self.current = ""
        self.ok = 0
        self.errors = []
        self.done = False

    def run(self):
        for i, (src, dst) in enumerate(self.jobs):
            self.index = i + 1
            self.current = os.path.basename(src)
            tmp = dst + ".part"
            try:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(src, "rb") as fi, open(tmp, "wb") as fo:
                    while True:
                        chunk = fi.read(self.CHUNK)
                        if not chunk:
                            break
                        fo.write(chunk)
                        self.done_bytes += len(chunk)
                    fo.flush()
                    os.fsync(fo.fileno())
                os.replace(tmp, dst)
                self.ok += 1
            except OSError as err:
                self.errors.append("%s : %s" % (self.current, err.strerror or err))
                try:
                    os.remove(tmp)
                except OSError:
                    pass
        self.done = True


class GenWorker(threading.Thread):
    """Lance gen_csv.py pour chaque émulateur demandé. Le CSV est écrit dans un fichier
    temporaire puis renommé seulement en cas de succès (l'ancien reste sinon). Un
    pourcentage affiché par le script alimente la jauge ; sinon progression inconnue."""
    def __init__(self, jobs):
        threading.Thread.__init__(self)
        self.daemon = True
        self.jobs = jobs
        self.idx = 0
        self.frac = None
        self.results = []           # (libellé, réussite, message)
        self.done = False
        self.t0 = time.time()

    def run(self):
        for i, job in enumerate(self.jobs):
            self.idx = i
            self.frac = None
            ok, msg = self.run_one(job)
            self.results.append((job["label"], ok, msg))
        self.idx = len(self.jobs)
        self.done = True

    def run_one(self, job):
        try:
            os.remove(job["tmp"])
        except OSError:
            pass
        env = dict(os.environ, PYTHONUNBUFFERED="1")
        try:
            proc = subprocess.Popen(job["cmd"], cwd=job["cwd"], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        except OSError as err:
            return False, str(err)
        lines, buf = [], b""
        fd = proc.stdout.fileno()
        while True:
            chunk = os.read(fd, 4096)
            if not chunk:
                break
            for m in PCT_RE.findall(chunk):
                self.frac = min(100, int(m)) / 100.0
            buf += chunk
            parts = re.split(rb"[\r\n]+", buf)
            buf = parts.pop()
            lines += [x.decode("utf-8", "replace").strip() for x in parts if x.strip()]
            del lines[:-8]
        if buf.strip():
            lines.append(buf.decode("utf-8", "replace").strip())
        rc = proc.wait()
        if rc == 0 and os.path.isfile(job["tmp"]) and os.path.getsize(job["tmp"]) > 0:
            try:
                os.replace(job["tmp"], job["out"])
                return True, ""
            except OSError as err:
                return False, str(err)
        try:
            os.remove(job["tmp"])
        except OSError:
            pass
        return False, last_line("\n".join(lines)) if lines else "code %d" % rc


class Menu:
    def __init__(self, csv_dir, snap_dir, title_dir, fonts=(),
                 ui_font=None, scripts_dir=None, start_sound=None, state_path=None,
                 windowed=False, debug_joy=False):
        self.dirs = {"snap": snap_dir, "titles": title_dir}
        self.ui_font_path = ui_font     # police fixe de l'interface (ou None)
        self.csv_dir = csv_dir
        self.scripts_dir = scripts_dir or os.path.join(BASE, "scripts")
        self.start_sound = start_sound
        self.state_path = state_path
        self.debug_joy = debug_joy
        self.windowed = windowed
        # catalogue de jeux (rempli par load_catalog, en fin d'initialisation)
        self.all_rows = []          # lignes du CSV de l'émulateur courant
        self.games = []             # un représentant par famille de clones, selon le mode
        self.families = {}          # nom du parent -> [parent, clones...]
        self.tree = {}
        self.type_counts = {}
        self.emu_open = False       # petite liste de choix de l'émulateur
        self.emu_cursor = 0
        # préférences mémorisées (police, taille, orientation)
        state = load_state(state_path) if state_path else {}
        self.font_files = list(fonts)
        names = [os.path.basename(p) for p in self.font_files]
        self.font_idx = names.index(state["font"]) if state.get("font") in names else 0
        try:
            size = int(state.get("list_size", LIST_SIZE_DEFAULT))
        except (TypeError, ValueError):
            size = LIST_SIZE_DEFAULT
        self.list_size = clamp(size, LIST_SIZE_MIN, LIST_SIZE_MAX)
        self.tate = state.get("orientation") == "tate"
        labels = [e[0] for e in EMULATORS]
        self.emu_idx = labels.index(state["emulator"]) if state.get("emulator") in labels else 0
        # overscan : valeurs du fichier par défaut, remplacées par le réglage enregistré
        default = {"left": OVERSCAN_LEFT, "right": OVERSCAN_RIGHT,
                   "top": OVERSCAN_TOP, "bottom": OVERSCAN_BOTTOM}
        saved = state.get("overscan") if isinstance(state.get("overscan"), dict) else {}
        self.overscan = {}
        for mode in ("yoko", "tate"):
            m = dict(default)
            sm = saved.get(mode)
            if isinstance(sm, dict):
                for k in m:
                    try:
                        m[k] = max(0, int(sm.get(k, m[k])))
                    except (TypeError, ValueError):
                        pass
            self.overscan[mode] = m
        saved_st = state.get("status_show") if isinstance(state.get("status_show"), dict) else {}
        self.status_show = {k: bool(saved_st.get(k, True)) for k in STATUS_VALUES}
        if not any(self.status_show.values()):
            self.status_show = {k: True for k in STATUS_VALUES}
        self.ov_open = False        # cadre de réglage de l'overscan
        self.ov_cursor = 0
        self.ov_backup = None
        # écran de veille : réglages mémorisés, cadre de réglage et état d'exécution
        try:
            delay = int(state.get("saver_delay", SAVER_DELAY_DEFAULT))
        except (TypeError, ValueError):
            delay = SAVER_DELAY_DEFAULT
        self.ss_delay = delay if delay in SAVER_DELAYS else SAVER_DELAY_DEFAULT
        mode = state.get("saver_mode")
        self.ss_mode = mode if mode in [k for k, _l in SAVER_MODES] else SAVER_MODE_DEFAULT
        self.rw = None              # assistant d'ajout / suppression de roms (None = fermé)
        self.romset_pref = state.get("romset") if state.get("romset") in GEN_CSV_FLAGS else "split"
        self.ss_open = False        # cadre de réglage de l'écran de veille
        self.ss_row = 0
        self.ss_col = 0
        self.saver_on = False       # écran de veille actif
        self.last_activity = pygame.time.get_ticks()
        self.ignore_until = 0       # fin de la courte période d'insensibilité après un réveil
        self.saver_order = []       # jeux du slideshow, dans un ordre aléatoire
        self.saver_pos = 0
        self.saver_next = 0
        self.saver_img = None
        self.saver_xy = (0, 0)
        self.saver_title = ""
        self.saver_game = None      # jeu du snap affiché (lancé par le bouton 3)
        self.saver_none = False     # aucun snap trouvé : écran noir
        # liste principale
        self.filter = None          # None = tous les jeux, sinon (type, sous-type)
        self.sort_key = SORTS[0][0]     # tri courant (clé) ; voir la propriété sort_idx
        self.cursor = 0
        self._view_key = None
        self._view = None
        # volets
        self.active = None          # volet ouvert (un seul à la fois) ou None
        self.prog = {n: 0.0 for n in PANELS}    # avancement de l'animation 0..1
        self.exp_type = None        # type déplié dans l'arborescence
        self.tree_cursor = 0        # sélection dans l'arborescence (mémorisée)
        self.action_cursor = 0      # sélection dans le volet des actions
        self.pending = None         # action en attente de confirmation
        self.bottom_cursor = 0      # bouton sélectionné dans le volet du bas
        self.clones_open = False    # cadre des clones au milieu de l'écran
        self.clones = []            # jeux de la famille affichés dans le cadre
        self.clone_cursor = 0
        self.clone_title = ""
        self.message = None         # (texte, échéance en ms ou None)
        self.pw = {"left": MIN_PANEL_W, "right": MIN_PANEL_W}   # largeurs actuelles
        self._pw_cache = {}
        # divers
        self.fonts_cache = {}
        self._glyph_cache = {}
        self.cache = {}
        self.running = True
        self.esc_down = False
        self.joysticks = []
        self.axis_dir = {AXIS_H: 0, AXIS_V: 0}
        self.axis_next = {AXIS_H: 0, AXIS_V: 0}
        self.all_rows, err = self.read_emulator_csv(self.emu_idx)
        self.load_catalog()
        if err:
            print(err)
            self.toast(err, 6000)
        self.init_display()

    # ---------- affichage ----------
    def init_display(self):
        pygame.display.init()
        pygame.font.init()
        self.real = None
        if hasattr(pygame, "SCALED"):
            # pygame 2 : rendu logique 320x240, adapté par pygame à l'écran,
            # sans jamais changer le mode vidéo (utilise le mode du bureau).
            flags = pygame.SCALED
            if not self.windowed:
                flags |= pygame.FULLSCREEN
            self.phys = pygame.display.set_mode((PHYS_W, PHYS_H), flags)
        else:
            # pygame 1.9 (SDL 1.2) : pas de SCALED. On demande un plein écran
            # à la résolution ACTUELLE (aucun changement de mode) et on dessine
            # le 320x240 dessus, centré et agrandi d'un facteur entier.
            if self.windowed:
                self.real = pygame.display.set_mode((PHYS_W, PHYS_H))
            else:
                info = pygame.display.Info()  # avant set_mode = résolution du bureau
                self.real = pygame.display.set_mode(
                    (info.current_w, info.current_h), pygame.FULLSCREEN)
            if self.real.get_size() == (PHYS_W, PHYS_H):
                self.phys = self.real
            else:
                self.phys = pygame.Surface((PHYS_W, PHYS_H)).convert()
        pygame.mouse.set_visible(False)
        self.load_fonts()
        self.init_joysticks()
        self.apply_layout()

    def apply_layout(self):
        """Calcule la géométrie selon l'orientation (YOKO 320x240 / TATE 240x320) et
        l'overscan. Tout est dessiné dans self.screen, sous-surface "zone utile" du
        canevas self.canvas : le reste du code travaille donc en coordonnées relatives
        à cette zone (self.W x self.H) sans se soucier de l'overscan."""
        cw, ch = TATE_SIZE if self.tate else (PHYS_W, PHYS_H)
        self.canvas = pygame.Surface((cw, ch)).convert()    # (TATE : puis pivoté)
        m = self.margins()
        ml, mr = clamp(m["left"], 0, cw // 4), clamp(m["right"], 0, cw // 4)
        mt, mb = clamp(m["top"], 0, ch // 4), clamp(m["bottom"], 0, ch // 4)
        self.safe = pygame.Rect(ml, mt, cw - ml - mr, ch - mt - mb)
        self.screen = self.canvas.subsurface(self.safe)
        self.W, self.H = self.safe.width, self.safe.height
        self.zone_h = self.H - HEADER_H - FOOTER_H     # espace entre les lignes jaunes
        top = HEADER_H
        if self.tate:
            # liste en haut sur toute la largeur, title et snap côte à côte en bas
            bw = clamp(IMG_BORDER_W, 0, 8)              # épaisseur du cadre des images
            iw = max(8, min(TATE_IMG_W, (self.W - 12) // 2 - 2 * bw))
            ih = max(8, TATE_IMG_H * iw // TATE_IMG_W)
            self.img_size = (iw, ih)
            block = ih + 2 * bw + 6
            self.list_rect = pygame.Rect(0, top + LIST_PAD_Y, self.W, self.zone_h - block)
            y = top + self.zone_h - block + 3 + bw
            gap = max(2, (self.W - 2 * (iw + 2 * bw)) // 3)
            self.img_pos = [(gap + bw, y), (self.W - gap - bw - iw, y)]
            self.img_block = block
        else:
            # les deux images (4:3) sont empilées à droite de la liste, réduites au besoin
            bw = clamp(IMG_BORDER_W, 0, 8)              # épaisseur du cadre des images
            avail_w = self.W - LIST_W - 10 - 2 * bw
            avail_h = (self.zone_h - 6) // 2 - 2 * bw
            ih = max(8, min(IMG_H, avail_h, avail_w * 3 // 4))
            iw = ih * 4 // 3
            self.img_size = (iw, ih)
            x = LIST_W + 6 + bw + max(0, (avail_w - iw) // 2)
            total = 2 * (ih + 2 * bw) + 2
            y0 = top + max(2, (self.zone_h - total) // 2) + bw
            self.img_pos = [(x, y0), (x, y0 + ih + 2 * bw + 2)]
            self.list_rect = pygame.Rect(0, top + LIST_PAD_Y, LIST_W, self.zone_h)
            self.img_block = 0
        self.cache = {}                                # images à remettre à l'échelle
        self.update_panel_widths(0, immediate=True)

    def set_tate(self, flag):
        if flag != self.tate:
            self.tate = flag
            self.apply_layout()
            self.load_catalog()         # la liste suit le mode : jeux YOKO ou jeux TATE
            self.save_state()
            script = TATE_SCRIPT if flag else YOKO_SCRIPT
            if script:
                mode = "tate" if flag else "yoko"
                self.exec_script(script, mode.upper(), [mode])

    # ---------- polices ----------
    def font_path(self):
        return self.font_files[self.font_idx] if self.font_files else None

    def font_name(self):
        path = self.font_path()
        return os.path.basename(path) if path else "police par défaut"

    def make_font(self, path, size):
        key = (path, size)
        if key not in self.fonts_cache:
            self.fonts_cache[key] = pygame.font.Font(path, size)
        return self.fonts_cache[key]

    def fit_font(self, path, max_h):
        """Plus grande taille de la police dont le texte ne dépasse pas max_h pixels."""
        size = max_h + 3
        while size > 5:
            f = self.make_font(path, size)
            if f.get_height() <= max_h:
                return f
            size -= 1
        return self.make_font(path, 5)

    def load_fonts(self):
        # 1) interface : police FIXE (self.font et self.small sont la même police)
        try:
            if self.ui_font_path:
                self.font = self.small = self.make_font(self.ui_font_path, UI_FONT_SIZE)
            else:
                raise OSError("police fixe absente")
        except (OSError, RuntimeError) as err:     # repli : police par défaut de pygame
            if self.ui_font_path:
                print("Police fixe inutilisable :", self.ui_font_path, err)
            self.ui_font_path = None
            self.font = self.fit_font(None, UI_MAX_H)
            self.small = self.fit_font(None, UI_SMALL_MAX_H)
        # 2) liste des jeux + volet gauche : police choisie avec « Changer font »
        path = self.font_path()
        try:
            self.list_font = self.make_font(path, self.list_size)
        except (OSError, RuntimeError) as err:     # police illisible : on repasse au défaut
            print("Police inutilisable :", path, err)
            self.font_files = []
            self.font_idx = 0
            self.list_font = self.make_font(None, self.list_size)
        self.row_h = self.list_font.get_height() + 1

    def glyph_box(self, font):
        """(décalage du haut, hauteur) des majuscules/chiffres réellement dessinés dans
        la ligne de la police : sert à centrer le texte verticalement à l'oeil, car
        get_height() inclut des marges (surtout en bas) qui décalent le texte."""
        box = self._glyph_cache.get(font)
        if box is None:
            try:
                rect = font.render(GLYPH_SAMPLE, False, (255, 255, 255)).get_bounding_rect()
                box = (rect.top, max(1, rect.height))
            except Exception:
                box = (0, font.get_height())
            self._glyph_cache[font] = box
        return box

    def center_y(self, font, y, h):
        """Ordonnée où dessiner un texte pour qu'il soit centré dans [y, y+h]."""
        gt, gh = self.glyph_box(font)
        return y + (h - gh) // 2 - gt

    def best_font(self, text, maxw):
        return self.font if self.font.size(text)[0] <= maxw else self.small

    def save_state(self):
        if not self.state_path:
            return
        data = {"font": os.path.basename(self.font_path()) if self.font_path() else None,
                "list_size": self.list_size,
                "orientation": "tate" if self.tate else "yoko",
                "emulator": EMULATORS[self.emu_idx][0],
                "overscan": self.overscan,
                "saver_delay": self.ss_delay,
                "saver_mode": self.ss_mode,
                "romset": self.romset_pref,
                "status_show": self.status_show}
        try:
            os.makedirs(os.path.dirname(self.state_path), exist_ok=True)
            with open(self.state_path, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except OSError as err:
            print("Impossible d'enregistrer les préférences :", err)

    def init_joysticks(self):
        pygame.joystick.quit()
        pygame.joystick.init()
        self.joysticks = []     # on garde les objets (nécessaire avec pygame 2)
        for i in range(pygame.joystick.get_count()):
            js = pygame.joystick.Joystick(i)
            js.init()
            self.joysticks.append(js)

    def image(self, kind, name):
        key = (kind, name)
        if key not in self.cache:
            p = os.path.join(self.dirs[kind], name + ".png")
            img = None
            if os.path.isfile(p):
                img = pygame.image.load(p).convert()
                img = pygame.transform.scale(img, self.img_size)
            self.cache[key] = img
        return self.cache[key]

    # ---------- liste principale ----------
    def layout(self, items):
        """Lignes affichées (titres de groupe + entrées) et ligne de chaque entrée."""
        rows, item_rows, last = [], [], None
        for i, (label, _game, group) in enumerate(items):
            if group is not None and group.lower() != last:
                rows.append(("header", group, None))
                last = group.lower()
            item_rows.append(len(rows))
            rows.append(("item", label, i))
        return rows, item_rows

    def view(self):
        """(items, rows, item_rows) de la liste courante, mis en cache."""
        key = (self.filter, self.sort_key)
        if key != self._view_key:
            if self.filter is None:
                games = self.games
            elif self.filter[1] is None:        # un type entier (tous ses sous-types)
                games = [g for sub in self.tree[self.filter[0]].values() for g in sub]
            else:
                games = self.tree[self.filter[0]][self.filter[1]]
            sort_key = self.sorts()[self.sort_idx][0]
            st = {id(g): short_title(g["title"]).lower() for g in games}

            def tkey(g):
                return (st[id(g)], g["title"].lower())

            if sort_key == "title":
                games = sorted(games, key=tkey)
                items = [(short_title(g["title"]), g, None) for g in games]
            elif sort_key == "type":
                # tri par sous-catégorie ; dans un type entier, le titre de section
                # est le sous-type seul, sinon « Type / Sous-type »
                whole_type = self.filter is not None

                def tgroup(g):
                    return g["subtype"] if whole_type else g["type"] + " / " + g["subtype"]

                games = sorted(games, key=lambda g: (g["type"].lower(), g["subtype"].lower())
                               + tkey(g))
                items = [(short_title(g["title"]), g, tgroup(g)) for g in games]
            else:
                # tri par éditeur, année ou résolution : chaque entrée porte son
                # groupe, affiché comme titre de section (valeurs vides en dernier)
                def value(g):
                    return (g.get(sort_key) or "").strip()

                if sort_key == "resolution":
                    def order(g):
                        return (res_order(value(g)),) + tkey(g)
                else:
                    def order(g):
                        return (value(g) == "", value(g).lower()) + tkey(g)

                games = sorted(games, key=order)
                items = [(short_title(g["title"]), g, value(g) or "Inconnu") for g in games]
            rows, item_rows = self.layout(items)
            self._view, self._view_key = (items, rows, item_rows), key
        return self._view

    def list_rows(self):
        """Nombre de lignes visibles dans la liste des jeux."""
        return max(1, self.list_rect.height // self.row_h)

    def selected_game(self):
        items = self.view()[0]
        return items[self.cursor][1] if items else None

    def move(self, d):
        n = len(self.view()[0])
        if n:   # la sélection s'arrête aux extrémités (pas de bouclage)
            self.cursor = clamp(self.cursor + d, 0, n - 1)

    def move_page(self, d):
        """Saute d'une page affichée (titres de groupe compris), sans boucler."""
        items, _rows, item_rows = self.view()
        n = len(items)
        if not n:
            return
        target = item_rows[self.cursor] + d * (self.list_rows() - 1)
        if d > 0:
            new = max(bisect_right(item_rows, target) - 1, self.cursor + 1)
        else:
            new = min(bisect_left(item_rows, target), self.cursor - 1)
        self.cursor = clamp(new, 0, n - 1)

    def sorts(self):
        """Tris proposés dans le volet du haut : « Type » n'est proposé que quand la
        liste contient plusieurs sous-types (tous les jeux, ou un type entier)."""
        if self.filter is None or self.filter[1] is None:
            return SORTS
        return [x for x in SORTS if x[0] != "type"]

    @property
    def sort_idx(self):
        keys = [k for k, _l in self.sorts()]
        return keys.index(self.sort_key) if self.sort_key in keys else 0

    def set_sort(self, idx):
        """Change le tri en gardant, si possible, le même jeu sélectionné."""
        key = self.sorts()[clamp(idx, 0, len(self.sorts()) - 1)][0]
        if key == self.sort_key:
            return
        game = self.selected_game()
        self.sort_key = key
        if game is not None:
            for i, (_l, g, _grp) in enumerate(self.view()[0]):
                if g is game:
                    self.cursor = i
                    break

    def set_filter(self, flt):
        self.filter = flt
        self.cursor = 0
        if self.sort_key not in [k for k, _l in self.sorts()]:   # « Type » n'existe plus
            self.sort_key = SORTS[0][0]

    # ---------- volet gauche : arborescence ----------
    def tree_rows(self):
        """Lignes de l'arbre : (genre, libellé, nombre, type, sous-type)."""
        rows = [("all", "Tous les jeux", len(self.games), None, None)]
        for t in sorted(self.tree):
            if t == self.exp_type:
                rows.append(("type", t, None, t, None))
                for s in sorted(self.tree[t]):
                    rows.append(("sub", s, len(self.tree[t][s]), t, s))
            else:
                rows.append(("type", t, self.type_counts[t], t, None))
        return rows

    def tree_vis(self):
        return max(2, self.zone_h // self.row_h)

    def tree_move(self, d):
        n = len(self.tree_rows())
        self.tree_cursor = clamp(self.tree_cursor + d, 0, n - 1)

    def tree_page(self, d):
        self.tree_move(d * (self.tree_vis() - 1))

    def tree_enter(self):
        rows = self.tree_rows()
        kind, _label, _count, t, s = rows[clamp(self.tree_cursor, 0, len(rows) - 1)]
        if kind == "type" and self.exp_type == t:
            # 2e validation d'un type déjà déplié : toute sa liste de jeux est chargée
            self.set_filter((t, None))
            self.active = None
        elif kind == "type":
            self.exp_type = t
            # le repliement d'un autre type décale les lignes : on suit le type
            for i, r in enumerate(self.tree_rows()):
                if r[0] == "type" and r[3] == t:
                    self.tree_cursor = i
                    break
        else:
            self.set_filter(None if kind == "all" else (t, s))
            self.active = None      # le volet se range tout seul

    # ---------- volet bas : police ----------
    def bottom_enter(self):
        action = FONT_BUTTONS[self.bottom_cursor][1]
        if action == "font":
            if self.font_files:
                self.font_idx = (self.font_idx + 1) % len(self.font_files)
        elif action == "plus":
            self.list_size = min(LIST_SIZE_MAX, self.list_size + 1)
        elif action == "minus":
            self.list_size = max(LIST_SIZE_MIN, self.list_size - 1)
        self.load_fonts()
        self.tree_cursor = clamp(self.tree_cursor, 0, len(self.tree_rows()) - 1)
        self.save_state()

    # ---------- volet droit : actions ----------
    def action_move(self, d):
        self.action_cursor = clamp(self.action_cursor + d, 0, len(ACTIONS) - 1)
        self.pending = None

    def action_enter(self):
        _label, _kind, _arg, confirm = ACTIONS[self.action_cursor]
        if confirm and self.pending != self.action_cursor:
            self.pending = self.action_cursor      # demande une 2e validation
            return
        self.pending = None
        self.run_action(self.action_cursor)

    def run_action(self, idx):
        label, kind, arg, _confirm = ACTIONS[idx]
        self.active = None
        if kind == "tate":
            self.set_tate(True)
        elif kind == "yoko":
            self.set_tate(False)
        elif kind == "script":
            self.run_script(label, arg)
        elif kind == "emulator":
            self.open_emulators()
        elif kind == "overscan":
            self.open_overscan()
        elif kind == "saver":
            self.open_saver_settings()
        elif kind == "addroms":
            self.rw_start_add()
        elif kind == "delrom":
            self.rw_start_del()
        elif kind == "delhi":
            self.rw_start_hi()
        elif kind == "getinp":
            self.rw_start_inp()
        elif kind == "status":
            self.rw_start_status()
        elif kind == "reboot":
            self.rw_new("reboot")
            self.rw_dialog("reboot_confirm", "Rebooter la borne ?", [],
                           [("yes", "Oui"), ("no", "Non")], cursor=1, row=True)

    def reboot(self):
        """Envoie REBOOT_CMD (sans terminal : sudo ne peut pas rester bloqué sur un mot de passe)."""
        try:
            proc = subprocess.Popen(REBOOT_CMD, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, universal_newlines=True,
                                    start_new_session=True)
            try:
                out, _ = proc.communicate(timeout=2)
            except subprocess.TimeoutExpired:
                self.toast("Redémarrage en cours...", None)
                return
        except OSError as err:
            self.toast("Reboot impossible : %s" % (err.strerror or err), 5000)
            return
        if proc.returncode != 0:
            self.toast("Reboot impossible : %s" % (last_line(out) if (out or "").strip()
                                                   else "code %d" % proc.returncode), 5000)
        else:
            self.toast("Redémarrage en cours...", None)

    def toast(self, text, ms=2500):
        """Message affiché en bas de l'écran (ms=None : jusqu'au message suivant)."""
        self.message = (text, None if ms is None else pygame.time.get_ticks() + ms)

    def run_script(self, label, script):
        """Action « script » : scripts/<script> reçoit le nom du jeu sélectionné en $1."""
        game = self.selected_game() or {}
        self.exec_script(os.path.join(self.scripts_dir, script), label,
                         [game.get("name", "")], cwd=self.scripts_dir)

    def exec_script(self, path, label, args=(), cwd=None):
        """Exécute un script (via bash s'il n'est pas exécutable) en affichant « en cours »
        puis OK / ECHEC. Il reçoit args en paramètres et des variables CRTMENU_* :
        ROM, TITLE, MAME (binaire), EMULATOR, MODE (tate/yoko)."""
        path = os.path.expanduser(path)
        if not os.path.isfile(path):
            self.toast("Script introuvable : " + os.path.basename(path), 4000)
            return
        game = self.selected_game() or {}
        emu = EMULATORS[self.emu_idx]
        cmd = [path] if os.access(path, os.X_OK) else [shutil.which("bash") or "sh", path]
        cmd += list(args)
        env = dict(os.environ, CRTMENU_ROM=game.get("name", ""),
                   CRTMENU_TITLE=game.get("title", ""), CRTMENU_MAME=emu[1],
                   CRTMENU_EMULATOR=emu[0], CRTMENU_MODE="tate" if self.tate else "yoko")
        self.toast(label + " ...", None)
        self.draw()                     # affiche "en cours" avant d'attendre le script
        try:
            rc = subprocess.run(cmd, env=env,
                                cwd=cwd or os.path.dirname(os.path.abspath(path))).returncode
            result = "OK" if rc == 0 else "ECHEC (code %d)" % rc
        except OSError as err:
            result = "ECHEC (%s)" % err
        pygame.event.clear()
        self.axis_dir = {AXIS_H: 0, AXIS_V: 0}
        self.last_activity = pygame.time.get_ticks()
        self.toast("%s : %s" % (label, result), 3500)

    # ---------- émulateurs et catalogue de jeux ----------
    def read_emulator_csv(self, idx):
        """Lit le CSV de l'émulateur idx. Renvoie (lignes, message d'erreur ou None)."""
        csv_name = EMULATORS[idx][3]
        path = os.path.join(self.csv_dir, os.path.expanduser(csv_name))
        if not os.path.isfile(path):
            return [], "CSV introuvable : " + csv_name
        try:
            return load_games(path), None
        except (OSError, ValueError, csv.Error) as err:
            return [], "CSV illisible : %s (%s)" % (csv_name, err.__class__.__name__)

    def load_catalog(self):
        """Construit la liste affichée : jeux du CSV de l'émulateur courant, filtrés selon
        le mode (YOKO/TATE), avec UN SEUL représentant par famille de clones (le parent
        s'il est présent, sinon le premier par titre). Les clones restent accessibles
        dans le cadre des clones."""
        mode = "tate" if self.tate else "yoko"
        rows = [g for g in self.all_rows
                if (g.get("mode") or "").strip().lower() in ("", mode)
                and self.status_show.get((g.get("status") or "").strip().lower(), True)]
        self.families = {}
        for g in rows:
            self.families.setdefault(g.get("cloneof") or g["name"], []).append(g)
        for key, fam in self.families.items():
            fam.sort(key=lambda g, k=key: (g["name"] != k, g["title"].lower()))
        self.games = [fam[0] for fam in self.families.values()]
        self.tree = build_tree(self.games)
        self.type_counts = {t: sum(len(v) for v in sub.values())
                            for t, sub in self.tree.items()}
        self.filter = None
        self.cursor = 0
        self.exp_type = None
        self.tree_cursor = 0
        self._view_key = None
        self._view = None
        self._pw_cache = {}
        self.clones_open = False
        self.clones = []

    def apply_status_filter(self):
        """Reconstruit la liste après un changement des états affichés, en gardant autant que
        possible le filtre de l'arbre et le jeu en surbrillance."""
        old_filter, old_exp = self.filter, self.exp_type
        g = self.selected_game()
        key = (g.get("cloneof") or g["name"]) if g else None
        self.load_catalog()
        if old_exp in self.tree:
            self.exp_type = old_exp
        if old_filter is not None:
            t, sub = old_filter
            if t in self.tree and (sub is None or sub in self.tree[t]):
                self.filter = old_filter
                self.exp_type = t if sub is not None or old_exp == t else self.exp_type
        for i, (kind, _n, _c, t, sub) in enumerate(self.tree_rows()):
            if (self.filter is None and kind == "all") or \
               (self.filter is not None and kind == ("type" if self.filter[1] is None else "sub")
                    and (t, sub) == self.filter):
                self.tree_cursor = i
                break
        self._view_key = None
        for i, (_l, gg, _grp) in enumerate(self.view()[0]):
            if (gg.get("cloneof") or gg["name"]) == key:
                self.cursor = i
                break

    def rw_start_status(self):
        rw = self.rw_new("status")
        rw.checks = [self.status_show[k] for k in STATUS_VALUES]
        opts = [("st%d" % i, k) for i, k in enumerate(STATUS_VALUES)] + [("ok", "Valider")]
        self.rw_dialog("status_pick", "État des roms", ["Jeux à afficher :"], opts,
                       checks=rw.checks)

    def open_emulators(self):
        """Ouvre la petite liste de choix de l'émulateur."""
        self.emu_open = True
        self.emu_cursor = self.emu_idx
        self.active = None
        self.pending = None
        self.clones_open = False

    def emu_move(self, d):
        self.emu_cursor = clamp(self.emu_cursor + d, 0, len(EMULATORS) - 1)

    def emu_select(self):
        """Valide l'émulateur en surbrillance : charge son CSV et reconstruit la liste."""
        idx = self.emu_cursor
        self.emu_open = False
        if idx == self.emu_idx:
            return
        rows, err = self.read_emulator_csv(idx)
        if err:
            self.toast(err, 4000)       # on garde l'émulateur actuel
            return
        self.emu_idx = idx
        self.all_rows = rows
        self.load_catalog()
        self.save_state()
        self.toast("%s : %d jeux" % (EMULATORS[idx][0], len(self.games)), 3000)

    # ---------- réglage interactif de l'overscan ----------
    def margins(self):
        """Marges d'overscan de l'orientation courante : {left, right, top, bottom}."""
        return self.overscan["tate" if self.tate else "yoko"]

    def overscan_limit(self, edge):
        cw, ch = TATE_SIZE if self.tate else (PHYS_W, PHYS_H)
        return (cw if edge in ("left", "right") else ch) // 4

    def open_overscan(self):
        self.ov_open = True
        self.ov_cursor = 0                      # « OK »
        self.ov_backup = dict(self.margins())   # pour annuler
        self.active = None
        self.pending = None
        self.clones_open = False
        self.emu_open = False

    def cancel_overscan(self):
        """Ferme le cadre sans enregistrer : retour aux marges d'avant."""
        if not self.ov_open:
            return
        self.ov_open = False
        if self.ov_backup:
            self.margins().update(self.ov_backup)
        self.ov_backup = None
        self.apply_layout()
        self.toast("Overscan : réglage annulé", 2000)

    def ov_layout(self):
        """(cadre, mini-écran, centres des 9 éléments dans l'ordre de OV_ITEMS)."""
        W, H = self.W, self.H
        bw, bh = min(150, W - 6), min(116, H - 6)
        box = pygame.Rect((W - bw) // 2, (H - bh) // 2, bw, bh)
        r = box.inflate(-36, -36)
        cx, cy = r.centerx, r.centery
        xe, ye = r.right - 1, r.bottom - 1
        pos = {("ok", "ok"): (cx, cy),
               ("top", "out"): (cx, r.top - 10), ("top", "in"): (cx, r.top + 8),
               ("bottom", "in"): (cx, ye - 8), ("bottom", "out"): (cx, ye + 10),
               ("left", "out"): (r.left - 10, cy), ("left", "in"): (r.left + 8, cy),
               ("right", "in"): (xe - 8, cy), ("right", "out"): (xe + 10, cy)}
        return box, r, [pos[it] for it in OV_ITEMS]

    def ov_move(self, dx, dy):
        """Sélectionne l'élément le plus proche dans la direction donnée."""
        pts = self.ov_layout()[2]
        x0, y0 = pts[self.ov_cursor]
        best, best_cost = None, None
        for i, (x, y) in enumerate(pts):
            if dx:
                prim, perp = (x - x0) * dx, abs(y - y0)
            else:
                prim, perp = (y - y0) * dy, abs(x - x0)
            if prim <= 0:
                continue
            cost = prim + 2 * perp
            if best_cost is None or cost < best_cost:
                best, best_cost = i, cost
        if best is not None:
            self.ov_cursor = best

    def ov_validate(self):
        edge, kind = OV_ITEMS[self.ov_cursor]
        if edge == "ok":                        # enregistre et ferme
            self.ov_open = False
            self.ov_backup = None
            self.save_state()
            self.toast("Overscan enregistré", 2500)
            return
        m = self.margins()
        # flèche intérieure : le bord rentre (marge +1) ; extérieure : il sort (marge -1)
        new = clamp(m[edge] + (1 if kind == "in" else -1), 0, self.overscan_limit(edge))
        if new != m[edge]:
            m[edge] = new
            self.apply_layout()                 # en direct

    # ---------- écran de veille ----------
    def ss_rows(self):
        """Lignes du cadre de réglage : (type, libellés des choix)."""
        return [("delay", ["%d min" % d for d in SAVER_DELAYS]),
                ("mode", [lbl for _k, lbl in SAVER_MODES]),
                ("ok", ["OK"])]

    def ss_current(self, kind):
        """Index du choix actuellement enregistré pour une ligne."""
        if kind == "delay":
            return SAVER_DELAYS.index(self.ss_delay)
        if kind == "mode":
            return [k for k, _l in SAVER_MODES].index(self.ss_mode)
        return None

    def open_saver_settings(self):
        self.ss_open = True
        self.ss_row = 0
        self.ss_col = self.ss_current("delay")
        self.active = None
        self.pending = None
        self.clones_open = False
        self.emu_open = False
        self.ov_open = False

    def ss_move(self, dx, dy):
        rows = self.ss_rows()
        if dy:      # on arrive sur le choix actuel de la nouvelle ligne
            self.ss_row = clamp(self.ss_row + dy, 0, len(rows) - 1)
            self.ss_col = self.ss_current(rows[self.ss_row][0]) or 0
        else:
            n = len(rows[self.ss_row][1])
            self.ss_col = clamp(self.ss_col + dx, 0, n - 1)

    def ss_validate(self):
        kind, _labels = self.ss_rows()[self.ss_row]
        if kind == "ok":
            self.ss_open = False
            return
        if kind == "delay":
            self.ss_delay = SAVER_DELAYS[self.ss_col]
        else:
            self.ss_mode = SAVER_MODES[self.ss_col][0]
        self.save_state()

    def start_saver(self):
        """Active l'écran de veille : noir, ou slideshow des snaps du mode en cours."""
        self.saver_on = True
        self.saver_img = None
        self.saver_title = ""
        self.saver_game = None
        self.saver_none = False
        self.saver_next = 0                     # première image tout de suite
        self.saver_order = list(self.games)     # jeux du mode (YOKO/TATE) et de l'émulateur
        random.shuffle(self.saver_order)
        self.saver_pos = 0

    def stop_saver(self):
        self.saver_on = False
        self.saver_img = None
        self.saver_game = None
        self.saver_order = []

    def saver_pick(self):
        """Choisit le prochain snap qui existe, l'étire pour remplir tout l'écran (largeur et
        hauteur), et mémorise son jeu et son titre simplifié."""
        self.saver_img = None
        self.saver_title = ""
        self.saver_game = None
        n = len(self.saver_order)
        aw, ah = self.W, self.H
        for _ in range(n):
            g = self.saver_order[self.saver_pos % n]
            self.saver_pos += 1
            path = os.path.join(self.dirs["snap"], g["name"] + ".png")
            if not os.path.isfile(path):
                continue
            try:
                img = pygame.image.load(path).convert()
                iw, ih = img.get_size()
                size = (aw, ah)
                try:
                    img = pygame.transform.smoothscale(img, size)
                except (ValueError, pygame.error):
                    img = pygame.transform.scale(img, size)
            except (pygame.error, OSError, ZeroDivisionError):
                continue
            self.saver_img = img
            self.saver_xy = ((aw - size[0]) // 2, (ah - size[1]) // 2)
            self.saver_title = short_title(g["title"])
            self.saver_game = g
            return
        self.saver_none = True                          # aucun snap : écran noir

    def draw_saver(self):
        self.canvas.fill((0, 0, 0))
        self.cz("saver_title")
        if self.ss_mode == "slides" and not self.saver_none:
            now = pygame.time.get_ticks()
            if now >= self.saver_next:
                self.saver_pick()
                self.saver_next = now + SAVER_SLIDE_MS
            if self.saver_img is not None:
                self.screen.blit(self.saver_img, self.saver_xy)
                # titre jaune à contour noir, sans fond, centré ; le bas des
                # lettres est à SAVER_TITLE_BOTTOM pixels du bas de l'écran
                font = self.list_font
                gt, gh = self.glyph_box(font)
                tw = font.size(self.saver_title)[0]
                tx = max(2, (self.W - tw) // 2)
                ty = self.H - SAVER_TITLE_BOTTOM - gt - gh
                ow = max(0, SAVER_TITLE_OUTLINE_W)
                for dx in range(-ow, ow + 1):           # contour : le titre décalé en noir
                    for dy in range(-ow, ow + 1):
                        if dx or dy:
                            self.text(self.saver_title, (tx + dx, ty + dy),
                                      SAVER_TITLE_OUTLINE_COLOR, font, maxw=self.W - 4, caps=False)
                self.text(self.saver_title, (tx, ty), SAVER_TITLE_COLOR, font, maxw=self.W - 4)
        self.present()

    def draw_saver_settings(self):
        """Cadre de réglage : délai, mode, OK (choix actuel en vert, sélection surlignée)."""
        if not self.ss_open:
            return
        scr, f = self.screen, self.small
        fh = f.get_height()
        head = fh + 6
        bw = min(200, self.W - 6)
        block = fh + 2 + CELL_H + 4
        bh = head + 3 + 2 * block + CELL_H + 6
        box = pygame.Rect((self.W - bw) // 2, (self.H - bh) // 2, bw, bh)
        pygame.draw.rect(scr, PANEL_BG, box)
        pygame.draw.rect(scr, ACCENT, box, 1)
        self.text("Écran de veille", (box.x + 5, box.y + 3), ACCENT, f, maxw=bw - 10)
        pygame.draw.line(scr, ACCENT, (box.x, box.y + head - 1), (box.right - 1, box.y + head - 1))
        captions = {"delay": "Délai avant veille", "mode": "Mode"}
        y, gap = box.y + head + 3, 3
        for ri, (kind, labels) in enumerate(self.ss_rows()):
            n = len(labels)
            if kind == "ok":
                cw = 36
                x0 = box.x + (bw - cw) // 2
            else:
                self.text(captions[kind], (box.x + 6, y), DIM, f, maxw=bw - 12)
                y += fh + 2
                cw = (bw - 12 - gap * (n - 1)) // n
                x0 = box.x + 6
            cur = self.ss_current(kind)
            for ci, label in enumerate(labels):
                cell = pygame.Rect(x0 + ci * (cw + gap), y, cw, CELL_H)
                sel = ri == self.ss_row and ci == self.ss_col
                chosen = ci == cur
                if sel:
                    pygame.draw.rect(scr, SEL_BG, cell)
                else:
                    pygame.draw.rect(scr, GREEN if chosen else (60, 60, 110), cell, 1)
                tw = f.size(label)[0]
                self.text(label, (cell.x + max(1, (cw - tw) // 2), self.center_y(f, cell.y, cell.h)),
                          SEL_FG if sel else (GREEN if chosen else FG), f, maxw=cw - 2)
            y += CELL_H + 4

    # ---------- ajout / suppression de roms ----------
    def rw_busy(self):
        return self.rw is not None and self.rw.step in ("usb_busy", "copy", "gen", "unmount")

    def rw_new(self, kind):
        self.active = None
        self.pending = None
        self.clones_open = False
        self.emu_open = False
        self.ov_open = False
        self.ss_open = False
        self.rw = types.SimpleNamespace(
            kind=kind, step="", dlg=None, cursor=0, worker=None,
            dirs=romdirs_from_rows(self.all_rows), queue=[], sel=[], cwd=USB_MOUNT,
            items=[], bcur=0, focus="list", bar=0, romset=self.romset_pref,
            checks=[True] * len(EMULATORS), copied=0, notes=[], files=[], mounted=False)
        return self.rw

    def rw_dialog(self, step, title, lines, options, cursor=0, checks=None, row=False):
        """Affiche une boîte de dialogue : lignes de texte (ou (texte, couleur)) et choix
        [(identifiant, libellé)] ; checks = cases à cocher des premiers choix ;
        row=True : choix affichés côte à côte sur une ligne (gauche/droite pour choisir)."""
        rw = self.rw
        rw.step = step
        rw.dlg = {"title": title, "lines": lines, "options": options, "checks": checks, "row": row}
        rw.cursor = cursor

    def rw_busy_dialog(self, step, title, lines):
        self.rw.step = step
        self.rw.dlg = {"title": title, "lines": lines, "options": [], "checks": None, "row": False}

    def rw_close(self):
        self.rw = None
        self.axis_dir = {AXIS_H: 0, AXIS_V: 0}

    # --- ajout : clé USB
    def rw_start_add(self):
        rw = self.rw_new("add")
        if is_mounted(USB_MOUNT):
            rw.mounted = True
            self.rw_enter_browse()
        else:
            self.rw_dialog("usb_prompt", "Ajouter des roms",
                           ["Insérez une clé USB, puis validez."],
                           [("mount", "Monter la clé"), ("cancel", "Annuler")])

    def rw_mount(self):
        self.rw_busy_dialog("usb_busy", "Clé USB", ["Montage de la clé..."])
        writable = self.rw.kind == "inp"            # la copie des INP écrit sur la clé
        self.rw.worker = TaskWorker(lambda: mount_usb(readonly=not writable))
        self.rw.worker.start()

    def rw_unmount(self):
        self.rw_busy_dialog("unmount", "Clé USB", ["Démontage de la clé..."])
        self.rw.worker = TaskWorker(umount_usb)
        self.rw.worker.start()

    def rw_finish(self):
        """Fin de l'assistant : démonte la clé (ajout), puis invite à la débrancher."""
        rw = self.rw
        if rw.kind in ("add", "inp") and (rw.mounted or is_mounted(USB_MOUNT)):
            self.rw_unmount()
        else:
            self.rw_close()

    # --- navigateur de la clé
    def rw_enter_browse(self):
        rw = self.rw
        rw.step = "browse"
        rw.dlg = None
        rw.cwd = USB_MOUNT
        rw.bar = 0
        self.rw_load_dir()

    def rw_load_dir(self, select=None):
        rw = self.rw
        dirs, zips = list_usb_dir(rw.cwd)
        items = []
        if os.path.realpath(rw.cwd) != os.path.realpath(USB_MOUNT):
            items.append(("up", "..", 0))
        items += [("dir", d, 0) for d in dirs]
        for z in zips:
            try:
                size = os.path.getsize(os.path.join(rw.cwd, z))
            except OSError:
                size = 0
            items.append(("zip", z, size))
        rw.items = items
        rw.bcur = 0
        if select:
            for i, it in enumerate(items):
                if it[1] == select:
                    rw.bcur = i
                    break
        elif len(items) > 1 and items[0][0] == "up":
            rw.bcur = 1                     # on n'arrive pas sur « .. »
        rw.focus = "list" if items else "bar"

    def rw_geom(self):
        """(y du haut de la liste, hauteur d'une ligne, lignes visibles) du navigateur."""
        top = HEADER_H + CELL_H + 6
        rh = CELL_H
        return top, rh, max(1, (self.H - FOOTER_H - top) // rh)

    def rw_browse_validate(self):
        rw = self.rw
        if rw.focus == "bar":
            if rw.bar == 0:                                  # valider la sélection
                if not rw.sel:
                    self.toast("Cochez d'abord des fichiers zip", 2500)
                    return
                self.rw_dialog("pick_mode", "Copier pour...",
                               ["%d fichier(s) sélectionné(s)." % len(rw.sel)],
                               [("tate", "TATE"), ("yoko", "YOKO"), ("back", "Retour")])
            elif rw.bar == 1:                                # transférer
                if rw.sel:
                    self.toast("Validez d'abord la sélection en cours", 3000)
                elif not rw.queue:
                    self.toast("Aucun lot validé à transférer", 2500)
                else:
                    self.rw_start_copy()
            else:
                self.rw_cancel_request()
            return
        kind, name, _size = rw.items[rw.bcur]
        if kind == "up":
            left = os.path.basename(rw.cwd)
            rw.cwd = os.path.dirname(rw.cwd)
            self.rw_load_dir(select=left)
        elif kind == "dir":
            rw.cwd = os.path.join(rw.cwd, name)
            self.rw_load_dir()
        else:
            path = os.path.join(rw.cwd, name)
            if path in rw.sel:
                rw.sel.remove(path)
            else:
                rw.sel.append(path)

    def rw_queue_selection(self, mode):
        rw = self.rw
        n = 0
        for path in rw.sel:
            if (mode, path) not in rw.queue:
                rw.queue.append((mode, path))
                n += 1
        rw.sel = []
        rw.step = "browse"
        rw.dlg = None
        self.toast("%d fichier(s) pour %s" % (n, mode.upper()), 2500)

    # --- transfert
    # --- effacement des hiscores (.hi) du jeu sélectionné et de ses clones
    def rw_start_hi(self):
        g = self.selected_game()
        if g is None:
            self.toast("Aucun jeu sélectionné", 2500)
            return
        key = g.get("cloneof") or g["name"]
        members = [r for r in self.all_rows if (r.get("cloneof") or r["name"]) == key]
        members.sort(key=lambda r: r["name"] != g["name"])      # le jeu en surbrillance d'abord
        rw = self.rw_new("hi")
        title = short_title(g["title"])
        hi_dirs = find_sibling_dirs(HI_DIR_NAME, members, rw.dirs, HI_DIR)
        if not hi_dirs:
            self.rw_dialog("message", "Effacer les hiscores",
                           ["Dossier « %s » introuvable" % HI_DIR_NAME,
                            "à côté des dossiers de roms."], [("ok", "OK")])
            return
        rw.files = find_hi_files(members, hi_dirs)
        if not rw.files:
            self.rw_dialog("message", "Effacer les hiscores",
                           ["Aucun fichier %s pour" % HI_EXT, title], [("ok", "OK")])
            return
        own = g["name"].lower() + HI_EXT
        rw.hi_checks = [HI_PRECHECK_SELECTED and os.path.basename(p).lower() == own
                        for p in rw.files]
        opts = [("hi%d" % i, os.path.basename(p)) for i, p in enumerate(rw.files)]
        opts += [("go", "Effacer la sélection"), ("cancel", "Annuler")]
        self.rw_dialog("hi_pick", "Effacer les hiscores",
                       ["Hiscores de « %s »." % title, "Cochez ceux à effacer :"],
                       opts, checks=rw.hi_checks)

    def rw_hi_delete(self):
        rw = self.rw
        todo = [p for p, c in zip(rw.files, rw.hi_checks) if c]
        if not todo:
            self.toast("Cochez au moins un fichier", 2500)
            return
        done, errs = 0, []
        for path in todo:
            try:
                os.remove(path)
                done += 1
            except OSError as err:
                errs.append("%s : %s" % (os.path.basename(path), err.strerror or err))
        if errs:
            lines = ["%d fichier(s) effacé(s), %d erreur(s) :" % (done, len(errs))]
            lines += [(x, ORANGE) for x in errs[:4]]
            self.rw_dialog("hi_report", "Effacer les hiscores", lines, [("ok", "OK")])
        else:
            self.toast("%d hiscore(s) effacé(s)" % done, 3000)
            self.rw_close()

    # --- récupération du dossier inp sur une clé USB
    def rw_start_inp(self):
        g = self.selected_game()
        rw = self.rw_new("inp")
        dirs = find_sibling_dirs(INP_DIR_NAME, [g] if g else [], rw.dirs, INP_DIR)
        title = "Récupérer les INP"
        if not dirs:
            self.rw_dialog("message", title, ["Dossier « %s » introuvable" % INP_DIR_NAME,
                                              "à côté des dossiers de roms."], [("ok", "OK")])
            return
        rw.jobs = inp_jobs(dirs[0], USB_MOUNT)
        if not rw.jobs:
            self.rw_dialog("message", title, ["Le dossier « %s » est vide." % INP_DIR_NAME],
                           [("ok", "OK")])
            return
        if is_mounted(USB_MOUNT):
            self.rw_mount()                 # déjà montée : remontée en écriture si besoin
        else:
            self.rw_dialog("usb_prompt", title,
                           ["Insérez une clé USB, puis validez.",
                            "%d fichier(s) à copier." % len(rw.jobs)],
                           [("mount", "Monter la clé"), ("cancel", "Annuler")])

    def rw_inp_copy(self):
        rw = self.rw
        need = 0
        for src, _dst in rw.jobs:
            try:
                need += os.path.getsize(src)
            except OSError:
                pass
        try:
            free = shutil.disk_usage(USB_MOUNT).free
        except OSError:
            free = None
        if free is not None and need > free:
            self.rw_dialog("inp_error", "Récupérer les INP",
                           [("Place insuffisante sur la clé : %s requis, %s libre."
                             % (fmt_size(need), fmt_size(free)), ORANGE)], [("ok", "OK")])
            return
        self.rw_busy_dialog("copy", "Récupérer les INP", [])
        rw.worker = CopyWorker(rw.jobs)
        rw.worker.start()

    def rw_start_copy(self):
        rw = self.rw
        jobs = [(path, os.path.join(rw.dirs[mode], os.path.basename(path)))
                for mode, path in rw.queue]
        self.rw_busy_dialog("copy", "Transfert des roms", [])
        rw.worker = CopyWorker(jobs)
        rw.worker.start()

    def rw_after_copy(self):
        if self.rw.kind == "inp":
            self.rw_finish()                # démonte la clé et invite à la retirer
        elif self.rw.copied:
            self.rw_ask_romset()
        else:
            self.rw_finish()

    # --- romset, émulateurs, génération du CSV (commun à l'ajout et à la suppression)
    def rw_ask_romset(self):
        opts = [("split", "Split"), ("merged", "Merged"), ("skip", "Annuler")]
        cur = [o[0] for o in opts].index(self.rw.romset)
        self.rw_dialog("romset", "Régénérer le CSV", ["Le romset est-il split ou merged ?"],
                       opts, cursor=cur)

    def rw_ask_emus(self):
        rw = self.rw
        opts = [("emu%d" % i, e[0]) for i, e in enumerate(EMULATORS)]
        opts += [("go", "Lancer la génération"), ("skip", "Annuler")]
        self.rw_dialog("emus", "Régénérer le CSV", ["Pour quels émulateurs ?"], opts,
                       cursor=len(EMULATORS), checks=rw.checks)

    def rw_gen_jobs(self):
        """Commandes gen_csv.py des émulateurs cochés. Les dossiers de roms sont repris du
        CSV actuel de chaque émulateur. Renvoie (jobs, problèmes)."""
        rw = self.rw
        gen = os.path.join(self.csv_dir, GEN_CSV_SCRIPT)
        cat = os.path.join(self.csv_dir, CATVER_INI)
        if not os.path.isfile(gen):
            return [], ["%s introuvable dans %s" % (GEN_CSV_SCRIPT, self.csv_dir)]
        if not os.path.isfile(cat):
            return [], ["%s introuvable dans %s" % (CATVER_INI, self.csv_dir)]
        jobs, problems = [], []
        for i, checked in enumerate(rw.checks):
            if not checked:
                continue
            label, binary, _args, csv_name = EMULATORS[i][:4]
            xml = os.path.join(self.csv_dir, os.path.basename(os.path.expanduser(binary)) + ".xml")
            if not os.path.isfile(xml):
                problems.append("%s : %s introuvable" % (label, os.path.basename(xml)))
                continue
            rows = self.all_rows if i == self.emu_idx else self.read_emulator_csv(i)[0]
            dirs = romdirs_from_rows(rows) if rows else rw.dirs
            out = os.path.join(self.csv_dir, os.path.expanduser(csv_name))
            cmd = [sys.executable, gen, xml, cat] + GEN_CSV_FLAGS[rw.romset] + \
                ["--roms-yoko", dirs["yoko"], "--roms-tate", dirs["tate"], "--out", out + ".tmp"]
            jobs.append({"label": label, "cmd": cmd, "cwd": self.csv_dir,
                         "tmp": out + ".tmp", "out": out})
        return jobs, problems

    def rw_start_gen(self):
        rw = self.rw
        if not any(rw.checks):
            self.toast("Cochez au moins un émulateur", 2500)
            return
        self.romset_pref = rw.romset
        self.save_state()
        jobs, rw.notes = self.rw_gen_jobs()
        if not jobs:
            self.rw_dialog("gen_report", "Génération du CSV",
                           [(x, ORANGE) for x in rw.notes] or ["Rien à générer."],
                           [("ok", "OK")])
            return
        self.rw_busy_dialog("gen", "Génération du CSV", [])
        rw.worker = GenWorker(jobs)
        rw.worker.start()

    def rw_gen_done(self, w):
        rw = self.rw
        if any(r[1] for r in w.results):
            self.refresh_catalog()          # la liste du menu utilise déjà le nouveau CSV
        bad = [r for r in w.results if not r[1]]
        if bad or rw.notes:
            lines = [("%s : ECHEC (%s)" % (r[0], r[2]), ORANGE) for r in bad]
            lines += [(x, ORANGE) for x in rw.notes]
            self.rw_dialog("gen_report", "Génération du CSV", lines, [("ok", "OK")])
        else:
            self.toast("CSV régénéré (%d)" % len(w.results), 3000)
            self.rw_finish()

    def refresh_catalog(self):
        """Relit le CSV de l'émulateur courant en gardant, si possible, le jeu et le filtre."""
        cur = self.selected_game()
        name = cur["name"] if cur else None
        old_filter, old_cursor = self.filter, self.cursor
        rows, err = self.read_emulator_csv(self.emu_idx)
        if err:
            self.toast(err, 4000)
            return
        self.all_rows = rows
        self.load_catalog()
        f = old_filter
        if f is not None and f[0] in self.tree and (f[1] is None or f[1] in self.tree[f[0]]):
            self.filter = f
        self._view_key = None
        items = self.view()[0]
        self.cursor = clamp(old_cursor, 0, max(0, len(items) - 1))
        for i, (_l, g, _grp) in enumerate(items):
            if g["name"] == name:
                self.cursor = i
                break

    # --- suppression de la rom sélectionnée
    def rw_start_del(self):
        g = self.selected_game()
        if g is None:
            self.toast("Aucun jeu sélectionné", 2500)
            return
        key = g.get("cloneof") or g["name"]
        members = [r for r in self.all_rows if (r.get("cloneof") or r["name"]) == key]
        rw = self.rw_new("del")
        rw.files = find_game_zips(members, rw.dirs)
        title = short_title(g["title"])
        if not rw.files:
            self.rw_dialog("message", "Effacer la rom", ["Aucun fichier zip trouvé pour", title],
                           [("ok", "OK")])
            return
        what = "de « %s » et de ses clones" % title if len(members) > 1 else "de « %s »" % title
        lines = ["Effacer définitivement %d zip %s ?" % (len(rw.files), what)]
        lines += [(os.path.join(os.path.basename(os.path.dirname(p)), os.path.basename(p)), ORANGE)
                  for p in rw.files[:5]]            # « romsYOKO/nom.zip » : on voit le dossier
        if len(rw.files) > 5:
            lines.append("... et %d autre(s)" % (len(rw.files) - 5))
        self.rw_dialog("del_confirm", "Effacer la rom", lines,
                       [("cancel", "Annuler"), ("delete", "Effacer")])

    def rw_delete(self):
        rw = self.rw
        done, errs = 0, []
        for path in rw.files:
            try:
                os.remove(path)
                done += 1
            except OSError as err:
                errs.append("%s : %s" % (os.path.basename(path), err.strerror or err))
        rw.copied = done
        if errs:
            lines = ["%d fichier(s) effacé(s), %d erreur(s) :" % (done, len(errs))]
            lines += [(x, ORANGE) for x in errs[:4]]
            self.rw_dialog("del_report", "Effacer la rom", lines, [("ok", "OK")])
        elif done:
            self.rw_ask_romset()
        else:
            self.rw_close()

    # --- boucle : fin des tâches de fond
    def rw_update(self):
        rw = self.rw
        if rw is None or rw.worker is None or not rw.worker.done:
            return
        w, st = rw.worker, rw.step
        rw.worker = None
        if st == "usb_busy":
            if w.result:
                self.rw_dialog("usb_error", "Clé USB", [(w.result, ORANGE)],
                               [("retry", "Réessayer"), ("cancel", "Annuler")])
            else:
                rw.mounted = True
                if rw.kind == "inp":
                    self.rw_inp_copy()
                else:
                    self.rw_enter_browse()
        elif st == "copy":
            rw.copied = w.ok
            if w.errors:
                lines = ["%d fichier(s) copié(s), %d erreur(s) :" % (w.ok, len(w.errors))]
                lines += [(x, ORANGE) for x in w.errors[:4]]
                self.rw_dialog("copy_report",
                               "Récupérer les INP" if rw.kind == "inp" else "Transfert des roms",
                               lines, [("ok", "OK")])
            else:
                self.rw_after_copy()
        elif st == "gen":
            self.rw_gen_done(w)
        elif st == "unmount":
            if w.result:
                self.rw_dialog("unmount_error", "Clé USB",
                               [(w.result, ORANGE), "Ne débranchez pas la clé."],
                               [("retry", "Réessayer"), ("close", "Fermer")])
            else:
                rw.mounted = False
                if rw.kind == "inp":
                    lines = ["%d fichier(s) INP copié(s)." % rw.copied,
                             "La clé est démontée.", "Vous pouvez la retirer."]
                else:
                    lines = ["La clé est démontée.", "Vous pouvez la débrancher."]
                self.rw_dialog("unplug", "Clé USB", lines, [("ok", "OK")])

    # --- commandes
    def rw_move(self, d):
        rw = self.rw
        if rw.step == "browse":
            n = len(rw.items)
            if rw.focus == "bar":
                if n:
                    rw.focus = "list"
                    rw.bcur = n - 1 if d < 0 else 0
            elif not 0 <= rw.bcur + d < n:
                rw.focus = "bar"            # au-delà du début ou de la fin : barre de boutons
            else:
                rw.bcur += d
        elif rw.dlg and rw.dlg["options"]:
            rw.cursor = clamp(rw.cursor + d, 0, len(rw.dlg["options"]) - 1)

    def rw_hmove(self, d):
        rw = self.rw
        if rw.step != "browse":
            if rw.dlg and rw.dlg.get("row") and rw.dlg["options"]:
                rw.cursor = clamp(rw.cursor + d, 0, len(rw.dlg["options"]) - 1)
            return
        if rw.focus == "bar":
            rw.bar = clamp(rw.bar + d, 0, 2)
        else:
            vis = self.rw_geom()[2]
            rw.bcur = clamp(rw.bcur + d * max(1, vis - 1), 0, len(rw.items) - 1)

    def rw_validate(self):
        rw = self.rw
        st = rw.step
        if st == "browse":
            self.rw_browse_validate()
            return
        if not rw.dlg or not rw.dlg["options"]:
            return                          # étape occupée : rien à valider
        oid = rw.dlg["options"][rw.cursor][0]
        if st in ("usb_prompt", "usb_error"):
            if oid in ("mount", "retry"):
                self.rw_mount()
            else:
                self.rw_close()
        elif st == "quit_confirm":
            if oid == "quit":
                self.rw_finish()
            else:
                rw.step = "browse"
        elif st == "pick_mode":
            if oid == "back":
                rw.step = "browse"
            else:
                self.rw_queue_selection(oid)
        elif st == "copy_report":
            self.rw_after_copy()
        elif st == "romset":
            if oid == "skip":
                self.rw_finish()
            else:
                rw.romset = oid
                self.rw_ask_emus()
        elif st == "emus":
            if oid.startswith("emu"):
                i = int(oid[3:])
                rw.checks[i] = not rw.checks[i]
            elif oid == "go":
                self.rw_start_gen()
            else:
                self.rw_finish()
        elif st == "gen_report":
            self.rw_finish()
        elif st == "unplug":
            self.rw_close()
        elif st == "unmount_error":
            if oid == "retry":
                self.rw_unmount()
            else:
                self.rw_close()
        elif st == "del_confirm":
            if oid == "delete":
                self.rw_delete()
            else:
                self.rw_close()
        elif st == "del_report":
            if rw.copied:
                self.rw_ask_romset()
            else:
                self.rw_close()
        elif st == "message":
            self.rw_close()
        elif st == "hi_pick":
            if oid == "go":
                self.rw_hi_delete()
            elif oid == "cancel":
                self.rw_close()
            else:
                i = int(oid[2:])
                rw.hi_checks[i] = not rw.hi_checks[i]
        elif st == "hi_report":
            self.rw_close()
        elif st == "status_pick":
            if oid == "ok":
                self.rw_close()
            else:
                i = int(oid[2:])
                if rw.checks[i] and sum(rw.checks) == 1:
                    self.toast("Au moins un état doit rester coché", 2500)
                else:
                    rw.checks[i] = not rw.checks[i]
                    self.status_show = {k: c for k, c in zip(STATUS_VALUES, rw.checks)}
                    self.apply_status_filter()
                    self.save_state()
        elif st == "reboot_confirm":
            self.rw_close()
            if oid == "yes":
                self.reboot()
        elif st == "inp_error":
            self.rw_finish()                # démonte la clé

    def rw_cancel_request(self):
        """Bouton de volet / Echap pendant l'assistant : retour en arrière ou abandon."""
        rw = self.rw
        st = rw.step
        if self.rw_busy():
            self.toast("Opération en cours...", 1500)
        elif st == "browse":
            if rw.queue or rw.sel:
                self.rw_dialog("quit_confirm", "Abandonner ?",
                               ["La sélection en cours et les lots", "validés seront perdus."],
                               [("stay", "Continuer"), ("quit", "Abandonner")])
            else:
                self.rw_finish()
        elif st in ("pick_mode", "quit_confirm"):
            rw.step = "browse"
        elif st in ("copy_report", "del_report"):
            if rw.kind == "inp":
                self.rw_finish()
            elif rw.copied:
                (self.rw_after_copy if rw.kind == "add" else self.rw_ask_romset)()
            else:
                self.rw_finish()
        elif st in ("romset", "emus", "gen_report", "inp_error"):
            self.rw_finish()
        else:                               # invite USB, erreurs, confirmation, messages...
            self.rw_close()

    # --- dessin
    def rw_gauge(self):
        rw = self.rw
        w, st = rw.worker, rw.step
        if st == "copy" and w is not None:
            frac = min(1.0, w.done_bytes / float(w.total)) if w.total else 0.0
            return {"seg": 1, "done": 0, "frac": frac,
                    "label": "Copie %d/%d : %s" % (w.index, len(w.jobs), w.current),
                    "right": "%d %%" % int(frac * 100)}
        if st == "gen" and w is not None:
            n = len(w.jobs)
            el = int(time.time() - w.t0)
            right = "%d:%02d" % (el // 60, el % 60)
            if w.frac is not None:
                right = "%d %% %s" % (int(w.frac * 100), right)
            return {"seg": n, "done": min(w.idx, n), "frac": w.frac,
                    "label": "%s (%d/%d)" % (w.jobs[min(w.idx, n - 1)]["label"],
                                             min(w.idx + 1, n), n),
                    "right": right}
        if st in ("usb_busy", "unmount"):
            return {"seg": 1, "done": 0, "frac": None, "label": "", "right": ""}
        return None

    def draw_gauge(self, x, y, w, h, g):
        """Jauge en g['seg'] segments : les terminés sont pleins, le courant se remplit
        (g['frac']) ou, si la progression est inconnue, un bloc va et vient."""
        scr = self.screen
        seg, done, frac = g["seg"], g["done"], g["frac"]
        gap = 2
        sw = (w - gap * (seg - 1)) // seg
        t = pygame.time.get_ticks()
        for i in range(seg):
            sx = x + i * (sw + gap)
            pygame.draw.rect(scr, FG, (sx, y, sw, h), 1)
            ix, iy, iw, ih = sx + 2, y + 2, sw - 4, h - 4
            if i < done:
                pygame.draw.rect(scr, GREEN, (ix, iy, iw, ih))
            elif i == done:
                if frac is not None:
                    pygame.draw.rect(scr, GREEN, (ix, iy, int(iw * frac), ih))
                else:
                    bw = max(6, iw // 4)
                    span = max(1, iw - bw)
                    p = (t // 12) % (2 * span)
                    off = p if p <= span else 2 * span - p
                    pygame.draw.rect(scr, GREEN, (ix + off, iy, bw, ih))

    def draw_rw_dialog(self):
        rw, scr, f = self.rw, self.screen, self.font
        W, H = self.W, self.H
        dlg = rw.dlg
        fh = f.get_height()
        lh, head, oh = fh + 2, fh + 6, CELL_H + 2
        bw = min(W - 8, 280)
        inner = bw - 12
        opts = dlg["options"]
        gauge = self.rw_gauge()
        wrapped = []
        for ln in dlg["lines"]:
            text, color = ln if isinstance(ln, tuple) else (ln, FG)
            wrapped += [(part, color) for part in (wrap_text(text, f, inner) or [""])]
        gh = (lh + 12 + 4) if gauge else 0
        row = bool(dlg.get("row"))
        vis = 1 if row else len(opts)   # nombre de lignes de choix visibles (les autres défilent)
        if not row and vis > 3 and H - 8 - head - 12 - gh - vis * oh < min(len(wrapped), 2) * lh:
            vis = max(3, (H - 8 - head - 12 - gh - min(len(wrapped), 2) * lh) // oh)
        start = 0 if row else clamp(rw.cursor - vis // 2, 0, max(0, len(opts) - vis))
        room = H - 8 - head - 12 - gh - vis * oh
        wrapped = wrapped[:max(0, room // lh)]
        bh = head + 4 + len(wrapped) * lh + gh + (4 + vis * oh if opts else 0) + 4
        box = pygame.Rect((W - bw) // 2, (H - bh) // 2, bw, bh)
        pygame.draw.rect(scr, PANEL_BG, box)
        pygame.draw.rect(scr, ACCENT, box, 1)
        self.text(dlg["title"], (box.x + 5, box.y + 3), ACCENT, f, maxw=bw - 10)
        pygame.draw.line(scr, ACCENT, (box.x, box.y + head - 1), (box.right - 1, box.y + head - 1))
        y = box.y + head + 4
        for part, color in wrapped:
            self.text(part, (box.x + 6, y), color, f, maxw=inner)
            y += lh
        if gauge:
            right = gauge["right"]
            rw_w = f.size(right)[0] if right else 0
            self.text(gauge["label"], (box.x + 6, y), FG, f, maxw=inner - rw_w - 6)
            if right:
                self.text(right, (box.right - 6 - rw_w, y), ACCENT, f)
            self.draw_gauge(box.x + 6, y + lh + 1, inner, 10, gauge)
            y += gh
        y += 4
        checks = dlg["checks"]
        if row:
            n = len(opts)
            gap = 6
            cw = (bw - 8 - gap * (n - 1)) // n
            for i, (_oid, label) in enumerate(opts):
                cell = pygame.Rect(box.x + 4 + i * (cw + gap), y, cw, oh - 1)
                sel = i == rw.cursor
                if sel:
                    pygame.draw.rect(scr, SEL_BG, cell)
                else:
                    pygame.draw.rect(scr, (60, 60, 110), cell, 1)
                tw = f.size(label)[0]
                self.text(label, (cell.x + max(1, (cell.w - tw) // 2), self.center_y(f, cell.y, cell.h)),
                          SEL_FG if sel else FG, f, maxw=cell.w - 2)
            return
        if start > 0:
            pygame.draw.polygon(scr, ACCENT, [(box.right - 10, y + 3), (box.right - 4, y + 3),
                                              (box.right - 7, y)])
        if start + vis < len(opts):
            by = y + vis * oh - 1
            pygame.draw.polygon(scr, ACCENT, [(box.right - 10, by - 3), (box.right - 4, by - 3),
                                              (box.right - 7, by)])
        for i in range(start, start + vis):
            label = opts[i][1]
            cell = pygame.Rect(box.x + 4, y + (i - start) * oh, bw - 8, oh - 1)
            sel = i == rw.cursor
            if sel:
                pygame.draw.rect(scr, SEL_BG, cell)
            if checks is not None and i < len(checks):
                label = "[%s] %s" % ("x" if checks[i] else " ", label)
            self.text(label, (cell.x + 6, self.center_y(f, cell.y, cell.h)),
                      SEL_FG if sel else FG, f, maxw=cell.w - 10)

    def draw_rw_browser(self):
        rw, scr, f = self.rw, self.screen, self.font
        W, H = self.W, self.H
        scr.fill(PANEL_BG)
        # en-tête : chemin sur la clé (tronqué à gauche s'il est trop long)
        rel = os.path.relpath(rw.cwd, USB_MOUNT)
        label = "USB:/" + ("" if rel == "." else rel)
        while len(label) > 4 and f.size(label)[0] > W - 8:
            label = ".." + label[4:]
        self.text(label, (4, self.center_y(f, 0, HEADER_H - 1)), ACCENT, f)
        pygame.draw.line(scr, ACCENT, (0, HEADER_H - 1), (W, HEADER_H - 1))
        # barre de boutons : Valider / Transférer / Annuler
        n_sel, n_q = len(rw.sel), len(rw.queue)
        variants = [("Valider (%d)", "Transférer (%d)", "Annuler"),
                    ("Valider %d", "Transf. %d", "Annuler"),
                    ("Valid. %d", "Transf. %d", "Annul.")]
        gap = 3
        cw = (W - 8 - 2 * gap) // 3
        for v in variants:
            labels = [v[0] % n_sel, v[1] % n_q, v[2]]
            if all(f.size(x)[0] <= cw - 4 for x in labels):
                break
        by = HEADER_H + 2
        enabled = [n_sel > 0, n_q > 0, True]
        for i, text in enumerate(labels):
            cell = pygame.Rect(4 + i * (cw + gap), by, cw, CELL_H)
            sel = rw.focus == "bar" and rw.bar == i
            if sel:
                pygame.draw.rect(scr, SEL_BG, cell)
            else:
                pygame.draw.rect(scr, (60, 60, 110), cell, 1)
            tw = f.size(text)[0]
            color = SEL_FG if sel else (FG if enabled[i] else DIM)
            self.text(text, (cell.x + max(1, (cw - tw) // 2), self.center_y(f, cell.y, cell.h)),
                      color, f, maxw=cw - 2)
        # liste : dossiers, puis fichiers zip avec leur case
        top, rh, vis = self.rw_geom()
        n = len(rw.items)
        qmodes = {}
        for mode, path in rw.queue:
            qmodes[path] = qmodes.get(path, "") + ("T" if mode == "tate" else "Y")
        first = clamp(rw.bcur - vis // 2, 0, max(0, n - vis))
        if not n:
            self.text("(dossier vide)", (8, top + 4), DIM, f)
        for r in range(first, min(n, first + vis)):
            kind, name, size = rw.items[r]
            y = top + (r - first) * rh
            sel = rw.focus == "list" and r == rw.bcur
            if sel:
                pygame.draw.rect(scr, SEL_BG, (0, y, W - 3, rh))
            ty = self.center_y(f, y, rh)
            if kind == "zip":
                path = os.path.join(rw.cwd, name)
                if path in rw.sel:
                    mark, mcol = "[x]", GREEN
                elif path in qmodes:
                    mark, mcol = "[%s]" % qmodes[path], ORANGE
                else:
                    mark, mcol = "[ ]", FG
                self.text(mark, (4, ty), SEL_FG if sel else mcol, f)
                sz = fmt_size(size)
                sw = f.size(sz)[0]
                self.text(name, (40, ty), SEL_FG if sel else FG, f, maxw=W - 40 - sw - 12)
                self.text(sz, (W - sw - 6, ty), SEL_FG if sel else DIM, f)
            elif kind == "dir":
                self.text(name + "/", (4, ty), SEL_FG if sel else ACCENT, f, maxw=W - 14)
            else:
                self.text("../", (4, ty), SEL_FG if sel else DIM, f)
        if n > vis:                         # petit ascenseur à droite
            sh = self.H - FOOTER_H - top
            th = clamp(int(sh * vis / float(n)), 5, sh)
            pos = int((sh - th) * rw.bcur / float(max(1, n - 1)))
            pygame.draw.rect(scr, SCROLL_COLOR, (W - 2, top + pos, 1, th))
        # pied : décompte
        pygame.draw.line(scr, ACCENT, (0, H - FOOTER_H), (W, H - FOOTER_H))
        info = "%d coché(s) - %d en attente" % (n_sel, n_q)
        self.text(info, (4, self.center_y(self.small, H - FOOTER_H + 1, FOOTER_H - 1)),
                  DIM, self.small, maxw=W - 8)

    def draw_rw(self):
        if self.rw is None:
            return
        if self.rw.step == "browse":
            self.draw_rw_browser()
        else:
            self.draw_rw_dialog()

    # ---------- cadre des clones ----------
    def toggle_clones(self):
        """Ouvre le cadre des clones du jeu sélectionné, ou le ferme s'il est ouvert."""
        if self.clones_open:
            self.clones_open = False
            return
        g = self.selected_game()
        if g is None:
            return
        key = g.get("cloneof") or g["name"]
        self.clones = self.families.get(key, [g])
        parent = self.clones[0]
        self.clone_title = (parent if parent["name"] == key else g)["title"]
        self.clone_cursor = 0
        for i, c in enumerate(self.clones):
            if c is g:
                self.clone_cursor = i
        self.active = None
        self.pending = None
        self.clones_open = True

    def shown_game(self):
        """Jeu dont on affiche les images et les infos : le clone en surbrillance
        si le cadre est ouvert, sinon le jeu sélectionné dans la liste."""
        if self.clones_open and len(self.clones) > 1 \
                and self.clone_cursor < len(self.clones):     # (sinon : « Annuler »)
            return self.clones[self.clone_cursor]
        return self.selected_game()

    def clone_vis(self):
        """Nombre maximal de lignes de clones affichables dans le cadre."""
        head = self.small.get_height() + 6
        return max(1, (self.zone_h - 20 - head - 8) // self.row_h - 1)   # -1 : ligne « Annuler »

    def clone_move(self, d):
        n = len(self.clones)
        if n:       # avec plusieurs entrées, la dernière position est « Annuler »
            self.clone_cursor = clamp(self.clone_cursor + d, 0, n if n > 1 else 0)

    # ---------- volets ----------
    def toggle_panel(self, name):
        if self.rw is not None:         # pendant l'assistant : retour en arrière / abandon
            self.rw_cancel_request()
            return
        self.cancel_overscan()
        self.ss_open = False
        self.active = None if self.active == name else name
        self.pending = None
        self.clones_open = False
        self.emu_open = False

    def close_panel(self):
        """Range le cadre des clones, annule une confirmation, ou range le volet.
        Renvoie True si quelque chose a été fermé."""
        if self.rw is not None:
            self.rw_cancel_request()
            return True
        if self.ov_open:
            self.cancel_overscan()
            return True
        if self.ss_open:
            self.ss_open = False
            return True
        if self.emu_open:
            self.emu_open = False
            return True
        if self.clones_open:
            self.clones_open = False
            return True
        if self.pending is not None:
            self.pending = None
            return True
        was_open = self.active is not None
        self.active = None
        return was_open

    def target_panel_w(self, name):
        """Largeur qui convient au contenu d'un volet gauche/droit, bornée à l'écran."""
        key = (name, self.exp_type, self.font_idx, self.list_size, self.W)
        if key not in self._pw_cache:
            need = 0
            if name == "left":
                font = self.list_font
                for _kind, label, count, _t, _s in self.tree_rows():
                    cs = "(%d)" % count if count is not None else ""
                    w = TREE_INDENT[_kind] + TREE_PAD_X + font.size(label)[0] + \
                        (font.size(cs)[0] if cs else 0) + 10
                    need = max(need, w)
            else:
                font = self.small
                need = max(font.size(a[0])[0] for a in ACTIONS) + 12
            self._pw_cache[key] = clamp(need, MIN_PANEL_W, self.W - SCREEN_MARGIN)
        return self._pw_cache[key]

    def update_panel_widths(self, dt, immediate=False):
        """Adapte la largeur des volets gauche/droit à leur contenu (avec transition)."""
        for n in ("left", "right"):
            target = self.target_panel_w(n)
            if immediate or self.prog[n] <= 0:       # fermé : on s'ajuste d'un coup
                self.pw[n] = target
            elif self.active == n:                   # ouvert : transition douce
                cur = self.pw[n]
                step = max(1, int(PANEL_RESIZE_SPEED * dt))
                self.pw[n] = int(cur + clamp(target - cur, -step, step))

    def update(self, dt):
        self.update_panel_widths(dt)
        step = dt / float(ANIM_MS)
        for n in PANELS:
            target = 1.0 if self.active == n else 0.0
            p = self.prog[n]
            if p < target:
                p = min(target, p + step)
            elif p > target:
                p = max(target, p - step)
            self.prog[n] = p
        if self.message and self.message[1] is not None \
                and pygame.time.get_ticks() > self.message[1]:
            self.message = None

    @staticmethod
    def ease(p):
        return p * p * (3 - 2 * p)

    def panel_rect(self, name, p):
        e = self.ease(p)
        top, bottom = HEADER_H, HEADER_H + self.zone_h
        if name == "left":
            pw = self.pw["left"]
            return pygame.Rect(-pw + int(round(e * pw)), top, pw, self.zone_h)
        if name == "right":
            pw = self.pw["right"]
            return pygame.Rect(self.W - int(round(e * pw)), top, pw, self.zone_h)
        if name == "top":
            return pygame.Rect(0, top - PANEL_H + int(round(e * PANEL_H)), self.W, PANEL_H)
        return pygame.Rect(0, bottom - int(round(e * PANEL_H)), self.W, PANEL_H)

    def cover_rows(self, name):
        """Nombre de lignes de la liste masquées par le volet haut ou bas."""
        p = self.prog[name]
        if p <= 0:
            return 0
        px = int(round(self.ease(p) * PANEL_H))
        if name == "bottom":
            px -= self.img_block     # en TATE, les images absorbent le début du volet
        px = max(0, px)
        return -(-px // self.row_h)

    # ---------- routage des directions ----------
    def nav_v(self, d):
        if self.rw is not None:
            self.rw_move(d)
        elif self.ov_open:
            self.ov_move(0, d)
        elif self.ss_open:
            self.ss_move(0, d)
        elif self.emu_open:
            self.emu_move(d)
        elif self.clones_open:
            self.clone_move(d)
        elif self.active == "left":
            self.tree_move(d)
        elif self.active == "right":
            self.action_move(d)
        else:
            self.move(d)

    def nav_h(self, d):
        if self.rw is not None:
            self.rw_hmove(d)
        elif self.ov_open:
            self.ov_move(d, 0)
        elif self.ss_open:
            self.ss_move(d, 0)
        elif self.emu_open:
            pass
        elif self.clones_open:
            self.clone_move(d * (self.clone_vis() - 1))
        elif self.active == "left":
            self.tree_page(d)
        elif self.active == "top":
            self.set_sort(clamp(self.sort_idx + d, 0, len(self.sorts()) - 1))
        elif self.active == "bottom":
            self.bottom_cursor = clamp(self.bottom_cursor + d, 0, len(FONT_BUTTONS) - 1)
        elif self.active == "right":
            pass
        else:
            self.move_page(d)

    def page(self, d):
        if self.rw is not None:
            self.rw_hmove(d)
        elif self.ov_open or self.ss_open or self.emu_open:
            pass
        elif self.clones_open:
            self.clone_move(d * (self.clone_vis() - 1))
        elif self.active == "left":
            self.tree_page(d)
        elif self.active != "right":
            self.move_page(d)

    def has_clones(self, game):
        """True si d'autres versions (parent ou clones) de ce jeu sont disponibles."""
        return len(self.families.get(game.get("cloneof") or game["name"], [game])) > 1

    def launch_selected(self):
        """BTN_LAUNCH : valide l'action utile du volet ouvert ; sinon agit sur la liste.
          - assistant d'ajout / suppression de roms : valide l'étape en cours ;
          - réglage de l'overscan : déplace le bord (flèche) ou enregistre (OK) ;
          - réglage de l'écran de veille : applique le choix, ou ferme (OK) ;
          - liste des émulateurs ouverte : choisit l'émulateur en surbrillance ;
          - volet gauche / droit / bas : valide l'entrée, l'action ou le bouton choisi ;
          - cadre des clones ouvert : lance l'entrée en surbrillance, ou « Annuler » ferme ;
          - sinon (aucun volet, ou volet du tri) : si le jeu a des clones, ouvre le
            cadre des clones ; sinon lance le jeu normalement."""
        if self.rw is not None:
            self.rw_validate()
            return
        if self.ov_open:
            self.ov_validate()
            return
        if self.ss_open:
            self.ss_validate()
            return
        if self.emu_open:
            self.emu_select()
            return
        if self.clones_open and len(self.clones) > 1 and self.clone_cursor >= len(self.clones):
            self.clones_open = False            # « Annuler » : retour au menu
            return
        if not self.clones_open:
            if self.active == "left":
                self.tree_enter()
                return
            if self.active == "right":
                self.action_enter()
                return
            if self.active == "bottom":
                self.bottom_enter()
                return
            game = self.selected_game()
            if game is not None and self.has_clones(game):
                self.toggle_clones()
                return
        game = self.shown_game()
        if game is not None:
            self.launch(game)

    def play_start_sound(self):
        """Joue start.wav en entier puis libère la carte son pour l'émulateur."""
        if not self.start_sound or not os.path.isfile(self.start_sound):
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            channel = pygame.mixer.Sound(self.start_sound).play()
            t0 = pygame.time.get_ticks()
            while channel is not None and channel.get_busy() \
                    and pygame.time.get_ticks() - t0 < 5000:
                pygame.event.pump()
                pygame.time.wait(10)
        except Exception as err:        # pas de carte son, fichier invalide...
            print("start.wav non joué :", err)
        finally:
            try:
                pygame.mixer.quit()
            except Exception:
                pass

    def launch(self, game):
        template = game.get("cmd") or "{mame} {name}"
        if template.startswith("mame "):         # anciens CSV : "mame {name}"
            template = "{mame}" + template[4:]
        entry = EMULATORS[self.emu_idx]
        binary = entry[1]
        cmd = template.format(mame=shlex.quote(os.path.expanduser(binary)), **game)
        # paramètres de l'émulateur, puis ceux de l'orientation (TATE / YOKO) ; %s = nom du jeu
        for args in (entry[2], emu_orientation_args(entry, self.tate)):
            if args.strip():
                cmd += " " + args.strip().replace("%s", shlex.quote(game["name"]))
        self.play_start_sound()
        pygame.display.quit()      # libère l'écran pour l'émulateur
        try:
            subprocess.run(cmd, shell=True)
        finally:
            self.init_display()
            pygame.event.clear()   # oublie ce qui s'est passé pendant le jeu
            self.esc_down = False
            self.axis_dir = {AXIS_H: 0, AXIS_V: 0}
            self.last_activity = pygame.time.get_ticks()
            self.stop_saver()
            self.active = None
            self.pending = None
            self.clones_open = False
            self.emu_open = False
            self.prog = {n: 0.0 for n in PANELS}

    # ---------- axes du joystick (avec répétition) ----------
    def axis_event(self, axis, value):
        d = 1 if value > AXIS_THRESHOLD else (-1 if value < -AXIS_THRESHOLD else 0)
        if d != self.axis_dir[axis]:
            self.axis_dir[axis] = d
            if d:
                self.axis_fire(axis, d)
                self.axis_next[axis] = pygame.time.get_ticks() + REPEAT[axis][0]

    def axis_fire(self, axis, d):
        if axis == AXIS_V:
            self.nav_v(d)           # haut = -1, bas = +1
        else:
            self.nav_h(d)

    def axis_repeat(self):
        now = pygame.time.get_ticks()
        for axis, d in self.axis_dir.items():
            if d:
                self.last_activity = now        # joystick maintenu = pas d'inaction
            if d and now >= self.axis_next[axis]:
                self.axis_fire(axis, d)
                self.axis_next[axis] = now + REPEAT[axis][1]

    # ---------- rendu ----------
    def cz(self, zone):
        """Zone d'affichage courante (clé de UPPER_ZONES) pour les majuscules colorées."""
        self.caps_zone = zone

    def text(self, s, pos, color=FG, font=None, maxw=None, caps=None):
        font = font or self.font
        if not s:
            return
        if maxw is not None:
            while s and font.size(s)[0] > maxw:
                s = s[:-1]
        if caps is None:
            caps = UPPER_ZONES.get(getattr(self, "caps_zone", None), True)
        if not caps or UPPER_COLOR is None or not any(c.isupper() for c in s):
            self.screen.blit(font.render(s, False, color), pos)
            return
        # majuscules dans leur propre couleur : le texte est tracé par tronçons
        upper = UPPER_COLOR_SELECTED if color == SEL_FG else UPPER_COLOR
        x, y = pos
        i = 0
        while i < len(s):
            up = s[i].isupper()
            j = i
            while j < len(s) and s[j].isupper() == up:
                j += 1
            surf = font.render(s[i:j], False, upper if up else color)
            self.screen.blit(surf, (x, y))
            x += surf.get_width()
            i = j

    def draw_bitmap(self, rows, x, y, color):
        """Dessine un motif pixel par pixel ('#' = pixel allumé)."""
        for j, row in enumerate(rows):
            i = 0
            while i < len(row):
                if row[i] != "#":
                    i += 1
                    continue
                k = i
                while k < len(row) and row[k] == "#":
                    k += 1
                pygame.draw.rect(self.screen, color, (x + i, y + j, k - i, 1))
                i = k

    def draw(self):
        scr = self.screen
        W, H = self.W, self.H
        self.canvas.fill(BG)            # fond partout, marges d'overscan comprises
        items, rows, item_rows = self.view()

        # en-tête : filtre courant et nombre de jeux
        label = "Tous les jeux" if self.filter is None else \
            " > ".join(x for x in self.filter if x is not None)
        hy = self.center_y(self.font, 0, HEADER_H - 1) + HEADER_TEXT_DY
        self.cz("header")
        self.text("%s (%d)" % (label, len(items)), (2, hy), ACCENT, self.font, maxw=W - 4)
        pygame.draw.line(scr, ACCENT, (0, HEADER_H - 1), (W, HEADER_H - 1))

        # liste des jeux (le défilement tient compte des volets haut/bas ouverts)
        lr, rh, font = self.list_rect, self.row_h, self.list_font
        nrows = self.list_rows()
        ct, cb = self.cover_rows("top"), self.cover_rows("bottom")
        indent = 14 if items and items[0][2] is not None else 3   # retrait sous les titres
        cur_row = item_rows[self.cursor] if items else 0
        vis = max(1, nrows - ct - cb)
        top = clamp(cur_row - ct - vis // 2, -ct, max(0, len(rows) - nrows) + cb)
        scr.set_clip(lr)
        for r in range(max(0, top), min(len(rows), top + nrows)):
            kind, text, idx = rows[r]
            y = lr.top + (r - top) * rh
            ty = self.center_y(font, y, rh)
            if kind == "header":
                self.cz("list_headers")
                self.text(text + " :", (2 + LIST_PAD_X, ty), ACCENT, font,
                          maxw=lr.width - 4 - LIST_PAD_X)
            else:
                self.cz("list")
                sel = idx == self.cursor
                if sel:
                    pygame.draw.rect(scr, SEL_BG, (0, y, lr.width, rh))
                self.text(text, (indent + LIST_PAD_X, ty), SEL_FG if sel else FG, font,
                          maxw=lr.width - indent - 3 - LIST_PAD_X)
        scr.set_clip(None)

        # images : title + snap du jeu sélectionné
        if self.tate:
            pygame.draw.line(scr, ACCENT, (0, lr.bottom), (W, lr.bottom))
        else:
            pygame.draw.line(scr, ACCENT, (LIST_W + 1, HEADER_H), (LIST_W + 1, H - FOOTER_H))

        # ascenseur : petit curseur vert sur le trait de séparation (au bord droit de la
        # liste en TATE) ; sa hauteur = part visible de la liste, sa position = sélection
        if items and len(rows) > nrows:
            if self.tate:
                sx, sy0, sh0 = W - SCROLL_W, lr.top, lr.height
            else:
                sx, sy0, sh0 = LIST_W + 1 - SCROLL_W // 2, HEADER_H + 1, self.zone_h - 2
            th = clamp(int(sh0 * nrows / float(len(rows))), 5, sh0)
            frac = self.cursor / float(max(1, len(items) - 1))
            pygame.draw.rect(scr, SCROLL_COLOR,
                             (sx, sy0 + int(round((sh0 - th) * frac)), SCROLL_W, th))
        g = self.shown_game()
        if g is not None:
            iw, ih = self.img_size
            for kind, pos in zip(("titles", "snap"), self.img_pos):
                img = self.image(kind, g["name"])
                if img:
                    scr.blit(img, pos)
                else:
                    pygame.draw.rect(scr, (40, 40, 60), (pos[0], pos[1], iw, ih), 1)
                bw = clamp(IMG_BORDER_W, 0, 8)
                if bw > 0:      # cadre coloré autour de l'image (épaisseur/couleur réglables)
                    pygame.draw.rect(scr, IMG_BORDER_COLOR,
                                     (pos[0] - bw, pos[1] - bw, iw + 2 * bw, ih + 2 * bw), bw)

        # pied de page : infos du jeu / tri courant
        pygame.draw.line(scr, ACCENT, (0, H - FOOTER_H), (W, H - FOOTER_H))
        fy = self.center_y(self.small, H - FOOTER_H + 1, FOOTER_H - 1) + FOOTER_TEXT_DY
        self.cz("footer")
        sort_txt = "Tri: " + self.sorts()[self.sort_idx][1]
        sx = W - self.small.size(sort_txt)[0] - 4
        self.text(sort_txt, (sx, fy), ACCENT, self.small)
        if g is not None:
            info = "%s %s" % (g.get("year", ""), g.get("manufacturer", ""))
            self.text(info, (2, fy), FG, self.small, maxw=sx - 10)

        self.draw_panels()
        self.cz("submenus")
        self.draw_clones()
        self.draw_emulators()
        self.draw_overscan()
        self.draw_saver_settings()
        self.draw_rw()
        self.draw_toast()
        self.present()

    def draw_panels(self):
        scr = self.screen
        zone = pygame.Rect(0, HEADER_H, self.W, self.zone_h)
        for name in PANELS:
            p = self.prog[name]
            if p <= 0:
                continue
            r = self.panel_rect(name, p)
            scr.set_clip(zone.clip(r))      # les volets sortent de sous les lignes jaunes
            pygame.draw.rect(scr, PANEL_BG, r)
            if name == "left":
                pygame.draw.line(scr, ACCENT, (r.right - 1, r.top), (r.right - 1, r.bottom - 1))
                self.cz("left")
                self.draw_tree(r)
            elif name == "right":
                pygame.draw.line(scr, ACCENT, (r.left, r.top), (r.left, r.bottom - 1))
                self.cz("right")
                self.draw_actions(r)
            elif name == "top":
                pygame.draw.line(scr, ACCENT, (r.left, r.bottom - 1), (r.right - 1, r.bottom - 1))
                self.cz("top")
                self.draw_sortbar(r)
            else:
                pygame.draw.line(scr, ACCENT, (r.left, r.top), (r.right - 1, r.top))
                self.cz("bottom")
                self.draw_fontbar(r)
        scr.set_clip(None)

    def draw_tree(self, r):
        scr = self.screen
        rows = self.tree_rows()
        rh, font = self.row_h, self.list_font
        vis = self.tree_vis()
        cur = clamp(self.tree_cursor, 0, len(rows) - 1)
        top = clamp(cur - vis // 2, 0, max(0, len(rows) - vis))
        for i in range(top, min(len(rows), top + vis)):
            kind, name, count, t, s = rows[i]
            y = r.top + LIST_PAD_Y + (i - top) * rh
            x = r.left
            sel = i == cur
            current = (self.filter is None and kind == "all") or \
                      (kind == "sub" and self.filter == (t, s)) or \
                      (kind == "type" and self.filter == (t, None))
            if sel:
                pygame.draw.rect(scr, SEL_BG, (x, y, r.width - 1, rh))
            color = SEL_FG if sel else (GREEN if current else FG)
            indent = TREE_INDENT[kind] + TREE_PAD_X
            if kind == "type":      # petite flèche pixel : repliée (droite) / dépliée (bas)
                cy = y + rh // 2
                bm = TREE_ARROW_DOWN if t == self.exp_type else TREE_ARROW_RIGHT
                self.draw_bitmap(bm, x + TREE_PAD_X + TREE_ARROW_X, cy - len(bm) // 2 + TREE_ARROW_Y, TREE_ARROW_COLOR or color)
            cs = "(%d)" % count if count is not None else ""
            cw = font.size(cs)[0] if cs else 0
            ty = self.center_y(font, y, rh)
            self.text(name, (x + indent, ty), color, font, maxw=r.width - indent - cw - 6)
            if cs:
                self.text(cs, (x + r.width - cw - 4, ty), SEL_FG if sel else DIM, font)

    def draw_cells(self, r, labels, selected, y):
        """Rangée de boutons alignés ; renvoie rien. selected = index surligné."""
        scr, f = self.screen, self.font
        n, gap = len(labels), 3
        avail = self.W - 10 - gap * (n - 1)
        tw = [f.size(label)[0] for label in labels]
        pad = 12                                   # marge intérieure, réduite si ça déborde
        while pad > 2 and sum(tw) + pad * n > avail:
            pad -= 1
        extra = max(0, avail - (sum(tw) + pad * n)) // n    # l'espace restant est réparti
        widths = [t + pad + extra for t in tw]
        if sum(widths) > avail:                    # vraiment trop large : on comprime
            k = avail / float(sum(widths))
            widths = [int(w * k) for w in widths]
        x = r.left + 5
        for i, (label, w) in enumerate(zip(labels, widths)):
            cell = pygame.Rect(x, y, w, CELL_H)
            x += w + gap
            sel = i == selected
            if sel:
                pygame.draw.rect(scr, SEL_BG, cell)
            else:
                pygame.draw.rect(scr, (60, 60, 110), cell, 1)
            self.text(label, (cell.x + max(1, (cell.w - tw[i]) // 2),
                              self.center_y(f, cell.y, cell.h)),
                      SEL_FG if sel else FG, f, maxw=cell.w - 2)

    def draw_sortbar(self, r):
        self.text("Trier par", (r.left + 5, r.top + 3), ACCENT, self.small)
        labels = [lbl for _k, lbl in self.sorts()]
        n = len(labels)
        if sum(self.font.size(x)[0] for x in labels) + 6 * n + 3 * (n - 1) > self.W - 10:
            labels = ["Résol" if x == "Résolution" else x for x in labels]   # écran étroit
        self.draw_cells(r, labels, self.sort_idx, r.top + 15)

    def draw_fontbar(self, r):
        caption = "%s %dpx" % (os.path.splitext(self.font_name())[0], self.list_size)
        self.text(caption, (r.left + 5, r.top + 4), ACCENT, self.small, maxw=self.W - 10)
        self.draw_cells(r, [lbl for lbl, _a in FONT_BUTTONS], self.bottom_cursor, r.top + 16)

    def draw_actions(self, r):
        scr = self.screen
        font = self.small
        lh = font.get_height() + 1
        pad = 5
        maxw = r.width - 2 * pad - 1
        blocks, y = [], 2
        for i, (label, _k, _a, _c) in enumerate(ACTIONS):
            text = "Confirmer ? Bouton 3 = oui, autre = non" if self.pending == i else label
            lines = wrap_text(text, font, maxw)
            h = len(lines) * lh + 4
            blocks.append((y, h, lines))
            y += h + 2
        sy, sh, _ = blocks[self.action_cursor]
        off = max(0, sy + sh - (self.zone_h - 2))      # garde la sélection visible
        off = min(off, sy)
        for i, (by, bh, lines) in enumerate(blocks):
            top = r.top + by - off
            if top + bh < r.top or top > r.bottom:
                continue
            sel = i == self.action_cursor
            if sel:
                pygame.draw.rect(scr, SEL_BG, (r.left + 1, top, r.width - 2, bh))
            color = ORANGE if i == self.pending else (SEL_FG if sel else FG)
            gt, gh = self.glyph_box(font)
            y0 = top + (bh - ((len(lines) - 1) * lh + gh)) // 2 - gt   # bloc centré dans la surbrillance
            for k, line in enumerate(lines):
                self.text(line, (r.left + pad, y0 + k * lh), color, font, maxw=maxw)

    def draw_list_box(self, title, labels, cursor, marked=None, empty="", cancel=None):
        """Cadre centré contenant une liste (cadre des clones, choix de l'émulateur).
        marked = ligne affichée en vert (choix actuel) ; empty = texte si labels est vide ;
        cancel = libellé d'une ligne finale (index len(labels)) séparée par un trait."""
        scr, font, rh = self.screen, self.list_font, self.row_h
        n = len(labels)
        head = self.small.get_height() + 6
        label_w = max([font.size(t)[0] for t in labels] or [font.size(empty)[0]])
        box_w = clamp(max(label_w + 20, self.small.size(title)[0] + 12, 150),
                      150, self.W - 20)
        vis = min(max(n, 1), self.clone_vis())
        box_h = head + vis * rh + 8 + (rh + 8 if cancel else 0)
        box = pygame.Rect((self.W - box_w) // 2,
                          HEADER_H + (self.zone_h - box_h) // 2, box_w, box_h)
        pygame.draw.rect(scr, PANEL_BG, box)
        pygame.draw.rect(scr, ACCENT, box, 1)
        self.text(title, (box.x + 5, box.y + 3), ACCENT, self.small, maxw=box.w - 10)
        pygame.draw.line(scr, ACCENT, (box.x, box.y + head - 1), (box.right - 1, box.y + head - 1))
        if n == 0:
            self.text(empty, (box.x + 8, self.center_y(font, box.y + head + 4, rh)),
                      DIM, font, maxw=box.w - 12)
            return
        top = clamp(min(cursor, n - 1) - vis // 2, 0, n - vis)
        end = head + 4 + vis * rh                   # fin de la zone des lignes
        if cancel:
            # trait 4 px sous la dernière ligne ; la ligne « Annuler » est centrée entre
            # le trait et le bord du cadre (3 px de chaque côté)
            pygame.draw.line(scr, ACCENT, (box.x + 2, box.y + end + 4),
                             (box.right - 3, box.y + end + 4))
            y = box.y + end + 8
            sel = cursor >= n
            if sel:
                pygame.draw.rect(scr, SEL_BG, (box.x + 2, y, box.w - 4, rh))
            self.text(cancel, (box.x + 7, self.center_y(font, y, rh)),
                      SEL_FG if sel else FG, font, maxw=box.w - 22)
        for i in range(top, top + vis):
            y = box.y + head + 4 + (i - top) * rh
            sel = i == cursor
            if sel:
                pygame.draw.rect(scr, SEL_BG, (box.x + 2, y, box.w - 4, rh))
            self.text(labels[i], (box.x + 7, self.center_y(font, y, rh)),
                      SEL_FG if sel else (GREEN if i == marked else FG), font,
                      maxw=box.w - 22)
        cx = box.right - 9                       # flèches : d'autres lignes hors cadre
        if top > 0:
            pygame.draw.polygon(scr, ACCENT, [(cx, box.y + head + 4), (cx + 6, box.y + head + 4),
                                              (cx + 3, box.y + head + 1)])
        if top + vis < n:
            by = box.y + end
            pygame.draw.polygon(scr, ACCENT, [(cx, by - 3), (cx + 6, by - 3), (cx + 3, by)])

    def draw_clones(self):
        if self.clones_open:
            labels = [clone_label(g) for g in self.clones] if len(self.clones) > 1 else []
            self.draw_list_box("Clones de " + self.clone_title, labels, self.clone_cursor,
                               empty="Aucun clone disponible",
                               cancel="Annuler" if labels else None)

    def draw_emulators(self):
        if self.emu_open:
            self.draw_list_box("Changer d'émulateur", [e[0] for e in EMULATORS],
                               self.emu_cursor, marked=self.emu_idx)

    def draw_overscan(self):
        """Cadre de réglage de l'overscan + ligne de 1 pixel autour de l'écran."""
        if not self.ov_open:
            return
        scr, W, H = self.screen, self.W, self.H
        box, r, pts = self.ov_layout()
        edge_sel, _k = OV_ITEMS[self.ov_cursor]
        edge_sel = None if edge_sel == "ok" else edge_sel
        order = [x for x in OV_EDGES if x != edge_sel] + ([edge_sel] if edge_sel else [])
        pygame.draw.rect(scr, PANEL_BG, box)
        pygame.draw.rect(scr, ACCENT, box, 1)
        # mini-écran : ses 4 bords (le bord choisi en surbrillance, dessiné en dernier)
        pygame.draw.rect(scr, BG, r)
        xe, ye = r.right - 1, r.bottom - 1
        mini = {"top": ((r.left, r.top), (xe, r.top)), "bottom": ((r.left, ye), (xe, ye)),
                "left": ((r.left, r.top), (r.left, ye)), "right": ((xe, r.top), (xe, ye))}
        for e in order:
            pygame.draw.line(scr, ORANGE if e == edge_sel else FG, mini[e][0], mini[e][1],
                             2 if e == edge_sel else 1)
        # flèches : la sélectionnée est pleine
        for i, (e, kind) in enumerate(OV_ITEMS):
            if kind == "ok":
                continue
            x, y = pts[i]
            nx, ny = OV_NORMALS[e]
            if kind == "in":
                nx, ny = -nx, -ny
            px, py = -ny, nx
            tri = [(x + nx * 4, y + ny * 4),
                   (x - nx * 3 + px * 4, y - ny * 3 + py * 4),
                   (x - nx * 3 - px * 4, y - ny * 3 - py * 4)]
            if i == self.ov_cursor:
                pygame.draw.polygon(scr, ORANGE, tri)
            else:
                pygame.draw.polygon(scr, FG, tri, 1)
        # bouton OK
        ok = pygame.Rect(0, 0, 36, 18)
        ok.center = pts[0]
        sel = self.ov_cursor == 0
        if sel:
            pygame.draw.rect(scr, SEL_BG, ok)
        pygame.draw.rect(scr, SEL_FG if sel else FG, ok, 1)
        f = self.font
        tw = f.size("OK")[0]
        self.text("OK", (ok.centerx - tw // 2, self.center_y(f, ok.y, ok.h)),
                  SEL_FG if sel else FG, f)
        # valeurs des marges (G = gauche, D = droite, H = haut, B = bas)
        m = self.margins()
        for k, line in enumerate(("G%d D%d" % (m["left"], m["right"]),
                                  "H%d B%d" % (m["top"], m["bottom"]))):
            tw = self.small.size(line)[0]
            self.text(line, (r.centerx - tw // 2, ok.bottom + 2 + k * 8), DIM, self.small)
        # ligne de 1 pixel sur chaque bord de l'écran (le bord choisi en surbrillance)
        edges = {"top": ((0, 0), (W - 1, 0)), "bottom": ((0, H - 1), (W - 1, H - 1)),
                 "left": ((0, 0), (0, H - 1)), "right": ((W - 1, 0), (W - 1, H - 1))}
        for e in order:
            pygame.draw.line(scr, ORANGE if e == edge_sel else FG, edges[e][0], edges[e][1])

    def draw_toast(self):
        if not self.message:
            return
        scr = self.screen
        font = self.font
        lines = wrap_text(self.message[0], font, self.W - 28)[:3]
        lh = font.get_height() + 2
        bh = len(lines) * lh + 8
        box = pygame.Rect(8, self.H - FOOTER_H - bh - 6, self.W - 16, bh)
        pygame.draw.rect(scr, (10, 10, 60), box)
        pygame.draw.rect(scr, ACCENT, box, 1)
        for k, line in enumerate(lines):
            tw = font.size(line)[0]
            self.text(line, (box.x + max(2, (box.w - tw) // 2), box.y + 4 + k * lh),
                      SEL_FG, font, maxw=box.w - 4)

    def present(self):
        if self.tate:
            # le menu portrait 240x320 est pivoté pour remplir l'image 320x240
            self.phys.blit(pygame.transform.rotate(self.canvas, TATE_ANGLE), (0, 0))
        else:
            self.phys.blit(self.canvas, (0, 0))
        real = self.real
        if real is not None and self.phys is not real:
            rw, rh = real.get_size()
            s = max(1, min(rw // PHYS_W, rh // PHYS_H))
            frame = self.phys
            if s > 1:
                frame = pygame.transform.scale(self.phys, (PHYS_W * s, PHYS_H * s))
            real.fill((0, 0, 0))
            real.blit(frame, ((rw - frame.get_width()) // 2,
                              (rh - frame.get_height()) // 2))
        pygame.display.flip()

    # ---------- boucle ----------
    @staticmethod
    def is_activity(e):
        """Action du joueur : touche, bouton, croix, ou joystick poussé franchement."""
        if e.type in (pygame.KEYDOWN, pygame.JOYBUTTONDOWN):
            return True
        if e.type == pygame.JOYHATMOTION:
            return any(e.value)
        if e.type == pygame.JOYAXISMOTION:
            return e.axis in (AXIS_H, AXIS_V) and abs(e.value) > AXIS_THRESHOLD
        return False

    def handle(self, e):
        if e.type != pygame.QUIT and self.is_activity(e):
            now = pygame.time.get_ticks()
            self.last_activity = now
            if self.saver_on:
                game = self.saver_game
                start = (e.type == pygame.JOYBUTTONDOWN and e.button == BTN_LAUNCH) or \
                        (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE))
                self.stop_saver()
                if start and game is not None:      # bouton de lancement : jeu du snap affiché
                    self.launch(game)
                else:                               # sinon l'action sert seulement à réveiller
                    self.ignore_until = now + WAKE_IGNORE_MS
                return
            if now < self.ignore_until:     # touche maintenue ou rafale juste après le réveil
                return
        if e.type == pygame.QUIT:
            self.running = False

        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_UP:
                self.nav_v(-1)
            elif e.key == pygame.K_DOWN:
                self.nav_v(1)
            elif e.key == pygame.K_LEFT:
                self.nav_h(-1)
            elif e.key == pygame.K_RIGHT:
                self.nav_h(1)
            elif e.key == pygame.K_PAGEUP:
                self.page(-1)
            elif e.key == pygame.K_PAGEDOWN:
                self.page(1)
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.launch_selected()
            elif e.key in KEY_PANELS:
                self.toggle_panel(KEY_PANELS[e.key])
            elif e.key == pygame.K_ESCAPE:
                self.esc_down = True

        elif e.type == pygame.KEYUP:
            # Echap agit au relâchement : une seule action par appui, et un
            # Echap relâché après un jeu est ignoré.
            if e.key == pygame.K_ESCAPE and self.esc_down:
                self.esc_down = False
                if not self.close_panel():
                    self.running = False

        elif e.type == pygame.JOYAXISMOTION:
            if self.debug_joy:
                print("axe", e.axis, round(e.value, 2))
            if e.axis in (AXIS_H, AXIS_V):
                self.axis_event(e.axis, e.value)

        elif e.type == pygame.JOYHATMOTION:
            if e.value[1]:
                self.nav_v(-e.value[1])
            elif e.value[0]:
                self.nav_h(e.value[0])

        elif e.type == pygame.JOYBUTTONDOWN:
            if self.debug_joy:
                print("bouton", e.button)
            if e.button in BUTTON_PANELS:
                self.toggle_panel(BUTTON_PANELS[e.button])
            elif e.button == BTN_LAUNCH:
                self.launch_selected()

    def run(self):
        pygame.key.set_repeat(300, 60)
        clock = pygame.time.Clock()
        dt = 0
        while self.running:
            for e in pygame.event.get():
                self.handle(e)
                if not self.running:
                    break
            self.axis_repeat()
            self.rw_update()
            if self.rw is not None:
                self.last_activity = pygame.time.get_ticks()    # pas de veille pendant l'assistant
            if not self.saver_on and pygame.time.get_ticks() - self.last_activity \
                    >= self.ss_delay * 60000:
                self.start_saver()
            self.update(dt)
            if self.saver_on:
                self.draw_saver()
            else:
                self.draw()
            dt = clock.tick(30)


def main():
    ap = argparse.ArgumentParser(description="menu_astro%s : menu CRT 320x240" % VERSION)
    ap.add_argument("--csv-dir", default=BASE,
                    help="dossier des CSV de jeux, un par émulateur (défaut : à côté du script)")
    ap.add_argument("--snaps", default=os.path.join(BASE, "snap"),
                    help="dossier des snaps <n>.png (défaut : ./snap)")
    ap.add_argument("--titles", default=os.path.join(BASE, "titles"),
                    help="dossier des titles <n>.png (défaut : ./titles)")
    ap.add_argument("--fonts", default=os.path.join(BASE, "ttfonts"),
                    help="dossier des polices .ttf/.otf (défaut : ./ttfonts)")
    ap.add_argument("--scripts", default=os.path.join(BASE, "scripts"),
                    help="dossier des scripts d'actions (défaut : ./scripts)")
    ap.add_argument("--start-sound", default=os.path.join(BASE, "start.wav"),
                    help="son joué au lancement d'un jeu (défaut : ./start.wav)")
    ap.add_argument("--state", default="~/.config/crtmenu/state.json",
                    help="fichier des préférences mémorisées (police, taille, orientation, émulateur)")
    ap.add_argument("--windowed", action="store_true", help="fenêtre (pour tester)")
    ap.add_argument("--debug-joy", action="store_true",
                    help="affiche les événements manette dans le terminal")
    a = ap.parse_args()

    csv_dir = os.path.expanduser(a.csv_dir)
    snaps = os.path.expanduser(a.snaps)
    titles = os.path.expanduser(a.titles)
    fonts_dir = os.path.expanduser(a.fonts)
    scripts = os.path.expanduser(a.scripts)
    sound = os.path.expanduser(a.start_sound)

    found = 0
    for label, binary, _args, csv_name in [e[:4] for e in EMULATORS]:
        if os.path.isfile(os.path.join(csv_dir, os.path.expanduser(csv_name))):
            found += 1
        else:
            print("Attention : CSV de %s introuvable : %s" % (label, os.path.join(csv_dir, csv_name)))
        if shutil.which(os.path.expanduser(binary)) is None:
            print("Attention : binaire de %s introuvable ou non exécutable : %s" % (label, binary))
    if not found:
        sys.exit("Aucun CSV de jeux trouvé dans %s (voir gen_csv.py et la table EMULATORS)" % csv_dir)
    for fname in (GEN_CSV_SCRIPT, CATVER_INI):
        if not os.path.isfile(os.path.join(csv_dir, fname)):
            print("Attention : %s introuvable dans %s (régénération du CSV impossible)" % (fname, csv_dir))
    for label, script in (("TATE_SCRIPT", TATE_SCRIPT), ("YOKO_SCRIPT", YOKO_SCRIPT)):
        if script and not os.path.isfile(os.path.expanduser(script)):
            print("Attention : %s introuvable : %s" % (label, script))
    for label, d in (("snaps", snaps), ("titles", titles), ("scripts", scripts)):
        if not os.path.isdir(d):
            print("Attention : dossier %s introuvable : %s" % (label, d))
    fonts = find_fonts(fonts_dir)
    ui_font = os.path.join(fonts_dir, UI_FONT_FILE)
    if not os.path.isfile(ui_font):
        print("Attention : police fixe introuvable : %s (police par défaut)" % ui_font)
        ui_font = None
    if not fonts:
        print("Attention : aucune police .ttf/.otf dans %s (police par défaut)" % fonts_dir)
    if not os.path.isfile(sound):
        print("Attention : son de lancement introuvable : %s" % sound)

    pygame.init()
    pygame.mixer.quit()     # la carte son n'est ouverte que le temps de start.wav
    Menu(csv_dir, snaps, titles, fonts=fonts, ui_font=ui_font,
         scripts_dir=scripts, start_sound=sound,
         state_path=os.path.expanduser(a.state),
         windowed=a.windowed, debug_joy=a.debug_joy).run()
    pygame.quit()


if __name__ == "__main__":
    main()
