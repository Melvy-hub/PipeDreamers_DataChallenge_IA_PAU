# -*- coding: utf-8 -*-
"""
p3_jumeau_numerique.py : « Ce que prévoit le jumeau numérique » (méthode IA, Maraoua).

Contenu : grand titre-réponse en violet (nombre de tronçons en alerte de niveau), graphique mesuré contre
prévu (un point par tronçon ; au-dessus de la diagonale = vibre plus que prévu), encadré « Limite ».
Mesuré = médiane des V_rms des passages du tronçon (table des tronçons) ; prévu = v_rms_predit (Maraoua).
"""
import altair as alt
import pandas as pd
import streamlit as st

import composants as c
import theme as t

FICHIER = "pages/p3_jumeau_numerique.py"

lots = c.resultats()
ia, tt = lots["resultats_ia"].table, lots["table_troncons"].table
n = int(ia["alerte_niveau"].sum())
c.entete(FICHIER, "Jumeau numérique · 3/5",
         f"Sur {c.plaque(f'{n} tronçons', t.IA)}, le moteur vibre nettement plus que ne le prévoit le jumeau",
         "Le jumeau prévoit la vibration normale pour la vitesse et l'accélération du train. Un point au-dessus "
         "de la diagonale vibre plus que prévu.")
d = ia.merge(tt.groupby("troncon")["v_rms"].median().rename("mesure").reset_index(), on="troncon")
d["etat"] = d["alerte_niveau"].map({True: "plus que prévu"}).fillna("comme prévu")
gauche, droite = st.columns([2.2, 1], gap="medium")
with gauche:
    haut = float(max(d["mesure"].max(), d["v_rms_predit"].max()) * 1.05)
    diag = alt.Chart(pd.DataFrame({"x": [0, haut]})).mark_line(color=t.NEUTRE, strokeDash=[6, 4]).encode(x="x:Q", y="x:Q")
    pts = alt.Chart(d).mark_circle(size=70, opacity=0.9).encode(
        x=alt.X("v_rms_predit:Q", title="vibration prévue par le jumeau (g)", scale=alt.Scale(domain=[0, haut])),
        y=alt.Y("mesure:Q", title="vibration mesurée (g)", scale=alt.Scale(domain=[0, haut])),
        color=alt.Color("etat:N", scale=alt.Scale(domain=["comme prévu", "plus que prévu"], range=[t.NEUTRE, t.IA]),
                        legend=alt.Legend(title=None, orient="top-left")),
        tooltip=["troncon:Q", alt.Tooltip("ecart_z:Q", format=".1f", title="écart (écarts-types)")])
    st.altair_chart((diag + pts).properties(height=400).configure_view(strokeWidth=0).configure(background="transparent"),
                    width="stretch")
    c.source("Mesuré : médiane des V_rms des passages du tronçon (table des tronçons). Prévu : vibration attendue "
             "par le jumeau numérique (fichier de Maraoua).",
             d[["troncon", "v_rms_predit", "mesure", "ecart_z", "etat"]].rename(
                 columns={"v_rms_predit": "prévu (g)", "mesure": "mesuré (g)", "ecart_z": "écart"}))
with droite:
    c.tuiles([("robot", c.fr(n), "tronçons où le moteur<br>vibre plus que prévu", t.IA)], colonnes=1)
    st.write("")
    c.limite("Jumeau d'essai : la vibration prévue est la médiane des passages de même vitesse et même régime, "
             "en attendant le modèle de Maraoua.")
c.note_bas()
