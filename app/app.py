# -*- coding: utf-8 -*-
"""
app.py : point d'entrée de l'app du Data Challenge Alstom (équipe Pipe Dreamers).

Récit en 6 pages (liste dans recit.py), au design des maquettes vues par Melvyn. st.navigation permet des titres avec accents dans le menu,
alors que les noms de fichiers n'en ont pas (règle de Melvyn).

Lancer, depuis la racine du projet :
    .venv/Scripts/python.exe -m streamlit run app/app.py
Tout reste en LOCAL (phase de préparation, rien n'est publié).
"""
import streamlit as st

import recit

# Configuration commune, avant tout autre appel Streamlit
st.set_page_config(page_title="Vibrations des moteurs · Pipe Dreamers", page_icon=":material/train:",
                   layout="wide", initial_sidebar_state="auto")   # auto : ouvert sur ordinateur, fermé sur téléphone

pages = [st.Page(p.fichier, title=p.titre, icon=p.icone, default=(i == 0)) for i, p in enumerate(recit.PAGES)]
# Menu standard caché : la barre latérale est le plan de ligne dessiné par composants.menu() (maquettes)
st.navigation(pages, position="hidden").run()
