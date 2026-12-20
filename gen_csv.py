#!/usr/bin/env python3
"""
Génère le CSV des jeux pour menu_astro à partir de :
  - un export XML de l'émulateur  (mame -listxml > mame.xml)
  - catver.ini                    (catégories "Type / Sous-type")
  - (optionnel) les dossiers de ROMs, pour ne garder que les jeux que tu possèdes :
        --roms-yoko DIR   jeux affichés en mode YOKO
        --roms-tate DIR   jeux affichés en mode TATE
        --roms DIR        jeux affichés dans les deux modes
    Un jeu présent dans les deux dossiers apparaît dans les deux modes.
        --merged          romset merged : les clones sont listés dès que le zip du parent existe

Colonnes produites :
  name;title;year;manufacturer;category;resolution;cloneof;mode;romdir;cmd;status
  - mode   : "yoko", "tate", ou vide (= affiché dans les deux modes)
  - romdir : dossier où la ROM a été trouvée (utilisable dans --cmd avec {romdir})
  - status : statut du driver dans le XML : "good", "imperfect" ou "preliminary"
             (vide si le XML ne le donne pas). "preliminary" = émulation incomplète,
             ce que AdvanceMENU range dans les jeux "bad".

Un CSV par émulateur : lance le script une fois par émulateur, avec son propre XML
et le nom de fichier attendu par la table EMULATORS de menu_astro, par ex. :
  ./gen_csv.py mame0217.xml catver.ini \
      --roms-yoko /home/arcade/.advance/romsYOKO --roms-tate /home/arcade/.advance/romsTATE \
      --out mame64_0217_games.csv
(ne pas utiliser --no-clones : le menu a besoin des clones pour son cadre des clones et
ne montre de toute façon qu'une seule fois chaque famille de clones)
"""
import argparse
import csv
import os
import re
import sys
import xml.etree.ElementTree as ET


def load_catver(path):
    cats, in_cat = {}, False
    # catver.ini est souvent en latin-1
    with open(path, encoding="latin-1") as f:
        for line in f:
            line = line.strip()
            if line.startswith("["):
                in_cat = line.lower() == "[category]"
                continue
            if in_cat and "=" in line:
                name, cat = line.split("=", 1)
                cats[name.strip()] = re.sub(r"\s*\*.*\*\s*$", "", cat).strip()  # retire "* Mature *"
    return cats


def resolution(machine):
    """Résolution du premier écran : "320x240", "Vector", ou "" si inconnue."""
    disp = machine.find("display")          # MAME récent
    if disp is None:
        disp = machine.find("video")        # anciens listxml (AdvanceMAME, MAME 0.10x)
    if disp is None:
        return ""
    if (disp.get("type") or disp.get("screen")) == "vector":
        return "Vector"
    if disp.get("width") and disp.get("height"):
        return "%sx%s" % (disp.get("width"), disp.get("height"))
    return ""


def owned_roms(folder):
    names = set()
    for entry in os.listdir(folder):
        base, ext = os.path.splitext(entry)
        if ext.lower() in (".zip", ".7z") or os.path.isdir(os.path.join(folder, entry)):
            names.add(base)
    return names


def main():
    ap = argparse.ArgumentParser(description="Génère le CSV des jeux pour menu_astro")
    ap.add_argument("xml")
    ap.add_argument("catver")
    ap.add_argument("--roms-yoko", help="dossier des ROMs affichées en mode YOKO")
    ap.add_argument("--roms-tate", help="dossier des ROMs affichées en mode TATE")
    ap.add_argument("--roms", help="dossier de ROMs affichées dans les deux modes")
    ap.add_argument("--no-clones", action="store_true")
    ap.add_argument("--cmd", default="{mame} {name}")
    ap.add_argument("--out", default="games.csv")
    ap.add_argument("--merged", action="store_true",
                    help="romset merged : un clone est considéré présent si le zip de son parent l'est")
    a = ap.parse_args()

    for label, path in (("XML MAME", a.xml), ("catver.ini", a.catver)):
        if not os.path.isfile(path):
            sys.exit("%s introuvable : %s" % (label, path))
        if os.path.getsize(path) == 0:
            sys.exit("%s est VIDE : %s\n"
                     "Refais l'export en regardant les erreurs affichées, par ex. :\n"
                     "    mame -listxml > mame.xml\n"
                     "(vérifie que la commande mame existe : 'which mame')" % (label, path))

    # sources de ROMs : liste de (mode, dossier, noms) ; None = tous les jeux du XML
    sources = []
    for mode, folder in (("yoko", a.roms_yoko), ("tate", a.roms_tate), ("", a.roms)):
        if folder:
            folder = os.path.expanduser(folder)
            if not os.path.isdir(folder):
                sys.exit("Dossier de ROMs introuvable : %s" % folder)
            sources.append((mode, folder, owned_roms(folder)))
    sources = sources or None

    cats = load_catver(a.catver)

    # écriture dans un fichier temporaire : un échec ne détruit jamais l'ancien CSV
    tmp = a.out + ".tmp"
    try:
        counts = write_csv(a, cats, sources, tmp)
    except ET.ParseError as err:
        os.remove(tmp)
        sys.exit("XML illisible (%s) : %s\nL'export de MAME est probablement incomplet ou "
                 "ce n'est pas du XML. %s est inchangé." % (err, a.xml, a.out))
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    n = sum(counts.values())
    if n == 0:
        os.remove(tmp)
        sys.exit("Aucun jeu retenu : %s est inchangé.\nVérifie les dossiers de ROMs et le XML "
                 "(les noms de ROMs doivent correspondre aux noms MAME)." % a.out)
    os.replace(tmp, a.out)
    detail = ", ".join("%s : %d" % (m or "tous modes", c) for m, c in sorted(counts.items()))
    print("%d lignes écrites dans %s (%s ; %d catégories lues)" % (n, a.out, detail, len(cats)))


def write_csv(a, cats, sources, path):
    counts = {}
    with open(path, "w", newline="", encoding="utf-8") as out:
        w = csv.writer(out, delimiter=";")
        w.writerow(["name", "title", "year", "manufacturer", "category", "resolution",
                    "cloneof", "mode", "romdir", "cmd", "status"])
        # iterparse : le XML complet de MAME fait plusieurs centaines de Mo
        for _, el in ET.iterparse(a.xml, events=("end",)):
            if el.tag not in ("machine", "game"):   # "game" pour les anciens listxml
                continue
            name = el.get("name")
            skip = (
                el.get("isbios") == "yes"
                or el.get("isdevice") == "yes"
                or el.get("runnable") == "no"
                or el.get("ismechanical") == "yes"
                or (a.no_clones and el.get("cloneof"))
            )
            if not skip:
                if sources is None:
                    targets = [("", "")]
                else:   # une ligne par mode dans lequel la ROM est présente
                    parent = el.get("cloneof")
                    targets = [(mode, folder) for mode, folder, names in sources
                               if name in names
                               or (a.merged and parent and parent in names)]
                if targets:
                    title = (el.findtext("description") or name).replace(";", ",")
                    year = (el.findtext("year") or "").strip()
                    manu = (el.findtext("manufacturer") or "").replace(";", ",")
                    cat = cats.get(name, "Divers / Inconnu")
                    drv = el.find("driver")
                    status = (drv.get("status") or "") if drv is not None else ""
                    for mode, folder in targets:
                        w.writerow([name, title, year, manu, cat, resolution(el),
                                    el.get("cloneof") or "", mode, folder, a.cmd, status])
                        counts[mode] = counts.get(mode, 0) + 1
            el.clear()
    return counts


if __name__ == "__main__":
    main()
