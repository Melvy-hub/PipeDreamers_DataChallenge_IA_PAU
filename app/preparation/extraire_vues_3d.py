# -*- coding: utf-8 -*-
"""
extraire_vues_3d.py : reprend les deux vues 3D FIGÉES par Melvyn le 2026-12-05 pour les afficher dans l'app.

Pourquoi l'image ENTIÈRE (registre §7, décision du 2026-12-05) : « figé » veut dire l'image complète, panneaux
compris (tuiles, spectre, coupe, composition du train, « Faut-il agir ? », légende, notes). Une première version ne
gardait que le bloc 3D et perdait tout le reste : erreur corrigée. Le composant Three.js qui fait tourner la vue à la
souris remplacera ces images ; d'ici là, elles sont affichées telles quelles.

Confidentialité : vrais agrégats et forme de la trace ; app/static/vues_3d/ est exclu de Git.

Lancement, depuis la racine du projet (après avoir relancé les scripts de maquettes si les données changent) :
    .venv/Scripts/python.exe app/preparation/extraire_vues_3d.py
"""
from pathlib import Path

from PIL import Image

RACINE = Path(__file__).resolve().parents[2]
APERCUS = RACINE / "maquettes" / "apercus"
SORTIE = RACINE / "app" / "static" / "vues_3d"

# (image de la maquette, fichier servi par l'app)
VUES = [("maquette_ligne_3d_troncons.png", "ligne_3d_troncons.png"),
        ("maquette_metro_z1_3d.png", "metro_z1_3d.png")]


if __name__ == "__main__":
    SORTIE.mkdir(parents=True, exist_ok=True)
    for ancien in ("ligne_3d.png", "rame_z1_3d.png"):     # anciennes découpes (bloc 3D seul) : retirées
        (SORTIE / ancien).unlink(missing_ok=True)
    for source, nom in VUES:
        vue = Image.open(APERCUS / source)
        vue.save(SORTIE / nom)
        print(f"{nom} : {vue.size[0]} × {vue.size[1]} px (image entière)")
