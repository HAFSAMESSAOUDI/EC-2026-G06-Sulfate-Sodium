Interface graphique
===================

Choix de la technologie
-----------------------

L'interface est une application web **Flask** (serveur Python) avec une page
HTML, une feuille de style CSS et du JavaScript (bibliothèque Chart.js, fournie
dans ``GUI/static/``, donc utilisable hors ligne). Ce choix se justifie par :

* le serveur Flask appelle directement les fonctions du modèle Python
  (``flash``, ``resoudre``, ``optimisation``), sans duplication de calcul ;
* le navigateur ne fait que l'affichage : formulaires, graphiques interactifs,
  export CSV ;
* l'API JSON (``/api/calcul``, ``/api/optimisation``, ``/api/comparaison``,
  ``/api/export``) peut être réutilisée par un autre client ;
* l'application se lance en une commande.

GitHub Pages ne peut pas héberger une application Flask : elle se lance en
local ou sur un hébergeur Python.

Lancement
---------

.. code-block:: console

   pip install -r Python/requirements.txt
   python Python/main.py          # une fois : génère les CSV de comparaison
   python GUI/app_flask.py

Ouvrir ensuite http://127.0.0.1:5000.

Fonctions
---------

* scénario : évaporation sous vide (thénardite), refroidissement (mirabilite) ou
  évaporation multi-effets (1 à 6 effets, résultats : vapeur vive, économie de
  vapeur, écart de température minimal) ;
* solubilité : calée sur e-NRTL ou expérimentale (CRC) ;
* entrées : débit, teneur en sel, température d'alimentation, capacité
  calorifique, pression et puissance du chauffeur (ou température finale) ;
* résultats : température, vapeur, cristaux, puissance, chaleurs sensible,
  latente et de cristallisation, bilans et fermeture ;
* diagramme de solubilité avec l'alimentation et la liqueur mère ;
* courbe d'optimisation (énergie par kg de cristaux en fonction de la pression) ;
* tableau de comparaison avec DWSIM e-NRTL ;
* export CSV des résultats.

Les entrées sont validées côté serveur : un message d'erreur s'affiche si une
valeur sort du domaine (pression hors de 6-90 kPa, par exemple).
