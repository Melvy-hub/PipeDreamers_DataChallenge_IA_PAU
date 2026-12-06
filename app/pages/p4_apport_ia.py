# -*- coding: utf-8 -*-
"""
p4_apport_ia.py : « Ce que l'IA ajoute », comparaison statistique (Ruth) et IA (Maraoua).
Maquette : maquettes/apercus/maquette_page_comparaison.png (registre §6, lignes Q1 à Q6).

Contenu, dans l'ordre de la maquette :
  - titre-réponse, mots « statistique » et « IA » dans leur couleur, plaque violette « k sur N » (Q1) ;
  - graphique à 4 zones colorées et nommées, seuils en pointillés, aucun point hors du cadre (Q2 à Q4) ;
  - 3 tuiles (Q5) et encadré « Limite » (Q6).
Les catégories viennent des verdicts des deux fichiers (seuil_depasse, alerte_niveau), pas d'un seuil inventé ici.
"""
import streamlit as st

import composants as c
import graphiques
import theme as t

FICHIER = "pages/p4_apport_ia.py"

lots = c.resultats()
d = graphiques.points_comparaison(lots["resultats_stat"].table, lots["resultats_ia"].table)
ns, k = int(d["seuil_depasse"].sum()), int((d["seuil_depasse"] & d["alerte_niveau"]).sum())
compte = d["categorie"].value_counts()
c.entete(FICHIER, "Comparer les méthodes · 4/5",
         f'La <span class="mot-stat">statistique</span> signale {ns} tronçons, l\'<span class="mot-ia">IA</span> en '
         f'confirme {c.plaque(f"{k} sur {ns}", t.IA)}',
         "Chaque point est un tronçon de 20 m. En bas à gauche, rien à signaler ; en haut à droite, les deux "
         "méthodes donnent l'alerte.")


def _n(nombre):
    """« 1 tronçon », « 3 tronçons » : accord du mot avec le nombre, comme sur la maquette."""
    return f"{nombre} tronçon" + ("s" if nombre > 1 else "")


gauche, droite = st.columns([2.2, 1], gap="medium")
with gauche:
    st.altair_chart(graphiques.quadrants(d), width="stretch")
    c.source("Horizontal : part des passages où le tronçon dépasse le seuil (fichier de Ruth). Vertical : écart "
             "entre la vibration mesurée et celle que prévoit le jumeau numérique, en écarts-types (fichier de "
             "Maraoua). Pointillés : là où chaque méthode commence à alerter.",
             d[["troncon", "part", "ecart_z", "categorie"]].rename(
                 columns={"part": "passages au-dessus du seuil (%)", "ecart_z": "écart au jumeau"}))
with droite:
    c.tuiles([("cle", _n(compte.get("les deux alertent", 0)), "signalés par les deux méthodes :<br>à inspecter",
               t.CRITIQUE),
              ("calcul", _n(compte.get("statistique seule", 0)), "statistique seule :<br>à surveiller", t.STAT),
              ("robot", _n(compte.get("IA seule", 0)), "IA seule : vibration anormale<br>pour la vitesse du train",
               t.IA)], colonnes=1)
    st.write("")
    c.limite("Résultats d'essai : la comparaison prendra son sens avec les fichiers de Ruth et de Maraoua.")
c.note_bas()
