# -*- coding: utf-8 -*-
"""
composants.py : les éléments communs à toutes les pages, copiés des maquettes vues par Melvyn
(maquettes/apercus/maquette_accueil_pau.png, maquette_page_statistique.png, maquette_page_comparaison.png).

  - menu()        : barre latérale bleu nuit, en-tête « Pipe Dreamers », PLAN DE LIGNE (un arrêt par chapitre,
                    sans PK, décision N2 ; arrêts passés pleins, arrêt actuel en grand cercle blanc, à venir vides) ;
  - entete()      : surtitre turquoise, question, grand titre (la réponse) avec le chiffre clé en PLAQUE,
                    description, et l'écran « PROCHAIN ARRÊT » en haut à droite ;
  - tuiles()      : tuiles blanches, barre de couleur droite à gauche (modèle IDFM) et pastille-icône ;
  - source()      : sous chaque visuel, « D'où viennent ces chiffres ? » avec la phrase et le tableau des données ;
  - visuel()      : une image (SVG ou PNG) avec son texte alternatif ;
  - vue_3d()      : une vue 3D figée validée (en attendant le composant Three.js) ;
  - a_retenir(), limite() : les deux encadrés des maquettes ;
  - note_bas()    : la petite note grise de bas de page (avec la mention « données d'essai »).

Pourquoi un module unique (leçon d'IDFM, utils.py) : chaque page appelle ces fonctions ; le style est écrit une
fois. Couleurs et polices : theme.py. Données : donnees.py.
Les liens du menu sont de vrais liens <a> (clavier, lecteurs d'écran), comme dans IDFM.
"""
import html
from pathlib import Path

import streamlit as st

import donnees
import recit
import theme as t


# ------------------------------------------------------------------ données et formats
@st.cache_data(show_spinner=False)
def _lots():
    """Les trois fichiers du contrat, lus une seule fois puis gardés en mémoire (toutes les pages les partagent)."""
    return donnees.tout_charger()


def resultats():
    """Accès des pages aux données : {nom: Lot} (voir donnees.py)."""
    return _lots()


def fr(nombre: float, decimales: int = 0) -> str:
    """Nombre au format français : espace fine insécable pour les milliers, virgule décimale (12 345,6)."""
    return f"{nombre:,.{decimales}f}".replace(",", " ").replace(".", ",")


def km(metres: float) -> str:
    """Lieu le long de la ligne, « km 5,34 » partout (décision C3 ; la règle est dans ligne.py)."""
    import ligne
    return ligne.km(metres)


def icone(nom: str) -> str:
    """Caractère d'icône Font Awesome (décoratif : le sens est toujours porté par le texte voisin)."""
    return f'<span class="fa" aria-hidden="true">{t.ICONES[nom]}</span>'


def plaque(texte: str, couleur: str = t.STAT) -> str:
    """Le chiffre clé du titre, en plaque signalétique (coins peu arrondis, charte.md §2)."""
    return f'<span class="plaque" style="background:{couleur}">{html.escape(texte)}</span>'


# ------------------------------------------------------------------ style
def appliquer_style() -> None:
    """Polices locales, fond quadrillé, barre latérale bleu nuit ; retire les éléments par défaut de Streamlit."""
    polices = "\n".join(f"@font-face {{ font-family: '{f}'; src: url('app/static/polices/{fichier}'); "
                        f"font-weight: {g}; font-display: swap; }}" for f, fichier, g in t.POLICES)
    st.markdown(f"""<style>
{polices}
/* Éléments par défaut de Streamlit retirés : en-tête, bouton Deploy, barre d'outils, ancres des titres */
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stAppDeployButton"],
[data-testid="stDecoration"], [data-testid="stHeaderActionElements"], [data-testid="stSidebarCollapseButton"],
[data-testid="stElementToolbar"] {{ display: none !important; }}
/* Fond : calque technique quadrillé (charte.md §2) */
.stApp {{ background-color: {t.FOND};
  background-image: linear-gradient({t.GRILLE} 1px, transparent 1px), linear-gradient(90deg, {t.GRILLE} 1px, transparent 1px);
  background-size: 48px 48px; }}
.stApp p, .stApp li, .stApp span, .stApp div, [data-testid="stMarkdownContainer"] {{
  font-family: '{t.POLICE_TEXTE}', sans-serif; color: {t.ENCRE}; }}
[data-testid="stIconMaterial"] {{ font-family: 'Material Symbols Rounded' !important; }}
.fa {{ font-family: 'Font Awesome' !important; font-weight: 900; font-style: normal; }}
/* Tailles de la version FINALE d'IDFM (décision C1, registre T1-T2) : contenu 960 px, grand titre 30 px, texte de
   lecture 14 px minimum. 1 240 px y avait été rejeté (« tout a l'air plus gros »). Jamais les pixels des PNG. */
.block-container {{ max-width: 1400px; padding-top: 2.2rem; }}
/* Barre latérale : bleu nuit, liseré turquoise à droite, largeur des maquettes */
[data-testid="stSidebar"] {{ background: {t.BARRE}; border-right: 8px solid {t.STAT};
  min-width: 280px !important; max-width: 280px !important; }}
[data-testid="stSidebar"] > div {{ padding-top: 1.2rem; }}
.marque {{ display: flex; align-items: center; gap: 12px; margin: 4px 0 28px; }}
.marque .rond {{ width: 44px; height: 44px; border-radius: 50%; background: {t.BARRE_TEXTE}; display: flex;
  align-items: center; justify-content: center; flex-shrink: 0; }}
.marque .rond .fa {{ color: {t.BARRE}; font-size: 18px; }}
.marque b {{ font-family: '{t.POLICE_TITRE}', sans-serif; font-size: 17px; color: {t.BARRE_TEXTE}; display: block; }}
.marque small {{ font-size: 14px; color: {t.BARRE_2}; }}
/* Plan de ligne : un arrêt par chapitre */
nav.ligne {{ display: flex; flex-direction: column; }}
nav.ligne a {{ position: relative; display: grid; grid-template-columns: 40px 1fr; align-items: start;
  text-decoration: none !important; min-height: 56px; }}
nav.ligne .rail {{ position: absolute; left: 16px; top: 16px; width: 6px; height: 100%; border-radius: 4px; }}
nav.ligne .pastille {{ position: relative; z-index: 1; box-sizing: border-box; border-radius: 50%;
  width: 20px; height: 20px; margin: 6px 0 0 9px; background: {t.BARRE}; border: 3px solid {t.BARRE_2}; }}
nav.ligne .passe .pastille {{ width: 16px; height: 16px; margin: 8px 0 0 11px; background: {t.STAT}; border: none; }}
nav.ligne .actuel .pastille {{ width: 34px; height: 34px; margin: -1px 0 0 2px; background: #FFFFFF;
  border: 5px solid {t.STAT}; }}
nav.ligne .nom {{ font-family: '{t.POLICE_TEXTE}', sans-serif; font-weight: 600; font-size: 15px;
  color: {t.BARRE_TEXTE}; line-height: 1.25; padding-top: 4px; }}
nav.ligne .passe .nom {{ color: {t.BARRE_2}; }}
nav.ligne a:hover .nom {{ text-decoration: underline; }}
nav.ligne a:focus-visible {{ outline: 3px solid {t.STAT}; outline-offset: 2px; }}
.stApp p.aide-ligne {{ font-size: 14px; color: {t.BARRE_2} !important; line-height: 1.4; margin-top: 24px; }}
/* En-tête de page */
.surtitre {{ display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 14px; color: {t.STAT_TEXTE};
  text-transform: uppercase; letter-spacing: .02em; margin-top: 8px; }}
.surtitre .fa {{ color: {t.STAT_TEXTE}; }}
/* « .stApp p. » : plus précis que la règle de Streamlit sur les paragraphes, qui écrasait la taille */
.stApp p.question {{ font-family: '{t.POLICE_MESURE}', monospace; font-size: 14px; color: {t.TEXTE_2}; margin: 8px 0 0; }}
h1.titre {{ font-family: '{t.POLICE_TITRE}', sans-serif !important; font-weight: 700; font-size: 30px;
  line-height: 1.32; color: {t.ENCRE}; margin: 4px 0 10px; padding: 0; }}
h1.titre .plaque {{ font-family: inherit; color: #FFFFFF; border-radius: 4px; padding: 0 8px;
  white-space: nowrap; box-decoration-break: clone; }}
h1.titre .mot-stat {{ color: {t.STAT_TEXTE}; font-family: inherit; }}
h1.titre .mot-ia {{ color: {t.IA}; font-family: inherit; }}
.stApp p.description {{ font-size: 16px; line-height: 1.5; color: {t.TEXTE_2} !important; max-width: 640px; margin: 0; }}
.prochain-arret {{ display: flex; align-items: center; justify-content: space-between; gap: 14px;
  background: {t.ENCRE}; border-radius: 6px; padding: 7px 14px; text-decoration: none !important; }}
.prochain-arret .etiquette {{ font-family: '{t.POLICE_MESURE}', monospace; font-size: 11px; line-height: 1.25; color: {t.BARRE_2};
  flex-shrink: 0; width: 66px; }}
/* Jamais un mot coupé en deux (« PROCHA / IN », « numéri / que ») */
.prochain-arret span {{ word-break: keep-all; overflow-wrap: normal; hyphens: none; }}
.prochain-arret .suite {{ font-weight: 600; font-size: 14px; color: #FFFFFF; }}
.prochain-arret .suite .fa {{ color: #FFFFFF; margin-left: 6px; font-size: 12px; }}
.prochain-arret:hover .suite {{ text-decoration: underline; }}
/* Bouton d'action principal de l'accueil (« Parcourir la ligne »), même plaque sombre que les maquettes */
.bouton-principal {{ display: inline-flex; align-items: center; gap: 10px; margin-top: 20px; background: {t.ENCRE};
  color: #FFFFFF !important; border-radius: 6px; padding: 12px 34px; font-weight: 600; font-size: 16px;
  text-decoration: none !important; }}
.bouton-principal .fa {{ color: #FFFFFF; }}
/* Lien secondaire de l'accueil (« Aller à un point kilométrique »), comme la maquette */
.lien-secondaire {{ font-weight: 600; font-size: 15px; white-space: nowrap; color: {t.STAT_TEXTE} !important; margin-left: 16px; }}
/* Source sous chaque visuel (règles T7-T8 d'IDFM : d'où vient le chiffre, et les données en tableau) */
[data-testid="stExpander"] summary p {{ font-size: 14px !important; color: {t.TEXTE_2}; }}
/* Classement « Passages au-dessus du seuil » (maquette statistique) */
.classement .rang {{ display: flex; gap: 14px; align-items: center; margin-bottom: 18px; }}
.classement .rond {{ width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center;
  justify-content: center; flex-shrink: 0; }}
.classement .rond .fa {{ color: #FFFFFF; font-size: 15px; }}
.classement .lieu {{ font-weight: 600; font-size: 15px; }}
.classement .jauge {{ flex: 1; height: 12px; background: {t.GRILLE}; border-radius: 0; overflow: hidden; }}
.classement .compte {{ font-family: '{t.POLICE_MESURE}', monospace; font-size: 14px; white-space: nowrap; }}
/* Bloc des vues 3D (bleu de plan seulement autour de la vue, jamais en fond de page : G9) */
.vue-3d {{ margin: 8px 0 4px; }}
.vue-3d img {{ width: 100%; display: block; border-radius: 6px; }}
/* Tuiles, encadrés, notes */
.tuiles {{ display: grid; gap: 14px; }}
/* Barre de couleur DROITE, élément à part (modèle IDFM, pages/accueil.py) : une bordure colorée sur une carte
   arrondie se courbe dans les coins, erreur déjà corrigée sur les apps précédentes. */
.tuile {{ position: relative; display: flex; align-items: center; gap: 16px; background: {t.CARTE};
  border-radius: 10px; padding: 16px 18px 16px 24px; }}
.tuile .barre {{ position: absolute; left: 0; top: 12px; bottom: 12px; width: 6px; }}
.tuile .rond {{ width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center;
  justify-content: center; flex-shrink: 0; }}
.tuile .rond .fa {{ color: #FFFFFF; font-size: 17px; }}
.tuile b {{ font-family: '{t.POLICE_TITRE}', sans-serif; font-size: 22px; line-height: 1.1; display: block; }}
.tuile small {{ font-size: 14px; color: {t.TEXTE_2}; line-height: 1.3; display: block; margin-top: 6px; }}
/* Téléphone (moins de 640 px) : tuiles empilées (côte à côte, la dernière sortait de l'écran et le texte passait
   à un mot par ligne) ; en-tête réaffiché, transparent, pour garder le bouton qui ouvre le menu (menu fermé au départ) */
@media (max-width: 640px) {{
  .tuiles {{ grid-template-columns: 1fr !important; }}
  [data-testid="stHeader"] {{ display: block !important; background: transparent !important; }}
  /* le bouton du menu est rangé dans la barre d'outils : on la réaffiche, sans ses autres actions */
  [data-testid="stToolbar"] {{ display: flex !important; }}
  [data-testid="stMainMenu"], [data-testid="stToolbarActions"] {{ display: none !important; }}
}}
.encadre {{ border-radius: 10px; padding: 16px 20px; font-size: 15px; line-height: 1.45; }}
.encadre .entete-encadre {{ display: flex; align-items: center; gap: 10px; font-weight: 600; font-size: 16px;
  margin-bottom: 8px; }}
.titre-bloc {{ font-weight: 600; font-size: 17px; color: {t.ENCRE}; margin: 0 0 16px; }}
.stApp p.note-bas {{ font-size: 14px; color: {t.TEXTE_2} !important; margin-top: 24px; }}
.note-bas b {{ color: {t.SURVEILLANCE_TEXTE}; }}
</style>""", unsafe_allow_html=True)


# ------------------------------------------------------------------ menu : le plan de ligne
def _adresse(i: int) -> str:
    """Adresse d'une page : « / » pour l'accueil, sinon le nom du fichier sans extension (règle de st.Page)."""
    return "/" if i == 0 else "/" + Path(recit.PAGES[i].fichier).stem


def menu(fichier_courant: str) -> None:
    """Barre latérale des maquettes : marque Pipe Dreamers, plan de ligne, aide de lecture."""
    courant = next(i for i, p in enumerate(recit.PAGES) if p.fichier == fichier_courant)
    arrets = []
    for i, p in enumerate(recit.PAGES):
        etat = "passe" if i < courant else ("actuel" if i == courant else "a-venir")
        # Trait vers l'arrêt suivant : turquoise sur la partie déjà parcourue, sombre après l'arrêt actuel
        rail = "" if i == len(recit.PAGES) - 1 else \
            f'<span class="rail" aria-hidden="true" style="background:{t.STAT if i < courant else t.RAIL_A_VENIR}"></span>'
        arrets.append(f'<a class="{etat}" href="{_adresse(i)}" target="_self"'
                      f'{" aria-current=" + chr(34) + "page" + chr(34) if i == courant else ""}>{rail}'
                      f'<span class="pastille" aria-hidden="true"></span>'
                      f'<span class="nom">{html.escape(p.titre)}</span></a>')     # pas de PK (décision de Melvyn)
    with st.sidebar:
        st.markdown(f'<div class="marque"><span class="rond">{icone("metro")}</span>'
                    f'<span><b>Pipe Dreamers</b><small>Data Challenge IA Pau 2026</small></span></div>'
                    f'<nav class="ligne" aria-label="Chapitres du récit">{"".join(arrets)}</nav>'
                    f'<p class="aide-ligne">Chaque chapitre est un arrêt de la ligne. Suivez-la, ou cliquez sur un '
                    f'arrêt.</p>', unsafe_allow_html=True)


# ------------------------------------------------------------------ en-tête de page
_PAGE_COURANTE = None                        # index de la page affichée (fixé par entete)


def entete(fichier: str, surtitre: str, titre_html: str, description: str) -> None:
    """En-tête des maquettes : surtitre, question, grand titre (la réponse, chiffre en plaque), description,
    écran « Prochain arrêt » en haut à droite. titre_html est construit par la page (plaque() pour le chiffre)."""
    appliquer_style()
    menu(fichier)
    i = next(k for k, p in enumerate(recit.PAGES) if p.fichier == fichier)
    gauche, droite = st.columns([2.4, 1], vertical_alignment="top")
    with gauche:
        st.markdown(f'<div class="surtitre">{icone("metro")}{html.escape(surtitre)}</div>'
                    f'<p class="question">{html.escape(recit.PAGES[i].question)}</p>'
                    f'<h1 class="titre">{titre_html}</h1><p class="description">{description}</p>',
                    unsafe_allow_html=True)
    global _PAGE_COURANTE
    _PAGE_COURANTE = i                       # le bouton « Prochain arrêt » est posé en bas, par note_bas()


# ------------------------------------------------------------------ blocs de contenu
def tuiles(liste: list[tuple[str, str, str, str]], colonnes: int = 2) -> None:
    """Tuiles des maquettes. liste = [(icône, valeur, texte, couleur)] ; la couleur sert à la barre et à la pastille."""
    cases = "".join(f'<div class="tuile"><span class="barre" aria-hidden="true" style="background:{c}"></span>'
                    f'<span class="rond" style="background:{c}">'
                    f'{icone(ic)}</span><span><b>{html.escape(v)}</b><small>{texte}</small></span></div>'
                    for ic, v, texte, c in liste)
    st.markdown(f'<div class="tuiles" style="grid-template-columns:repeat({colonnes}, 1fr)">{cases}</div>',
                unsafe_allow_html=True)


def a_retenir(texte: str) -> None:
    """Encadré « À retenir » (le message, avec une action)."""
    st.markdown(f'<div class="encadre" style="background:{t.STAT_FOND}"><div class="entete-encadre" '
                f'style="color:{t.STAT_TEXTE}"><span class="fa" aria-hidden="true" style="color:{t.STAT}">'
                f'{t.ICONES["ampoule"]}</span><span style="color:{t.STAT_TEXTE}">À retenir</span></div>{texte}</div>',
                unsafe_allow_html=True)


def limite(texte: str) -> None:
    """Encadré « Limite » (ce que la donnée ne dit pas)."""
    st.markdown(f'<div class="encadre" style="background:{t.LIMITE_FOND}"><div class="entete-encadre">'
                f'<span class="fa" aria-hidden="true" style="color:{t.TEXTE_2}">{t.ICONES["attention"]}</span>'
                f'<span style="color:{t.TEXTE_2}">Limite</span></div>{texte}</div>', unsafe_allow_html=True)


def note_bas(texte: str = "", essai: bool = True) -> None:
    """Note grise de bas de page. Règle d'honnêteté : signale les fichiers d'essai et ce qu'ils remplacent
    (sauf essai=False : page qui lit les vrais résultats de data/interim/, le message serait faux) ;
    une colonne non conforme au contrat est signalée au lieu d'afficher des chiffres faux."""
    from contrats import CONTRATS
    lots = resultats().values()
    essais = [f"{CONTRATS[l.nom]['produit_par']}" for l in lots if l.essai and l.nom != "table_troncons"]
    morceaux = [texte] if texte else []
    if essai and essais:
        morceaux.append(f"<b>Données d'essai</b> : vrais agrégats d'un seul boîtier (M1-B2-TM1) ; les résultats de "
                        f"{' et de '.join(essais)} remplaceront les remplaçants simples.")
    problemes = [p for l in lots for p in l.problemes]
    if problemes:
        st.warning("Fichier non conforme au contrat :\n\n" + "\n".join(f"- {p}" for p in problemes))
    st.markdown(f'<p class="note-bas">{" ".join(morceaux)}</p>', unsafe_allow_html=True)
    if _PAGE_COURANTE is not None and _PAGE_COURANTE < len(recit.PAGES) - 1:
        suivante = recit.PAGES[_PAGE_COURANTE + 1]
        _, droite = st.columns([2.4, 1])
        with droite:
            st.markdown(f'<a class="prochain-arret" href="{_adresse(_PAGE_COURANTE + 1)}" target="_self">'
                        f'<span class="etiquette">PROCHAIN ARRÊT</span>'
                        f'<span class="suite">{html.escape(suivante.titre)}{icone("fleche")}</span></a>',
                        unsafe_allow_html=True)


def vue_3d(fichier: str, alt: str) -> None:
    """Vue 3D FIGÉE par Melvyn, image ENTIÈRE (registre §7 : figé = l'image entière, panneaux compris), en attendant
    le composant Three.js qui la fera tourner à la souris. Servie depuis app/static/vues_3d (exclu de Git)."""
    st.markdown(f'<div class="vue-3d"><img class="visuel" src="app/static/vues_3d/{fichier}" '
                f'alt="{html.escape(alt)}"></div>', unsafe_allow_html=True)


def source(phrase: str, table=None) -> None:
    """Sous chaque visuel (règles T7 et T8 du registre, reprises d'IDFM) : d'où viennent les chiffres, en une
    phrase, et les données en tableau pour qui ne lit pas le graphique (accessibilité)."""
    with st.expander("D'où viennent ces chiffres ? Voir les données"):
        st.markdown(phrase)
        if table is not None:
            st.dataframe(table, hide_index=True, width="stretch")


def visuel(adresse: str, alt: str) -> None:
    """Une image (adresse « data: » ou fichier servi), avec son texte alternatif ; classe « visuel » pour les tests."""
    st.markdown(f'<img class="visuel" src="{adresse}" alt="{html.escape(alt)}" style="width:100%;display:block">',
                unsafe_allow_html=True)


# ------------------------------------------------------------------ supervision des capteurs (page Les données)
# Maquette v6 validée par Melvyn le 2026-12-09 (scratchpad maquette_supervision_v6.py). Lecture de haut en bas, une
# idée par étage : le train vu de profil avec ses 3 capteurs et la part de voie mesurée par chacun (le SEUL endroit où
# figurent ces %), puis « À noter » (le trajet le moins couvert), puis le détail par trajet, replié.
# Un schéma 2D plutôt que la 3D : en 3D, un lecteur non technique devait chercher les boîtiers (retour de Melvyn).
SUPERVISION = Path(__file__).resolve().parent / "static" / "vues_3d" / "supervision.json"


@st.cache_data(show_spinner=False)
def _lire_supervision(chemin: str, date_modif: float) -> dict:
    """Lecture mise en cache ; date_modif fait partie de la clé : le fichier régénéré est relu."""
    import json
    return json.loads(Path(chemin).read_text(encoding="utf-8"))


def donnees_supervision() -> dict | None:
    """Chiffres réels de la supervision (preparer_supervision.py) ; None si le fichier n'a pas encore été préparé."""
    return _lire_supervision(str(SUPERVISION), SUPERVISION.stat().st_mtime) if SUPERVISION.exists() else None


def _insecable(texte: str) -> str:
    """Espaces insécables : un chiffre ne se sépare ni de son unité, ni de « PK », ni de ses milliers (téléphone)."""
    import re
    texte = re.sub(r"(\d) (\d{3})", lambda m: m.group(1) + " " + m.group(2), texte)
    return texte.replace(" %", " %").replace(" km", " km").replace("PK ", "PK ")


def supervision_capteurs(d: dict) -> None:
    """Le train de profil, les 3 capteurs et leur part de voie mesurée, « À noter » et le détail par trajet replié.
    Tout est calculé depuis d (aucun chiffre écrit à la main) : une 2e livraison s'affichera sans changer ce code."""
    caps = d["capteurs"]
    n_traj = len(next(iter(caps.values()))["trajets"])
    # Positions sur le schéma (unités du viewBox 1000 x 276) : bogie B1 à gauche, B2 à droite ; moteur TM1 = roue de
    # gauche, TM2 = roue de droite (convention d'après le nom des fichiers, signalée dans la note du bas)
    roues = {"B1": (200, 300), "B2": (700, 800)}
    x_roue = {c: roues[c[:2]][0 if c.endswith("TM1") else 1] for c in caps}
    # Étiquettes : sous leur roue, mais écartées quand 2 capteurs sont sur le même bogie (sinon elles se touchent
    # sur téléphone) : TM1 décalé de 60 vers la gauche, TM2 de 80 vers la droite (réglé sur la maquette v6)
    x_etiq = {c: x_roue[c] + (0 if sum(k[:2] == c[:2] for k in caps) == 1 else (-60 if c.endswith("TM1") else 80)) for c in caps}

    # Trajet le moins couvert, tous capteurs confondus (calculé) ; heure = départ le plus tôt des capteurs sur ce trajet
    depart = lambda k: min(v["trajets"][k]["depart"] for v in caps.values())
    cap_min, k_min = min(((c, k) for c in caps for k in range(n_traj)), key=lambda ck: caps[ck[0]]["trajets"][ck[1]]["part"])
    m = caps[cap_min]["trajets"][k_min]
    autres = min(t["part"] for c in caps for k, t in enumerate(caps[c]["trajets"]) if (c, k) != (cap_min, k_min))
    a_noter = (f"À {depart(k_min)}, vers l'{'est' if m['est'] else 'ouest'}, <b>{cap_min}</b> n'a mesuré que "
               f"<b>{m['part']} % de la voie</b>")
    if m["trou"]:                                         # où la voie manque, dans le sens du trajet, et sur combien de km
        a, b = (m["trou"][0], m["trou"][1]) if m["est"] else (m["trou"][1], m["trou"][0])
        a_noter += (f" : il lui manque {fr(abs(b - a) / 1000, 1)} km de voie, de PK {fr(a)} à PK {fr(b)}")
    a_noter += f". Sur les autres trajets, chaque capteur a mesuré au moins {autres} % de la voie."
    a_noter = _insecable(a_noter)

    roues_svg = "".join(f'<circle cx="{x}" cy="214" r="20" class="roue"/><circle cx="{x}" cy="214" r="5" class="moyeu"/>'
                        for r in roues.values() for x in r)
    bogies_svg = "".join(f'<rect x="{r[0] - 42}" y="188" width="{r[1] - r[0] + 84}" height="12" rx="4" class="bogie"/>'
                         for r in roues.values())
    vitres_svg = "".join(f'<rect x="{x}" y="66" width="{w}" height="50" rx="8" class="vitre"/>'
                         for x, w in [(92, 110), (232, 110), (452, 96), (578, 96), (798, 110)])
    portes_svg = "".join(f'<rect x="{x}" y="58" width="74" height="118" rx="5" class="porte"/>'
                         f'<line x1="{x + 37}" y1="62" x2="{x + 37}" y2="172" class="joint"/>' for x in (360, 704))
    capteurs_svg = "".join(
        f'<path d="M{x_roue[c]} 214 V 250 L {x_etiq[c]} 286 V 300" class="filet"/>'
        f'<circle cx="{x_roue[c]}" cy="214" r="17" class="halo"/><circle cx="{x_roue[c]}" cy="214" r="8" class="point"/>'
        for c in caps)
    # st.html filtre le HTML (DOMPurify) et retire tout SVG : le dessin est donc servi comme une image (data:), avec
    # son propre style ; les zones à toucher sont des boutons invisibles posés par-dessus, en % de l'image
    import base64
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 24 1000 276"><style>
.caisse {{ fill: #F3F6F9; stroke: #CBD4DE; stroke-width: 1.2; }} .lisere {{ fill: {t.STAT}; opacity: .55; }}
.vitre {{ fill: #34506F; opacity: .85; }} .porte {{ fill: #E9EEF3; stroke: #C3CDD8; stroke-width: 1; }} .joint {{ stroke: #C3CDD8; stroke-width: 1; }}
.bogie {{ fill: #4A5563; }} .roue {{ fill: #6B7684; stroke: #4A5563; stroke-width: 1.5; }} .moyeu {{ fill: #B4BEC9; }}
.rail {{ stroke: #B4BEC9; stroke-width: 1.5; }} .filet {{ fill: none; stroke: {t.STAT}; stroke-width: 1.2; }}
.halo {{ fill: {t.STAT}; opacity: .14; transform-box: fill-box; transform-origin: center; animation: p 2.4s ease-in-out infinite; }}
.point {{ fill: {t.STAT}; stroke: #FFF; stroke-width: 2.5; }}
@keyframes p {{ 50% {{ transform: scale(1.35); opacity: .06; }} }}
@media (prefers-reduced-motion: reduce) {{ .halo {{ animation: none; }} }}
</style>
<line x1="0" y1="236" x2="1000" y2="236" class="rail"/>
<path d="M60 176 V 74 Q 60 40 100 36 L 900 36 Q 940 40 940 74 V 176 Z" class="caisse"/>
<rect x="60" y="150" width="880" height="8" class="lisere"/>
{vitres_svg}{portes_svg}{bogies_svg}{roues_svg}{capteurs_svg}</svg>"""
    image = "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")
    zones = "".join(f'<button class="zone" data-c="{c}" aria-label="{c}, {v["part"]} % de la voie mesurée" '
                    f'style="left:{x_roue[c] / 10}%;top:{(214 - 24) / 276 * 100:.1f}%"></button>' for c, v in caps.items())
    etiquettes = "".join(
        f'<button class="etiq" data-c="{c}" style="left:{x_etiq[c] / 10}%"><span class="pc">{v["part"]} %</span>'
        f'<span class="nom">{c}</span><span class="pos">bogie {c[1]} · moteur {c[-1]}</span></button>'
        for c, v in caps.items())
    lignes = ""
    for k in range(n_traj):
        t0 = next(iter(caps.values()))["trajets"][k]
        cellules = "".join(
            f'<td data-c="{c}" class="{"bas" if (c, k) == (cap_min, k_min) else ""}"><span class="mini">'
            f'<i style="width:{v["trajets"][k]["part"]}%"></i></span>{v["trajets"][k]["part"]} %</td>'
            for c, v in caps.items())
        lignes += (f'<tr><th>{depart(k)}</th><td class="sens">{"→ est" if t0["est"] else "← ouest"}</td>{cellules}</tr>')
    entetes = "".join(f'<th data-c="{c}">{c}</th>' for c in caps)

    st.html(f"""<style>
.sup {{ color: {t.ENCRE}; font-family: '{t.POLICE_TEXTE}', sans-serif; }}
.sup .scene {{ background: #FFF; border-radius: 12px; padding: 44px 56px 26px; box-shadow: 0 1px 3px rgba(22,35,58,.05); }}
.sup .train {{ display: block; width: 100%; height: auto; overflow: visible; }}
.sup .cadre {{ max-width: 820px; margin: 0 auto; }}   /* largeur de la maquette v6 : étiré sur tout l'écran, le dessin redevient « gros » */
.sup .dessin {{ position: relative; }}
.sup .zone {{ position: absolute; width: 40px; height: 40px; transform: translate(-50%, -50%); border-radius: 50%; padding: 0;
  background: transparent; border: 2px solid transparent; cursor: pointer; }}
.sup .zone.choisi {{ border-color: {t.ENCRE}; width: 26px; height: 26px; }}
.sup .zone:focus-visible {{ outline: 2px solid {t.ENCRE}; outline-offset: 2px; }}
.sup .etiquettes {{ position: relative; height: 74px; }}
.sup .etiq {{ position: absolute; top: 0; transform: translateX(-50%); background: none; border: 0; padding: 0; cursor: pointer;
  text-align: center; color: inherit; font: inherit; white-space: nowrap; }}
.sup .etiq .pc {{ display: block; font: 700 26px/1 '{t.POLICE_TITRE}'; letter-spacing: -.01em; }}
.sup .etiq .nom {{ display: block; font: 500 11px '{t.POLICE_MESURE}'; margin-top: 7px; color: #34506F; }}
.sup .etiq .pos {{ display: block; font-size: 11px; color: #98A3B0; margin-top: 2px; }}
.sup .etiq.choisi .pc {{ color: #00797F; }}
.sup .noter {{ display: flex; gap: 16px; align-items: baseline; margin: 22px -24px 0; padding: 16px 24px 0;
  border-top: 1px solid #ECEEF1; font-size: 13.5px; line-height: 1.55; color: #34404F; }}
.sup .noter b {{ font-weight: 600; color: {t.ENCRE}; }}
.sup .noter .k {{ display: inline-flex; align-items: center; gap: 7px; font: 500 11px '{t.POLICE_MESURE}'; color: #00797F; white-space: nowrap; }}
.sup .noter .k::before {{ content: ""; width: 6px; height: 6px; border-radius: 50%; background: {t.STAT}; }}
.sup details {{ margin-top: 16px; background: #FFF; border-radius: 12px; padding: 4px 20px; }}
.sup summary {{ cursor: pointer; padding: 14px 0; font-weight: 600; font-size: 15px; list-style: none; display: flex; justify-content: space-between; }}
.sup summary::-webkit-details-marker {{ display: none; }}
.sup summary::after {{ content: "+"; font: 500 20px '{t.POLICE_MESURE}'; color: #00797F; line-height: 1; }}
.sup details[open] summary::after {{ content: "−"; }}
.sup table {{ width: 100%; border-collapse: collapse; margin: 0 0 16px; font: 500 13px '{t.POLICE_MESURE}'; }}
.sup th, .sup td {{ padding: 7px 6px; text-align: left; border-top: 1px solid #ECEEF1; white-space: nowrap; }}
.sup thead th {{ border-top: 0; color: {t.TEXTE_2}; font-weight: 500; font-size: 12px; }}
.sup tbody th {{ font-weight: 500; }} .sup .sens {{ color: {t.TEXTE_2}; }}
.sup .mini {{ display: inline-block; width: 64px; height: 6px; background: #ECEEF1; border-radius: 3px; vertical-align: middle; margin-right: 8px; overflow: hidden; }}
.sup .mini i {{ display: block; height: 100%; background: {t.STAT}; }}
.sup td.bas {{ font-weight: 700; }} .sup td.bas .mini i {{ background: {t.ENCRE}; }}
.sup .col-choisie {{ background: #EEF8F8; }}
@media (max-width: 640px) {{
  .sup .scene {{ padding: 26px 14px 18px; }}
  .sup .etiquettes {{ height: 52px; }} .sup .etiq .pc {{ font-size: 20px; }} .sup .etiq .nom {{ font-size: 10px; }} .sup .etiq .pos {{ display: none; }}
  .sup .noter {{ display: block; font-size: 13px; margin: 18px -14px 0; padding: 14px 14px 0; }} .sup .noter .k {{ display: flex; margin-bottom: 6px; }}
  .sup details {{ padding: 4px 12px; }} .sup .mini {{ display: none; }} .sup .sens {{ font-size: 11px; }} .sup th, .sup td {{ padding: 7px 3px; }} }}
</style>
<div class="sup">
<section class="scene">
<div class="cadre"><div class="dessin"><img class="train" src="{image}" alt="Train vu de profil avec ses {len(caps)} capteurs">{zones}</div>
<div class="etiquettes">{etiquettes}</div></div>
<div class="noter"><span class="k">À noter</span><span>{a_noter}</span></div>
</section>
<details><summary>Détail par trajet</summary>
<table><thead><tr><th>Départ</th><th>Sens</th>{entetes}</tr></thead><tbody>{lignes}</tbody></table></details>
</div>
<script>
// Toucher un capteur (pastille ou chiffre) : il passe en avant, et le détail s'ouvre sur sa colonne
(() => {{
  const racine = document.currentScript ? document.currentScript.previousElementSibling : document.querySelector(".sup");
  const sup = racine && racine.classList.contains("sup") ? racine : document.querySelector(".sup");
  const choisir = c => {{
    sup.querySelectorAll("[data-c]").forEach(e => e.classList.toggle(e.tagName === "TD" || e.tagName === "TH" ? "col-choisie" : "choisi", e.dataset.c === c));
    sup.querySelector("details").open = true;
  }};
  sup.querySelectorAll(".zone, .etiq").forEach(e => {{
    e.addEventListener("click", () => choisir(e.dataset.c));
    e.addEventListener("keydown", ev => {{ if (ev.key === "Enter" || ev.key === " ") {{ ev.preventDefault(); choisir(e.dataset.c); }} }});
  }});
}})();
</script>""", unsafe_allow_javascript=True)   # JS de notre propre code (aucune donnée saisie par un utilisateur)
