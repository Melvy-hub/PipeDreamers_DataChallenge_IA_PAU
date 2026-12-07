# -*- coding: utf-8 -*-
"""
p4_apport_ia.py : « Comparer les méthodes », copie de la maquette validée (maquettes/maquette_pages_methodes.py,
fonction page_comparaison()).

Contenu : titre « La statistique signale 11 tronçons, l'IA en confirme [6 sur 11] », un nuage de tronçons (part des
passages jugés anormaux par la statistique en x, par l'IA en y, couleur = la décision), 3 tuiles, « Limite » et « À retenir ».
Données RÉELLES : data/interim/stat_synthese_troncons.parquet (Ruth) et ia_par_troncon.parquet (Maroua), jointes sur
la voie ET le PK : les numéros de tronçon sont décalés d'un rang entre les deux notebooks, jamais joindre dessus.
Pas de fond coloré dans les quadrants : les décisions croisent plusieurs critères (retour de Melvyn).
"""
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

import composants as c
import theme as t

FICHIER = "pages/p4_apport_ia.py"
INTERIM = Path(__file__).resolve().parents[2] / "data" / "interim"
SEUIL = 0.5                        # « anormal à au moins un passage sur deux » : la règle des deux notebooks
ROUGE, VIOLET, GRIS = "#C62828", "#7A4FD0", "#C9D0D9"       # couleurs de la maquette : les deux / IA seule / normal
LIBELLES = ["signalé par les deux", "IA seule", "statistique seule", "normal"]


@st.cache_data(show_spinner=False)
def croiser() -> pd.DataFrame:
    """Un tronçon par ligne, avec la part de passages anormaux de chaque méthode et la décision de chacune.

    Règles recopiées de la maquette : la statistique signale un tronçon s'il n'est pas « normal » ; l'IA s'il a une
    priorité ; la part de passages anormaux est le plus grand entre la part de passages forts et celle avec choc."""
    s = pd.read_parquet(INTERIM / "stat_synthese_troncons.parquet")
    i = pd.read_parquet(INTERIM / "ia_par_troncon.parquet")
    m = s.merge(i, on=["voie", "pk"], suffixes=("_s", "_i"))
    m["stat"], m["ia"] = m["criticite"] != "normal", m["priorite"] != "-"
    m["x"] = np.maximum(m["R_j"], m["R_choc_s"])
    m["y"] = np.maximum(m["R_vrms"], m["R_choc_i"])
    m["decision"] = np.select([m["stat"] & m["ia"], m["ia"], m["stat"]],
                              ["signalé par les deux", "IA seule", "statistique seule"], default="normal")
    return m


def nuage(m: pd.DataFrame) -> alt.LayerChart:
    """Le nuage : tronçons normaux discrets en gris, tronçons signalés plus gros et colorés ; deux traits pointillés
    à « 1 sur 2 ». Toutes les couches partagent les mêmes échelles et les mêmes axes (sinon Vega étire ou masque l'axe)."""
    borne = alt.Scale(domain=[-0.05, 1.05])
    etiquette = "datum.value == 0 ? '0 %' : datum.value == 0.5 ? '1 sur 2' : '100 %'"
    axe = dict(values=[0, 0.5, 1], labelExpr=etiquette, labelFont=t.POLICE_MESURE, grid=False, ticks=False,
               domain=False, titleFont=t.POLICE_TEXTE, titleFontWeight=400)
    x = alt.X("x:Q", title="Statistique : part des passages anormaux", scale=borne, axis=alt.Axis(**axe))
    y = alt.Y("y:Q", title="IA : part des passages anormaux", scale=borne, axis=alt.Axis(**axe))
    ordre_couleur = alt.Scale(domain=LIBELLES, range=[ROUGE, VIOLET, t.STAT, GRIS])
    normaux = alt.Chart(m[m["decision"] == "normal"]).mark_circle(size=40, color=GRIS, opacity=0.9).encode(x=x, y=y)
    signales = alt.Chart(m[m["decision"] != "normal"]).mark_circle(size=130, opacity=1, stroke="white",
                                                                  strokeWidth=1.2).encode(
        x=x, y=y, color=alt.Color("decision:N", scale=ordre_couleur, legend=None),   # légende en HTML (voir plus bas)
        tooltip=[alt.Tooltip("voie:N", title="voie"), alt.Tooltip("pk:Q", title="PK (m)"),
                 alt.Tooltip("decision:N", title="décision")])
    traits = pd.DataFrame({"v": [SEUIL]})
    verticale = alt.Chart(traits).mark_rule(strokeDash=[5, 4], color="#9AA5B4").encode(x=alt.X("v:Q", scale=borne, axis=alt.Axis(**axe)))
    horizontale = alt.Chart(traits).mark_rule(strokeDash=[5, 4], color="#9AA5B4").encode(y=alt.Y("v:Q", scale=borne, axis=alt.Axis(**axe)))
    return (verticale + horizontale + normaux + signales).properties(height=470).configure_view(
        strokeWidth=0, fill="#FFFFFF").configure(background="transparent")


m = croiser()
n_stat, n_deux = int(m["stat"].sum()), int((m["stat"] & m["ia"]).sum())
n_ia_seule, n_stat_seule = int((m["ia"] & ~m["stat"]).sum()), int((m["stat"] & ~m["ia"]).sum())
c.entete(FICHIER, "Comparer les méthodes · 4/5",
         f"La statistique signale {n_stat} tronçons, l'IA en confirme {c.plaque(f'{n_deux} sur {n_stat}', t.IA)}",
         "Chaque point est un tronçon de 20 m, placé selon la part de ses passages jugés anormaux ; "
         "sa couleur dit quelle méthode l'a signalé.")

gauche, droite = st.columns([2.2, 1], gap="medium")
with gauche:
    # Légende HTML qui passe à la ligne (flex-wrap) : sur téléphone, la légende du graphique coupait le 3e libellé
    pastilles = "".join(f'<span style="display:inline-flex;align-items:center;gap:8px;font-size:14px">'
                        f'<span style="width:11px;height:11px;border-radius:50%;background:{coul}"></span>{lib}</span>'
                        for lib, coul in zip(LIBELLES[:3], [ROUGE, VIOLET, t.STAT]))
    st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:6px 22px;justify-content:center">{pastilles}</div>',
                unsafe_allow_html=True)
    st.altair_chart(nuage(m), width="stretch")
    c.source("Chaque point est un tronçon de 20 m (voie et PK). Abscisse : le plus grand de la part de passages forts et "
             "de la part de passages avec choc selon la statistique (Ruth). Ordonnée : la même idée pour l'IA (Maroua). "
             "Les deux fichiers sont joints sur la voie et le PK.",
             m[["voie", "pk", "x", "y", "decision"]].rename(columns={"pk": "PK (m)", "x": "statistique", "y": "IA",
                                                                    "decision": "décision"}))
with droite:
    c.tuiles([("cle", f"{n_deux} tronçons", "signalés par les deux :<br>PK 5 400 à 5 440 (à 5,4 km du terminus ouest)",
               ROUGE),
              ("robot", f"{n_ia_seule} tronçons", "IA seule : dont le PK 1 840<br>vers l'ouest (priorité 1, à confirmer)",
               t.IA),
              ("calcul", f"{n_stat_seule} tronçons", "statistique seule :<br>à surveiller", t.STAT)], colonnes=1)
    c.limite("Une seule soirée mesurée : à refaire sur la 2e livraison.")
c.a_retenir("IA : voit ce que les conditions cachent. Statistique : plus fiable sur les chocs. "
            "Croiser B1 et B2 contre les fausses alertes.")
c.note_bas(essai=False)
