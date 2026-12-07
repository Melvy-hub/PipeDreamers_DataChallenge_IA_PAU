# -*- coding: utf-8 -*-
"""
p3_jumeau_numerique.py : « Jumeau numérique » (méthode IA, Maroua), copie de la maquette validée
(maquettes/maquette_p3_jumeau_numerique.py).

Contenu : titre « Sur 10 méthodes testées, [la combinaison] arrive en tête », 3 tuiles et la carte « Lire un PK »,
un nuage de points (une méthode par point : précision en x, note sur 100 en y), la carte « Notre choix » et « À retenir ».
Chiffres : tableau « Classement final » de notebook_methode_IA/README.md (banc d'essai de 10 méthodes), recopiés à la main
car le README est un texte et non un fichier de données. Aucun calcul nouveau.
Pourquoi des points et pas des barres : retour de Melvyn (plus lisible, moins touffu).
"""
import altair as alt
import pandas as pd
import streamlit as st

import composants as c
import theme as t

FICHIER = "pages/p3_jumeau_numerique.py"
VIOLET, GRIS = "#6A4BC4", "#AEB8C6"      # violet = l'IA retenue ; gris = méthodes testées (couleurs de la maquette)

# Le banc d'essai : (rang, méthode, note sur 100, précision moyenne, marge ±). Source : README de Maroua, « Classement final ».
METHODES = [
    (1, "Combinaison jumeaux + autoencodeur", 84, 0.89, 0.03), (2, "Jumeaux quantiles", 77, 0.81, 0.05),
    (3, "Jumeaux V_rms + a_peak", 77, 0.83, 0.04), (4, "Ensemble de 3 spécialistes", 73, 0.86, 0.01),
    (5, "Isolation Forest sur écarts", 66, 0.86, 0.01), (6, "Jumeau a_peak seul", 58, 0.61, 0.03),
    (7, "Jumeau V_rms seul", 57, 0.62, 0.03), (8, "Isolation Forest brute", 37, 0.69, 0.04),
    (9, "Méthode statistique", 34, 0.52, 0.04), (10, "Autoencodeur seul", 19, 0.35, 0.04)]


def nuage() -> alt.LayerChart:
    """Un point par méthode ; la retenue est en violet et entourée d'un anneau, la statistique en turquoise ;
    seuls 3 points portent une étiquette (la retenue, la statistique, l'autoencodeur seul).

    Chaque couche reçoit la MÊME échelle (bornes fixes) : sinon Vega-Lite fait l'union des échelles et étire les axes."""
    d = pd.DataFrame(METHODES, columns=["rang", "methode", "note", "precision", "marge"])
    d["groupe"] = d["rang"].map(lambda r: "retenue" if r == 1 else ("statistique" if r == 9 else "autre"))
    d["gauche"], d["droite"] = d["precision"] - d["marge"], d["precision"] + d["marge"]
    ech_x, ech_y = alt.Scale(domain=[0.28, 0.96]), alt.Scale(domain=[10, 95])
    axe = dict(labelFont=t.POLICE_MESURE, titleFont=t.POLICE_MESURE, titleFontWeight=400, gridColor="#E3E7EC")
    titre_x = ["trouve les défauts simulés", "sans fausse alerte (précision sur 1)"]   # 2 lignes : tient sur téléphone
    axe_x = alt.Axis(grid=True, **axe)
    x = alt.X("precision:Q", title=titre_x, scale=ech_x, axis=axe_x)
    y = alt.Y("note:Q", title="note globale / 100", scale=ech_y, axis=alt.Axis(**axe))
    # Couches annexes : EXACTEMENT les mêmes axes que les points (un axe masqué sur une couche le masquerait partout)
    x_nu, y_nu = x, y
    couleur = alt.Color("groupe:N", scale=alt.Scale(domain=["retenue", "statistique", "autre"],
                                                    range=[VIOLET, t.STAT, GRIS]), legend=None)
    marges = alt.Chart(d).mark_rule(opacity=0.6).encode(
        x=alt.X("gauche:Q", title=titre_x, scale=ech_x, axis=axe_x), x2="droite:Q", y=y_nu, color=couleur)
    points = alt.Chart(d).mark_circle(opacity=1, stroke="white", strokeWidth=1.5).encode(
        x=x, y=y, color=couleur, size=alt.Size("groupe:N", scale=alt.Scale(domain=["retenue", "statistique", "autre"],
                                                                         range=[260, 130, 130]), legend=None),
        tooltip=[alt.Tooltip("methode:N", title="méthode"), alt.Tooltip("note:Q", title="note / 100"),
                 alt.Tooltip("precision:Q", title="précision")])
    anneau = alt.Chart(d[d["rang"] == 1]).mark_point(shape="circle", size=900, filled=False, color=VIOLET,
                                                      strokeWidth=1.5).encode(x=x_nu, y=y_nu)
    etiquettes = alt.Chart(d[d["rang"].isin([9, 10])]).mark_text(align="left", dx=14, dy=-2, fontSize=14,
                                                                 font=t.POLICE_TEXTE, fontWeight=600).encode(
        x=x_nu, y=y_nu, text="methode:N", color=couleur)
    # L'étiquette de la combinaison est à gauche de son point (à droite elle sortirait du graphique)
    etiquette_choix = alt.Chart(d[d["rang"] == 1]).mark_text(align="right", dx=-20, dy=-24, fontSize=14,
                                                              font=t.POLICE_TEXTE, fontWeight=600, color=VIOLET).encode(
        x=x_nu, y=y_nu, text=alt.value(["retenue : Combinaison", "jumeaux + autoencodeur"]))   # 2 lignes, idem
    return (marges + points + anneau + etiquettes + etiquette_choix).properties(height=330).configure_view(
        strokeWidth=0).configure(background="transparent")


c.entete(FICHIER, "Jumeau numérique · 3/5",
         f"Sur 10 méthodes testées, {c.plaque('la combinaison', VIOLET)} arrive en tête",
         "Deux jumeaux numériques prédisent la vibration normale, un autoencodeur sa forme ; "
         "chaque modèle seul a un angle mort.")

# Décor : 3 tuiles puis la légende du PK (même disposition que la page 1)
c.tuiles([("moteur", "3 modèles", "combinés en un<br>score d'anomalie", t.STAT),
          ("metro", "× 2", "mieux que la vitesse<br>seule (voie jamais vue)", t.STAT),
          ("regle", "84 / 100", "note de la méthode<br>retenue", t.STAT)], colonnes=3)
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

gauche, droite = st.columns([2.4, 1], gap="medium")
with gauche:
    st.markdown('<div class="titre-bloc" style="margin-top:14px">10 méthodes testées sur les mêmes données</div>',
                unsafe_allow_html=True)
    st.altair_chart(nuage(), width="stretch")
    c.source("Banc d'essai de la méthode IA : chaque méthode est notée sur 100 (précision moyenne 40 %, rappel 20 %, "
             "stabilité 15 %, indépendance à la vitesse 15 %, répétabilité entre bogies 10 %). Le trait horizontal "
             "est la marge à 95 %. Source : README de Maroua (notebook_methode_IA).",
             pd.DataFrame(METHODES, columns=["rang", "méthode", "note / 100", "précision moyenne", "marge ±"]))
with droite:
    # Carte « Notre choix » : la note et les 3 modèles qui composent la combinaison
    modeles = "".join(f'<div style="display:flex;gap:10px;align-items:center;margin-top:12px">'
                      f'<span style="width:10px;height:10px;border-radius:50%;background:{VIOLET};flex:none"></span>'
                      f'<span><b style="font-size:14px">{nom}</b><br><small style="color:{t.TEXTE_2}">voit {voit}</small>'
                      f'</span></div>' for nom, voit in [("jumeau V_rms", "la vibration moyenne"),
                                                         ("jumeau a_peak", "les chocs"),
                                                         ("autoencodeur", "la forme du spectre")])
    st.markdown(f"""<div style="background:{t.CARTE};border-radius:10px;padding:18px 20px;margin-top:14px">
<div style="color:{VIOLET};font-weight:600">Notre choix</div>
<div style="font-family:'{t.POLICE_TITRE}',sans-serif;font-weight:700;font-size:30px;margin-top:6px">84 / 100</div>
<div style="color:{t.TEXTE_2};font-size:14px">1re sur 10 méthodes</div>{modeles}</div>""", unsafe_allow_html=True)
c.a_retenir("Combiner plutôt que choisir : chaque modèle couvre l'angle mort des autres. "
            "La combinaison confirme le PK 5 400 (à 5,4 km du terminus ouest).")
c.note_bas(essai=False)
