# -*- coding: utf-8 -*-
"""
fabriquer_fichiers_essai.py : fabrique les 3 fichiers d'essai de l'app, au format des contrats (contrats.py).

Pourquoi : l'app se construit AVANT les résultats de Ruth (statistique) et de Maraoua (IA). Elle tourne sur
ces fichiers d'essai ; les vrais fichiers les remplacent sans toucher au code (voir donnees.py).

D'où viennent les chiffres :
  - table_troncons : VRAIS agrégats du boîtier de Melvyn (M1-B2-TM1), par tronçon de 20 m et par passage,
    même méthode que le notebook (filtre 2 Hz, V_rms, étape 7) via maquettes/maquette_vue_3d_vibrations.py ;
  - resultats_stat et resultats_ia : REMPLAÇANTS SIMPLES, calculés sur ces agrégats. Ils n'imitent pas les
    méthodes de Ruth et de Maraoua ; ils servent seulement à faire tourner l'app avec des valeurs plausibles.
    Chaque règle est écrite ci-dessous pour qu'on sache exactement ce qu'on regarde.

Confidentialité : uniquement des agrégats (une ligne par passage sur 20 m), dans data/essai/, ignoré par Git.

Lancement, depuis la racine du projet (le .venv du projet a scipy) :
    .venv/Scripts/python.exe app/preparation/fabriquer_fichiers_essai.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "maquettes"))        # UNE seule méthode de calcul : celle des maquettes validées
sys.path.insert(0, str(RACINE / "app"))
from maquette_vue_3d_vibrations import calculer_portions   # noqa: E402  (import après le chemin, voulu)
import contrats                                             # noqa: E402

CAPTEUR = "M1-B2-TM1"
FREQ = 200                  # mesures par seconde (vérifié à l'étape 1.2 du notebook)
MIN_MESURES = 20            # au moins 0,1 s de mesure sur le tronçon, comme à l'étape 7
SEUIL_ACC = 0.15            # m/s² : au-delà, freinage ou accélération (test du régime du 2026-12-05)
SEUIL_EXCES = 1.5           # un passage « dépasse » s'il vibre 1,5 fois plus que la référence
MIN_REFERENCE = 20          # au moins 20 passages pour une référence (même vitesse, même régime)
MIN_PASSAGES = 3            # un tronçon vu moins de 3 fois n'est pas classé


def table_troncons():
    """Une ligne par (tronçon de 20 m, passage) : position, conditions de circulation, indicateurs."""
    _, _, df, _ = calculer_portions(avec_details=True)
    # Accélération du train : vitesse lissée sur 1 s, puis variation sur 1 s (m/s²), passage par passage
    v = df["speed"] / 3.6
    lisse = v.groupby(df["morceau"]).transform(lambda s: s.rolling(FREQ, center=True, min_periods=50).mean())
    df["acc"] = lisse.groupby(df["morceau"]).diff(FREQ)
    df["norme"] = np.sqrt(df["accx1"] ** 2 + df["accy1"] ** 2 + df["accz1"] ** 2)   # vibration instantanée (g)
    d = df.dropna(subset=["accz1"])
    carre = lambda s: (s ** 2).mean()
    t = d.groupby(["portion", "morceau"]).agg(
        cx=("accx1", carre), cy=("accy1", carre), cz=("accz1", carre),
        a_peak=("norme", "max"),
        cac_x=("accx1", lambda s: s.max() - s.min()), cac_y=("accy1", lambda s: s.max() - s.min()),
        cac_z=("accz1", lambda s: s.max() - s.min()),
        lat=("latitude", "mean"), lon=("longitude", "mean"), vitesse_moy=("speed", "mean"),
        acceleration_moy=("acc", "mean"), n=("speed", "size")).reset_index()
    t = t[t["n"] >= MIN_MESURES]
    t["v_rms"] = np.sqrt(t["cx"] + t["cy"] + t["cz"])                    # même formule que l'étape 7
    t["crete_a_crete"] = t[["cac_x", "cac_y", "cac_z"]].max(axis=1)       # l'axe le plus secoué
    # Sens du passage : la position x augmente-t-elle pendant le morceau ? (ligne orientée ouest → est)
    sens = df.groupby("morceau")["x_km"].agg(lambda s: "aller" if s.iloc[-1] >= s.iloc[0] else "retour")
    t = t.dropna(subset=["acceleration_moy"])                             # début de morceau sans accélération
    sortie = pd.DataFrame({
        "passage": t["morceau"].astype("int64"), "capteur": CAPTEUR, "troncon": t["portion"].astype("int64"),
        "pk_debut_m": (t["portion"] * 20).astype(float), "sens": t["morceau"].map(sens),
        "lat": t["lat"], "lon": t["lon"], "vitesse_moy": t["vitesse_moy"],
        "acceleration_moy": t["acceleration_moy"],
        "courbure": np.nan,                                               # pas encore calculée (facultative)
        "v_rms": t["v_rms"], "a_peak": t["a_peak"], "facteur_crete": t["a_peak"] / t["v_rms"],
        "crete_a_crete": t["crete_a_crete"], "duree_s": t["n"] / FREQ})
    return sortie.reset_index(drop=True)


def exces_par_passage(t):
    """Excès de chaque passage : V_rms / médiane des passages de même vitesse (10 km/h) et même régime."""
    t = t.copy()
    t["tranche"] = (t["vitesse_moy"] // 10) * 10
    t["regime"] = np.select([t["acceleration_moy"] < -SEUIL_ACC, t["acceleration_moy"] > SEUIL_ACC],
                            ["freinage", "acceleration"], "stable")
    groupe = t.groupby(["tranche", "regime"])["v_rms"]
    t["reference"] = groupe.transform("median").where(groupe.transform("size") >= MIN_REFERENCE)
    # Dispersion robuste de la référence (écart absolu médian × 1,4826 ≈ écart-type si la loi est normale)
    t["dispersion"] = groupe.transform(lambda s: 1.4826 * (s - s.median()).abs().median())
    t["exces"] = t["v_rms"] / t["reference"]
    return t.dropna(subset=["exces"])


def _tendance(x):
    """Vrai si le tronçon ne dépasse jamais le seuil dans la 1re moitié de ses passages (ordre du temps), mais au
    moins une fois sur deux dans la 2e moitié : la vibration s'installe (règle provisoire « se dégrade »)."""
    if len(x) < 4:
        return False
    depasse = (x.sort_values("passage")["exces"] > SEUIL_EXCES).to_numpy()
    moitie = len(depasse) // 2
    return (not depasse[:moitie].any()) and depasse[moitie:].mean() >= 0.5


def resultats_stat(e):
    """REMPLAÇANT de Ruth. r_j = part des passages au-dessus de 1,5 fois la référence ;
    seuil dépassé si r_j ≥ 0,5 ; type « récurrent » si dépassé, « choc » si un passage a un facteur de crête
    dans le 1 % le plus haut sans être récurrent, sinon « aucun » ;
    « se dégrade » (sorte PROPOSÉE à Ruth, décision C5 du 2026-12-06) : tronçon non récurrent, vu au moins
    4 fois, jamais au-dessus du seuil dans la 1re moitié de ses passages mais au moins une fois sur deux dans la
    2e moitié (règle provisoire, à remplacer par celle de Ruth) ;
    d_rel = Σ r_j · (V_rms en g)² · durée (formule du sujet, a déjà en g, cf. context.md) ;
    exces_median (colonne PROPOSÉE, décision C11) : excès médian du tronçon, qui donne les 3 niveaux ;
    rang : r_j décroissant puis excès médian décroissant (1 = le plus sollicité)."""
    seuil_choc = e["facteur_crete"].quantile(0.99)
    g = e.groupby("troncon")
    s = pd.DataFrame({"r_j": g["exces"].apply(lambda x: (x > SEUIL_EXCES).mean()),
                      "exces_median": g["exces"].median(), "passages": g.size(),
                      "crete_max": g["facteur_crete"].max(),
                      "tendance": g.apply(_tendance, include_groups=False),
                      "energie": g.apply(lambda x: (x["v_rms"] ** 2 * x["duree_s"]).sum(), include_groups=False)})
    s = s[s["passages"] >= MIN_PASSAGES].reset_index()
    s["seuil_depasse"] = s["r_j"] >= 0.5
    s["type"] = np.select([s["seuil_depasse"], s["tendance"], s["crete_max"] >= seuil_choc],
                          ["récurrent", "se dégrade", "choc"], "aucun")
    s["d_rel"] = s["r_j"] * s["energie"]
    s = s.sort_values(["r_j", "exces_median"], ascending=False)
    s["rang"] = np.arange(1, len(s) + 1, dtype="int64")
    s["capteur"] = CAPTEUR
    return s[list(contrats.CONTRATS["resultats_stat"]["colonnes"])].reset_index(drop=True)


def resultats_ia(e, troncons):
    """REMPLAÇANT de Maraoua. « Jumeau » naïf : la vibration prévue est la médiane des passages de même
    vitesse et même régime ; ecart_z = écart médian mesuré - prévu, en dispersions ; alerte si > 2 ;
    erreur_reconstruction = variabilité de l'excès entre passages (écart-type du log), alerte si dans les 5 %
    les plus hauts. Aucun autoencodeur ici : c'est seulement un format pour l'app."""
    e = e[e["troncon"].isin(troncons)].copy()
    e["z"] = (e["v_rms"] - e["reference"]) / e["dispersion"]
    g = e.groupby("troncon")
    r = pd.DataFrame({"v_rms_predit": g["reference"].median(), "ecart_z": g["z"].median(),
                      "erreur_reconstruction": g["exces"].apply(lambda x: float(np.log(x).std(ddof=0)))}).reset_index()
    r["alerte_niveau"] = r["ecart_z"] > 2
    r["alerte_forme"] = r["erreur_reconstruction"] >= r["erreur_reconstruction"].quantile(0.95)
    r["capteur"] = CAPTEUR
    return r[list(contrats.CONTRATS["resultats_ia"]["colonnes"])]


if __name__ == "__main__":
    dossier = RACINE / "data" / "essai"
    dossier.mkdir(parents=True, exist_ok=True)
    t = table_troncons()
    e = exces_par_passage(t)
    s = resultats_stat(e)
    i = resultats_ia(e, s["troncon"])
    for nom, table in [("table_troncons", t), ("resultats_stat", s), ("resultats_ia", i)]:
        problemes = contrats.verifier(table, nom)
        assert not problemes, problemes                   # on n'écrit jamais un fichier hors contrat
        table.to_parquet(dossier / f"{nom}.parquet", index=False)
        print(f"{nom} : {len(table)} lignes → data/essai/{nom}.parquet")
    print("tête du classement (essai) :", s.head(5)[["troncon", "r_j", "type"]].to_dict("records"))
