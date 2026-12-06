# -*- coding: utf-8 -*-
"""
p1_mesures.py : « Comment on mesure », d'où viennent les chiffres.

Contenu : grand titre-réponse, 3 tuiles calculées sur la table des tronçons (passages, tronçons, temps mesuré).
À venir après validation : la rame et la position des boîtiers, le filtre (spectres avant et après).
"""
import composants as c
import theme as t

FICHIER = "pages/p1_mesures.py"

tt = c.resultats()["table_troncons"].table
c.entete(FICHIER, "Comment on mesure · 1/5",
         f"Un capteur sur le moteur, {c.plaque('200 mesures/s')}, sur {c.fr(tt['passage'].nunique())} passages",
         "Le boîtier est fixé sur le moteur. On garde la vibration du moteur et on retire les mouvements lents "
         "(filtre passe-haut à 2 Hz), puis on résume chaque passage sur chaque tronçon de 20 m.")
c.tuiles([("onde", c.fr(tt["passage"].nunique()), "passages enregistrés<br>sur la ligne", t.STAT),
          ("regle", c.fr(tt["troncon"].nunique()), "tronçons de 20 m<br>mesurés", t.STAT),
          ("moteur", f"{c.fr(tt['duree_s'].sum() / 60, 0)} min", "de vibration mesurée<br>sur les tronçons", t.STAT)],
         colonnes=3)
c.note_bas()
