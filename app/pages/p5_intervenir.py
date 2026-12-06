# -*- coding: utf-8 -*-
"""
p5_intervenir.py : « Où agir », la page de décision (maquette validée : maquette_p5_ou_agir).

Contenu :
  - grand titre-réponse « Envoyer une équipe en priorité [PK 5 380 à 5 460] » ;
  - à gauche, la vue 3D de la ligne (vues_3d.ligne, qui tourne à la souris et se bascule en 2D) ;
  - à droite, le panneau des 4 priorités d'intervention (diapo 29 de Ruth) ;
  - dessous, la rame sur la zone (vues_3d.rame), conservée mais repliée (elle n'est pas sur la maquette).

Choix de Melvyn (2026-12-06) : la vue 3D n'est PAS recalculée (version stable avant tout). Ses couleurs viennent de
l'essai à un seul boîtier (B2-TM1) : une note sous la vue le dit. Les zones Z1 à Z3 ne sont plus dessinées sur
la ligne (elles ne viennent pas du jeu de données du jury) ; la rame explique d'où vient son « Z1 ».
La page n'utilise plus la table d'essai des tronçons : le titre et le panneau sont écrits à partir des résultats finaux.
"""
import html

import streamlit as st

import composants as c
import theme as t
import vues_3d

FICHIER = "pages/p5_intervenir.py"

# Couleurs d'état propres au panneau (maquette) : « à vérifier » ambre, « écarté » gris, distincts du rouge critique
ROUGE, AMBRE, GRIS = "#C62828", "#D98A00", "#8A96A8"      # rouge critique de la maquette (pas l'orange du thème)

# Priorités d'intervention : (couleur, icône, étiquette, lieu, explication). Textes copiés de la maquette (diapo 29).
# Les lieux sont toujours légendés par la phrase du sous-titre (« à 5,4 km du terminus ouest »).
PRIORITES = [
    (ROUGE, "cle", "Priorité 1", "PK 5 380 à 5 460 · deux voies", "les 3 capteurs, chocs jusqu'à 2,95 g"),
    (ROUGE, "cle", "Priorité 2", "PK 5 180", "IA vers l'ouest + statistique vers l'est (à confirmer)"),
    (AMBRE, "oeil", "À vérifier", "PK 160 est · PK 1 080 ouest", "IA seule, capteurs B2"),
    (GRIS, "attention", "Écartés", "PK 1 200 est · PK 700 ouest", "B1 seul : effet du capteur"),
]

c.entete(FICHIER, "Où agir · 5/5",
         f"Envoyer une équipe en priorité {c.plaque('PK 5 380 à 5 460', ROUGE)}",
         "À 5,4 km du terminus ouest, sur les deux voies. Tournez autour de la ligne pour voir où le moteur vibre, "
         "puis autour de la rame pour décider s'il faut agir.")

# Une carte par priorité : barre de couleur à gauche, pastille d'icône, étiquette en police de mesure, lieu, explication
cartes = "".join(f"""<div style="position:relative;background:{t.CARTE};border-radius:8px;padding:12px 14px 12px 22px;margin-bottom:10px;display:flex;gap:12px;align-items:center">
<span style="position:absolute;left:0;top:0;bottom:0;width:6px;background:{coul};border-radius:8px 0 0 8px"></span>
<span style="flex:none;width:34px;height:34px;border-radius:50%;background:{coul};display:flex;align-items:center;justify-content:center;color:#fff;font-size:15px">{c.icone(ico)}</span>
<span><span style="font-family:'{t.POLICE_MESURE}',monospace;font-size:12px;color:{coul}">{html.escape(etiq)}</span><br>
<b style="font-size:15px">{html.escape(lieu)}</b><br>
<small style="color:{t.TEXTE_2};font-size:13px">{html.escape(expl)}</small></span></div>"""
                 for coul, ico, etiq, lieu, expl in PRIORITES)

vue, panneau = st.columns([2.6, 1], gap="medium")
with vue:
    vues_3d.ligne(allege=True)      # maquette : seulement le bloc bleu et sa légende, sans en-tête ni notes
with panneau:
    st.markdown(f"<div style=\"font-family:'{t.POLICE_TITRE}',sans-serif;font-weight:600;font-size:20px;"
                f"margin-bottom:10px\">Priorités d'intervention</div>{cartes}", unsafe_allow_html=True)

# Note d'honnêteté : la vue 3D vient d'un seul boîtier, les priorités des 3 capteurs et de l'IA
st.markdown(f'<div style="font-family:\'{t.POLICE_MESURE}\',monospace;font-size:12px;color:{t.TEXTE_2};margin:6px 0 14px">'
            "Les couleurs de la 3D viennent d'un seul boîtier (B2-TM1), sans zones nommées : elles ne sont qu'indicatives. "
            "Les priorités viennent des 3 capteurs et de l'IA (diapo 29 de Ruth, notebook IA de Maroua). "
            "Les lieux de la priorité 2 et de « À vérifier » sont à confirmer entre les deux sources.</div>",
            unsafe_allow_html=True)

# La rame n'est pas sur la maquette validée : elle reste disponible, repliée, pour ne pas surcharger la page
with st.expander("Voir la rame sur la zone la plus forte (analyse à un seul boîtier)"):
    vues_3d.rame()
c.note_bas(essai=False)
