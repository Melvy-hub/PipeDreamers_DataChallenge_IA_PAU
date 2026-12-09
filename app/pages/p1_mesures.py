# -*- coding: utf-8 -*-
"""
p1_mesures.py : « Les données », la supervision des capteurs (maquette v6 validée par Melvyn le 2026-12-09).

Vision produit : l'écran qu'un agent ouvre pour savoir quelle part de la voie chaque capteur a mesurée, et où il en
manque. DONNÉES RÉELLES uniquement, aucune simulation (choix de Melvyn ; la démonstration multi-lignes reste en page 5).
Le récit des méthodes d'exploration a été retiré : les slides le présentent déjà.
Chiffres : app/static/vues_3d/supervision.json (app/preparation/preparer_supervision.py) ; dessin : c.supervision_capteurs.
"""
import streamlit as st

import composants as c

FICHIER = "pages/p1_mesures.py"

d = c.donnees_supervision()
if d is None:                                    # fichier non préparé : la page le dit, sans planter
    c.entete(FICHIER, "Les données · 1/5", "Supervision des capteurs", "")
    st.info("Supervision non préparée : lancer app/preparation/preparer_supervision.py.")
else:
    parts = [v["part"] for v in d["capteurs"].values()]
    n_traj = len(next(iter(d["capteurs"].values()))["trajets"])
    # Titre-réponse : la fourchette de la part de voie mesurée ; « sur quoi » dans la description
    c.entete(FICHIER, "Les données · 1/5",
             f"Les {len(parts)} capteurs ont mesuré {c.plaque(f'{min(parts)} à {max(parts)} %')} de la voie",
             f"Sur les {n_traj} trajets de la soirée, aller et retour · données du {d['jour']}, "
             f"train {d['train']}, voiture {d['voiture']}.")
    c.supervision_capteurs(d)
    c.note_bas(f"% = tronçons de voie de 20 m mesurés, sur les {d['troncons_par_sens']} du sens parcouru (un arrêt du "
               "train ne compte pas). PK = distance en mètres depuis le terminus ouest (PK 5 400 = à 5,4 km). "
               "Emplacements d'après le nom des fichiers (bogie, moteur). Source : passages par tronçon de l'équipe.",
               essai=False)
