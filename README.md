# PipeDreamers — Data Challenge ALSTOM × IA PAU 2026

**Détecter les défauts de voie à partir des vibrations et des chocs mesurés sur les moteurs du métro de Pau.**

> 🚇 **Application de résultats, en ligne :** https://pipe-dreamers-challenge-data-ia-pau.streamlit.app
>
> Code de l'application : branche `visualisation-streamlit`, dossier `app/`.

Des boîtiers (DataLogger) fixés près des moteurs enregistrent l'accélération à 200 Hz et la position GPS à 10 Hz. À partir de ces mesures, ce projet cherche **où**, sur la voie, les moteurs subissent des vibrations ou des chocs anormaux, **quand** ils ont été observés, et **à quel point c'est sûr**, sans aucune étiquette de défaut.

---

## Résultat en bref

Deux approches indépendantes, une **méthode statistique** et une **méthode IA**, convergent vers les mêmes zones :

| Zone | Méthode statistique | Méthode IA | Boîtiers | Conclusion |
| --- | --- | --- | --- | --- |
| **PK 5 400 à 5 460 m, deux sens** (juste avant le terminus est) | critique (2 à 5 fois l'attendu, chocs jusqu'à 2,5 g) | priorité 1 (vibration 2 à 5 fois l'attente, pic jusqu'à 9 fois, chocs jusqu'à 3 g) | les 3 | **défaut de voie, priorité 1** ; chocs en plusieurs points, probablement un appareil de voie |
| **PK 1 840 m, vers l'ouest** | non signalé | priorité 1 (vibration 1,8 fois, chocs 3 fois l'attente, à chaque trajet) | les 3 | **défaut probable**, vu seulement par l'IA ; choc localisé au PK 1 847 m, à 5 m près |
| PK 1 200 m, vers l'est | à surveiller | normal | B1-TM2 seul | lié à la position du capteur B1, pas à la voie |
| Station intermédiaire (PK 2 860 à 2 880 m), PK 4 200 m | — | priorité 2 (chocs répétés modérés) | 2 ou 3 | à inspecter après la priorité 1 |

Le PK (point kilométrique) est la distance en mètres depuis le terminus ouest, le long d'un tracé commun aux trois boîtiers.

---

## Les données

| Fichier | Rame | Voiture | Position | Moteur |
| --- | --- | --- | --- | --- |
| `Metro de Pau 1970-01-01 2 M1-B1-TM2.csv` | 2 | M1 | B1 | TM2 |
| `Metro de Pau 2026-08-25 2 M1-B2-TM1.csv` | 2 | M1 | B2 | TM1 |
| `Metro de Pau 2026-08-25 2 M1-B2-TM2.csv` | 2 | M1 | B2 | TM2 |

Les trois boîtiers ont enregistré **la même soirée** (24 août 2026, environ 22 h 40 à 0 h 35) sur **la même rame**. Le nom « 1970-01-01 » est une erreur de date : les mesures datent bien du 24 août.

Points d'attention relevés pendant l'exploration :

- la colonne `time` recule parfois et contient des doublons : l'heure est **reconstruite à partir de `sync_point`** (blocs de 0,1 s contenant 20 mesures) ;
- la vitesse GPS contient des valeurs impossibles (jusqu'à 320 km/h), retirées ;
- les boîtiers B2 n'enregistrent qu'au-dessus d'environ 20 km/h ; B1-TM2 enregistre aussi à l'arrêt ;
- un décalage d'environ 1 g sur un axe, retiré par un filtre passe-haut à 2 Hz ;
- sur B2-TM2, 6 % des secondes sont incohérentes (le GPS avance alors que le capteur ne mesure aucune vibration) : elles sont écartées.

> **Confidentialité** : les données Alstom sont marquées *Restricted*. Elles ne sont **pas** dans ce dépôt et ne doivent jamais y être ajoutées (CSV, ZIP, cartes HTML, tableaux de résultats). Le `.gitignore` bloque tout par défaut et n'autorise que les notebooks, les README, `requirements.txt` et quelques figures.

---

## Organisation du dépôt

```
PipeDreamers_DataChallenge_IA_PAU/
├── README.md                        ← ce fichier : vue d'ensemble du projet
├── requirements.txt                 ← dépendances Python
├── notebooks/                       ← 1. exploration des données
│   ├── exploitation_donnees_1970_1.ipynb
│   ├── analyse_par_distance_donnees_1970.ipynb
│   ├── Exploration_TM2.ipynb
│   └── outputs_TM2/                 ← figures de l'exploration B2-TM2
├── notebook_methode_statistique/    ← 2. méthode statistique
│   ├── methode_statistique_1970.ipynb
│   ├── methode_statistique_2026_B2-TM1.ipynb
│   ├── methode_statistique_2026_B2-TM2.ipynb
│   └── methode_statistique_tous_fichiers.ipynb
└── notebook_methode_IA/             ← 3. méthode IA
    ├── README.md                    ← détail de la méthode IA et de ses résultats
    ├── methode_IA_1970.ipynb
    ├── methode_IA_2026_B2-TM1.ipynb
    ├── methode_IA_2026_B2-TM2.ipynb
    ├── methode_IA_tous_fichiers.ipynb
    ├── Methode_IA_jumeaux_numeriques.ipynb   ← méthode IA finale
    └── Banc_essai_methodes_IA.ipynb          ← comparaison de 10 méthodes
```

---

## La démarche

### 1. Exploration (`notebooks/`)

| Notebook | Contenu |
| --- | --- |
| `exploitation_donnees_1970_1.ipynb` | qualité des données du boîtier B1-TM2 : reconstruction de l'heure, trous, vitesses GPS impossibles, bruit de fond, spectres, filtrage, détection des chocs, lien vitesse-vibration |
| `analyse_par_distance_donnees_1970.ipynb` | passage du temps à la **distance** : tracé de référence, PK, stations (PK 30, 2 870, 5 510 m), passages, répétabilité le long de la ligne |
| `Exploration_TM2.ipynb` | exploration du boîtier B2-TM2 : enregistrement au-dessus de 20 km/h, contrôle de cohérence GPS/accéléromètre, raie de rotation f ≈ 0,77 × v, résonance vers 59 Hz, première carte des vibrations anormales |

Constat commun : la vibration dépend d'abord de la **vitesse**, et une partie est mécaniquement normale (rotation, résonances). Il faut donc juger chaque mesure **par rapport à ce qui est normal dans les mêmes conditions**.

### 2. Méthode statistique (`notebook_methode_statistique/`)

- Tronçons de 20 m le long du PK ; une ligne = un boîtier × un trajet × un tronçon.
- Normalisation des boîtiers (B1-TM2 mesure environ 9 % de moins que les B2).
- Vibration rapportée à une courbe commune V_rms ≈ a × vitesse^b, régimes de fonctionnement (courant, freinage, fortes vibrations, chocs).
- Indicateurs par tronçon (V_rms relatif, part de passages forts `R_j`, chocs `R_choc`, nombre de boîtiers concernés) et niveau de criticité (critique, à surveiller, normal).
- Une version par fichier et une version **tous fichiers** (jusqu'à 12 passages par tronçon).

Résultat : **5 tronçons critiques, tous entre les PK 5 400 et 5 460 m, sur les deux voies, vus par les trois boîtiers**. Le PK 1 200 m, critique avec le seul fichier 1970, est lié à la position du capteur B1.

### 3. Méthode IA (`notebook_methode_IA/`)

**Notebooks de Ruth** (`methode_IA_*.ipynb`) : Random Forest et XGBoost prédisent la vibration normale à partir des conditions ; validation par trajet, test sur un trajet et sur un capteur jamais vus ; « apprendre le normal » en retirant les 5 % de passages les plus forts ; comparaison avec la statistique. Ils font ressortir le PK 5 400 m et le **PK 1 840 m vers l'ouest**.

**Méthode IA finale** (`Methode_IA_jumeaux_numeriques.ipynb`) :

- **Deux jumeaux numériques XGBoost**, l'un pour la vibration moyenne (V_rms), l'autre pour le pic (a_peak), avec une contrainte de monotonie sur la vitesse. Ils prennent en entrée la vitesse, l'accélération, la pente, la courbure, le sens et le boîtier, **jamais la position**.
- Un **autoencodeur spectral** (réseau de neurones scikit-learn) détecte les vibrations de **forme** inhabituelle.
- **Validation sur des portions de voie jamais vues** (blocs de 500 m cachés à l'entraînement) : R² de 0,61 sur log(V_rms), contre 0,31 pour la vitesse seule. Le score « par trajet » (environ 0,78) est optimiste, car le modèle a déjà vu les mêmes endroits.
- **Preuve sans étiquettes** : les écarts d'un même tronçon se répètent d'un passage à l'autre (corrélation 0,84 à 0,91) et entre deux bogies indépendants (0,48 à 0,72).
- **Priorités d'inspection, avec le où et le quand** de chaque passage anormal.
- Fonction **`analyser()`** prête pour le dataset 2 : elle reconstruit le tracé à partir des nouveaux fichiers et applique les modèles sans réentraînement.

**Banc d'essai** (`Banc_essai_methodes_IA.ipynb`) : 10 méthodes comparées sur les mêmes données. Elles sont évaluées sur la répétabilité, la stabilité et l'indépendance à la vitesse, ainsi que sur **30 tests de défauts simulés** (vibration, choc, nouvelle fréquence). La **combinaison jumeaux + autoencodeur** arrive première (84/100, précision moyenne 0,89 ± 0,03), loin devant la méthode statistique (34/100). Le banc d'essai comprend aussi une typologie des anomalies (mélange gaussien) et la localisation des chocs à 3 ou 4 m près.

Le détail est dans [`notebook_methode_IA/README.md`](notebook_methode_IA/README.md).

### Comment les deux méthodes se complètent

- La **statistique** est simple et lisible ; elle confirme et priorise la zone à chocs répétés (PK 5 400 m).
- L'**IA** juge chaque tronçon par rapport à ce qui est normal **dans ses conditions** (vitesse, freinage, courbe). Elle trouve le PK 1 840 m, que la statistique ne voit pas, et détecte les chocs, que la statistique manque.
- **Croiser les boîtiers** élimine les fausses alertes propres à un capteur (PK 1 200 m) ou à un passage.

---

## Lancer les notebooks

1. **Installer les dépendances** (Python 3.11 ou plus récent, 64 bits) :

   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # Windows ; sous macOS / Linux : source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Placer les données**, sans jamais les ajouter à Git :
   - notebooks d'exploration, méthode statistique et notebooks IA de Ruth : dans un dossier `data/` à la racine du dépôt (les résultats sont écrits dans `resultats/`) ;
   - `Exploration_TM2.ipynb`, `Methode_IA_jumeaux_numeriques.ipynb` et `Banc_essai_methodes_IA.ipynb` : indiquer le dossier des CSV dans la variable `DATA_DIR` de la première cellule de code (les sous-dossiers sont parcourus).

3. **Lancer Run All.** Durées indicatives : environ 3 minutes pour la méthode IA finale, environ 25 minutes pour le banc d'essai (`TIRAGES = 2` pour l'accélérer).

Conseil : fermer les autres notebooks avant d'en lancer un, car chaque noyau ouvert garde les données en mémoire.

---

## D'où viennent les zones Z1, Z2, Z3 de l'application

Les zones **Z1, Z2 et Z3** affichées dans l'application (trajet animé et zoom sur le capteur, page « Où agir ») sont **calculées par l'équipe à partir du jeu de données Alstom**, sur un seul des 3 boîtiers (`M1-B2-TM1`). Elles ne sont pas fournies telles quelles dans le jeu de données, et ce ne sont pas les résultats des méthodes finales : elles illustrent la lecture d'une alerte (analyse préliminaire).

| Élément | Source |
| --- | --- |
| Mesures | **un seul boîtier**, `M1-B2-TM1`, sur **une soirée** (fichier `Metro de Pau 2026-08-25 2 M1-B2-TM1.csv`) |
| Agrégation | V_rms par passage et par portion de 20 m, après filtre passe-haut à 2 Hz (même méthode que le notebook d'exploration) |
| « Excès » | vibration d'une portion divisée par la vibration médiane des portions parcourues à la **même vitesse** (tranches de 10 km/h) ; 1,0 = normal |
| Niveaux | à surveiller : excès ≥ **1,30** (130 %) ; critique : excès ≥ **1,45** (145 %) |
| Zone | portions critiques distantes de **moins de 60 m** regroupées ; les 3 plus fortes sont nommées Z1 (la plus forte), Z2, Z3 |

Code : `app/ligne.py` (`profil`, `zones`) pour le trajet ; `maquettes/maquette_vue_3d_vibrations.py` (`calculer_portions`, `zones_critiques`) via `app/preparation/preparer_vues_3d.py` pour le zoom sur le capteur. Fichiers produits : `data/essai/*.parquet` et `app/static/vues_3d/*.json`.

**À ne pas confondre avec les résultats finaux.** Les priorités d'intervention (PK 5 380 à 5 460, etc.) viennent des **3 capteurs** et des deux méthodes finales (statistique et IA). Z1 (km 5,34 à 5,44) chevauche en partie la priorité 1, mais ce n'est pas le même calcul. Les seuils 1,30 et 1,45 sont des choix de l'équipe pour l'illustration, pas des seuils du sujet.

## Données ouvertes utilisées par l'application (fond de carte et réseau)

En plus du jeu Alstom, l'application utilise des **données ouvertes**, seulement pour le dessin (aucune mesure de vibration n'en vient) :

| Fichier | Contenu | Source et licence | Usage dans l'application |
| --- | --- | --- | --- |
| `app/donnees_ouvertes/reseau_idelis.csv` | tracés simplifiés des lignes de bus urbaines du réseau Idelis (Pau) | GTFS publié par **Idelis** sur transport.data.gouv.fr, Licence Ouverte 2.0 | tracé de la ligne mesurée (ligne F), lignes du réseau en fond de carte, et **2 lignes à circulation simulée** sur le trajet 3D (page « Où agir ») |
| `app/donnees_ouvertes/communes_agglo_pau.geojson` | contours des communes de la communauté d'agglomération Pau Béarn Pyrénées | API Découpage administratif (geo.api.gouv.fr), Licence Ouverte | fond de carte |

**Lignes de démonstration (lignes 6, 14 et 8).** Sur le trajet 3D, trois autres lignes du réseau (choisies automatiquement : les plus longues sur la zone affichée, hors rouge et orange réservés aux alertes, hors jaune et couleurs trop sombres sur le fond de carte) portent chacune une rame équipée d'un datalogger, avec le même comportement que la ligne mesurée : voie qui se colore au passage, datalogger qui s'allume, alerte sur une zone critique. Les **tracés sont réels** (chaque rame ne fait l'aller-retour que sur la plus longue portion de son tracé restant à au moins 200 m des autres lignes : aucune collision possible). En revanche, **le mouvement et les vibrations de ces trois lignes sont des valeurs de démonstration** : le jeu Alstom ne contient qu'un train, sur une ligne, avec 3 capteurs. Les chiffres de leurs alertes (par exemple « 159 % de la normale ») ne sont pas des mesures ; ils montrent ce que l'outil afficherait avec les données réelles de ces lignes. Code : `app/preparation/preparer_lignes_simulees.py` (écrit la clé `lignes_sim` de `app/static/vues_3d/trajet_3d.json`).

## Limites

- Une seule soirée et une seule rame : impossible de suivre l'évolution de la voie dans le temps.
- Un seul boîtier en position B1 ; peu de données sous 20 km/h.
- Sans vérité terrain, les zones signalées restent à confirmer par une inspection.
- À 200 Hz, les capteurs ne voient rien au-dessus de 100 Hz : les défauts de rail fins (squats, 200 à 2 000 Hz) échappent à la mesure.
- La localisation est limitée par la précision du GPS (quelques mètres).

## Recommandations de maintenance

1. Inspecter en priorité le **PK 5 380 à 5 460 m dans les deux sens** (appareil de voie avant le terminus est).
2. Inspecter le **PK 1 840 m vers l'ouest** (point de choc PK 1 847 m).
3. Programmer une visite des tronçons de priorité 2 (station intermédiaire, PK 4 200 m).
4. Relancer `analyser()` sur chaque nouvelle campagne pour suivre l'évolution des écarts.
5. Analyser tous les boîtiers ensemble : un boîtier seul alerte, le croisement confirme.
6. Ajouter un capteur plus rapide (plusieurs kHz) sur la boîte d'essieu.
7. Renvoyer les résultats d'inspection dans le modèle : chaque défaut confirmé ou écarté devient une étiquette.

---

*Équipe PipeDreamers — Data Challenge ALSTOM × IA PAU, 3 au 6 décembre 2026.*
