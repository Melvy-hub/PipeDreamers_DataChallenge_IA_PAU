# -*- coding: utf-8 -*-
"""
recit.py : la liste des pages de l'app, à UN seul endroit (titres validés par Melvyn le 2026-12-05).

Pourquoi un module à part (leçon d'IDFM, PAGES dans utils.py) : le menu, l'en-tête de chaque page et les
tests lisent tous cette même liste. Renommer une page = changer une ligne ici.

Chaque page a trois niveaux de titre (modèle IDFM) :
  - titre    : court, dans le menu, compréhensible par tous ;
  - question : ce que la page cherche, affichée au-dessus du grand titre ;
  - grand titre : LA RÉPONSE, calculée dans la page à partir des données (jamais écrite ici).
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Page:
    fichier: str        # chemin depuis app/ (sans accent ni espace)
    titre: str          # titre du menu
    question: str       # question de la page
    icone: str          # icône Material du menu (décorative)


PAGES = [
    Page("pages/accueil.py", "Accueil", "Où les moteurs vibrent-ils le plus ?", ":material/home:"),
    Page("pages/p1_mesures.py", "Comment on mesure", "D'où viennent les chiffres ?", ":material/sensors:"),
    Page("pages/p2_zones_sollicitees.py", "Les zones les plus sollicitées",
         "Où le moteur est-il le plus sollicité, et est-ce répété ?", ":material/bar_chart:"),
    Page("pages/p3_jumeau_numerique.py", "Ce que prévoit le jumeau numérique",
         "Où le moteur vibre-t-il plus que prévu ?", ":material/model_training:"),
    Page("pages/p4_apport_ia.py", "Ce que l'IA ajoute", "Que voit l'IA que la statistique ne voit pas ?",
         ":material/compare_arrows:"),
    Page("pages/p5_intervenir.py", "Où agir", "Que faire, et où ?", ":material/build:"),
]


def page(fichier: str) -> Page:
    """La page dont le fichier est donné (chaque page s'en sert pour retrouver son titre et sa question)."""
    return next(p for p in PAGES if p.fichier == fichier)
