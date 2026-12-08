Modèle Python et comparaison avec DWSIM
=======================================

Organisation du code
--------------------

Le code est dans ``Python/`` et sépare les rôles comme demandé :

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Fichier
     - Rôle
   * - ``src/thermo.py``
     - eau (pression de saturation, chaleur latente), activité de l'eau par Pitzer, élévation du point d'ébullition
   * - ``src/equilibre.py``
     - solubilité (source expérimentale ou calée sur e-NRTL), phase stable, transition à 32,4 °C
   * - ``src/bilans.py``
     - bilans de matière et d'énergie
   * - ``src/flash.py``
     - flash à pression imposée : T, vapeur et cristaux calculés à partir de P et Q
   * - ``src/solveur.py``
     - résolution d'un cas à T fixée (rendement ou évaporation imposés)
   * - ``src/scenarios.py``
     - scénarios d'étude
   * - ``src/optimisation.py``
     - minimisation de l'énergie spécifique
   * - ``tests/test_bilans.py``
     - 30 tests (fermeture, saturation, thermodynamique de l'eau, convergence du flash, cohérence DWSIM e-NRTL)

Modèle thermodynamique et flash
-------------------------------

Le flash reprend les données d'entrée du cas DWSIM e-NRTL : alimentation,
pression de l'évaporateur et puissance du chauffeur. Il calcule la température,
la vapeur et les cristaux au lieu de les imposer.

1. **Équilibre liquide-vapeur.** :math:`a_w(m,T)\,p_{sat}(T) = P`. L'activité de
   l'eau vient du modèle de Pitzer pour Na\ :sub:`2`\ SO\ :sub:`4` (paramètres
   :math:`\beta^{(0)}=0{,}01958`, :math:`\beta^{(1)}=1{,}113`,
   :math:`C^{\phi}=0{,}00497` à 25 °C, tirés de Pitzer (1987), tableau 3 ; :math:`A_\phi(T)` calculé à la
   température réelle). La dépendance en température de :math:`\beta` est
   négligée. À 82,24 °C et 29 % de sel, le modèle donne 47,3 kPa contre 47,0 kPa
   dans DWSIM (écart 0,6 %).
2. **Équilibre solide-liquide.** Dès que des cristaux existent, la liqueur est
   saturée : T est alors fixée par P seule (:math:`T = T_{sat}(P)`).
3. **Bilans.** Matière (``bilan_matiere``) et énergie (``bilan_energie``) ; la
   puissance impose la quantité d'eau évaporée, résolue par ``brentq``.

**Solubilité.** Deux sources : ``crc`` (valeurs expérimentales usuelles du
fichier ``data/solubilite_na2so4.csv``, à citer avec l'édition exacte) et
``enrtl`` (défaut), la même courbe multipliée par un facteur de calage de
0,955 à 82,24 °C, pour reproduire la liqueur à 29,02 % de DWSIM. Le facteur varie
linéairement de 1 (32,4 °C) à cette valeur, puis reste constant. Le modèle
e-NRTL de DWSIM sous-estime donc d'environ 4,5 % la solubilité de la thénardite (facteur 0,955).

Scénarios
---------

.. list-table::
   :header-rows: 1

   * - Scénario
     - Vapeur (kg/s)
     - Cristaux (kg/s)
     - Rendement
     - Puissance externe (kW)
   * - 1 : évaporation à 47 kPa (T calculée : 82,1 °C), thénardite
     - 0,796
     - 0,058
     - 57,6 %
     - 2060 (donnée)
   * - 2 : refroidissement à 5 °C, mirabilite
     - 0
     - 0,095
     - 41,7 %
     - -103 (refroidissement, dont -24 de cristallisation)
   * - 3 : multi-effets (N = 3, 47 à 20 kPa), thénardite
     - 0,796
     - 0,055
     - 55,1 %
     - 814 de vapeur vive (0,361 kg/s)

Le scénario 4 (impureté NaCl) n'est pas implémenté.

Scénario 3 : multi-effets
~~~~~~~~~~~~~~~~~~~~~~~~~

Le calcul se fait effet par effet (``src/multi_effets.py``), à alimentation
directe. Les pressions décroissent en progression géométrique de 47 kPa à
20 kPa. L'effet 1 est chauffé par de la vapeur vive saturée à 1 atm (100 °C) ;
chaque effet suivant est chauffé par la condensation de la vapeur de
l'effet précédent, soit :math:`Q_i = V_{i-1}\,\lambda(T_{sat}(P_{i-1}))`. La
boue (liqueur et cristaux) de l'effet :math:`i-1` alimente l'effet :math:`i`, qui
est résolu par le même flash que le scénario 1. La puissance de vapeur vive est
ajustée pour que l'évaporation totale soit celle du scénario 1 : le produit est
identique et seule l'énergie change.

.. list-table::
   :header-rows: 1

   * - Nombre d'effets
     - Vapeur vive (kW)
     - Vapeur vive (kg/s)
     - Économie de vapeur
     - Écart de T minimal (K)
   * - 1
     - 2060
     - 0,913
     - 0,87
     - 17,9
   * - 2
     - 1126
     - 0,499
     - 1,60
     - 17,5
   * - 3
     - 814
     - 0,361
     - 2,21
     - 7,3
   * - 4
     - 658
     - 0,291
     - 2,73
     - 4,0

L'économie de vapeur est le rapport de l'eau évaporée à la vapeur vive. Avec un
seul effet elle est inférieure à 1, car l'alimentation à 25 °C doit être
chauffée. Elle reste inférieure à N, à cause de la chaleur sensible de
l'alimentation. Les cristaux apparaissent seulement dans le dernier effet (62,3 °C,
liqueur à 30,2 %) ; la solubilité plus élevée à cette température explique les
0,055 kg/s contre 0,058 kg/s à 82 °C.

Hypothèses non sourcées de ce scénario : Cp de la boue égal à celui de
l'alimentation, absence de pertes thermiques et d'entraînement de liquide,
condensats saturés, pression du dernier effet fixée à 20 kPa, vapeur vive à
100 °C. Aucune surface d'échange n'est calculée : seul l'écart de température
est contrôlé (il diminue quand N augmente).

Comparaison avec DWSIM e-NRTL (scénario 1)
------------------------------------------

Mêmes entrées (1 kg/s, 10 %, 25 °C, 47 kPa, 2060 kW). P et Q sont des données.
La solubilité est calée sur la liqueur e-NRTL : la teneur de la liqueur et,
par le bilan de matière, les cristaux en dépendent directement. La colonne
« Python (CRC) » est le test sans calage.

.. list-table::
   :header-rows: 1

   * - Grandeur
     - DWSIM e-NRTL
     - Python (calage e-NRTL)
     - Écart
     - Python (CRC)
   * - Température (°C)
     - 82,239
     - 82,085
     - -0,15 K
     - 82,22
   * - Vapeur (kg/s)
     - 0,79745
     - 0,79634
     - -0,14 %
     - 0,79622
   * - Cristaux (kg/s)
     - 0,05807
     - 0,05760
     - -0,80 %
     - 0,05559
   * - Liqueur mère (kg/s)
     - 0,14449
     - 0,14606
     - +1,1 %
     - 0,14819
   * - Sel dans la liqueur
     - 29,02 %
     - 29,03 %
     - +0,02 %
     - 29,97 %
   * - Sel dans la vapeur (kg/s)
     - 0
     - 0
     - 0
     - 0

.. figure:: images/fig_comparaison_dwsim_python.png
   :alt: Comparaison du débit de vapeur et de la température de sortie
   :width: 75%

   Vapeur et température de sortie : DWSIM e-NRTL et Python.

**Lecture des écarts.** La teneur de la liqueur est reproduite par construction
(calage de la solubilité sur DWSIM), et les cristaux en découlent par le bilan de
matière : leur écart de -0,8 % n'est pas un test indépendant. Avec la solubilité
expérimentale (colonne CRC), la liqueur est plus riche (30,0 %) et les cristaux
sont 4,3 % moins abondants : ce sont les écarts entre e-NRTL et l'expérience.
Seules la température et la vapeur résistent au calage : la température vient de
l'équilibre liquide-vapeur de Pitzer (écart de 0,02 K avec la solubilité du CRC),
la vapeur du bilan d'énergie à Q imposé (écart de 0,15 %). La puissance du
chauffeur est une donnée dans les deux cas : elle n'est pas comparée.

Le cas NRTL du fichier ``.dwxmz`` n'est plus utilisé comme référence : il laisse
du sel dans la vapeur et ne forme pas de solide.

Contrôles
---------

Les tests vérifient la fermeture des bilans de matière, la saturation exacte de
la liqueur mère, l'absence de cristaux sous la saturation, la continuité de la
solubilité à 32,4 °C, la pression de vapeur de l'eau, l'activité de l'eau d'une
solution saturée à 25 °C (humidité relative d'environ 93 %), l'élévation du point
d'ébullition, la convergence du flash et la concordance avec DWSIM e-NRTL.

.. code-block:: console

   python -m pytest Python/tests
   python Python/main.py
