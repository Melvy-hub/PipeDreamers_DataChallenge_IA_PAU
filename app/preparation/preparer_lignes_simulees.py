"""SIMULATION : lignes 6, 14 et 8 du trajet 3D (page 5). AUCUNE MESURE N'EXISTE POUR CES LIGNES.

Seule la ligne F est mesurée (jeu Alstom). Ici : tracé réel (Idelis), mais mouvement, vibrations, réactions du
datalogger et alertes SIMULÉS (profil_demo), pour montrer le produit déployé sur un réseau. Le caractère simulé est
écrit dans ce code et dans le README, et dit à l'oral ; il n'est volontairement pas affiché dans l'application.

Lignes simulées du trajet 3D (page 5) : 2 autres lignes du réseau Idelis, pour montrer l'outil sur un réseau.

Demande de Melvyn (2026-12-06) : faire circuler 1 ou 2 véhicules sur d'autres lignes, en plus du train mesuré,
pour le réalisme. Les tracés sont RÉELS (app/donnees_ouvertes/reseau_idelis.csv, GTFS Idelis, Licence Ouverte 2.0) ;
la CIRCULATION et les VIBRATIONS sont simulées : ces lignes n'ont aucun capteur (voir profil_demo).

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
NB_LIGNES = 3                                                  # 3 lignes en plus de F (Melvyn : une de plus, sans surcharger)
PAS_KM = 0.02                                                  # un point tous les 20 m, comme les tronçons
ECART_KM = 0.09                                                # décalage d'une ligne qui longe une autre (≈ 1 rame)
PROCHE_KM = 0.12                                               # en deçà, deux tracés sont « dans la même rue »
LIBRE_KM = 0.20                                                # écart minimal entre deux voies : une voiture dessinée fait ≈ 190 m à l'échelle de la carte
SEUIL_SURVEILLER, SEUIL_CRITIQUE = 1.30, 1.45                  # mêmes seuils que la ligne F (app/ligne.py)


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


def reechantillonner(pts, pas):
    """Points régulièrement espacés de « pas » km le long de la polyligne (vitesse et couleurs homogènes)."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    t = np.arange(0, d[-1], pas)
    return np.c_[np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])]


def decaler(pts, autres, cote):
    """Décale le tracé sur le côté là où il passe trop près d'une ligne déjà posée (voies parallèles).

    Sans cela, deux lignes qui empruntent la même rue se superposent et leurs rames se traversent (remarque des
    collègues de Melvyn). Pour chaque point, on essaie les décalages 0, ±1 et ±2 « voies » (ECART_KM), côté préféré
    d'abord, et on garde le premier qui laisse au moins LIBRE_KM avec toutes les lignes déjà posées (sinon celui qui
    éloigne le plus). Le décalage est ensuite lissé (moyenne glissante) pour éviter les marches.
    """
    tout = np.vstack(autres)
    direction = np.gradient(pts, axis=0)
    normale = np.c_[-direction[:, 1], direction[:, 0]]
    normale /= np.maximum(np.hypot(*normale.T), 1e-9)[:, None]
    essais = [0, cote, -cote, 2 * cote, -2 * cote]
    choix = []
    for p, nrm in zip(pts, normale):
        dist = [np.hypot(*(tout - (p + e * ECART_KM * nrm)).T).min() for e in essais]
        bon = next((e for e, dd in zip(essais, dist) if dd >= LIBRE_KM), essais[int(np.argmax(dist))])
        choix.append(bon)
    decal = np.convolve(np.array(choix, float), np.ones(7) / 7, mode="same")
    return pts + ECART_KM * decal[:, None] * normale


def portion_libre(pts, autres):
    """Plus longue portion du tracé qui reste à au moins LIBRE_KM de toutes les lignes déjà posées.

    Les rames de démonstration font l'aller-retour sur cette portion seulement : elles ne croisent jamais une autre
    ligne, donc aucune collision n'est possible, quel que soit le moment (une logique d'attente aux carrefours ne
    suffisait pas : la ligne F, qui rejoue les mesures, ne s'arrête jamais).
    """
    tout = np.vstack(autres)
    libre = np.array([np.hypot(*(tout - p).T).min() >= LIBRE_KM for p in pts])
    meilleur, debut = (0, 0), None
    for i, ok in enumerate(np.r_[libre, False]):
        if ok and debut is None:
            debut = i
        elif not ok and debut is not None:
            if i - debut > meilleur[1] - meilleur[0]:
                meilleur = (debut, i)
            debut = None
    return pts[meilleur[0]:meilleur[1]]


def profil_demo(n, graine):
    """Profil de vibration de DÉMONSTRATION (aucune mesure sur ces lignes) : bruit autour de 1, une zone à
    surveiller et une zone critique, pour montrer le même comportement que la ligne mesurée. Graine fixe :
    la démonstration est identique à chaque chargement. Documenté dans le README."""
    rng = np.random.default_rng(graine)
    exces = 1 + np.convolve(rng.normal(0, 0.08, n), np.ones(5) / 5, mode="same")
    def bosse(centre, largeur, haut):
        i = np.arange(n)
        return haut * np.exp(-0.5 * ((i - centre) / largeur) ** 2)
    c_crit, c_surv = int(n * (0.62 if graine % 2 == 0 else 0.35)), int(n * (0.3 if graine % 2 == 0 else 0.7))
    exces += bosse(c_crit, 2.5, 0.62 + 0.08 * graine) + bosse(c_surv, 3, 0.36)
    for frac in (0.12, 0.48, 0.85):                            # 3 passages à 130-140 % en plus (le boîtier réagit)
        exces += bosse(int(n * frac), 4, 0.34)
    niveau = np.where(exces >= SEUIL_CRITIQUE, "critique", np.where(exces >= SEUIL_SURVEILLER, "surveiller", "normal"))
    crit = np.flatnonzero(niveau == "critique")
    zone = {"j0": int(crit.min()), "j1": int(crit.max()), "exces": round(float(exces[crit].max()), 3),
            "debut_m": int(crit.min() * PAS_KM * 1000), "fin_m": int((crit.max() + 1) * PAS_KM * 1000)}
    return {"exces": [round(float(e), 3) for e in exces], "niveau": niveau.tolist(), "zone": zone}


def rame_demo(c, graine):
    """SIMULATION : données du zoom « Voir la rame » pour une ligne sans mesure, au format de vues_3d.json (rames).

    Même géométrie que le calcul réel (preparer_vues_3d.vues_rame_par_zone) : notre moteur posé sur la portion la plus
    forte de la zone, rails colorés par le profil de démonstration. Le nombre de passages forts est fixé (pas de
    passages mesurés) : 5 sur 8 et 6 sur 8, pour montrer une zone « répétée » comme Z1.
    """
    z, exces = c["zone"], c["exces"]
    longueurs = [18.0, 17.0, 17.0, 17.0, 18.0]                 # mêmes voitures que la rame réelle
    u_notre = sum(longueurs[:4]) + 0.8 * 4 + 2.8 + 0.5
    pire = max(range(z["j0"], z["j1"] + 1), key=lambda i: exces[i])
    depart = pire * 20 + 10 - u_notre
    fen0, fen1 = int(depart - 4), int(np.ceil(depart + sum(longueurs) + 0.8 * 4 + 6))
    rails = {str(n): exces[n] for n in range(max(fen0 // 20, 0), min(fen1 // 20 + 1, len(exces)))}
    forts = 5 + graine % 2
    return {"nom": f"ligne {c['nom']}", "ligne": c["nom"], "couleur": c["couleur"], "sim": True,
            "debut_m": z["debut_m"], "fin_m": z["fin_m"], "depart_m": round(depart, 2), "exces": z["exces"],
            "forts": forts, "total": 8, "seuil_fort": 1.5, "rails": rails}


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
        # rouge ou orange (alertes) ; jaune (se confond avec l'ambre « à surveiller » de la ligne F) ; trop sombre
        # (invisible sur le fond bleu nuit de la carte : luminance relative sous 0,4, sauf le violet de la ligne 14
        # déjà validé par Melvyn, assez saturé pour se voir)
        sombre = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 < 0.4 and not (b > 100 and r > 100)
        return (r > 180 and g < 140 and b < 120) or (r > 200 and g > 150 and b < 100) or sombre
    candidates = [c for c in candidates if len(c["couleur"]) == 7 and not chaude(c["couleur"])]
    lignes = sorted(candidates, key=lambda c: c["km"], reverse=True)[:NB_LIGNES]
    trace_f = np.c_[donnees["trace"]["x"], donnees["trace"]["y"]]
    deja = [trace_f]                                           # lignes déjà posées : on s'en écarte
    for k, c in enumerate(lignes):
        pts = reechantillonner(np.array(c["pts"]), PAS_KM)
        pts = decaler(pts, deja, cote=1 if k % 2 == 0 else -1)
        pts = portion_libre(pts, deja)                          # aucune rencontre possible avec une autre rame
        deja.append(pts)
        c["pts"] = [[round(float(x), 4), round(float(y), 4)] for x, y in pts]
        c.update(profil_demo(len(pts), graine=k))
        c["rame"] = rame_demo(c, graine=k)                         # SIMULATION : zoom et décision de démo
    donnees["lignes_sim"] = lignes
    FICHIER.write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
    print("lignes simulées :", [(c["nom"], c["couleur"], c["km"], len(c["pts"]), c["zone"]) for c in lignes])


if __name__ == "__main__":
    main()
