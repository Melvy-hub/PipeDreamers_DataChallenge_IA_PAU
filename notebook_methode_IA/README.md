# Méthode IA : jumeaux numériques de la vibration normale

**Data Challenge ALSTOM × IA PAU 2026** · équipe PipeDreamers

Ce dossier contient la partie IA du projet : détecter **où** et **quand** les moteurs du métro de Pau subissent des vibrations ou des chocs anormaux, en séparant l'effet de la voie de celui des conditions de circulation, sans étiquettes, et avec une méthode applicable à des voies jamais vues (dataset 2).

---

## Contenu du dossier

| Fichier | Rôle | Durée d'exécution |
| --- | --- | --- |
| `Methode_IA_jumeaux_numeriques.ipynb` | **méthode finale** : préparation, jumeaux numériques, autoencodeur, validation, tronçons prioritaires, pipeline pour le dataset 2 | environ 3 min |
| `Banc_essai_methodes_IA.ipynb` | **comparaison de 10 méthodes** sur les mêmes données et les mêmes critères, classement final, typologie des anomalies, localisation des chocs | environ 25 min |

Les notebooks de Ruth (`methode_IA_*.ipynb`) restent la référence pour l'analyse fichier par fichier ; la méthode finale reprend son traitement (heure, PK, trajets, tronçons).

---

## Lancer les notebooks

1. Installer les dépendances (depuis la racine du dépôt) :

   ```bash
   pip install -r requirements.txt
   ```

   Bibliothèques utilisées : `numpy`, `pandas`, `scipy`, `matplotlib`, `scikit-learn`, `xgboost`, `lightgbm`, `folium`.

2. Placer les fichiers CSV du challenge (`Metro de Pau ... .csv`) dans un dossier local, **hors du dépôt**.

3. Dans la première cellule de code de chaque notebook, indiquer ce dossier :

   ```python
   DATA_DIR = r"C:\chemin\vers\Dataset Vendredi"
   ```

   Les sous-dossiers sont parcourus automatiquement.

4. Lancer **Run All**. Les figures, les cartes HTML, les modèles et les tableaux sont écrits dans `resultats_IA/` (ou `resultats_banc_essai/`).

**Conseils mémoire** : fermer les autres notebooks avant de lancer (un noyau ouvert garde les données en mémoire). Le banc d'essai lit un fichier à la fois et reste sous 600 Mo environ. Pour l'accélérer, mettre `TIRAGES = 2` dans sa section 4.

> **Confidentialité** : les données Alstom sont marquées *Restricted*. Ne jamais ajouter au dépôt les CSV, les ZIP, les cartes HTML ni les tableaux de résultats (`anomalies_ou_quand.csv`, `journal_passages_anormaux.csv`), qui contiennent des positions et des heures tirées des données. Le `.gitignore` du dépôt n'autorise que les notebooks.

---

## La démarche

### Le problème

Une vibration forte n'est pas forcément anormale : à 85 km/h, le métro vibre environ trois fois plus qu'à 40 km/h. Il faut donc comparer chaque mesure à **ce qui est normal dans les mêmes conditions**. Et comme aucune étiquette n'indique les défauts, il faut aussi prouver que les écarts trouvés viennent bien de la voie.

### Le pipeline

```
CSV bruts
  └─ préparation : heure reconstruite (sync_point), filtre passe-haut 2 Hz, tracé commun, PK, trajets, tronçons de 20 m
       └─ conditions de circulation : vitesse, accélération, pente, courbure, sens, boîtier
            ├─ jumeau Vrms  (XGBoost)        → vibration moyenne attendue
            ├─ jumeau apeak (XGBoost)        → pic attendu
            └─ autoencodeur spectral (MLP)   → spectre attendu
                 └─ écarts (mesure / attente) → score z → passages anormaux
                      └─ répétition sur les passages et les boîtiers → tronçons prioritaires (où et quand)
```

### 1. Préparation (traitement de Ruth)

- **Heure reconstruite** à partir de `sync_point` (blocs de 0,1 s de 20 mesures) : la colonne `time` recule parfois et contient des doublons.
- Vitesses GPS impossibles (plus de 120 km/h) retirées, altitude manquante interpolée.
- **Filtre passe-haut Butterworth à 2 Hz**, segment par segment : retire la gravité et le décalage d'environ 1 g.
- **Tracé commun** aux trois boîtiers et **PK** (distance en mètres depuis le terminus ouest) ; les points à plus de 30 m du tracé sont écartés (dépôt, erreurs GPS).
- **Trajets** (allers-retours entre terminus) et **tronçons de 20 m** sur la ligne commerciale : une ligne = un boîtier × un trajet × un tronçon (environ 6 250 lignes).
- Pour chaque passage : `V_rms`, `a_peak`, facteur de crête, vitesse, accélération, et le **spectre** (méthode de Welch, 16 bandes de 6 à 100 Hz).
- Contrôle de cohérence : on écarte les passages où le GPS avance sans aucune vibration.

### 2. Les jumeaux numériques

Un jumeau numérique est un modèle qui répond à la question : *dans ces conditions, quelle vibration est normale ?*

- **Entrées** : vitesse, accélération longitudinale, pente, courbure, sens, boîtier.
- **Volontairement écartées** :
  - la **position** (PK, GPS), pour que le modèle n'apprenne pas les défauts par cœur ;
  - la **distance à la station**, qui est une position déguisée (testée : elle n'aide pas sur une voie jamais vue) ;
  - la **température**, qui monte toute la soirée et code l'heure.
- **Modèle** : XGBoost avec une **contrainte de monotonie** (la vibration attendue ne peut que croître avec la vitesse).
- **Deux jumeaux** : un pour la vibration moyenne (`V_rms`), un pour le pic (`a_peak`).
- **Explicabilité** : valeurs SHAP calculées par XGBoost.

### 3. L'autoencodeur spectral

Un réseau de neurones (scikit-learn, 24 → 4 → 24 neurones) reçoit le spectre et les conditions, et doit reconstruire le spectre en passant par un goulot de 4 neurones. Il n'apprend que les formes habituelles : une **erreur de reconstruction** élevée signale une vibration de **forme inhabituelle** (par exemple une nouvelle fréquence).

### 4. Validation : la question clé

Tous les modèles sont évalués **hors bloc de 500 m** : on cache des morceaux de voie entiers, dans les deux sens et pour tous les trajets. Cela simule le dataset 2 (voies jamais vues).

| Modèle (R² sur log V_rms) | Trajet jamais vu | **Voie jamais vue** |
| --- | --- | --- |
| Vitesse seule (V_rms = a × v^b) | 0,35 | 0,31 |
| Random Forest | 0,78 | 0,61 |
| XGBoost monotone | 0,75 | 0,61 |
| LightGBM monotone | 0,76 | 0,60 |

- Le score « par trajet » (environ 0,8) est **optimiste** : les autres trajets passent aux mêmes endroits.
- Sur une **voie jamais vue**, les modèles atteignent **0,6**, deux fois mieux que la vitesse seule.
- Les trois algorithmes font jeu égal ; XGBoost est retenu pour sa contrainte de monotonie, son explicabilité et sa légèreté.

### 5. Score d'anomalie

Pour chaque passage : écart = mesure / attente, transformé en **score z robuste** par boîtier (médiane et MAD, insensibles aux défauts eux-mêmes). Un passage est anormal si :

- z > 2,5 pour la vibration ou le pic ;
- ou l'erreur de l'autoencodeur fait partie des 5 % les plus fortes du boîtier.

### 6. Preuve sans étiquettes : la répétabilité

Un défaut de voie revient au même endroit à chaque passage et sur chaque capteur ; du bruit, non.

| Comparaison (corrélation des écarts par tronçon) | Jumeau Vrms | Jumeau apeak | Autoencodeur |
| --- | --- | --- | --- |
| passages pairs / impairs | 0,84 | 0,91 | 0,74 |
| boîtiers B2 / B1 (deux bogies différents) | 0,48 à 0,64 | 0,61 à 0,72 | 0,44 |

Deux capteurs indépendants voient le même excès au même endroit : les écarts viennent de la voie.

### 7. Priorités d'inspection

Un tronçon est anormal pour un indicateur (vibration, choc, spectre) si au moins la moitié de ses passages le sont.

| Priorité | Règle |
| --- | --- |
| **1** | au moins 2 indicateurs anormaux, vus par au moins 2 boîtiers |
| **2** | 1 indicateur anormal, vu par au moins 2 boîtiers |
| **3** | anormal pour un seul boîtier |

---

## Résultats

### Où et quand

| Priorité | Endroit | Ce qu'on observe | Quand (trajets anormaux) |
| --- | --- | --- | --- |
| **1** | **PK 5 380 à 5 440 m, deux sens** (lat 43,2943, lon −0,3157), juste avant le terminus est | vibration 2 à 5 fois l'attente, pic jusqu'à 9 fois, chocs jusqu'à 3 g, vus par 2 ou 3 boîtiers | 3 ou 4 trajets sur 4 ; vers l'est 23:05, 23:18, 23:33, 23:46 ; vers l'ouest 22:54, 23:06, 23:19, 23:34 |
| **1** | **PK 1 840 m, vers l'ouest** (lat 43,2955, lon −0,3596) | vibration 1,8 fois l'attente, chocs 3 fois, 3 boîtiers ; non vu par la méthode statistique | 4 trajets sur 4 : 22:57, 23:10, 23:23, 23:38 |
| 2 | station intermédiaire (PK 2 860 à 2 880 m), PK 4 200 m vers l'est, terminus ouest (PK 180 à 260 m), PK 1 080 et 1 740 m | chocs répétés modérés (environ 2 fois l'attente, 0,6 à 1,3 g) | à chaque trajet |
| 2 | PK 20, 100 et 5 360 m | forme du spectre inhabituelle (autoencodeur) | 3 ou 4 trajets sur 4 |

Données : une rame (rame 2), trois boîtiers (B1-TM2, B2-TM1, B2-TM2), soirée du 24 août 2026, 22 h 54 à 23 h 47.

### Localisation des chocs

Un même choc tombe au même endroit **à 3 ou 4 m près** d'un passage à l'autre (contre 20 m pour un tronçon), par exemple au PK 1 847 m vers l'ouest. Au PK 5 400 m, les chocs s'étalent sur 25 à 30 m en plusieurs points : un **appareil de voie** (aiguillage) plutôt qu'un défaut ponctuel. La précision est limitée par le GPS.

### Typologie des anomalies

Un mélange gaussien sépare les passages anormaux en familles :

- **chocs forts à basse vitesse** près des stations et au PK 5 400 m (aiguillages probables) ;
- **effets de freinage** en approche de station ;
- **anomalies en pleine ligne** à vitesse de croisière (état de la voie).

---

## Banc d'essai : quelle méthode est la meilleure ?

Dix méthodes, mêmes données, mêmes critères. Sans étiquettes, on les juge :

- **sur les vraies données** : répétabilité entre passages et entre bogies, stabilité du top 20, indépendance à la vitesse ;
- **sur 30 tests de défauts simulés** (vibration, choc, nouvelle fréquence ; deux intensités ; cinq tirages) : rappel dans le top 30 et **précision moyenne** (pénalise les fausses alertes), avec intervalle de confiance à 95 %.

### Classement final

Note globale = moyenne pondérée des critères ramenés entre 0 et 1 (précision moyenne 40 %, rappel 20 %, stabilité 15 %, indépendance à la vitesse 15 %, répétabilité entre bogies 10 %).

| Rang | Méthode | Note /100 | Précision moyenne |
| --- | --- | --- | --- |
| **1** | **Combinaison jumeaux + autoencodeur** | **84** | **0,89 ± 0,03** |
| 2 | Jumeaux quantiles P95 (LightGBM) | 77 | 0,81 ± 0,05 |
| 3 | Jumeaux Vrms + apeak | 77 | 0,83 ± 0,04 |
| 4 | Ensemble des 3 spécialistes | 73 | 0,86 ± 0,01 |
| 5 | Isolation Forest sur les écarts aux jumeaux | 66 | 0,86 ± 0,01 |
| 6 | Jumeau apeak | 58 | 0,61 ± 0,03 |
| 7 | Jumeau Vrms | 57 | 0,62 ± 0,03 |
| 8 | Isolation Forest sur les mesures brutes | 37 | 0,69 ± 0,04 |
| 9 | Méthode statistique (V_rms / courbe vitesse) | 34 | 0,52 ± 0,04 |
| 10 | Autoencodeur seul | 19 | 0,35 ± 0,04 |

Avec 1 000 jeux de poids tirés au hasard, la combinaison reste première dans 42 % des cas (rang médian 2) : le podium ne dépend pas des poids choisis.

### Ce qu'on en retient

1. **Combiner plutôt que choisir** : chaque méthode seule a un angle mort (le jumeau Vrms et la statistique ne voient aucun choc, l'autoencodeur ne voit pas les vibrations plus fortes). Les quatre premières places sont des combinaisons.
2. **Retirer l'effet des conditions d'abord** : Isolation Forest passe de 0,69 (mesures brutes) à 0,86 (écarts aux jumeaux).
3. **« Répétable » ne veut pas dire « défaut »** : la statistique est la plus répétable (0,87) mais dépend de la vitesse et sa liste d'inspection est instable (0,18).

**La méthode finale (combinaison jumeaux + autoencodeur) est celle du notebook `Methode_IA_jumeaux_numeriques` : le banc d'essai la valide.**

---

## Appliquer au dataset 2

Le notebook `Methode_IA_jumeaux_numeriques` sauvegarde les modèles (`resultats_IA/jumeau_vrms.json`, `jumeau_apeak.json`, `autoencodeur_spectral.joblib`) et fournit la fonction `analyser()`, qui reconstruit le tracé à partir des nouveaux fichiers et applique les modèles **sans réentraînement** :

```python
nouveaux = glob.glob(r"CHEMIN_DU_DATASET_2/**/*.csv", recursive=True)
passages_d2, troncons_d2 = analyser(nouveaux)
troncons_d2[troncons_d2.priorite != "-"].sort_values("priorite")
```

Test effectué : entraînée sans le boîtier B2-TM2, puis appliquée à son seul fichier, elle retrouve en tête les zones du PK 5 380 m et du PK 1 820 m. Analyser **tous les boîtiers ensemble** : un boîtier seul alerte, le croisement des boîtiers confirme.

---

## Limites

- Une seule soirée, une seule rame, un seul boîtier en position B1.
- Peu de données sous 20 km/h (les boîtiers B2 n'enregistrent qu'au-dessus de cette vitesse).
- Le seuil (z > 2,5) est un choix, mais les tronçons de priorité 1 n'en dépendent pas (écarts de 2 à 9 fois l'attente).
- Les défauts simulés du banc d'essai sont idéalisés : ils mesurent ce qu'une méthode peut voir.
- À 200 Hz, les capteurs ne voient rien au-dessus de 100 Hz : les défauts de rail fins (squats, 200 à 2 000 Hz) restent invisibles. Recommandation : un capteur plus rapide sur la boîte d'essieu.

## Références

- Squat Detection of Railway Switches and Crossings Using Wavelets and Isolation Forest, *Sensors*, 2022 : https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9460305/
- DLR, détection d'anomalies sur véhicule en service (autoencodeur et mélange gaussien) : https://elib.dlr.de/136375/1/hafenbahn.pdf
- Molodova et al., détection de squats par accélération de boîte d'essieu, TU Delft, 2014 : https://pure.tudelft.nl/ws/files/48052927/Molodova_et_al_2014_PURE.pdf
