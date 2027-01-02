Ce Menu pour mame a été « vibecodé » avec claude en décembre 2026. Je le place dans le domaine public.

Il a été spécifiquement pensé pour être utilisé sur un écran cathodique dans une résolution assez petite (320x240 optimale), d'où son aspect pixelisé.
L'AstroMENU est inspiré d'AdvanceMENU d'Andrea Mazzoleni pour ce qui est du look et des filtres de liste de jeux, mais en rendant l'usage plus ergonomique.

En effet, pour manipuler le menu il suffit de 5 boutons. 4 pour faire apparaître des volets depuis les rebords de l'écran et un pour valider les changements importants. On peut donc tâtonner dans le menu avec les 4 boutons sans danger.

La motivation première à ce menu était de pouvoir lister et trier facilement les jeux dans la liste, afin de s'y retrouver rapidement.
C'est ce qu'on fera avec l'arborescence du volet de gauche et les filtres du volet du haut. Les deux autres volets sont là pour des opérations un peu plus techniques.

<table>
  <tr>
    <td align="center">
      <img src="AstroMenu_yoko.png"  width="100%" alt="Description 1" /><br />
      <em>Une capture d'écran du menu, en mode yoko (horizontal 4/3)</em>
    </td>
    <td align="center">
      <img src="AstroMenu_tate.png" width="100%" alt="Description 2" /><br />
      <em>Une capture d'écran du menu en mode tate (vertical 3/4)</em>
    </td>
  </tr>
</table>

Suggestion de configuration du stick arcade :

![alt text](panel_sega.jpg)

La documentation a été rédigée par le robot, elle est imparfaite, je la réviserais moi-même plus tard.
En attendant voici la vidéo de démonstration :

[![Watch the video](vignette_video.png)](https://peertube.makotoworkshop.org/w/kZGPmZXFzEB4qAvYYcp5RV)

# installer pygame

sudo apt install python3-pygame



# Mise en place du menu

Créer un dossier « AstroMenu » avec dedans les assets et les scripts avec les droits qui vont bien :

	ll AstroMenu/
	-rw-r--r-- 1 arcade arcade   2515350 déc.  14 19:28 catver.ini
	-rwxr-xr-x 1 arcade arcade      7461 déc.  14 19:28 gen_csv.py
	-rwxr-xr-x 1 arcade arcade      1720 déc.  14 20:07 gen.sh
	-rwxr-xr-x 1 arcade arcade    151414 déc.  14 20:13 menu_astro16.py
	-rwxr-xr-x 1 arcade arcade       126 déc.  14 19:59 menu.sh
	-rw-r--r-- 1 arcade arcade     80416 déc.  14 19:28 selection.wav
	-rw-r--r-- 1 arcade arcade    109016 déc.  14 19:28 start.wav
	drwxr-xr-x 2 arcade arcade      4096 déc.  14 19:29 ttfonts
	
# configuration du joystick

	sudo apt install joystick


Donne droit à la commande jstest pour repérer les identifiants des boutons.

	jstest /dev/input/js0
	jstest /dev/input/js1

Pour le joystick joueur 1, choisir 4 boutons pour les volets du haut, du bas, de gauche et de droite.
Et repérer le bouton start aussi.

Dams le python menu_astro16.py, éditer alors les inputs des boutons 

	# ---------------------------------------------------------------------------
	# Manette : numéros tels qu'affichés par jstest
	# ---------------------------------------------------------------------------
	# Stick Arcade Bartop
	BTN_VOLET_GAUCHE = 10
	BTN_VOLET_DROIT = 5
	BTN_VOLET_HAUT = 9
	BTN_VOLET_BAS = 7
	BTN_LAUNCH = 0


Il faut si nécessaire éditer les deux script bash suivant pour ajuster les chemins afin de pointer les binaires des émulateurs et les dossiers de roms et d'images :

AstroMenu/gen.sh 

	/home/arcade/.advance/mame64_0208 -listxml > mame64_0208.xml
	./gen_csv.py mame64_0208.xml catver.ini --merged \
		--roms-yoko /home/arcade/.advance/romsYOKO \	
		--roms-tate /home/arcade/.advance/romsTATE \
		--out mame64_0208_games.csv


AstroMenu/menu.sh 

	/home/arcade/AstroMenu/menu_astro16.py --snaps /home/arcade/.advance/snap --titles /home/arcade/.advance/titles/

Il faut éditer aussi menu_astroXX.py pour indiquer le chemin de l'émulateur, dans le cas présent : /home/arcade/.advance/mame64_0208

	EMULATORS = [
	    ("Mame 0208", "/home/arcade/.advance/mame64_0208", "-record %s.inp",
	     "mame64_0208_games.csv", "-ror", ""),
	]

# Utilisation 

- Le bash gen.sh est à lancer en premier, une seule fois, afin de générer la base de données du menu.
- Ensuite on utilise menu.sh pour lancer le menu.
