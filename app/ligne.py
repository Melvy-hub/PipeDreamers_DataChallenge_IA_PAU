# -*- coding: utf-8 -*-
"""
ligne.py : le LANGAGE COMMUN de toute l'app (lieux, niveaux, sortes de tronçons, arrêts, zones).

Pourquoi un module à part : chaque page et chaque graphique parle de la même façon d'un endroit et de sa gravité.
Les règles viennent du registre (maquettes/REGISTRE_VALIDE.md, décisions de Melvyn du 2026-12-06) :
  - C3 : un lieu s'écrit « km 5,34 », comme sur les vues 3D figées (plus de « PK 5+340 ») ;
  - C4 : 3 niveaux, avec les seuils de la vue figée maquette_ligne_3d_troncons : « normal » sous 130 % de la
         normale, « à surveiller » de 130 à 145 %, « critique » au-delà (maquettes/maquette_ligne_3d_troncons.py,
         SEUIL_SURVEILLER et SEUIL_CRITIQUE) ;
  - C5 / G8 : 3 sortes de tronçons, chacune avec son mot et son pictogramme (charte.md §6) ;
  - arrêts et zones : même méthode que les maquettes 3D (maquette_vue_3d_vibrations.py), mais calculée à partir
    de la table des tronçons du contrat, pour fonctionner aussi avec les vrais fichiers.
Aucun calcul de Streamlit ici : ce module se teste seul (test_ligne.py).
"""
import numpy as np
import pandas as pd

import theme as t

SEUIL_SURVEILLER = 1.30      # 130 % de la normale (vue figée maquette_ligne_3d_troncons)
SEUIL_CRITIQUE = 1.45        # 145 %
ECART_ARRETS_M = 300         # deux fins de trajets à moins de 300 m = le même arrêt (maquettes 3D, étape 4.3)
ECART_ZONE_M = 60            # deux tronçons critiques à moins de 60 m = la même zone (maquettes 3D)

NIVEAUX = {  # nom → mot affiché, couleur de marque, couleur de texte sur fond clair
    "normal": {"mot": "normal", "couleur": t.NORMAL, "texte": t.TEXTE_2},
    "surveiller": {"mot": "à surveiller", "couleur": t.SURVEILLANCE, "texte": t.SURVEILLANCE_TEXTE},
    "critique": {"mot": "critique", "couleur": t.CRITIQUE, "texte": t.CRITIQUE_TEXTE},
}

# Sortes de tronçons (colonne « type » du contrat de Ruth) → mot de la maquette, pictogramme, couleur
SORTES = {
    "récurrent": {"libelle": "défaut installé", "icone": "cle", "couleur": t.CRITIQUE},
    "se dégrade": {"libelle": "se dégrade", "icone": "hausse", "couleur": t.SURVEILLANCE},
    "choc": {"libelle": "événement isolé", "icone": "oeil", "couleur": t.NORMAL},
}


def km(metres: float) -> str:
    """Lieu le long de la ligne, comme sur les vues 3D : 5 340 m → « km 5,34 »."""
    return f"km {metres / 1000:.2f}".replace(".", ",")


def niveau(exces: float) -> str:
    """Niveau d'un tronçon d'après son excès (vibration / normale à même vitesse) : normal, surveiller, critique."""
    if exces >= SEUIL_CRITIQUE:
        return "critique"
    if exces >= SEUIL_SURVEILLER:
        return "surveiller"
    return "normal"


def profil(troncons: pd.DataFrame, stat: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par tronçon : position (m, lat, lon), excès médian, niveau, verdict de Ruth, nombre de passages.

    L'excès vient de Ruth (colonne proposée « exces_median ») ; tant qu'elle ne la donne pas, on prend la
    vibration du tronçon rapportée à la médiane des tronçons parcourus à la même vitesse (même idée, plus simple),
    pour que l'app ne soit jamais vide. Les tronçons que Ruth ne classe pas restent « normal ».
    """
    tt = troncons.copy()
    tranche = (tt["vitesse_moy"] // 10) * 10
    tt["exces_simple"] = tt["v_rms"] / tt.groupby(tranche)["v_rms"].transform("median")
    p = tt.groupby("troncon").agg(pk_debut_m=("pk_debut_m", "first"), lat=("lat", "mean"), lon=("lon", "mean"),
                                  v_rms=("v_rms", "median"), passages=("passage", "nunique"),
                                  exces_simple=("exces_simple", "median")).reset_index()
    colonnes = [c for c in ["troncon", "seuil_depasse", "type", "r_j", "rang", "exces_median"] if c in stat.columns]
    p = p.merge(stat[colonnes].drop_duplicates("troncon"), on="troncon", how="left")
    if "exces_median" not in p:
        p["exces_median"] = np.nan
    # Seuls les tronçons que Ruth classe ont un niveau : un tronçon vu une ou deux fois n'est pas fiable
    # (il sortait « critique » sur un seul passage). Les autres restent « normal », excès non affiché.
    p["classe"] = p["troncon"].isin(stat["troncon"])
    p["exces"] = p["exces_median"].fillna(p["exces_simple"]).where(p["classe"])
    p["niveau"] = p["exces"].map(lambda x: "normal" if pd.isna(x) else niveau(x))
    p["seuil_depasse"] = p["seuil_depasse"].fillna(False).astype(bool)
    p["type"] = p["type"].fillna("aucun")
    return p.sort_values("pk_debut_m").reset_index(drop=True)


def arrets(troncons: pd.DataFrame) -> list[float]:
    """Arrêts de la ligne (m) : la fin de chaque passage, fins voisines (moins de 300 m) regroupées.

    Même méthode que les maquettes 3D (fin des vrais trajets), à partir de la table des tronçons : un passage
    finit là où le train s'est arrêté. On garde les deux sens (début et fin du passage), car un trajet commence
    aussi à un arrêt.
    """
    bouts = troncons.groupby("passage")["pk_debut_m"].agg(["min", "max"])
    fins = np.sort(np.concatenate([bouts["min"].to_numpy(), bouts["max"].to_numpy()]))
    groupes, courant = [], [fins[0]]
    for x in fins[1:]:
        if x - courant[-1] < ECART_ARRETS_M:
            courant.append(x)
        else:
            groupes.append(courant)
            courant = [x]
    groupes.append(courant)
    return [float(np.mean(g)) for g in groupes]


def zones(p: pd.DataFrame, n: int = 3) -> pd.DataFrame:
    """Zones critiques Z1, Z2… : tronçons critiques voisins (moins de 60 m) regroupés ; Z1 = la plus forte.

    Pourquoi des zones (maquettes 3D) : trois tronçons collés de 20 m forment un seul endroit pour un mainteneur.
    Rend : nom, debut_m, fin_m (fin du dernier tronçon), exces (le plus fort de la zone), troncons (liste).
    """
    fortes = p[p["exces"] >= SEUIL_CRITIQUE].sort_values("pk_debut_m")
    if fortes.empty:
        return pd.DataFrame(columns=["nom", "debut_m", "fin_m", "exces", "troncons"])
    groupe = (fortes["pk_debut_m"].diff() > ECART_ZONE_M).cumsum()
    z = fortes.groupby(groupe).agg(debut_m=("pk_debut_m", "min"), fin_m=("pk_debut_m", "max"),
                                   exces=("exces", "max"), troncons=("troncon", list))
    z["fin_m"] = z["fin_m"] + 20
    z = z.sort_values("exces", ascending=False).head(n).reset_index(drop=True)
    z.insert(0, "nom", [f"Z{k + 1}" for k in range(len(z))])
    return z
