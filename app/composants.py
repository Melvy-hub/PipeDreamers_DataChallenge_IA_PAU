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
