# -*- coding: utf-8 -*-
"""
p2_zones_sollicitees.py : « Les zones les plus sollicitées » (méthode statistique, Ruth).
Maquette : maquettes/apercus/maquette_page_statistique.png (registre §5, lignes S1 à S8).

Contenu, dans l'ordre de la maquette :
  - titre-réponse avec le nombre de tronçons en plaque ; description avec le seuil en clair (S7) ;
  - carte de chaleur passages × tronçons en turquoise, colonnes signalées encadrées, plan de ligne dessous (S1, S2,
    S4), avec informations au survol (S8, exigé par le sujet) ;
  - « Passages au-dessus du seuil » : une ligne par sorte (le tronçon le plus fort de chacune), avec sa sorte en mot et en icône (S5) et « k sur n »
    (décision C7) ;
  - « À retenir » avec une action (S6).
Le « k sur n » d'un tronçon = r_j × nombre de passages mesurés sur ce tronçon (table des tronçons).
"""
import pandas as pd
import streamlit as st

import composants as c
import graphiques
import ligne
import theme as t

FICHIER = "pages/p2_zones_sollicitees.py"

lots = c.resultats()
stat, tt = lots["resultats_stat"].table, lots["table_troncons"].table
profil = ligne.profil(tt, stat)
n = int(stat["seuil_depasse"].sum())
c.entete(FICHIER, "Méthode statistique · 2/5",
         f"Sur {c.plaque(f'{n} tronçons')} de 20 m, la vibration dépasse le seuil de façon répétée",
         f"Une ligne par passage, une case par tronçon de 20 m. Case foncée = forte vibration ; cadre orange = "
         f"tronçon au-dessus du seuil ({ligne.SEUIL_CRITIQUE * 100:.0f} % de la normale à la même vitesse).")

gauche, droite = st.columns([2.2, 1], gap="medium")
with gauche:
    st.altair_chart(graphiques.carte_de_chaleur(tt, profil), width="content")   # largeur fixée dans le graphique
    c.source("Chaque case : vibration V_rms d'un passage sur un tronçon de 20 m (table des tronçons). Gris clair : "
             "le passage n'a pas couvert cet endroit. Cadre : tronçon au-dessus du seuil selon la méthode "
             "statistique (fichier de Ruth).",
             tt[["passage", "sens", "pk_debut_m", "vitesse_moy", "v_rms"]].rename(
                 columns={"pk_debut_m": "début (m)", "vitesse_moy": "vitesse (km/h)", "v_rms": "vibration (g)"}))
with droite:
    st.markdown('<div class="titre-bloc">Passages au-dessus du seuil</div>', unsafe_allow_html=True)
    lignes = []
    # Maquette (S5) : une ligne par SORTE, le tronçon le plus fort de chacune (défaut installé, se dégrade,
    # événement isolé) ; une sorte absente des résultats n'a pas de ligne
    choix = [profil[profil["type"] == s].sort_values("r_j", ascending=False).head(1) for s in ligne.SORTES]
    for _, r in pd.concat(choix).iterrows():
        sorte = ligne.SORTES.get(r["type"], ligne.SORTES["récurrent"])
        k = int(round(r["r_j"] * r["passages"]))
        lignes.append(f'<div class="rang"><span class="rond" style="background:{sorte["couleur"]}">'
                      f'{c.icone(sorte["icone"])}</span><span style="flex:1"><span class="lieu">'
                      f'{ligne.km(r["pk_debut_m"])}, {sorte["libelle"]}</span>'
                      f'<span style="display:flex;align-items:center;gap:10px;margin-top:6px">'
                      f'<span class="jauge"><span style="display:block;height:100%;width:{r["r_j"] * 100:.0f}%;'
                      f'background:{sorte["couleur"]}"></span></span>'
                      f'<span class="compte">{k} sur {int(r["passages"])}</span></span></span></div>')
    st.markdown(f'<div class="classement">{"".join(lignes)}</div>', unsafe_allow_html=True)
    premier = profil[profil["seuil_depasse"]].sort_values("rang").iloc[0]
    k1 = int(round(premier["r_j"] * premier["passages"]))
    c.a_retenir(f"Le {ligne.km(premier['pk_debut_m'])} dépasse le seuil à {k1} passages sur "
                f"{int(premier['passages'])} : inspection prioritaire.")
c.note_bas()
