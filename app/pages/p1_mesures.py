# -*- coding: utf-8 -*-
"""
p1_mesures.py : « Les données », l'histoire de l'exploration (maquette validée : maquette_p1_histoire_exploration).

Contenu : grand titre-réponse, 3 tuiles + la légende du PK, puis 5 arrêts « ce que nous avons découvert →
ce que nous avons décidé », et « À retenir ». Chiffres : présentation de Ruth (diapos 3 à 14), aucun nouveau calcul.
Longueur : la ligne commerciale va du PK 22 au PK 5 495 (notebook IA) ; les 549 tronçons couvrent les 2 voies.
"""
import html

import streamlit as st

import composants as c
import theme as t

FICHIER = "pages/p1_mesures.py"

# Les 5 arrêts de l'histoire : (chiffre clé, découverte, détail, décision). Chiffres de Ruth, diapos 6 à 14.
ETAPES = [
    ("17 + 340", "Le temps recule et se répète", "17 retours en arrière, 61 trous", "Heure recalculée ; trous jamais inventés"),
    ("320 km/h", "Des vitesses GPS impossibles", "impossible pour un métro", "Au-delà de 120 km/h : supprimée"),
    ("1,4 g", "Le capteur mesure la gravité", "gravité + décalage du capteur", "Filtre passe-haut à 2 Hz"),
    ("× 2", "La vitesse fait vibrer", "à 80 km/h, 2 fois plus qu'à 40 km/h", "Passage comparé à l'attendu pour sa vitesse"),
    ("− 9 %", "La position du capteur compte", "B1-TM2 mesure 9 % de moins", "Chaque capteur ramené au même niveau"),
]

c.entete(FICHIER, "Les données · l'exploration · 1/5",
         f"L'exploration a révélé {c.plaque('5 pièges')} ; chacun a fixé une règle",
         "Avant de chercher les défauts, il a fallu comprendre et réparer les mesures. "
         "Voici ce que nous avons découvert, et ce que nous en avons fait.")

# Le décor : 3 tuiles + la légende du PK (sans elle, « PK 5 400 » ne dit rien au jury)
# Choix de Melvyn (2026-12-06, option A) : les 3 tuiles puis la carte « Lire un PK » chacune sur toute la largeur,
# au lieu de 4 blocs côte à côte : sur une fenêtre étroite ou zoomée, le texte des tuiles se tassait.
c.tuiles([("moteur", "3 capteurs", "même train,<br>même soirée", t.STAT),
          ("metro", "8 trajets", "4 vers l'est,<br>4 vers l'ouest", t.STAT),
          ("regle", "549", "tronçons de 20 m<br>(2 voies de 5,5 km)", t.STAT)], colonnes=3)
st.markdown(f"""<div style="background:{t.CARTE};border-radius:10px;padding:14px 18px;margin-top:14px">
<b style="font-size:15px">Lire un PK</b>
<div style="position:relative;height:30px;margin:10px 6px 0">
  <div style="position:absolute;top:13px;left:0;right:0;height:4px;background:{t.ENCRE};border-radius:2px"></div>
  <div style="position:absolute;top:8px;left:-6px;width:10px;height:10px;border:2px solid {t.ENCRE};background:#fff;border-radius:50%"></div>
  <div style="position:absolute;top:8px;right:-6px;width:10px;height:10px;border:2px solid {t.ENCRE};background:#fff;border-radius:50%"></div>
  <div style="position:absolute;top:8px;left:98%;width:12px;height:12px;background:#EB6834;border-radius:50%;transform:translateX(-100%)"></div>
</div>
<div style="display:flex;justify-content:space-between;font-family:'{t.POLICE_MESURE}',monospace;font-size:11px;color:{t.TEXTE_2}">
<span>PK 0 · terminus ouest</span><span>PK 5 500 · terminus est</span></div>
<div style="font-family:'{t.POLICE_MESURE}',monospace;font-size:11px;color:#EB6834;text-align:right;margin-top:4px">
PK 5 400 = à 5,4 km du terminus ouest</div></div>""", unsafe_allow_html=True)

# Les 5 arrêts « découvert → décidé », reliés par une ligne (la métaphore du plan de ligne)
lignes = "".join(f"""<div style="display:grid;grid-template-columns:44px 1fr 28px 0.85fr;align-items:center;gap:0;margin:8px 0">
<span style="width:30px;height:30px;border:3px solid {t.STAT};border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-weight:600;color:{t.STAT_TEXTE};z-index:1">{k + 1}</span>
<div style="background:{t.CARTE};border-radius:8px;padding:10px 16px;display:grid;grid-template-columns:150px 1fr;align-items:center">
<span style="font-family:'{t.POLICE_TITRE}',sans-serif;font-size:22px;font-weight:700;color:{t.CRITIQUE}">{html.escape(ch)}</span>
<span><b style="font-size:15px">{html.escape(tit)}</b><br><small style="color:{t.TEXTE_2};font-size:13px">{html.escape(det)}</small></span></div>
<span style="color:{t.STAT};text-align:center;font-size:18px">→</span>
<div style="background:{t.STAT_FOND};border-radius:8px;padding:16px;font-size:14px">{html.escape(dec)}</div></div>"""
                 for k, (ch, tit, det, dec) in enumerate(ETAPES))
st.markdown(f"""<div style="display:grid;grid-template-columns:44px 1fr 28px 0.85fr;margin-top:18px">
<span></span><span style="background:{t.ENCRE};color:#fff;border-radius:16px;padding:5px 16px;width:fit-content;font-weight:600;font-size:14px">Ce que nous avons découvert</span>
<span></span><span style="background:{t.STAT};color:#fff;border-radius:16px;padding:5px 16px;width:fit-content;font-weight:600;font-size:14px">Ce que nous avons décidé</span></div>
<div style="position:relative"><div style="position:absolute;left:14px;top:20px;bottom:20px;width:4px;background:{t.STAT}"></div>{lignes}</div>""",
            unsafe_allow_html=True)

c.a_retenir("Défaut de voie = anormal pour sa vitesse, répété, vu par plusieurs capteurs : "
            "c'est le cas du PK 5 400 (à 5,4 km du terminus ouest).")
c.note_bas("Source : exploration de l'équipe (présentation de Ruth, diapos 3 à 14).", essai=False)
