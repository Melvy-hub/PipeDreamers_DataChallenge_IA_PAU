# -*- coding: utf-8 -*-
"""
preparer_vues_3d.py : écrit les chiffres des deux vues 3D validées dans app/static/vues_3d/vues_3d.json.

Pourquoi ce script : les vues 3D validées par Melvyn (maquettes/maquette_ligne_3d_troncons.py et
maquettes/maquette_metro_z1_3d.py) sont calculées sur les mesures brutes du boîtier B2-TM1. On NE RÉÉCRIT PAS
ces calculs : on appelle les fonctions des maquettes telles quelles (calculer_portions, zones_critiques,
analyser_zone, signal_le_long_de_la_voie, excès_par_regime) et on garde seulement ce que les vues affichent.
Le composant Three.js (app/vues_3d.py) lit ensuite ce fichier ; l'app ne relit jamais les données brutes.

Confidentialité : le fichier ne contient que des agrégats (excès par portion de 20 m, spectre moyen, enveloppe
d'un passage). Il est dans app/static/vues_3d, dossier exclu de Git.
Lancement, depuis la racine du projet :
    .venv/Scripts/python.exe app/preparation/preparer_vues_3d.py
"""
import json
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
sys.path.insert(0, str(RACINE / "maquettes"))               # les modules des maquettes validées

from maquette_vue_3d_vibrations import calculer_portions, zones_critiques, ETIRE_Y      # noqa: E402
from maquette_ligne_3d_troncons import regrouper, trace_lisse, SEUIL_CRITIQUE, SEUIL_SURVEILLER  # noqa: E402
from maquette_troncon_z1_3d import analyser_zone, signal_le_long_de_la_voie, AXES, SEUIL_FORT  # noqa: E402
from maquette_rame_z1_3d import excès_par_regime                                       # noqa: E402

SORTIE = RACINE / "app" / "static" / "vues_3d" / "vues_3d.json"


def arrondi(valeurs, n=4):
    """Liste de nombres arrondis (fichier plus léger, précision largement suffisante pour le dessin)."""
    return [None if not np.isfinite(v) else round(float(v), n) for v in valeurs]


def vue_ligne():
    """Chiffres de maquette_ligne_3d_troncons : portions, trace lissée, arrêts, zones critiques et à surveiller."""
    portions, arrets = calculer_portions()
    arrets = arrets.reset_index(drop=True)
    critiques = zones_critiques(portions)
    surveiller = regrouper(portions, SEUIL_SURVEILLER, SEUIL_CRITIQUE)
    xs, ys = trace_lisse(portions)
    return {
        "etire_y": ETIRE_Y, "seuil_critique": SEUIL_CRITIQUE, "seuil_surveiller": SEUIL_SURVEILLER,
        "portions": {"x": arrondi(portions["x_km"]), "y": arrondi(portions["y_km"]),
                     "exces": arrondi(portions["exces"], 3), "passages": [int(n) for n in portions["passages"]]},
        "trace": {"x": arrondi(xs), "y": arrondi(ys)},
        "arrets": {"x": arrondi(arrets["x_km"]), "y": arrondi(arrets["y_km"])},
        "critiques": [{"nom": f"Z{i + 1}", "debut": round(float(z.debut), 4), "fin": round(float(z.fin), 4),
                       "x": round(float(z.x), 4), "y": round(float(z.y), 4), "exces": round(float(z.exces), 3)}
                      for i, z in critiques.iterrows()],
        "surveiller": [{"debut": round(float(z.debut), 4), "fin": round(float(z.fin), 4),
                        "exces": round(float(z.exces), 3)} for _, z in surveiller.iterrows()],
    }


def vue_rame():
    """Chiffres de maquette_metro_z1_3d : tuiles, rails de la fenêtre, enveloppe, spectre, coupe, décision."""
    portions, q, _ = excès_par_regime()
    d = analyser_zone()
    z1 = list(d["numeros"])                                  # portions de la zone Z1 (même calcul que la maquette)
    debut_m, fin_m = z1[0] * 20, (z1[-1] + 1) * 20
    pz = q[q.index.get_level_values("portion").isin(z1)]
    par_passage = pz.groupby(level="morceau")["exces"].mean()
    forts, total = int((par_passage > SEUIL_FORT).sum()), len(par_passage)
    exces_z1 = float(portions.loc[[n for n in z1 if n in portions.index], "exces"].max())
    # Fenêtre de voie : formule de la maquette, la rame (≈ 89 m) placée pour que notre moteur soit sur la portion
    # la plus forte, puis 4 m avant et 6 m après la rame
    pire = int(portions.loc[[n for n in z1 if n in portions.index], "exces"].idxmax())
    longueurs = [18.0, 17.0, 17.0, 17.0, 18.0]                        # DM1 M1 T M2 DM2 (maquette)
    u_notre_relatif = sum(longueurs[:4]) + 0.8 * 4 + 2.8 + 0.5      # DM2 : bogie B2 à 2,8 m, TM1 à +0,5 m
    depart = pire * 20 + 10 - u_notre_relatif
    fen0, fen1 = int(depart - 4), int(np.ceil(depart + sum(longueurs) + 0.8 * 4 + 6))
    p = signal_le_long_de_la_voie(d["df"], d["representatif"], fen0 / 1000, fen1 / 1000)
    pas = max(len(p) // 500, 1)                              # ~500 points par axe : assez pour une courbe nette
    enveloppe = {a: arrondi(p["env_" + a].to_numpy()[::pas]) for a in AXES}
    rails = {str(n): round(float(portions.loc[n, "exces"]), 3)
             for n in range(fen0 // 20, fen1 // 20 + 1) if n in portions.index}
    # Coupe : 0,25 s autour du pic de l'axe le plus secoué (maquette « Comment ça bouge ? »)
    pic = p["env_accy1"].to_numpy().argmax()
    morceau = p.iloc[max(pic - 25, 0): pic + 25]
    dans = p.index[(p["s_km"] >= debut_m / 1000) & (p["s_km"] <= fin_m / 1000)]
    rms = {a: float(np.sqrt((p.loc[dans, a] ** 2).mean())) for a in AXES}
    garde = d["f"] <= 100
    return {
        "debut_m": debut_m, "fin_m": fin_m, "fen0_m": fen0, "fen1_m": fen1, "depart_m": round(depart, 2), "exces": round(exces_z1, 3),
        "forts": forts, "total": total, "seuil_fort": SEUIL_FORT,
        "rails": rails, "s_km": arrondi(p["s_km"].to_numpy()[::pas], 5), "enveloppe": enveloppe,
        "spectre": {"f": arrondi(d["f"][garde], 2), "zone": arrondi(d["e_zone"][garde], 8),
                    "ailleurs": arrondi(d["e_ailleurs"][garde], 8), "rapport_bande": round(float(d["rapport_bande"]), 1),
                    "vitesses": [round(float(v)) for v in d["vitesses"]]},
        "coupe": {"x": arrondi(morceau["accx1"]), "y": arrondi(morceau["accy1"])},
        "rms": {a[-2]: round(v, 3) for a, v in rms.items()},
    }


def vues_rame_par_zone():
    """Solution B (Melvyn, 2026-12-06) : une rame par zone du trajet animé, pour que le zoom et la décision
    correspondent à la zone de l'alerte cliquée. Bornes = celles du trajet (app/static/vues_3d/trajet_3d.json),
    seule référence ; chiffres recalculés sur le même fichier brut (boîtier M1-B2-TM1), même méthode que vue_rame."""
    zones = json.loads((RACINE / "app" / "static" / "vues_3d" / "trajet_3d.json").read_text(encoding="utf-8"))["zones"]
    portions, q, _ = excès_par_regime()
    longueurs = [18.0, 17.0, 17.0, 17.0, 18.0]                        # DM1 M1 T M2 DM2 (maquette)
    u_notre_relatif = sum(longueurs[:4]) + 0.8 * 4 + 2.8 + 0.5      # DM2 : bogie B2 à 2,8 m, TM1 à +0,5 m
    rames = {}
    for z in zones:
        numeros = list(range(int(z["debut_m"]) // 20, int(z["fin_m"]) // 20))     # fin = bout du dernier tronçon
        presents = [n for n in numeros if n in portions.index]
        pz = q[q.index.get_level_values("portion").isin(numeros)]
        par_passage = pz.groupby(level="morceau")["exces"].mean()
        pire = int(portions.loc[presents, "exces"].idxmax())
        depart = pire * 20 + 10 - u_notre_relatif                   # notre moteur posé sur la portion la plus forte
        fen0, fen1 = int(depart - 4), int(np.ceil(depart + sum(longueurs) + 0.8 * 4 + 6))
        rames[z["nom"]] = {
            "nom": z["nom"], "debut_m": int(z["debut_m"]), "fin_m": int(z["fin_m"]), "depart_m": round(depart, 2),
            "exces": round(float(portions.loc[presents, "exces"].max()), 3),
            "forts": int((par_passage > SEUIL_FORT).sum()), "total": int(len(par_passage)), "seuil_fort": SEUIL_FORT,
            "rails": {str(n): round(float(portions.loc[n, "exces"]), 3)
                      for n in range(fen0 // 20, fen1 // 20 + 1) if n in portions.index}}
    return rames


if __name__ == "__main__":
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    donnees = {"ligne": vue_ligne(), "rame": vue_rame(), "rames": vues_rame_par_zone()}
    SORTIE.write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
    print(f"{SORTIE.name} : {SORTIE.stat().st_size // 1024} Ko ; zones {[z['nom'] for z in donnees['ligne']['critiques']]}"
          f" ; Z1 ×{donnees['rame']['exces']} à {donnees['rame']['forts']} sur {donnees['rame']['total']}")
