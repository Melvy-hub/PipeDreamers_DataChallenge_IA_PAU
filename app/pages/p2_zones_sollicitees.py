# -*- coding: utf-8 -*-
"""
p2_zones_sollicitees.py : « Méthode statistique » (Ruth), version simple de la maquette validée
(maquettes/maquette_pages_methodes.py, fonction page_statistique()).

Contenu : titre-réponse, 3 lignes de points (une par capteur) le long de la voie vers l'est, classement et « À retenir ».
Le calcul est recopié de la maquette : un point = un tronçon de 20 m où CE capteur voit le train vibrer trop à au
moins un passage sur deux (vibration relative au-dessus de 1,77, seuil du notebook de Ruth) ; rouge vif = au moins
2 capteurs d'accord. Données : data/interim/stat_par_passage.parquet et stat_synthese_troncons.parquet (réelles).
Pourquoi des points et pas la carte de chaleur : Melvyn l'a jugée trop technique.
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

import composants as c
import theme as t

FICHIER = "pages/p2_zones_sollicitees.py"
INTERIM = Path(__file__).resolve().parents[2] / "data" / "interim"
VOIE = "vers l'est"
TRONCON_M = 20            # taille d'un tronçon (m), imposée par le sujet
HAUTEUR = 240             # hauteur du graphique de points (px)
SEUIL_FORT = 1.77         # seuil « passage fort » du notebook de Ruth (95e centile)
# Couleurs de la maquette validée (le rouge de la maquette, pas l'orange du thème de l'app)
ROUGE, ROUGE_PALE, ROUGE_BANDE, GRIS_POINT, GRIS_VOIE = "#C62828", "#E5AEAF", "#EFDDDE", "#C3CBD5", "#D5DAE0"


@st.cache_data(show_spinner=False)
def calculer() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Points à tracer (un par capteur et par tronçon) et synthèse des tronçons, pour la voie vers l'est.

    Même calcul que la maquette : part des passages forts par capteur et par tronçon, point « fort » si cette part
    atteint 0,5, « d'accord » si au moins 2 capteurs sont forts sur le même tronçon."""
    par_passage = pd.read_parquet(INTERIM / "stat_par_passage.parquet")
    synthese = pd.read_parquet(INTERIM / "stat_synthese_troncons.parquet")
    p = par_passage[par_passage["voie"] == VOIE]
    p = p.assign(fort=p["v_rms_rel"] > SEUIL_FORT)
    part = p.groupby(["capteur", "troncon"])["fort"].mean().rename("part").reset_index()
    part["fort"] = part["part"] >= 0.5
    nb = part.groupby("troncon")["fort"].transform("sum")                       # capteurs forts sur ce tronçon
    part["categorie"] = "normal"
    part.loc[part["fort"], "categorie"] = "un seul capteur"
    part.loc[part["fort"] & (nb >= 2), "categorie"] = "au moins 2 capteurs"
    part["pk"] = part["troncon"] * TRONCON_M + TRONCON_M // 2
    part["capteur"] = part["capteur"].str.replace("M1-", "", regex=False)
    return part, synthese[synthese["voie"] == VOIE]


def graphique(points: pd.DataFrame) -> alt.LayerChart:
    """3 lignes de points le long de la voie, comme la maquette ; la zone PK 5 400 à 5 460 est surlignée."""
    ordre = ["normal", "un seul capteur", "au moins 2 capteurs"]
    x = alt.X("pk:Q", scale=alt.Scale(domain=[0, 5500]), axis=None)
    y = alt.Y("capteur:N", title=None, axis=alt.Axis(labelFont=t.POLICE_MESURE, labelFontSize=14, domain=False,
                                                    ticks=False, labelPadding=14), scale=alt.Scale(paddingInner=0.9))
    bande = alt.Chart(pd.DataFrame({"a": [5400], "b": [5470]})).mark_rect(color=ROUGE_BANDE).encode(
        x=alt.X("a:Q", scale=alt.Scale(domain=[0, 5500]), axis=None), x2="b:Q",
        y=alt.value(0), y2=alt.value(HAUTEUR))      # hauteur fixe : sans elle, la bande fait planter les autres couches
    voies = alt.Chart(pd.DataFrame({"capteur": sorted(points["capteur"].unique()), "a": 0, "b": 5500})).mark_rule(
        color=GRIS_VOIE, strokeWidth=5).encode(x=alt.X("a:Q", scale=alt.Scale(domain=[0, 5500]), axis=None),
                                               x2="b:Q", y=y)
    # Les points « normal » ne sont pas dessinés (comme la maquette) : la voie grise suffit, et des centaines de petits
    # points cerclés de blanc cachaient la voie et déformaient les gros points.
    pts = alt.Chart(points[points["categorie"] != "normal"]).mark_circle(opacity=1, stroke="white", strokeWidth=2).encode(
        x=x, y=y,
        size=alt.Size("categorie:N", scale=alt.Scale(domain=ordre, range=[25, 190, 420]), legend=None),
        color=alt.Color("categorie:N", scale=alt.Scale(domain=ordre, range=[GRIS_POINT, ROUGE_PALE, ROUGE]),
                        legend=None),
        tooltip=[alt.Tooltip("capteur:N", title="capteur"), alt.Tooltip("pk:Q", title="position (m)"),
                 alt.Tooltip("categorie:N", title="lecture")])
    return (bande + voies + pts).properties(height=HAUTEUR).configure_view(strokeWidth=0).configure(
        background="transparent")


points, synthese = calculer()
c.entete(FICHIER, "Méthode statistique · 2/5",
         f"À 5,4 km du terminus ouest, les {c.plaque('3 capteurs sur 3', t.STAT)} voient la voie vibrer trop",
         "Voie vers l'est · une ligne = un capteur · un point = un tronçon où il voit le train vibrer trop "
         "(1 passage sur 2) ; rouge vif = au moins 2 capteurs d'accord.")

gauche, droite = st.columns([2.2, 1], gap="medium")
with gauche:
    st.altair_chart(graphique(points), width="stretch")
    mono = f"font-family:'{t.POLICE_MESURE}',monospace;font-size:12px"
    st.markdown(f"""<div style="{mono};display:flex;justify-content:space-between;color:{t.TEXTE_2}">
<span>pâle = un seul capteur : le capteur</span><span style="color:{ROUGE}">les 3 capteurs : la voie</span></div>
<div style="position:relative;height:6px;background:{t.ENCRE};border-radius:3px;margin:40px 10px 10px">
<span style="position:absolute;left:-10px;top:-7px;width:14px;height:14px;border:3px solid {t.ENCRE};background:#fff;border-radius:50%"></span>
<span style="position:absolute;right:-10px;top:-7px;width:14px;height:14px;border:3px solid {t.ENCRE};background:#fff;border-radius:50%"></span>
<span style="{mono};position:absolute;right:20px;top:-28px;color:{ROUGE}">PK 5 400 = à 5,4 km du terminus ouest</span></div>
<div style="display:flex;justify-content:space-between;font-weight:600;font-size:14px"><span>Terminus ouest</span><span>Terminus est</span></div>""",
                unsafe_allow_html=True)
    c.source("Chaque point : un tronçon de 20 m où un capteur voit la vibration relative dépasser 1,77 à au moins un "
             "passage sur deux (seuil du notebook de Ruth). Voie vers l'est.",
             points[["capteur", "pk", "categorie"]].rename(columns={"pk": "position (m)", "categorie": "lecture"}))
with droite:
    st.markdown('<div class="titre-bloc">Capteurs qui le voient fort</div>', unsafe_allow_html=True)
    # Classement de la maquette : PK 5 400 et 5 440 (critique), PK 1 200 (un seul capteur)
    lignes = []
    for pk, etiquette, coul, icone in [(5400, "critique", ROUGE, "cle"), (5440, "critique", ROUGE, "cle"),
                                       (1200, "un seul capteur, B1", "#DD8F8F", "oeil")]:
        n = int(synthese.loc[synthese["pk"] == pk, "capteurs_forts"].iloc[0])
        lignes.append(f'<div class="rang"><span class="rond" style="background:{coul}">{c.icone(icone)}</span>'
                      f'<span style="flex:1"><span class="lieu">PK {pk:,}'.replace(",", " ") +
                      f', {etiquette}</span><span style="display:flex;align-items:center;gap:10px;margin-top:6px">'
                      f'<span class="jauge"><span style="display:block;height:100%;width:{n / 3 * 100:.0f}%;'
                      f'background:{coul}"></span></span><span class="compte">{n} / 3</span></span></span></div>')
    st.markdown(f'<div class="classement">{"".join(lignes)}</div>', unsafe_allow_html=True)
    c.a_retenir("3 capteurs : la voie, à inspecter. Un seul : le capteur.")
c.note_bas(essai=False)
