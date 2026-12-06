"""Lignes simulées du trajet 3D (page 5) : 2 autres lignes du réseau Idelis, pour montrer l'outil sur un réseau.

Demande de Melvyn (2026-12-06) : faire circuler 1 ou 2 véhicules sur d'autres lignes, en plus du train mesuré,
pour le réalisme. Les tracés sont RÉELS (app/donnees_ouvertes/reseau_idelis.csv, GTFS Idelis, Licence Ouverte 2.0) ;
la CIRCULATION est simulée : ces lignes n'ont aucun capteur, donc ni mesure ni alerte (la vue le dit en légende).

Même repère que le trajet (maquettes/maquette_trajet_3d.py) : longitude raccourcie par cos(latitude), km centrés
sur le trajet. On garde les 2 lignes qui ont le plus long morceau continu sur le plateau de la vue.
Écrit la clé « lignes_sim » dans app/static/vues_3d/trajet_3d.json (le reste du fichier ne change pas).
"""
import json
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
sys.path.insert(0, str(RACINE / "maquettes"))                 # même calcul que la vue validée
from maquette_trajet_anime_pau import preparer                 # noqa: E402

FICHIER = RACINE / "app" / "static" / "vues_3d" / "trajet_3d.json"
KM_PAR_DEGRE = 111.32                                          # identique à maquette_trajet_3d.py
NB_LIGNES = 2                                                  # « une ou deux » lignes en plus (Melvyn)


def plus_long_morceau(x, y, bx, by):
    """Plus long morceau continu de la polyligne qui reste sur le plateau (la vue coupe tout au bord)."""
    meilleur, cour = [], []
    for a, b in zip(x, y):
        if bx[0] <= a <= bx[1] and by[0] <= b <= by[1]:
            cour.append([round(float(a), 4), round(float(b), 4)])
        else:
            meilleur, cour = max(meilleur, cour, key=len), []
    return max(meilleur, cour, key=len)


def longueur(pts):
    """Longueur en km d'une polyligne (sert à choisir les lignes les plus visibles)."""
    p = np.array(pts)
    return float(np.hypot(*np.diff(p, axis=0).T).sum()) if len(p) > 1 else 0.0


def main():
    d = preparer()
    # Repère local : exactement celui de maquette_trajet_3d.py (centre du trajet, en km)
    x0, y0 = (d["xs"].min() + d["xs"].max()) / 2, (d["ys"].min() + d["ys"].max()) / 2
    donnees = json.loads(FICHIER.read_text(encoding="utf-8"))
    bx, by = donnees["plateau"]["x"], donnees["plateau"]["y"]
    candidates = []
    for nom, r in d["reseau"].sort_values(["ligne", "ordre"]).groupby("ligne"):
        if nom == "F":                                         # F = la ligne mesurée (le trajet lui-même)
            continue
        x = (r["lon"].to_numpy() * d["kx"] - x0) * KM_PAR_DEGRE
        y = (r["lat"].to_numpy() - y0) * KM_PAR_DEGRE
        pts = plus_long_morceau(x, y, bx, by)
        couleur = str(r["couleur_officielle"].iloc[0]).lstrip("#") or "FFFFFF"
        candidates.append({"nom": str(nom), "couleur": "#" + couleur, "pts": pts, "km": round(longueur(pts), 2)})
    # Pas de ligne rouge ou orange : ces couleurs sont réservées aux alertes de la vue (critique, à surveiller)
    def chaude(h):
        r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
        return r > 180 and g < 140 and b < 120
    candidates = [c for c in candidates if len(c["couleur"]) == 7 and not chaude(c["couleur"])]
    lignes = sorted(candidates, key=lambda c: c["km"], reverse=True)[:NB_LIGNES]
    donnees["lignes_sim"] = lignes
    FICHIER.write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
    print("lignes simulées :", [(c["nom"], c["couleur"], c["km"], len(c["pts"])) for c in lignes])


if __name__ == "__main__":
    main()
