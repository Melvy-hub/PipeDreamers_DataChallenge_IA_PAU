# -*- coding: utf-8 -*-
"""
theme.py : TOUTES les couleurs, polices et icônes de l'app, à un seul endroit (charte d'essai).

Pourquoi (demande de Melvyn) : changer la police des titres ou une couleur plus tard = changer une ligne ici ;
toutes les pages suivent. Aucune page n'écrit de couleur en dur.

Source des valeurs : maquettes/maquette_commun.py (les maquettes de pages vues par Melvyn) et charte.md §3-§5
(couleurs validées par calcul : contraste et daltonisme).
Police des grands titres : PROVISOIRE (IBM Plex Sans Bold). Melvyn a écarté Archivo Expanded des maquettes
(« on n'est pas dans un jeu vidéo ») ; son choix final (A Archivo, B IBM Plex Sans, C Poppins, D Sora) est à venir.
"""

# --- Page (charte.md §2) : calque technique avec quadrillage discret
FOND = "#F5F6F7"
GRILLE = "#E7EAEE"
CARTE = "#FFFFFF"
LIGNE = "#DCE1E7"
ENCRE = "#16233A"            # texte principal (contraste 14,5)
TEXTE_2 = "#5E6B7D"          # texte secondaire (5,0)
NEUTRE = "#9AA5B4"

# --- Barre latérale (maquettes) : bleu nuit, liseré turquoise, plan de ligne
BARRE = "#16233A"
BARRE_TEXTE = "#EEF3FA"
BARRE_2 = "#9DB8D9"          # texte secondaire de la barre
RAIL_A_VENIR = "#3A4A66"     # trait de la ligne après l'arrêt actuel

# --- Entités du récit (charte.md §3) : une couleur = une méthode, sur toutes les pages
STAT = "#00949E"             # méthode statistique (Ruth) : marque
STAT_TEXTE = "#00747C"       # le mot « statistique » en texte
STAT_FOND = "#DDEFF0"        # fond de l'encadré « À retenir »
IA = "#7A4FD0"               # méthode IA, jumeau numérique (Maraoua)
# --- Niveaux de vibration (décision C4 de Melvyn, 2026-12-06) : les 3 niveaux et les couleurs de la vue figée
#     maquette_ligne_3d_troncons (« celle que j'ai appréciée »), sur toutes les pages. Le rouge de la charte sort.
NORMAL = "#9DB8D9"           # gris-bleu de la voie au repos
SURVEILLANCE = "#FFB547"     # ambre « à surveiller » (130 à 145 % de la normale) : marque seulement, jamais en texte
SURVEILLANCE_TEXTE = "#8A5D00"   # texte « à surveiller » sur fond clair (5,3:1)
CRITIQUE = "#EB6834"         # orange « critique » (plus de 145 %) : toujours avec une icône et un mot
CRITIQUE_TEXTE = "#B8461B"   # texte orange sur fond clair : l'orange de la maquette ne fait que 3,0:1, celui-ci 4,9:1
CRITIQUE_FOND = "#FBE7DE"    # fond pâle (barres de fond, encadrés) de la même teinte
LIMITE_FOND = "#ECEEF1"

# --- Bloc 3D (« bleu de plan ») : un bloc dans la page, jamais le fond de toute la page
PLAN = "#0D3A66"

# --- Polices : fichiers locaux servis par l'app (app/static/polices), aucune dépendance en ligne
POLICE_TITRE = "Outfit"            # choisie sur les maquettes validées (2026-12-06)
POLICE_TEXTE = "Archivo"
POLICE_MESURE = "IBM Plex Mono"     # lieux (km) et mesures : lecture d'instrument
POLICES = [  # (famille, fichier, graisse)
    ("Outfit", "Outfit-700.ttf", 700), ("Outfit", "Outfit-600.ttf", 600),
    ("IBM Plex Sans", "IBMPlexSans-Bold.ttf", 700), ("IBM Plex Sans", "IBMPlexSans-SemiBold.ttf", 600),
    ("Archivo", "Archivo-Regular.ttf", 400), ("Archivo", "Archivo-SemiBold.ttf", 600),
    ("Archivo", "Archivo-Bold.ttf", 700),
    ("IBM Plex Mono", "IBMPlexMono-Regular.ttf", 400), ("IBM Plex Mono", "IBMPlexMono-Medium.ttf", 500),
    ("Font Awesome", "fa-solid-900.ttf", 900),      # icônes (Font Awesome Free, licence SIL OFL 1.1)
]

# --- Icônes Font Awesome (mêmes codes que les maquettes, maquette_commun.py)
ICONES = {"metro": "", "train": "", "cle": "", "hausse": "", "oeil": "",
          "ampoule": "", "onde": "", "moteur": "", "regle": "", "robot": "",
          "attention": "", "calcul": "", "fleche": ""}
