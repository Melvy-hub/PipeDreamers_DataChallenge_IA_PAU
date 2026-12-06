# -*- coding: utf-8 -*-
"""
accueil.py : page d'accueil, « Où les moteurs vibrent-ils le plus ? ».
Maquette : maquettes/apercus/maquette_accueil_pau.png (registre §4, lignes A1 à A5).

Contenu, dans l'ordre de la maquette :
  - grand titre-réponse, chiffre en plaque (A1), description ;
  - 4 tuiles, chiffres du sujet (A2, mention G4 en bas de page) ;
  - bouton « Parcourir la ligne » et lien « Aller à un point kilométrique » (A3) ;
  - à droite, la carte de Pau (A4), même dessin que la maquette (graphiques.carte_pau), avec la VRAIE trace et la
    mention « trace probablement déplacée » (décision C2), légende, phrase « Lecture » (T9) et sources.
Les vues 3D ne sont pas ici : elles vont sur la page « Où intervenir en priorité » (décision C10).
"""
import streamlit as st

import composants as c
import graphiques
import ligne
import theme as t

FICHIER = "pages/accueil.py"


@st.cache_data(show_spinner=False)
def _carte(_profil, _arrets, cle):
    """La carte ne change que si les données changent : on la dessine une fois (matplotlib prend ~1 s)."""
    return graphiques.svg_en_image(graphiques.carte_pau(_profil, _arrets))


lots = c.resultats()
stat, tt = lots["resultats_stat"].table, lots["table_troncons"].table
profil = ligne.profil(tt, stat)
arrets = ligne.arrets(tt)
n = int(stat["seuil_depasse"].sum())
c.entete(FICHIER, "Vibrations et chocs · Métro de Pau",
         f"{c.plaque(f'{n} tronçons')} de 20 m font vibrer le moteur au-delà du seuil, passage après passage",
         "Deux trains équipés de capteurs ont parcouru la ligne. Nous comparons deux méthodes pour trouver les "
         "zones les plus sollicitées : une étude statistique de la ligne et un jumeau numérique fondé sur l'IA.")

gauche, droite = st.columns([1.25, 1], gap="medium")
with gauche:
    st.write("")
    # Chiffres du sujet (PDF Alstom, §2 et §3), comme sur la maquette ; la note du bas le dit (G4)
    c.tuiles([("train", "2 trains", "instrumentés,<br>sur deux journées", t.STAT),
              ("onde", "200 / s", "mesures d'accélération<br>par axe (X, Y, Z)", t.STAT),
              ("moteur", "1 moteur", "sur 4 équipé d'un<br>enregistreur, par train", t.STAT),
              ("regle", "20 m", "unité de comparaison<br>des deux méthodes", t.IA)])
    st.markdown(f'<a class="bouton-principal" href="/p1_mesures" target="_self">Parcourir la ligne'
                f'{c.icone("fleche")}</a><a class="lien-secondaire" href="/p5_intervenir" target="_self">'
                f'Aller à un point kilométrique</a>', unsafe_allow_html=True)
with droite:
    c.visuel(_carte(profil, arrets, (len(tt), float(tt["v_rms"].sum()))),
             "Carte de Pau : la trace de la ligne mesurée, plus épaisse là où le moteur vibre le plus, "
             "en orange sur les tronçons critiques")
    zones = ligne.zones(profil)
    st.markdown(f'<div style="font-size:14px;margin-top:6px">Épaisseur = niveau de vibration ; '
                f'<b style="color:{t.CRITIQUE_TEXTE}">orange</b> = critique.</div>'
                f'<div style="font-size:14px;margin-top:4px"><b>Lecture</b> : les {len(zones)} pastilles marquent les '
                f'zones où le moteur vibre le plus fort, de {ligne.km(zones["debut_m"].min())} à '
                f'{ligne.km(zones["fin_m"].max())}.</div>'
                f'<div style="font-size:14px;color:{t.TEXTE_2};margin-top:4px">Vibrations mesurées, posées le long du tracé de la ligne F : position '
                f'approximative (la trace GPS des données est probablement déplacée). Fond : réseau Idelis (Licence Ouverte 2.0), communes geo.api.gouv.fr.</div>',
                unsafe_allow_html=True)
    c.source("Trace : centre de chaque tronçon de 20 m (table des tronçons). Épaisseur : vibration médiane du "
             "tronçon. Couleur : niveau, d'après la vibration comparée à la normale à la même vitesse "
             "(130 % : à surveiller ; 145 % : critique).",
             profil[["troncon", "pk_debut_m", "v_rms", "exces", "niveau"]].rename(
                 columns={"pk_debut_m": "début (m)", "v_rms": "vibration (g)", "exces": "× la normale"}))

c.note_bas("Chiffres des tuiles : sujet du challenge. Couleurs de la carte : essai sur un seul capteur, indicatives.", essai=False)
