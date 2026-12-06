# Bitou - Document de conception

## Règles de travail (pour l'agent)
- Travailler uniquement sur la branche `dev`. Ne jamais toucher à `main`.
- Ouvrir une pull request et ne jamais fusionner soi-même.
- Une fonctionnalité à la fois, petits changements.
- Ne pas changer l'équilibrage (prix, vitesses) sans le dire.
- Résumer les fichiers modifiés à la fin.

## Architecture
- Serveur Python (Flask) : api_3d.py, vie_bitou.py, boutique_bitou.py,
  inventaire_bitou.py, agenda.py, sport_bitou.py, equilibre_bitou.py.
- Client : static/chambre3d.html (panneaux JS, ex. frigo, shop, table_repas).
- Stats : définies dans vie_bitou.py sous forme (min, max, départ, groupe).
  Les clés sauvegardées sont listées dans api_3d.py (tuple `cles`).
- Hébergement : Render, redéploiement à chaque commit sur `main`.

## Principe du jeu
- Une semaine de jeu = environ 3h15 de temps réel.
- Boucle : planifier la semaine (agenda) -> accomplir les tâches sur
  les lieux avec une jauge -> clôturer / simuler la semaine.

## Envies (jauges de besoins)
Faim, soif, énergie/sommeil, hygiène, social (amis), plaisir, mental.
Sens des jauges : faim et soif hautes = mauvais (0 = rassasié).
Stress, santé, confiance, popularité sont des conséquences, pas des envies.

## Vases communicants
Une envie négligée pénalise d'autres jauges. Exemples :
- faim > 70 : santé, énergie, mental baissent.
- soif > 70 : énergie et mental baissent.
- hygiène basse : confiance et popularité baissent.
- amis bas : plaisir baisse.
Système existant : table de règles R(...) dans vie_bitou.py.
La soif doit suivre le même modèle que la faim (montée avec le temps).

## Repas et boissons
- Pas d'agenda pour les repas : la jauge de faim suffit.
- Les produits sont dans PRODUITS_SHOP (boutique_bitou.py) avec "effets".
- Consommation : route /api/shop/consommer, appelée par consoProd().
- Eau : pas chère (0.5 $), étanche bien la soif.

## Agenda (à construire)
- Le joueur remplit la semaine (7 jours) dans l'agenda, sans effet immédiat.
- Chaque tâche planifiée doit être accomplie sur son lieu, avec une jauge
  (ex. sport 2 x 2 h = 2 appuis sur "Entraîner" au terrain).
- La jauge montre fait / requis (partiel, puis complet).
- "Simuler 7 jours" clôture la semaine : tâches faites = bonus,
  tâches non faites = pénalité.
- Une tâche est bloquée si une envie est critique (ex. trop affamé).

## Activités prévues
- Lecture : bibliothèque avec manuels scolaires (bonus brevet),
  encyclopédies (mental, culture), romans (plaisir, créativité).
  Un livre déjà lu rapporte moins.
- Sport : terrain, bouton "Entraîner".
- Console, amis, matchs, lessive, nettoyage : chacun un lieu, un bouton.

## Ordre de développement
1. Soif : règle "très soif" et montée avec le temps.
2. Agenda à validation (sport au terrain en premier).
3. Bibliothèque et lecture.
4. Autres activités.
