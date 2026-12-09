# -*- coding: utf-8 -*-
"""
preparer_supervision.py : chiffres de la page « Les données » (supervision des capteurs, maquette v6 validée par
Melvyn le 2026-12-09).

DONNÉES RÉELLES uniquement, aucune simulation (choix de Melvyn pour cette page).
Chiffre principal : PART DE LA VOIE MESURÉE par chaque capteur. Un tronçon de 20 m compte comme mesuré sur un trajet
s'il figure dans la table des passages de l'équipe (stat_par_passage) pour ce capteur et ce trajet ; la référence est
l'ensemble des tronçons du sens parcouru (275 par sens).
Pourquoi pas « mesures reçues / mesures attendues » (essayé d'abord) : ce calcul comptait les arrêts du train comme
des pertes. Au trajet 6, les 2 capteurs du bogie B2 « perdaient » 2,6 min, mais le train était à l'arrêt (vitesse GPS 0,
B1-TM2 enregistrait) : un arrêt n'apprend rien sur la voie, il ne doit pas faire baisser le chiffre.

Entrée (locale, jamais dans Git) : data/interim/stat_par_passage.parquet.
Sortie (versionnée, agrégats seulement, comme trajet_3d.json) : app/static/vues_3d/supervision.json.
Lancer : .venv/Scripts/python.exe app/preparation/preparer_supervision.py
"""
import json
from pathlib import Path

import pandas as pd

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
PASSAGES = RACINE / "data" / "interim" / "stat_par_passage.parquet"
SORTIE = RACINE / "app" / "static" / "vues_3d" / "supervision.json"
TRAIN, VOITURE = "2", "M1"            # d'après le nom des fichiers bruts (« Metro de Pau … 2 M1-B2-TM1.csv »)


def plus_long_trou(manquants: list, pk: pd.Series) -> list | None:
    """Plus longue suite de tronçons consécutifs non mesurés, en [PK début, PK fin] ; None si rien ne manque.
    Sert à dire OÙ la voie n'a pas été mesurée (un pourcentage seul ne le dit pas)."""
    meilleur, courant = [], []
    for t in sorted(manquants):
        courant = courant + [t] if courant and t == courant[-1] + 1 else [t]   # suite interrompue : on repart
        meilleur = courant if len(courant) > len(meilleur) else meilleur
    return [int(pk[meilleur].min()), int(pk[meilleur].max())] if meilleur else None


def calculer() -> dict:
    """Part de la voie mesurée par capteur, globale et par trajet (heure de départ, sens, %, plus long trou)."""
    p = pd.read_parquet(PASSAGES, columns=["capteur", "trajet", "sens", "troncon", "pk", "debut"])
    # Tronçons de chaque sens, avec leur PK médian : c'est la référence « 100 % » d'un trajet dans ce sens
    voie = {sens: g.groupby("troncon")["pk"].median() for sens, g in p.groupby("sens")}
    capteurs = {}
    for cap, gc in p.groupby("capteur"):
        trajets, vus, dus = [], 0, 0
        for _, g in gc.groupby("trajet"):
            sens = g["sens"].iloc[0]
            ref = voie[sens]
            mesures = set(g["troncon"]) & set(ref.index)
            trajets.append(dict(depart=g["debut"].min().strftime("%H:%M"),       # heure de Paris (comme stat_par_passage)
                                est=bool(sens > 0),                               # sens +1 = PK croissants = vers l'est
                                part=round(100 * len(mesures) / len(ref)),
                                trou=plus_long_trou([t for t in ref.index if t not in mesures], ref)))
            vus, dus = vus + len(mesures), dus + len(ref)
        capteurs[cap] = dict(part=round(100 * vus / dus), trajets=trajets)
    jour = p["debut"].min().strftime("%d/%m/%Y")
    return dict(jour=jour, train=TRAIN, voiture=VOITURE, troncons_par_sens=len(next(iter(voie.values()))),
                capteurs=capteurs)


def main() -> None:
    """Calcule et écrit supervision.json (agrégats seulement : aucune mesure brute)."""
    d = calculer()
    SORTIE.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("supervision.json :", {k: f"{v['part']} %" for k, v in d["capteurs"].items()}, "·", d["jour"])


if __name__ == "__main__":
    main()
