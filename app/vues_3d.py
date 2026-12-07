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
# Version du dessin 3D (date de modification) : ajoutée à l'adresse du fichier pour contourner le cache du navigateur
VERSION_JS = int((ICI / "static" / "js" / "vues_3d.js").stat().st_mtime)
PLAN_FOND = "#0D3A66"
VERT = "#2E9E6B"             # « oui » des étapes de décision (maquette)


def fr(x: float, d: int = 2) -> str:
    """Virgule française, comme les maquettes : 1.906 → « 1,91 »."""
    return f"{x:.{d}f}".replace(".", ",")


@st.cache_data(show_spinner=False)
def _lire(chemin: str, date_modif: float) -> dict:
    """Lecture mise en cache ; date_modif fait partie de la clé : fichier changé = relu (sinon l'ancien reste servi)."""
    return json.loads(Path(chemin).read_text(encoding="utf-8"))


def charger() -> dict | None:
    """Chiffres des vues 3D ; None si le fichier n'a pas encore été préparé (la page le dit, sans planter)."""
    return _lire(str(DONNEES), DONNEES.stat().st_mtime) if DONNEES.exists() else None


def _entete_html() -> str:
    """Polices locales, import de Three.js (carte d'import) et styles communs des étiquettes posées sur la 3D."""
    polices = "".join(f"@font-face {{ font-family: '{f}'; src: url('./app/static/polices/{fichier}'); font-weight: {g}; }}"
                      for f, fichier, g in t.POLICES)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<script type="importmap">{{"imports": {{"three": "./app/static/js/three.module.min.js",
  "three/addons/OrbitControls.js": "./app/static/js/OrbitControls.js"}}}}</script>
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
import {{ vueLigne }} from "./app/static/js/vues_3d.js?v={VERSION_JS}";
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
    """Zoom sur le capteur, une zone à la fois (solution B, Melvyn 2026-12-06).

    Titre, vue 3D et décision « Faut-il agir ? » sont dans le même bloc : choisirZone("Z2") (appelée par le bouton
    « Voir la rame » de l'alerte du trajet, ou par les onglets Z1/Z2/Z3) met les trois à jour sans recharger la page.
    Règle « Répété ? » : au moins un passage sur deux trop fort (règle A, celle de la méthode statistique).
    """
    d = charger()
    if d is None or "rames" not in d:
        st.info("Vue 3D : lancer d'abord app/preparation/preparer_vues_3d.py.")
        return
    rames = dict(d["rames"])
    # SIMULATION (POC) : rames des lignes 6, 14 et 8, préparées par app/preparation/preparer_lignes_simulees.py ; aucune
    # mesure n'existe pour ces lignes. Seules Z1, Z2, Z3 (ligne F) viennent des données Alstom.
    if TRAJET_DONNEES.exists():
        for l in json.loads(TRAJET_DONNEES.read_text(encoding="utf-8")).get("lignes_sim", []):
            if "rame" in l:
                rames[l["rame"]["nom"]] = l["rame"]
    vert, ambre, rouge, orange, gris = VERT, "#FFB547", "#E5484D", "#EB6834", "#9DB8D9"
    page = _entete_html() + f"""
<style>
.coin {{ position: absolute; background: rgba(9,40,72,.88); border: 1px solid #2A5A8A; border-radius: 6px;
  padding: 10px 12px; color: #EEF3FA; font-size: 13px; line-height: 1.6; z-index: 2; }}
.coin i {{ display: inline-block; width: 26px; height: 5px; margin-right: 8px; vertical-align: middle; }}
.coin b {{ font-family: '{t.POLICE_MESURE}', monospace; font-weight: 500; font-size: 12px; color: #9DB8D9;
  letter-spacing: .05em; display: block; margin-bottom: 4px; }}
.surt {{ font-family: '{t.POLICE_MESURE}', monospace; font-size: 14px; color: {t.TEXTE_2}; margin-top: 6px; }}
.surt button {{ font-family: inherit; font-size: 13px; border: 1px solid {t.GRILLE}; background: #FFFFFF; color: {t.ENCRE};
  border-radius: 4px; padding: 2px 10px; margin-left: 6px; cursor: pointer; }}
.surt button.actif {{ background: {PLAN_FOND}; color: #FFFFFF; border-color: {PLAN_FOND}; }}
h2 {{ font-family: '{t.POLICE_TITRE}', sans-serif; font-weight: 700; font-size: 22px; margin: 6px 0 10px; color: {t.ENCRE}; }}
.decision {{ background: {PLAN_FOND}; border-radius: 8px; padding: 18px 22px 20px; margin-top: 14px; }}
.decision .t {{ font-family: '{t.POLICE_TITRE}', sans-serif; font-weight: 600; font-size: 17px; color: #FFFFFF; margin-bottom: 12px; }}
.col {{ flex: 1; padding-right: 14px; }}
.q {{ font-family: '{t.POLICE_MESURE}', monospace; font-size: 12px; letter-spacing: .06em; color: {gris}; }}
.v {{ font-family: '{t.POLICE_TITRE}', sans-serif; font-weight: 700; font-size: 24px; margin: 4px 0 2px; }}
.d {{ font-size: 13px; color: {gris}; line-height: 1.35; min-height: 36px; }}
.rail {{ position: relative; height: 14px; margin: 12px 0 4px; width: calc(75% + 20px);
  background: repeating-linear-gradient(90deg, #7F9FC4 0 5px, transparent 5px 18px); }}
.rail .f {{ position: absolute; left: 0; right: 0; height: 2px; background: #E3EAF3; }}
.feu {{ position: absolute; top: -5px; width: 22px; height: 22px; border-radius: 50%; border: 3px solid {PLAN_FOND}; }}
.fleche {{ position: absolute; right: -6px; top: -8px; color: {orange}; font-size: 28px; line-height: 1; text-shadow: 0 0 10px {orange}; }}
.pt {{ display: none; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; vertical-align: middle; }}
/* Téléphone (moins de 600 px) : 4 étapes en 2 × 2, rail masqué (il suppose 4 colonnes en ligne), textes plus petits */
@media (max-width: 600px) {{
  h2 {{ font-size: 17px; }}
  .surt {{ font-size: 12px; }}
  #cols {{ display: grid !important; grid-template-columns: 1fr 1fr; gap: 12px 10px; }}
  .col {{ padding-right: 0; }}
  .v {{ font-size: 19px; }}
  .d {{ min-height: 0; }}
  .rail {{ display: none; }}
  .pt {{ display: inline-block !important; }}          /* les feux du rail deviennent des pastilles près des questions */
  .decision {{ padding: 14px 16px; }}
  .coin {{ font-size: 11px; line-height: 1.5; padding: 6px 8px; }}
  .coin i {{ width: 16px; }}
}}
</style>
<div class="surt" id="rame-haut">ZOOM SUR LE CAPTEUR · ce qu’il mesure quand le train passe sur la zone ·
  <span id="onglets"></span></div>
<h2 id="titre"></h2>
<div class="bloc" id="vue" style="height:{hauteur}px">
<div class="coin" style="left:14px;top:14px"><b>LÉGENDE</b>
<i style="background:#C9D6E6"></i>rail · vibration normale<br><i style="background:{t.SURVEILLANCE}"></i>à surveiller · 130 à 145 %<br>
<i style="background:{t.CRITIQUE}"></i>critique · plus de 145 %</div>
<div class="aide" style="right:14px;bottom:10px">Glisser pour tourner autour du boîtier</div></div>
<div class="decision"><div class="t">Faut-il agir sur cette zone ?</div><div id="cols" style="display:flex"></div>
<div class="rail"><div class="f" style="top:3px"></div><div class="f" style="bottom:3px"></div><span id="feux"></span>
<span class="fleche">▶</span></div></div>
<script type="module">
import {{ vueRame }} from "./app/static/js/vues_3d.js?v={VERSION_JS}";
// Sur téléphone, vue moins haute : le cadre de l'app a une hauteur fixe et le titre, plus long, passe sur 3 lignes
const RAMES = {json.dumps(rames)}, HAUTEUR = innerWidth < 600 ? 360 : {hauteur};
document.getElementById("vue").style.height = HAUTEUR + "px";
const fr = (x, n) => x.toFixed(n).replace(".", ",");
const P1 = [5380, 5460];                                    // priorité 1 (3 capteurs, deux méthodes)
function decision(z) {{
  if (z.sim) {{                                             // SIMULATION (POC) : ligne sans mesure, même lecture que Z1
    return [
      ["ANORMAL ?", "×" + fr(z.exces, 1), "la normale, à même vitesse et même régime", "{orange}", "{vert}"],
      ["RÉPÉTÉ ?", z.forts + " sur " + z.total, "passages trop forts", "{orange}", "{vert}"],
      ["VOIE OU MOTEUR ?", "La voie", "vue par les rames de la ligne " + z.ligne, "#FFFFFF", "{vert}"],
      ["ACTION", "Inspecter le rail", "ligne " + z.ligne + " · km " + fr(z.debut_m / 1000, 2) + " à " + fr(z.fin_m / 1000, 2), "#FFFFFF", null]];
  }}
  // Règle A : répété si au moins un passage sur deux est trop fort (même règle que la méthode statistique)
  const repete = z.forts / z.total >= 0.5, p1 = z.debut_m < P1[1] && z.fin_m > P1[0];
  return [
    ["ANORMAL ?", "×" + fr(z.exces, 1), "la normale, à même vitesse et même régime", "{orange}", "{vert}"],
    ["RÉPÉTÉ ?", z.forts + " sur " + z.total, "passages trop forts", repete ? "{orange}" : "#FFFFFF", repete ? "{vert}" : "{rouge}"],
    ["VOIE OU MOTEUR ?", p1 ? "La voie" : "Pas confirmé", p1 ? "3 capteurs sur 3 (résultat final, page 2)"
                                                             : "les 3 capteurs : normal (méthode statistique)", "#FFFFFF", p1 ? "{vert}" : "{ambre}"],
    ["ACTION", p1 ? "Inspecter le rail" : "Pas d'intervention",
     p1 ? "PK 5 380 à 5 460 (à 5,4 km du terminus ouest)" : "excès vu par un seul boîtier", "#FFFFFF", null]];
}}
window.choisirZone = (nom) => {{
  const z = RAMES[nom]; if (!z) return;
  document.querySelectorAll("#onglets button").forEach(b => b.classList.toggle("actif", b.dataset.z === nom));
  document.getElementById("titre").textContent = "Au km " + fr(z.debut_m / 1000, 2) + " (" + (z.sim ? nom : "ligne F, " + nom) + "), le moteur vibre "
    + fr(z.exces, 1) + " fois plus que la normale, " + z.forts + " passages sur " + z.total;
  const etapes = decision(z);
  document.getElementById("cols").innerHTML = etapes.map(([q, v, d, c, f]) =>
    `<div class="col"><div class="q">${{f ? `<span class="pt" style="background:${{f}}"></span>` : ""}}${{q}}</div>`
    + `<div class="v" style="color:${{c}}">${{v}}</div><div class="d">${{d}}</div></div>`).join("");
  document.getElementById("feux").innerHTML = etapes.slice(0, 3).map(([, , , , f], k) =>
    `<span class="feu" style="left:calc(${{k}} * (100% - 20px) / 3);background:${{f}};box-shadow:0 0 10px ${{f}}"></span>`).join("");
  // Nouvelle vue 3D : on retire l'ancien dessin (canvas et étiquettes), la légende et l'aide restent
  const vue = document.getElementById("vue");
  vue.querySelectorAll("canvas, .calque").forEach(e => e.remove());
  vueRame(vue, z, HAUTEUR);
}};
document.getElementById("onglets").innerHTML = Object.keys(RAMES).map(n =>
  `<button data-z="${{n}}" onclick="choisirZone('${{n}}')">${{n}}</button>`).join("");
choisirZone("Z1");
</script></body></html>"""
    components.html(page, height=hauteur + 330)
    st.markdown(f'<div style="font-size:13px;color:{t.TEXTE_2};margin-top:4px">Rame illustrative · un seul boîtier '
                f'(B2-TM1), une soirée · zones Z de notre analyse préliminaire (voir le README) ; Z1 chevauche la '
                f'priorité 1 (PK 5 380 à 5 460).</div>', unsafe_allow_html=True)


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
    """« Faut-il agir sur cette zone ? » : 4 étapes posées sur un rail, de gauche à droite (le train avance vers
    l'action). Étapes 1 et 2 : zone Z1 (un boîtier) ; étape 3 : résultat final des 3 capteurs (page 2)."""
    ORANGE, GRIS_PLAN = "#EB6834", "#9DB8D9"                 # orange vif et gris clair du bloc 3D (lisibles sur bleu)
    etapes = [("ANORMAL ?", f"×{fr(r['exces'], 1)}", "la normale, à même vitesse", ORANGE),
              ("RÉPÉTÉ ?", f"{r['forts']} sur {r['total']}", "passages trop forts", ORANGE),
              ("VOIE OU MOTEUR ?", "La voie", "3 capteurs sur 3 (résultat final, page 2)", "#FFFFFF"),
              ("ACTION", "Inspecter le rail", "PK 5 380 à 5 460 (à 5,4 km du terminus ouest)", "#FFFFFF")]
    textes = "".join(f"""<div style="flex:1;padding-right:14px">
<div style="font-family:'{t.POLICE_MESURE}',monospace;font-size:12px;letter-spacing:.06em;color:{GRIS_PLAN}">{html.escape(q)}</div>
<div style="font-family:'{t.POLICE_TITRE}',sans-serif;font-weight:700;font-size:24px;color:{c};margin:4px 0 2px">{html.escape(v)}</div>
<div style="font-size:13px;color:{GRIS_PLAN};line-height:1.35;min-height:36px">{html.escape(d)}</div></div>"""
                     for q, v, d, c in etapes)
    # Feux : verts (critère rempli) puis une flèche orange (l'action), posés sur le rail à l'aplomb de chaque colonne
    feux = "".join(f'<span style="position:absolute;left:calc({k} * (100% - 20px) / 3);top:-5px;width:22px;height:22px;'
                   f'border-radius:50%;background:{VERT};box-shadow:0 0 10px {VERT};border:3px solid {PLAN_FOND}"></span>'
                   for k in range(3))
    feux += (f'<span style="position:absolute;right:-6px;top:-8px;color:{ORANGE};font-size:28px;line-height:1;'
             f'text-shadow:0 0 10px {ORANGE}">▶</span>')
    # Rail : deux files de rails fines + traverses régulières (dégradé répété), lisible sans image
    # Le rail s'arrête à la flèche de l'action (75 % + sa largeur) : plus de bout de voie qui dépasse
    rail = (f'<div style="position:relative;height:14px;margin:12px 0 4px;width:calc(75% + 20px);'
            f'background:repeating-linear-gradient(90deg,#7F9FC4 0 5px,transparent 5px 18px);">'
            f'<div style="position:absolute;left:0;right:0;top:3px;height:2px;background:#E3EAF3"></div>'
            f'<div style="position:absolute;left:0;right:0;bottom:3px;height:2px;background:#E3EAF3"></div>{feux}</div>')
    st.markdown(f"""<div style="background:{PLAN_FOND};border-radius:8px;padding:18px 22px 20px;margin-top:14px">
<div style="font-family:'{t.POLICE_TITRE}',sans-serif;font-weight:600;font-size:17px;color:#FFFFFF;margin-bottom:12px">
Faut-il agir sur cette zone ?</div><div style="display:flex">{textes}</div>{rail}</div>""", unsafe_allow_html=True)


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
    page = TRAJET_MODELE.read_text(encoding="utf-8").replace("../app/static/", "./app/static/")
    page = page.replace('await (await fetch("apercus/trajet_3d.json")).json()',
                        TRAJET_DONNEES.read_text(encoding="utf-8"))
    allege = ("<style>.surtitre, h1, .chapeau, .colonne, .pied { display: none !important; }"
              " .page { width: auto; padding: 0; } body { background: transparent; }</style></head>")
    page = page.replace("</head>", allege, 1)
    components.html(page, height=hauteur, scrolling=False)
