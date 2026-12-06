# -*- coding: utf-8 -*-
"""
vues_3d.py : les deux vues 3D validées par Melvyn, placées dans les pages (composant Three.js).

  ligne()  : maquettes/apercus/maquette_ligne_3d_troncons.png, en entier : surtitre, titre « Carte des vibrations »,
             ligne de chiffres, bascule 3D / 2D, bloc bleu de plan qui tourne à la souris, légende à 3 niveaux, notes.
  rame()   : maquettes/apercus/maquette_metro_z1_3d.png, en entier : titre-chiffre, bloc 3D (rame, rails, murs de
             vibration qui circule dans les rails, légende et schéma 2D en coin), 2 tuiles, spectre, coupe, composition du train, « Faut-il agir sur Z1 ? », notes.

Pourquoi un iframe (st.components.v1.html) : Three.js dessine dans un canvas et écoute la souris ; Streamlit ne sait
pas le faire lui-même. La bibliothèque est servie en local (app/static/js, licence MIT) : rien ne part en ligne.
Les chiffres viennent de app/static/vues_3d/vues_3d.json (preparation/preparer_vues_3d.py, fonctions des maquettes).
Deux mentions de la maquette sont retirées : le mot « MAQUETTE » et les renvois « (Q2) » aux questions du jury
(registre G1 : l'app ne pose pas de questions) ; « à confirmer » les remplace.
"""
import html
import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import composants
import theme as t

ICI = Path(__file__).resolve().parent
DONNEES = ICI / "static" / "vues_3d" / "vues_3d.json"
PLAN_FOND = "#0D3A66"
VERT = "#2E9E6B"             # « oui » des étapes de décision (maquette)


def fr(x: float, d: int = 2) -> str:
    """Virgule française, comme les maquettes : 1.906 → « 1,91 »."""
    return f"{x:.{d}f}".replace(".", ",")


@st.cache_data(show_spinner=False)
def charger() -> dict | None:
    """Chiffres des vues 3D ; None si le fichier n'a pas encore été préparé (la page le dit, sans planter)."""
    return json.loads(DONNEES.read_text(encoding="utf-8")) if DONNEES.exists() else None


def _entete_html() -> str:
    """Polices locales, import de Three.js (carte d'import) et styles communs des étiquettes posées sur la 3D."""
    polices = "".join(f"@font-face {{ font-family: '{f}'; src: url('/app/static/polices/{fichier}'); font-weight: {g}; }}"
                      for f, fichier, g in t.POLICES)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<script type="importmap">{{"imports": {{"three": "/app/static/js/three.module.min.js",
  "three/addons/OrbitControls.js": "/app/static/js/OrbitControls.js"}}}}</script>
<style>{polices}
body {{ margin: 0; background: {t.FOND}; font-family: '{t.POLICE_TEXTE}', sans-serif; color: {t.ENCRE}; }}
.bloc {{ position: relative; background: {PLAN_FOND}; overflow: hidden; }}
.bloc canvas {{ display: block; cursor: grab; }}
.calque {{ position: absolute; inset: 0; pointer-events: none; z-index: 1; }}
.etiq {{ position: absolute; transform: translate(-50%, -50%); white-space: nowrap; font-family: '{t.POLICE_MESURE}',
  monospace; font-size: 12px; color: #EEF3FA; text-align: center; line-height: 1.35; }}
.etiq.km {{ color: #9DB8D9; }}
.etiq.arret {{ font-weight: 600; }}
.etiq.zone {{ background: {t.CRITIQUE}; color: #FFFFFF; padding: 5px 10px; border-radius: 4px; font-size: 13px; }}
.etiq.portion {{ color: #9DB8D9; }} .etiq.portion.chaud {{ color: {t.CRITIQUE}; }}
.etiq.fichier {{ font-size: 12px; }} .etiq.voiture {{ color: #9DB8D9; font-size: 11px; }}
.etiq.axe {{ color: #FFD08A; }}
.etiq.info {{ background: #FFFFFF; color: {t.ENCRE}; padding: 6px 10px; border-radius: 4px; font-size: 12px;
  transform: translate(-50%, -110%); box-shadow: 0 2px 8px rgba(0,0,0,.25); }}
.etiq.info span {{ color: {t.TEXTE_2}; }}
.aide {{ text-shadow: 0 0 4px #0B2F55, 0 0 2px #0B2F55; position: absolute; font-family: '{t.POLICE_MESURE}', monospace; font-size: 12px; color: #9DB8D9; }}
</style></head><body>"""


# ------------------------------------------------------------------ vue 1 : la ligne
def ligne(hauteur: int = 470, allege: bool = False) -> None:
    """Maquette maquette_ligne_3d_troncons, qui tourne à la souris.

    allege=True : seulement le bloc bleu et sa légende sur une ligne (page « Où agir », maquette validée) ;
    allege=False : version complète avec en-tête, légende détaillée et notes (comportement d'origine).
    """
    d = charger()
    if d is None:
        st.info("Vue 3D : lancer d'abord app/preparation/preparer_vues_3d.py.")
        return
    # Choix de Melvyn (2026-12-06) : les zones Z1 à Z3 ne viennent pas du jeu de données du jury, on ne les dessine
    # plus sur la ligne. On passe à la vue une copie SANS « critiques » : le fichier et le JavaScript restent intacts.
    lg = {**d["ligne"], "critiques": []}
    seuil = lg["seuil_critique"]
    n_crit = sum(1 for e in lg["portions"]["exces"] if e >= seuil)      # portions de 20 m au-dessus du seuil critique
    n_surv, n_port = len(lg["surveiller"]), len(lg["portions"]["x"])
    # Légende des 3 couleurs : la même dans les deux versions (sans elle, les couleurs ne disent rien)
    legende = (f'<div class="legende"><span><i style="background:#C9D6E6"></i>Voie · vibration normale</span>'
               f'<span><i style="background:{t.SURVEILLANCE}"></i>À surveiller · 130 à 145 % de la normale</span>'
               f'<span><i style="background:{t.CRITIQUE}"></i>Critique · plus de 145 % de la normale</span></div>')
    if allege:      # page « Où agir » : ni en-tête ni notes, la page porte déjà son titre et sa propre note
        entete, notes, supplement = "", "", 60
    else:
        entete = (f'<div class="haut"><div><div class="sur">OÙ ÇA VIBRE · LIGNE EN 3D</div><h2>Carte des vibrations</h2>'
                  f'<div class="chiffres">{n_crit} portions critiques · {n_surv} à surveiller · {n_port} portions de 20 m '
                  f'· boîtier B2-TM1</div></div></div>')
        notes = ('<div class="note">% = vibration du moteur comparée à la normale À LA MÊME VITESSE (100 % = normal). '
                 'Dans un tronçon critique, la hauteur de la gaine et l\'ondulation des filaments suivent ce pourcentage.</div>'
                 '<div class="note gris">Vraies valeurs d\'un seul boîtier (B2-TM1, une soirée). Nord-sud exagéré ×2,5, voie, '
                 'rame et tronçons hors échelle pour être visibles. Ondulations : forme illustrative, amplitude réelle. '
                 'Pointillés : voie non mesurée.</div>')
        supplement = 250
    page = _entete_html() + f"""
<style>
.haut {{ display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 8px; }}
.sur {{ font-family: '{t.POLICE_MESURE}', monospace; font-size: 13px; color: {t.TEXTE_2}; letter-spacing: .04em; }}
h2 {{ font-family: '{t.POLICE_TITRE}', sans-serif; font-size: 24px; margin: 6px 0 2px; }}
.chiffres {{ font-family: '{t.POLICE_MESURE}', monospace; font-size: 13px; color: {t.TEXTE_2}; }}
.legende {{ display: flex; gap: 40px; margin: 12px 0 6px; font-size: 14px; }}
.legende i {{ display: inline-block; width: 46px; height: 5px; margin-right: 10px; vertical-align: middle; }}
.note {{ font-size: 14px; margin: 4px 0; }} .note.gris {{ color: {t.TEXTE_2}; }}
</style>
{entete}
<div class="bloc" id="vue" style="height:{hauteur}px">
<div class="aide" style="left:16px;bottom:12px">Glisser pour pivoter · cliquer un tronçon pour voir comment il vibre</div></div>
{legende}{notes}
<script type="module">
import {{ vueLigne }} from "/app/static/js/vues_3d.js";
vueLigne(document.getElementById("vue"), {json.dumps(lg)}, {hauteur}, [...document.querySelectorAll(".bascule button")]);
</script></body></html>"""
    components.html(page, height=hauteur + supplement)


# ------------------------------------------------------------------ vue 2 : la rame sur la zone Z1
def _spectre(r: dict) -> alt.LayerChart:
    """« À quel rythme ça vibre ? » : énergie par fréquence, Z1 (orange) contre le reste de la ligne (bleu pâle)."""
    s = r["spectre"]
    d = pd.DataFrame({"f": s["f"], "tronçon Z1": s["zone"], "ailleurs, même vitesse": s["ailleurs"]}).melt(
        "f", var_name="où", value_name="énergie")
    bande = alt.Chart(pd.DataFrame({"a": [20], "b": [50]})).mark_rect(color=t.CRITIQUE_FOND).encode(x="a:Q", x2="b:Q")
    texte = alt.Chart(pd.DataFrame({"x": [35], "t": [f"20-50 Hz : ×{fr(s['rapport_bande'], 0)} d'énergie"]})).mark_text(
        dy=-8, font=t.POLICE_MESURE, fontSize=12, color=t.CRITIQUE_TEXTE, baseline="bottom").encode(
        x="x:Q", y=alt.value(0), text="t:N")
    lignes = alt.Chart(d).mark_line(strokeWidth=1.8).encode(
        x=alt.X("f:Q", title="fréquence (Hz)", scale=alt.Scale(domain=[0, 100]),
                axis=alt.Axis(labelFont=t.POLICE_MESURE, titleFont=t.POLICE_TEXTE, titleFontWeight=400, grid=False)),
        y=alt.Y("énergie:Q", title=None, scale=alt.Scale(type="log"), axis=None),
        color=alt.Color("où:N", scale=alt.Scale(domain=["ailleurs, même vitesse", "tronçon Z1"],
                                                range=[t.NORMAL, t.CRITIQUE]),
                        legend=alt.Legend(title=None, orient="bottom", labelFont=t.POLICE_TEXTE, labelFontSize=12)),
        tooltip=[alt.Tooltip("f:Q", format=".0f", title="Hz"), "où:N"])
    return (bande + lignes + texte).properties(height=190).configure_view(strokeWidth=0).configure(
        background="transparent")


def _coupe(r: dict) -> alt.Chart:
    """« Comment ça bouge ? » : trajectoire de l'accélération (axes x et y) sur 0,25 s autour du pic."""
    d = pd.DataFrame({"x": r["coupe"]["x"], "y": r["coupe"]["y"]}).reset_index()
    return alt.Chart(d).mark_line(color=t.CRITIQUE, strokeWidth=1.1).encode(
        x=alt.X("x:Q", axis=None), y=alt.Y("y:Q", axis=None), order="index:Q").properties(
        width=120, height=110).configure_view(strokeWidth=0).configure(background="transparent")


def _schema_2d(lg: dict, r: dict) -> str:
    """Petit schéma 2D de la ligne (coin du bloc, comme la référence) : la voie, les arrêts, Z1 en orange."""
    xs, ys = lg["trace"]["x"], lg["trace"]["y"]
    x0, x1, y0, y1 = min(xs), max(xs + lg["arrets"]["x"]), min(ys), max(ys)
    sx = lambda x: 8 + (x - x0) / (x1 - x0) * 184                       # 200 × 70 px
    sy = lambda y: 62 - (y - y0) / max(y1 - y0, 1e-9) * 50
    trace = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in zip(xs[::3], ys[::3]))
    arrets = "".join(f'<circle cx="{sx(x):.1f}" cy="{sy(y * lg["etire_y"]):.1f}" r="3.5" fill="#0B2F55" stroke="#EEF3FA"/>'
                     for x, y in zip(lg["arrets"]["x"], lg["arrets"]["y"]))
    z = next(c for c in lg["critiques"] if c["nom"] == "Z1")
    return (f'<svg width="200" height="70"><polyline points="{trace}" fill="none" stroke="#C9D6E6" stroke-width="2"/>'
            f'{arrets}<circle cx="{sx(z["x"]):.1f}" cy="{sy(z["y"] * lg["etire_y"]):.1f}" r="6" fill="{t.CRITIQUE}"/>'
            f'<text x="{sx(z["x"]):.1f}" y="{sy(z["y"] * lg["etire_y"]) - 9:.1f}" fill="#FFFFFF" font-size="11" '
            f'text-anchor="middle" font-family="{t.POLICE_MESURE}">Z1</text></svg>')


def rame(hauteur: int = 500) -> None:
    """Maquette maquette_metro_z1_3d, en entier : bloc 3D qui tourne à la souris, panneaux, composition, décision."""
    d = charger()
    if d is None:
        st.info("Vue 3D : lancer d'abord app/preparation/preparer_vues_3d.py.")
        return
    r = d["rame"]
    km = lambda m: fr(m / 1000, 2)
    st.markdown(f'<div id="rame" style="font-family:\'{t.POLICE_MESURE}\',monospace;font-size:14px;color:{t.TEXTE_2};'
                f'margin-top:26px">ZONE Z1 · LA RAME SUR LA ZONE</div>'
                f'<h2 class="titre-bloc-3d" style="padding:0;line-height:1.3;font-family:\'{t.POLICE_TITRE}\',sans-serif;font-weight:700;font-size:22px;margin:4px 0">'
                f'Au km {km(r["debut_m"])}, le moteur instrumenté vibre {fr(r["exces"], 1)} fois plus que la normale, '
                f'à {r["forts"]} passages sur {r["total"]}</h2>'
                f'<div style="font-size:14px;color:{t.TEXTE_2}">Comparé aux passages à la même vitesse et au même régime '
                f'(freinage, accélération, stable) · train 2 · boîtier B2-TM1</div>'
                f'<div style="font-size:14px;color:{t.TEXTE_2};margin-top:4px">Origine de « Z1 » : la zone la plus forte '
                f'de notre analyse préliminaire à un seul boîtier (B2-TM1, une soirée). Ce n’est pas un découpage '
                f'du jeu de données du jury. Elle chevauche en partie la priorité 1 (PK 5 380 à 5 460).</div>',
                unsafe_allow_html=True)
    # Bloc 3D à PLEINE LARGEUR (la donnée était trop petite dans une colonne), avec légende et schéma 2D en coin,
    # comme la référence de Melvyn (vidéo « Site Radio » du 2026-12-06)
    lg = d["ligne"]
    page = _entete_html() + f"""
<style>
.coin {{ position: absolute; background: rgba(9,40,72,.88); border: 1px solid #2A5A8A; border-radius: 6px;
  padding: 10px 12px; color: #EEF3FA; font-size: 13px; line-height: 1.6; z-index: 2; }}
.coin i {{ display: inline-block; width: 26px; height: 5px; margin-right: 8px; vertical-align: middle; }}
.coin b {{ font-family: '{t.POLICE_MESURE}', monospace; font-weight: 500; font-size: 12px; color: #9DB8D9;
  letter-spacing: .05em; display: block; margin-bottom: 4px; }}
.etiq.grande {{ font-size: 15px; padding: 7px 12px; }}
.etiq.moteur {{ color: #FFFFFF; font-size: 13px; font-weight: 600; }}
</style>
<div class="bloc" id="vue" style="height:{hauteur}px">
<div class="coin" style="left:14px;top:14px"><b>LÉGENDE</b>
<i style="background:#C9D6E6"></i>rail · vibration normale<br><i style="background:{t.SURVEILLANCE}"></i>à surveiller · 130 à 145 %<br>
<i style="background:{t.CRITIQUE}"></i>critique · plus de 145 %<br>
<span style="color:#FFD08A">● ● ●</span> la vibration circule : plus vite et plus dense là où elle dépasse la normale</div>
<div class="coin" style="left:14px;bottom:14px"><b>LA LIGNE EN 2D</b>{_schema_2d(lg, r)}</div>
<div class="aide" style="right:14px;bottom:10px">Glisser pour tourner autour de la rame · cliquer un moteur</div></div>
<script type="module">
import {{ vueRame }} from "/app/static/js/vues_3d.js";
vueRame(document.getElementById("vue"), {json.dumps(r)}, {hauteur});
</script></body></html>"""
    components.html(page, height=hauteur + 4)

    # Dessous, en grand : les 2 tuiles, le spectre, la coupe (même contenu que la maquette)
    tuiles, spectre, coupe = st.columns([0.9, 1.7, 1.1], gap="medium")
    with tuiles:
        st.markdown(f"""<div class="tuile-3d"><b>×{fr(r["exces"], 1)}</b>vibration du tronçon comparée à la normale,
même vitesse et même régime</div><div class="tuile-3d" style="margin-top:10px"><b>{r["forts"]} sur {r["total"]}</b>
passages au-dessus de {int(r["seuil_fort"] * 100)} % : le phénomène se répète</div>
<style>.tuile-3d {{ background:#FFFFFF; border:1px solid {t.GRILLE}; border-radius:6px; padding:12px 14px;
font-size:14px; line-height:1.35; }} .tuile-3d b {{ display:block; font-family:'{t.POLICE_TITRE}',sans-serif;
font-size:24px; color:{t.CRITIQUE_TEXTE}; margin-bottom:4px; }}</style>""", unsafe_allow_html=True)
    with spectre:
        v0, v1 = r["spectre"]["vitesses"]
        st.markdown(f'<div style="font-weight:600;font-size:16px">À quel rythme ça vibre ?</div>'
                    f'<div style="font-size:14px;color:{t.TEXTE_2}">énergie par fréquence · Z1 contre le reste de la '
                    f'ligne à {v0}-{v1} km/h</div>', unsafe_allow_html=True)
        st.altair_chart(_spectre(r), width="stretch")
        composants.source("Énergie par fréquence (méthode de Welch, 3 axes additionnés), moyenne des passages dans Z1, "
                          "comparée au reste de la ligne à vitesse comparable : boîtier B2-TM1, une soirée.",
                          pd.DataFrame({"fréquence (Hz)": r["spectre"]["f"], "Z1": r["spectre"]["zone"],
                                        "ailleurs": r["spectre"]["ailleurs"]}))
    with coupe:
        dom = max(r["rms"], key=r["rms"].get)
        st.markdown('<div style="font-weight:600;font-size:16px">Comment ça bouge ?</div>'
                    f'<div style="font-size:14px;color:{t.TEXTE_2}">coupe, 0,25 s au pic</div>', unsafe_allow_html=True)
        st.altair_chart(_coupe(r), width="content")
        st.markdown(f'<div style="font-size:14px">Surtout secoué sur l’axe {dom} (RMS {fr(r["rms"][dom])} g contre '
                    f'{fr(min(r["rms"].values()))} g sur l’axe le plus calme). Nom réel des axes à confirmer.</div>',
                    unsafe_allow_html=True)
        composants.source("Coupe : accélération sur les axes x et y pendant 0,25 s autour du pic d'un passage "
                          "représentatif (le passage médian parmi les passages forts).",
                          pd.DataFrame({"axe x (g)": r["coupe"]["x"], "axe y (g)": r["coupe"]["y"]}))
    _composition()
    _decision(r, km)
    st.markdown(f'<div style="font-size:14px;margin-top:14px">Rails : couleur de chaque portion de 20 m selon son excès '
                f'(gris normal · ambre 130 à 145 % · orange plus de 145 %). Points lumineux : leur vitesse et '
                f'leur nombre suivent l\'excès mesuré de chaque portion ; leur forme est illustrative. Le léger '
                f'mouvement de la rame est décoratif.</div>'
                f'<div style="font-size:14px;color:{t.TEXTE_2};margin-top:4px">Rame et bogies : géométrie '
                f'approximative, illustrative. Sens de marche et voiture réelle du boîtier à confirmer. Un seul boîtier, '
                f'une soirée.</div>', unsafe_allow_html=True)


COMPOSITION = [("DM1", [("B1", ["TM1", "TM2"]), ("B2", ["TM1", "TM2"])]),
               ("M1", [("B1", ["TM1", "TM2"]), ("B2", ["TM1", "TM2"])]),
               ("T", [("B", []), ("B", [])]),
               ("M2", [("B2", ["TM2", "TM1"]), ("B1", ["TM2", "TM1"])]),
               ("DM2", [("B2", ["TM2", "TM1"]), ("B1", ["TM2", "TM1"])])]       # tableaux 1 et 2 du sujet (maquette)
KITS = {("DM2", "B2", "TM2"), ("DM2", "B2", "TM1"), ("DM2", "B1", "TM2"), ("DM2", "B1", "TM1")}
NOTRE, SELON_NOM = ("DM2", "B2", "TM1"), ("M1", "B2", "TM1")


def _composition() -> None:
    """Bandeau « Composition du train 2 et position des boîtiers » (maquette), en HTML."""
    voitures = []
    for nom, bogies in COMPOSITION:
        cases = [(b, m) for b, ms in bogies for m in ms] or [("B", ""), ("B", "")]
        cellules = []
        for b, m in cases:
            cle = (nom, b, m)
            fond = t.CRITIQUE if cle == NOTRE else (t.SURVEILLANCE if cle in KITS else "#FFFFFF")
            bord = f"1px dashed {t.ENCRE}" if cle == SELON_NOM else f"1px solid {t.GRILLE}"
            cellules.append(f'<span style="flex:1;background:{fond};border:{bord};color:'
                            f'{"#FFFFFF" if cle == NOTRE else t.ENCRE};font-size:14px;text-align:center;padding:2px 0">'
                            f'{b}-{m}</span>' if m else
                            f'<span style="flex:1;background:#FFFFFF;border:1px solid {t.GRILLE};font-size:14px;'
                            f'text-align:center;padding:2px 0">{b}</span>')
        voitures.append(f'<div style="flex:1;background:{"#C9D6E6" if nom == "DM2" else "#DCE6F2"};border-radius:4px;'
                        f'padding:6px"><div style="text-align:center;font-family:\'{t.POLICE_MESURE}\',monospace;'
                        f'font-size:14px">{nom}</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:2px;margin-top:4px;'
                        f'font-family:\'{t.POLICE_MESURE}\',monospace">{"".join(cellules)}</div></div>')
    st.markdown(f'<div style="font-weight:600;font-size:16px;margin-top:18px">Composition du train 2 et position des '
                f'boîtiers (tableau 2 du sujet)</div><div style="display:flex;gap:6px;margin-top:8px">{"".join(voitures)}'
                f'</div><div style="font-size:14px;color:{t.TEXTE_2};margin-top:6px">orange : notre boîtier (kit3) · '
                f'ambre : les 3 autres kits · pointillés : position selon le nom du fichier (à confirmer). Tête ou centre '
                f'du train : le sujet dit que la position change les réactions de la caisse.</div>',
                unsafe_allow_html=True)


def _decision(r: dict, km) -> None:
    """Bandeau « Faut-il agir sur Z1 ? » en 4 étapes (maquette)."""
    etapes = [("Anormal ?", f"oui, ×{fr(r['exces'], 1)} à régime égal", VERT),
              ("Répété ?", f"oui, {r['forts']} passages sur {r['total']}", VERT),
              ("Voie ou moteur ?", "en attente des 3 autres kits", "#B07A00"),
              ("Action ?", f"rail km {km(r['debut_m'])}-{km(r['fin_m'])} ou moteur TM1", t.TEXTE_2)]
    cases = "".join(f'<div style="flex:1;background:#FFFFFF;border:1.5px solid {c};border-radius:6px;padding:8px 12px">'
                    f'<div style="color:{c};font-weight:600;font-size:15px">{i + 1} · {html.escape(q)}</div>'
                    f'<div style="font-size:14px">{html.escape(rep)}</div></div>'
                    for i, (q, rep, c) in enumerate(etapes))
    st.markdown(f'<div style="font-weight:600;font-size:16px;margin-top:18px">Faut-il agir sur Z1 ?</div>'
                f'<div style="display:flex;gap:10px;margin-top:8px">{cases}</div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ vue 3 : le trajet animé (maquette validée)
TRAJET_MODELE = Path(__file__).parent / "trajet_3d_modele.html"                 # dessin Three.js (code, versionné)
TRAJET_DONNEES = Path(__file__).parent / "static" / "vues_3d" / "trajet_3d.json"  # chiffres (hors Git, confidentiels)


def trajet(hauteur: int = 620) -> None:
    """Trajet rejoué sur Pau : le train roule, le datalogger s'allume, l'alerte propose « Envoyer une équipe ».
    On reprend tel quel le dessin validé (trajet_3d_modele.html) : chemins remis à ceux du serveur de l'app,
    chiffres injectés dans la page (pas de fetch), et habillage masqué (titre, colonnes, pied), jugé surchargé
    par Melvyn : seul le bloc 3D interactif reste, avec son alerte et sa barre de lecture."""
    if not TRAJET_DONNEES.exists():                      # fichier absent : la page le dit, sans planter
        st.info("Trajet 3D non préparé : lancer maquettes/maquette_trajet_3d.py.")
        return
    page = TRAJET_MODELE.read_text(encoding="utf-8").replace("../app/static/", "/app/static/")
    page = page.replace('await (await fetch("apercus/trajet_3d.json")).json()',
                        TRAJET_DONNEES.read_text(encoding="utf-8"))
    allege = ("<style>.surtitre, h1, .chapeau, .colonne, .pied { display: none !important; }"
              " .page { width: auto; padding: 0; } body { background: transparent; }</style></head>")
    page = page.replace("</head>", allege, 1)
    components.html(page, height=hauteur, scrolling=False)
