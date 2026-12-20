# Génére le fichier CSV

/home/arcade/.advance/mame64_0208 -listxml > mame64_0208.xml

./gen_csv.py mame64_0208.xml catver.ini --merged \
    --roms-yoko /home/arcade/.advance/romsYOKO \
    --roms-tate /home/arcade/.advance/romsTATE \
    --out mame64_0208_games.csv
