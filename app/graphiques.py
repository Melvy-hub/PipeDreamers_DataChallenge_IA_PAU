# -*- coding: utf-8 -*-
"""
graphiques.py : les graphiques de l'app, chacun REPRIS D'UNE MAQUETTE VALIDÉE (registre maquettes/REGISTRE_VALIDE.md).

  carte_pau()         : la carte de l'accueil, même dessin que maquettes/maquette_accueil_pau.py (fonction carte) :
                        communes réelles, Pau en gris clair, réseau Idelis en gris #C9D0D9, trace épaisse selon la
                        vibration, pastilles d'icônes au niveau des zones, mot « PAU » dans le coin. Seul changement
                        décidé (C2) : la VRAIE trace GPS au lieu de la trace fictive sur la ligne F, et nos arrêts
                        au lieu de « Gare de Pau » et « Hôpital ». Dessinée avec matplotlib comme la maquette, puis
                        servie en SVG (net à toute taille).
  carte_de_chaleur()  : maquette_page_statistique : une ligne par passage, une case par tronçon de 20 m en teintes de
                        turquoise, colonne signalée encadrée, plan de ligne dessous (arrêts, pastilles, km).
                        Interactive (survol), comme l'exige le sujet (méthodologie et piste 7.3).
  quadrants()         : maquette_page_comparaison : 4 zones colorées nommées dans leur coin, seuils en pointillés.
Couleurs : theme.py ; niveaux, sortes, km : ligne.py.
"""
import base64
import io
import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

import ligne
import theme as t

ICI = Path(__file__).resolve().parent
OUVERTES = ICI / "donnees_ouvertes"
POLICES = ICI / "static" / "polices"
RESEAU = "#C9D0D9"           # réseau de bus en gris (valeur de la maquette : on n'imite pas les couleurs officielles)
CONTOUR = "#C3CAD3"
PAU_FOND = "#EBEEF1"
GRIS_POINT = "#C3CAD3"       # tronçon sans alerte (maquette comparaison)
# Largeur fixe de la carte de chaleur : colonne gauche (2,2 / 3,2 de 960 px) moins les libellés de lignes ;
# « container » ne marche pas dans un empilement vertical Altair et le graphique débordait sur le classement
LARGEUR_CHALEUR = 450


# ------------------------------------------------------------------ carte de Pau (accueil)
def _polices_matplotlib():
    """Déclare à matplotlib les polices de l'app (fichiers locaux) ; rend les propriétés texte, mesure, icône."""
    from matplotlib import font_manager as fm
    for f in POLICES.glob("*.ttf"):
        fm.fontManager.addfont(str(f))
    return (fm.FontProperties(fname=str(POLICES / "Archivo-Regular.ttf")),
            fm.FontProperties(fname=str(POLICES / "IBMPlexSans-SemiBold.ttf")),
            fm.FontProperties(fname=str(POLICES / "fa-solid-900.ttf")))


def carte_pau(profil: pd.DataFrame, arrets_m: list[float]) -> str:
    """Carte de Pau en SVG : COPIE de carte() de maquettes/maquette_accueil_pau.py (validée par Melvyn).

    Mêmes communes, même réseau gris, même cadrage sur la ville (format portrait 3,7 × 4,75), même épaisseur
    (1,5 + 9 × niveau de vibration), mêmes pastilles à gauche de la trace, mêmes extrémités. SEULS changements,
    décidés par Melvyn (C2, C4) : la trace FICTIVE posée sur la ligne F est remplacée par la VRAIE trace GPS
    (centre des tronçons de 20 m, vibration médiane) ; nos arrêts remplacent « Gare de Pau » et « Hôpital » ;
    l'orange remplace le rouge. La ligne F redevient donc une ligne grise comme les autres.
    """
    import matplotlib
    matplotlib.use("Agg")                                   # dessin sans fenêtre, comme la maquette
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Polygon
    _, titre, icone = _polices_matplotlib()
    libelle = _polices_matplotlib()[0]
    plt.rcParams["svg.fonttype"] = "path"                   # textes en tracés : rendu identique sans les polices

    fig = plt.figure(figsize=(3.7, 4.75))                   # taille de la carte dans la maquette (pouces)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(t.FOND)
    ax.axis("off")
    geo = json.loads((OUVERTES / "communes_agglo_pau.geojson").read_text(encoding="utf-8"))
    kx = np.cos(np.radians(43.3))                           # longitude raccourcie à cette latitude : carte non étirée
    for f in geo["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        pau = f["properties"]["nom"] == "Pau"
        for poly in polys:
            xy = np.array(poly[0]); xy[:, 0] *= kx
            ax.add_patch(Polygon(xy, closed=True, fc=PAU_FOND if pau else t.FOND, ec=CONTOUR,
                                 lw=0.6 if pau else 0.4, zorder=1))
    ax.text(0.04, 0.97, "PAU", transform=ax.transAxes, fontproperties=titre, fontsize=11, color="#9AA5B4",
            va="top", zorder=8)
    reseau = pd.read_csv(OUVERTES / "reseau_idelis.csv", usecols=["ligne", "ordre", "lat", "lon"])
    for nom, r in reseau.sort_values(["ligne", "ordre"]).groupby("ligne"):
        if nom != "F":                                      # comme la maquette : F porte la trace, pas de gris dessous
            ax.plot(r["lon"] * kx, r["lat"], color=RESEAU, lw=0.9, zorder=2, solid_capstyle="round")

    # Trace : même tracé que la maquette (ligne F, de la gare à l'hôpital), densifié en 400 points. Décision de
    # Melvyn (2026-12-06) : la trace GPS des données est probablement déplacée (elle passe hors de la ville) ; on
    # pose donc les VRAIES vibrations le long de F, au prorata du km (position approximative, écrite sous la carte).
    f = reseau[reseau["ligne"] == "F"].sort_values("ordre")
    pf = np.c_[f["lon"].to_numpy() * kx, f["lat"].to_numpy()]
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pf, axis=0).T))]
    tt_ = np.linspace(0, d[-1], 400)
    xs, ys = np.interp(tt_, d, pf[:, 0]), np.interp(tt_, d, pf[:, 1])
    p = profil.sort_values("pk_debut_m").reset_index(drop=True)
    km_trace = tt_ / tt_[-1] * p["pk_debut_m"].max()        # chaque point du tracé ↔ un km de la ligne mesurée
    proche = np.abs(p["pk_debut_m"].to_numpy()[None, :] - km_trace[:, None]).argmin(axis=1)
    # Épaisseur = écart à la normale à la même vitesse (1 = normal) : trait fin partout, épais aux vrais pics,
    # comme la maquette (une vibration brute épaississait toute la ligne, les pics ne ressortaient plus)
    exces = pd.Series(p["exces_simple"].to_numpy()[proche]).rolling(5, center=True, min_periods=1).max().to_numpy()
    v = 0.12 + 0.88 * np.clip((exces - 1) / max(np.nanmax(exces) - 1, 1e-9), 0, 1)   # échelle de la maquette
    critique = pd.Series(p["niveau"].to_numpy()[proche] == "critique").rolling(5, center=True,
                                                                               min_periods=1).max().to_numpy() > 0
    seg = np.stack([np.c_[xs[:-1], ys[:-1]], np.c_[xs[1:], ys[1:]]], axis=1)
    couleurs = [t.CRITIQUE if c else t.ENCRE for c in critique[:-1]]
    ax.add_collection(LineCollection(seg, linewidths=1.5 + 9 * v[:-1], colors=couleurs, capstyle="round", zorder=4))
    # Pastilles : une par zone (Z1 à Z3), icône et couleur de sa sorte, juste à gauche de la trace (maquette)
    for _, z in ligne.zones(p).iterrows():
        fort = p[p["troncon"].isin(z["troncons"])].sort_values("exces", ascending=False).iloc[0]
        sorte = ligne.SORTES.get(fort["type"], ligne.SORTES["récurrent"])
        k = int(np.abs(km_trace - fort["pk_debut_m"]).argmin())
        bx = xs[k] - 0.0042
        ax.scatter([bx], [ys[k]], s=300, color=sorte["couleur"], zorder=6, linewidths=1.5, edgecolors=t.FOND)
        ax.text(bx, ys[k], t.ICONES[sorte["icone"]], fontproperties=icone, fontsize=8.5, color="white",
                ha="center", va="center", zorder=7)
    # Extrémités, dessin de la maquette ; nos arrêts en km (C2)
    for k, m in [(0, arrets_m[0]), (len(xs) - 1, arrets_m[-1])]:
        ax.scatter([xs[k]], [ys[k]], s=55, color=t.FOND, edgecolors=t.ENCRE, linewidths=1.8, zorder=6)
        ax.text(xs[k] + 0.0025, ys[k], f"arrêt {ligne.km(m)}", fontproperties=libelle, fontsize=8, color=t.ENCRE,
                ha="left", va="center", zorder=7, bbox=dict(boxstyle="round,pad=0.15", fc=t.FOND, ec="none",
                                                             alpha=0.85))
    # Cadrage sur la ville, mêmes règles que la maquette
    mx, my = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    demi = max(xs.max() - xs.min(), ys.max() - ys.min()) * 0.85
    ax.set_xlim(mx - demi * 0.87, mx + demi * 0.87)
    ax.set_ylim(my - demi, my + demi)
    ax.set_aspect("equal")
    sortie = io.StringIO()
    fig.savefig(sortie, format="svg", facecolor=t.FOND)
    plt.close(fig)
    svg = sortie.getvalue()
    return svg[svg.index("<svg"):]


def svg_en_image(svg: str) -> str:
    """Adresse « data: » d'un SVG, pour l'afficher dans une balise <img> (avec son texte alternatif)."""
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


# ------------------------------------------------------------------ carte de chaleur + plan de ligne (statistique)
def carte_de_chaleur(troncons: pd.DataFrame, profil: pd.DataFrame, n_pastilles: int = 3) -> alt.VConcatChart:
    """Maquette statistique : passages × tronçons, colonnes signalées encadrées, plan de ligne dessous."""
    d = troncons[["passage", "sens", "troncon", "pk_debut_m", "v_rms", "vitesse_moy"]].copy()
    d["ligne"] = "P" + d["passage"].astype(str) + " " + d["sens"]          # court : « P4 aller » (sinon tronqué)
    ordre = d.drop_duplicates("passage").sort_values("passage")["ligne"].tolist()
    # Fond gris clair sous chaque ligne : là où le passage n'a pas couvert la ligne, on voit « non mesuré »
    # (une bande par passage plutôt qu'une case vide par tronçon : 15 lignes au lieu de 10 000 dans la page)
    grille = pd.DataFrame({"ligne": ordre, "km_debut": 0.0, "km_fin": float(troncons["pk_debut_m"].max() / 1000 + 0.02)})
    d["km_debut"] = d["pk_debut_m"] / 1000
    d["km_fin"] = d["km_debut"] + 0.02
    d["lieu"] = d["pk_debut_m"].map(ligne.km)
    echelle_x = alt.Scale(domain=[0, float(d["km_fin"].max())], nice=False)    # la même pour la carte et le plan
    x = alt.X("km_debut:Q", title=None, axis=None, scale=echelle_x)
    y = alt.Y("ligne:N", title=None, sort=ordre, axis=alt.Axis(labelFont=t.POLICE_MESURE, labelFontSize=11,
                                                                  labelColor=t.TEXTE_2, ticks=False, domain=False,
                                                                  labelLimit=90))
    vides = alt.Chart(grille).mark_rect(color=t.GRILLE).encode(x=x, x2="km_fin:Q", y=y)
    cases = alt.Chart(d).mark_rect().encode(
        x=x, x2="km_fin:Q", y=y,
        color=alt.Color("v_rms:Q", scale=alt.Scale(scheme="tealblues"), legend=None),
        tooltip=[alt.Tooltip("lieu:N", title="lieu"), alt.Tooltip("ligne:N", title="passage"),
                 alt.Tooltip("v_rms:Q", format=".2f", title="vibration V_rms (g)"),
                 alt.Tooltip("vitesse_moy:Q", format=".0f", title="vitesse (km/h)")])
    signales = profil[profil["seuil_depasse"]].assign(km_debut=lambda q: q["pk_debut_m"] / 1000,
                                                      km_fin=lambda q: q["pk_debut_m"] / 1000 + 0.02)
    cadres = alt.Chart(signales).mark_rect(fill=None, stroke=t.CRITIQUE, strokeWidth=2).encode(x=x, x2="km_fin:Q")
    haut = (vides + cases + cadres).properties(height=max(180, 17 * len(ordre)), width=LARGEUR_CHALEUR)

    # Plan de ligne (maquette) : trait de la ligne, arrêts en cercles blancs, pastilles au droit des colonnes
    arr = pd.DataFrame({"km_debut": [a / 1000 for a in ligne.arrets(troncons)]})
    arr["nom"] = ["arrêt · " + ligne.km(a * 1000) for a in arr["km_debut"]]
    arr["y"] = 0
    trait = alt.Chart(pd.DataFrame({"a": [0.0], "b": [float(d["km_fin"].max())], "y": [0]})).mark_rule(
        color=t.ENCRE, strokeWidth=5).encode(x=alt.X("a:Q", axis=None, scale=echelle_x), x2="b:Q",
                                             y=alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[-1.9, 1.3])))
    yq = alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[-1.9, 1.3]))
    ronds = alt.Chart(arr).mark_point(shape="circle", size=150, filled=True, fill=t.CARTE, stroke=t.ENCRE,
                                      strokeWidth=2.5).encode(x=x, y=yq)
    # Libellés des arrêts sous la ligne, un sur deux plus bas : des arrêts proches (fin de ligne) ne se chevauchent pas
    arr["nom"] = ["arrêt " + ligne.km(a * 1000) for a in arr["km_debut"]]
    arr["y_lib"] = [(-0.5, -0.9, -1.3)[k % 3] for k in range(len(arr))]   # 3 hauteurs : 3 arrêts proches en fin de ligne
    noms = alt.Chart(arr).mark_text(font=t.POLICE_MESURE, fontSize=11, color=t.ENCRE).encode(
        x=x, y=alt.Y("y_lib:Q", axis=None, scale=alt.Scale(domain=[-1.9, 1.3])), text="nom:N")
    # Une pastille par ZONE (Z1, Z2…), comme les vues 3D figées : trois tronçons voisins = un seul endroit
    zs = ligne.zones(profil, n=n_pastilles)
    sortes = profil.set_index("troncon")["type"]
    top = pd.DataFrame({"km_debut": (zs["debut_m"] + zs["fin_m"]) / 2000, "y": 0.72,
                        "icone": [t.ICONES[ligne.SORTES.get(sortes.get(z[0], "récurrent"),
                                                            ligne.SORTES["récurrent"])["icone"]] for z in zs["troncons"]],
                        "couleur": t.CRITIQUE,
                        "lieu": [ligne.km(m) for m in zs["debut_m"]]})
    pastilles = alt.Chart(top).mark_point(shape="circle", size=420, filled=True, opacity=1).encode(
        x=x, y=yq, color=alt.Color("couleur:N", scale=None))
    icones = alt.Chart(top).mark_text(font="Font Awesome", fontSize=12, color="white").encode(x=x, y=yq, text="icone:N")
    # Maquette : le km de chaque pastille tout en bas, sous les noms d'arrêts
    lieux = alt.Chart(top.assign(y_bas=-1.75)).mark_text(font=t.POLICE_MESURE, fontSize=11, color=t.TEXTE_2).encode(
        x=x, y=alt.Y("y_bas:Q", axis=None, scale=alt.Scale(domain=[-1.9, 1.3])), text="lieu:N")
    bas = (trait + ronds + noms + pastilles + icones + lieux).properties(height=140, width=LARGEUR_CHALEUR)
    return (alt.vconcat(haut, bas, spacing=4).resolve_scale(x="shared")
            .configure_view(strokeWidth=0).configure(background="transparent"))


# ------------------------------------------------------------------ quadrants (comparaison)
CATEGORIES = ["rien à signaler", "statistique seule", "IA seule", "les deux alertent"]


def points_comparaison(stat: pd.DataFrame, ia: pd.DataFrame) -> pd.DataFrame:
    """Un point par tronçon : part des passages au-dessus du seuil (statistique) et écart au jumeau (IA).
    La catégorie vient des verdicts des deux fichiers (seuil_depasse, alerte_niveau), pas d'un seuil inventé ici."""
    d = stat.merge(ia, on=["troncon", "capteur"])
    d["part"] = d["r_j"] * 100
    # Ordre explicite (une découpe de liste avait inversé « IA seule » et « statistique seule »)
    d["categorie"] = np.select([d["seuil_depasse"] & d["alerte_niveau"], d["seuil_depasse"], d["alerte_niveau"]],
                               ["les deux alertent", "statistique seule", "IA seule"], "rien à signaler")
    return d


def _frontiere(valeurs: pd.Series, alerte: pd.Series, defaut: float) -> float:
    """Où tracer le seuil en pointillés : entre la plus forte valeur sans alerte et la plus faible avec alerte."""
    if alerte.any() and (~alerte).any():
        haut, bas = valeurs[alerte].min(), valeurs[~alerte].max()
        return float((haut + bas) / 2) if haut > bas else float(haut)
    return defaut


def quadrants(d: pd.DataFrame) -> alt.LayerChart:
    """Maquette comparaison : 4 zones colorées et nommées, seuils en pointillés, un point par tronçon."""
    sx = _frontiere(d["part"], d["seuil_depasse"], 50.0)
    sy = _frontiere(d["ecart_z"], d["alerte_niveau"], 2.0)
    y0, y1 = float(min(d["ecart_z"].min(), 0) - 0.3), float(d["ecart_z"].max() + 0.6)   # aucun point hors cadre
    ex = alt.Scale(domain=[0, 100], nice=False)
    ey = alt.Scale(domain=[y0, y1], nice=False)
    zones = pd.DataFrame([
        {"x": 0, "x2": sx, "y": sy, "y2": y1, "fond": "#EFE9FA", "nom": "IA seule", "tx": 2, "ty": y1, "a": "left",
         "coul": t.IA},
        {"x": sx, "x2": 100, "y": sy, "y2": y1, "fond": t.CRITIQUE_FOND, "nom": "les deux alertent", "tx": 98,
         "ty": y1, "a": "right", "coul": t.CRITIQUE_TEXTE},
        {"x": sx, "x2": 100, "y": y0, "y2": sy, "fond": "#E3F2F3", "nom": "statistique seule", "tx": 98, "ty": y0,
         "a": "right", "coul": t.STAT_TEXTE}])
    fonds = alt.Chart(zones).mark_rect().encode(x=alt.X("x:Q", scale=ex), x2="x2:Q", y=alt.Y("y:Q", scale=ey),
                                                y2="y2:Q", color=alt.Color("fond:N", scale=None))
    noms_g = alt.Chart(zones[zones["a"] == "left"]).mark_text(align="left", baseline="top", dy=8, fontSize=14,
                                                              fontWeight=600, font=t.POLICE_TEXTE).encode(
        x=alt.X("tx:Q", scale=ex), y=alt.Y("ty:Q", scale=ey), text="nom:N", color=alt.Color("coul:N", scale=None))
    noms_d_haut = alt.Chart(zones[(zones["a"] == "right") & (zones["ty"] == y1)]).mark_text(
        align="right", baseline="top", dy=8, fontSize=14, fontWeight=600, font=t.POLICE_TEXTE).encode(
        x=alt.X("tx:Q", scale=ex), y=alt.Y("ty:Q", scale=ey), text="nom:N", color=alt.Color("coul:N", scale=None))
    noms_d_bas = alt.Chart(zones[zones["ty"] == y0]).mark_text(
        align="right", baseline="bottom", dy=-8, fontSize=14, fontWeight=600, font=t.POLICE_TEXTE).encode(
        x=alt.X("tx:Q", scale=ex), y=alt.Y("ty:Q", scale=ey), text="nom:N", color=alt.Color("coul:N", scale=None))
    seuils = pd.DataFrame({"x": [sx], "y": [sy]})
    vertical = alt.Chart(seuils).mark_rule(strokeDash=[5, 4], color=t.NEUTRE).encode(x=alt.X("x:Q", scale=ex))
    horizontal = alt.Chart(seuils).mark_rule(strokeDash=[5, 4], color=t.NEUTRE).encode(y=alt.Y("y:Q", scale=ey))
    d = d.assign(lieu=d["troncon"].map(lambda k: ""))      # le lieu (km) est ajouté par la page si elle le connaît
    pts = alt.Chart(d).mark_circle(size=70, opacity=0.95).encode(
        x=alt.X("part:Q", scale=ex, title="Méthode statistique : part des passages au-dessus du seuil (%)",
                axis=alt.Axis(labelFont=t.POLICE_MESURE, titleFont=t.POLICE_TEXTE, titleFontSize=14,
                              titleFontWeight=400, labelFontSize=12, grid=False)),
        y=alt.Y("ecart_z:Q", scale=ey, title="IA : écart au jumeau numérique (écarts-types)",
                axis=alt.Axis(labelFont=t.POLICE_MESURE, titleFont=t.POLICE_TEXTE, titleFontSize=14,
                              titleFontWeight=400, labelFontSize=12, grid=False)),
        color=alt.Color("categorie:N", scale=alt.Scale(domain=CATEGORIES,
                                                       range=[GRIS_POINT, t.STAT, t.IA, t.CRITIQUE]), legend=None),
        tooltip=[alt.Tooltip("troncon:Q", title="tronçon"), alt.Tooltip("categorie:N", title="verdict"),
                 alt.Tooltip("part:Q", format=".0f", title="passages au-dessus du seuil (%)"),
                 alt.Tooltip("ecart_z:Q", format=".1f", title="écart au jumeau")])
    return (alt.layer(fonds, vertical, horizontal, noms_g, noms_d_haut, noms_d_bas, pts).properties(height=400)
            .configure_view(strokeWidth=0).configure(background="transparent"))
