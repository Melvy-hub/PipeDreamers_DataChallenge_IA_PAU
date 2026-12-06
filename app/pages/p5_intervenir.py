# -*- coding: utf-8 -*-
"""
p5_intervenir.py : « Où intervenir en priorité », la page de décision.

Contenu = les deux vues 3D validées par Melvyn, en entier et qui tournent à la souris (registre §7, décision C10) :
  1. maquette_ligne_3d_troncons : la ligne en 3D (où ça vibre), bascule 3D / 2D, clic sur un tronçon ;
  2. maquette_metro_z1_3d : la rame sur la zone Z1 (faut-il agir ?), avec ses panneaux et la décision en 4 étapes ;
  et le lien « ← retour à la ligne » entre les deux (décision C8).
Rien d'autre : un champ « point kilométrique » ajouté sans validation a été retiré (2026-12-06).
"""
import streamlit as st

import composants as c
import ligne
import theme as t
import vues_3d

FICHIER = "pages/p5_intervenir.py"

lots = c.resultats()
profil = ligne.profil(lots["table_troncons"].table, lots["resultats_stat"].table)
z1 = ligne.zones(profil).iloc[0]
c.entete(FICHIER, "Où intervenir · 5/5",
         f"Priorité : la zone {c.plaque(f'Z1 · {ligne.km(z1.debut_m)}', t.CRITIQUE)}",
         "Tournez autour de la ligne pour voir où le moteur vibre, puis autour de la rame pour décider s'il faut agir.")

st.markdown('<div id="ligne"></div>', unsafe_allow_html=True)
vues_3d.ligne()
st.markdown(f'<a href="#ligne" target="_self" style="font-weight:600;font-size:15px;color:{t.STAT_TEXTE}">'
            f'← retour à la ligne</a>', unsafe_allow_html=True)
vues_3d.rame()
c.note_bas()
