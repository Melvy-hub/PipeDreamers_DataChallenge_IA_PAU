# -*- coding: utf-8 -*-
"""
contrats.py : la description des 3 fichiers échangés dans l'équipe (les « contrats »).

D'où viennent ces colonnes : rendu_exploration_donnees.md, §8 « Les trois contrats », décidés en équipe.
  - table_troncons : produite par Melvyn (socle), lue par Ruth et Maraoua ;
  - resultats_stat : produite par Ruth (statistique), lue par l'app ;
  - resultats_ia   : produite par Maraoua (IA, jumeau numérique), lue par l'app.

Pourquoi un module à part : c'est le SEUL endroit où les colonnes sont écrites. Si le contrat évolue
(Melvyn : « ça peut évoluer »), on change une ligne ici, et les tests et l'app suivent.
Pourquoi vérifier : un fichier mal formé ne doit jamais donner des chiffres faux en silence ;
verifier() dit en français QUELLE colonne pose problème.

Chaque colonne est décrite par :
  - type    : "entier", "decimal", "texte" ou "booleen" ;
  - valeurs : liste des valeurs permises (facultatif) ;
  - min/max : bornes permises (facultatif) ;
  - facultatif : True si la colonne peut contenir des cases vides (ex. courbure pas encore validée) ;
  - propose : True si la colonne est PROPOSÉE à son auteur et pas encore acceptée : elle peut manquer.
"""
import pandas as pd
from pandas.api import types as pdt

CONTRATS = {
    "table_troncons": {
        "produit_par": "Melvyn",
        "fichier": "data/interim/table_troncons.parquet",
        "description": "une ligne par passage du train sur un tronçon de 20 m, pour un capteur",
        "colonnes": {
            "passage": {"type": "entier"},                       # numéro du passage (morceau d'enregistrement)
            "capteur": {"type": "texte"},                        # ex. « M1-B2-TM1 » (voiture, bogie, moteur)
            "troncon": {"type": "entier", "min": 0},             # numéro du tronçon de 20 m le long de la ligne
            "pk_debut_m": {"type": "decimal", "min": 0},         # position du début du tronçon (mètres)
            "sens": {"type": "texte", "valeurs": ["aller", "retour"]},
            "lat": {"type": "decimal", "min": -90, "max": 90},
            "lon": {"type": "decimal", "min": -180, "max": 180},
            "vitesse_moy": {"type": "decimal", "min": 0},        # km/h
            "acceleration_moy": {"type": "decimal"},             # m/s², négative au freinage
            "courbure": {"type": "decimal", "facultatif": True}, # 1/m, pas encore validée : peut être vide
            "v_rms": {"type": "decimal", "min": 0},              # g
            "a_peak": {"type": "decimal", "min": 0},             # g
            "facteur_crete": {"type": "decimal", "min": 0},      # a_peak / v_rms
            "crete_a_crete": {"type": "decimal", "min": 0},      # g
            "duree_s": {"type": "decimal", "min": 0},            # temps passé sur le tronçon
        },
    },
    "resultats_stat": {
        "produit_par": "Ruth",
        "fichier": "data/resultats/resultats_stat.parquet",
        "description": "une ligne par tronçon et par capteur : le verdict statistique",
        "colonnes": {
            "troncon": {"type": "entier", "min": 0},
            "capteur": {"type": "texte"},
            "seuil_depasse": {"type": "booleen"},                # le §8 dit « oui / non » : un booléen
            # « se dégrade » : PROPOSÉ à Ruth (décision C5 de Melvyn, 2026-12-06), pour les 3 sortes de la maquette
            "type": {"type": "texte", "valeurs": ["choc", "récurrent", "se dégrade", "aucun"]},
            "r_j": {"type": "decimal", "min": 0, "max": 1},      # répétabilité : part des passages au-dessus du seuil
            "d_rel": {"type": "decimal", "min": 0},              # indice relatif de sollicitation, jamais une durée de vie
            "rang": {"type": "entier", "min": 1},                # 1 = le plus sollicité
            # PROPOSÉ (décision C11, 2026-12-06) : vibration médiane du tronçon / normale à même vitesse et même
            # régime. Donne les 3 niveaux des vues figées (130 % et 145 %). Facultatif tant que Ruth n'a pas dit oui.
            "exces_median": {"type": "decimal", "min": 0, "facultatif": True, "propose": True},
        },
    },
    "resultats_ia": {
        "produit_par": "Maraoua",
        "fichier": "data/resultats/resultats_ia.parquet",
        "description": "une ligne par tronçon et par capteur : ce que prévoit le jumeau numérique",
        "colonnes": {
            "troncon": {"type": "entier", "min": 0},
            "capteur": {"type": "texte"},
            "v_rms_predit": {"type": "decimal", "min": 0},       # g, vibration attendue dans ces conditions
            "ecart_z": {"type": "decimal"},                      # écart mesuré - prédit, en nombre d'écarts-types
            "alerte_niveau": {"type": "booleen"},                # vibre nettement plus que prévu
            "erreur_reconstruction": {"type": "decimal", "min": 0},  # autoencodeur : forme inhabituelle
            "alerte_forme": {"type": "booleen"},
        },
    },
}

# Pour chaque type du contrat : la fonction pandas qui reconnaît une colonne de ce type.
# Un entier est aussi accepté comme décimal (une colonne 1, 2, 3 est un décimal valable).
_EST_DU_TYPE = {
    "entier": lambda s: pdt.is_integer_dtype(s) and not pdt.is_bool_dtype(s),
    "decimal": lambda s: pdt.is_numeric_dtype(s) and not pdt.is_bool_dtype(s),
    "texte": lambda s: pdt.is_string_dtype(s) or pdt.is_object_dtype(s),
    "booleen": pdt.is_bool_dtype,
}


def verifier(table: pd.DataFrame, nom: str) -> list[str]:
    """Compare une table à son contrat ; rend la liste des problèmes en français (vide = conforme).

    On ne s'arrête pas au premier problème : on les liste tous, pour que Ruth ou Maraoua corrigent
    tout en une fois. Les colonnes en plus sont tolérées (le contrat peut s'enrichir sans tout casser).
    """
    problemes = []
    for colonne, regle in CONTRATS[nom]["colonnes"].items():
        if colonne not in table.columns:
            if regle.get("propose"):                     # colonne proposée, pas encore acceptée : son absence est permise
                continue
            problemes.append(f"{nom} : colonne « {colonne} » manquante")
            continue
        serie = table[colonne]
        vides = int(serie.isna().sum())
        if vides and not regle.get("facultatif"):
            problemes.append(f"{nom} : colonne « {colonne} » : {vides} case(s) vide(s)")
        serie = serie.dropna()
        if not _EST_DU_TYPE[regle["type"]](serie):
            problemes.append(f"{nom} : colonne « {colonne} » : type {serie.dtype}, attendu {regle['type']}")
            continue                                     # inutile de tester les bornes d'un mauvais type
        if "valeurs" in regle:
            interdites = sorted(set(serie) - set(regle["valeurs"]))
            if interdites:
                problemes.append(f"{nom} : colonne « {colonne} » : valeur(s) interdite(s) {interdites}, "
                                 f"permises {regle['valeurs']}")
        if "min" in regle and (serie < regle["min"]).any():
            problemes.append(f"{nom} : colonne « {colonne} » : valeur(s) sous {regle['min']}")
        if "max" in regle and (serie > regle["max"]).any():
            problemes.append(f"{nom} : colonne « {colonne} » : valeur(s) au-dessus de {regle['max']}")
    return problemes
