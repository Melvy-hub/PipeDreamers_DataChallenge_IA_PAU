# -*- coding: utf-8 -*-
"""
donnees.py : le SEUL module de l'app qui sait d'où viennent les chiffres.

Pourquoi (modèle repris de Factur-Ahead, dashboard/data.py) : les pages demandent « les résultats
statistiques », « les résultats de l'IA »… et ne lisent jamais un fichier elles-mêmes. Brancher les vrais
résultats de Ruth et de Maraoua = déposer leurs fichiers à l'endroit prévu, sans toucher aux pages.

Règle de choix, pour chaque fichier du contrat (voir contrats.py) :
  1. le vrai fichier existe (ex. data/resultats/resultats_stat.parquet) → on le lit ;
  2. sinon, le fichier d'essai data/essai/<nom>.parquet → on le lit et on le signale (essai = True),
     pour que l'app affiche un bandeau « données d'essai » (règle d'honnêteté) ;
  3. aucun des deux → erreur claire : quel fichier manque, et qui le produit.
La conformité au contrat est toujours vérifiée ; les problèmes sont rendus, pas cachés.

Pourquoi pas de cache ici : ce module reste du pandas pur, testable sans Streamlit. La mise en cache
(st.cache_data) se fait dans l'app, autour de tout_charger().
"""
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

import contrats

# Racine du projet : le dossier qui contient app/ (les chemins des contrats partent de là).
RACINE = Path(__file__).resolve().parents[1]
DOSSIER_ESSAI = "data/essai"


@dataclass
class Lot:
    """Une table chargée, avec ce qu'il faut savoir pour l'afficher honnêtement."""
    nom: str                                         # nom du contrat (ex. « resultats_stat »)
    table: pd.DataFrame
    essai: bool                                      # True = fichier d'essai, pas encore le vrai résultat
    chemin: Path                                     # fichier réellement lu
    problemes: list[str] = field(default_factory=list)   # écarts au contrat (vide = conforme)


def charger(nom: str, racine: Path = RACINE) -> Lot:
    """Charge un fichier du contrat : le vrai s'il existe, sinon l'essai ; vérifie le contrat."""
    contrat = contrats.CONTRATS[nom]
    vrai = Path(racine) / contrat["fichier"]
    essai = Path(racine) / DOSSIER_ESSAI / f"{nom}.parquet"
    if vrai.exists():
        chemin, est_essai = vrai, False
    elif essai.exists():
        chemin, est_essai = essai, True
    else:
        raise FileNotFoundError(f"{nom} introuvable : ni {vrai} (produit par {contrat['produit_par']}), "
                                f"ni le fichier d'essai {essai}")
    table = pd.read_parquet(chemin)
    return Lot(nom, table, est_essai, chemin, contrats.verifier(table, nom))


def tout_charger(racine: Path = RACINE) -> dict[str, Lot]:
    """Les trois fichiers du contrat, dans un dictionnaire {nom: Lot}."""
    return {nom: charger(nom, racine) for nom in contrats.CONTRATS}
