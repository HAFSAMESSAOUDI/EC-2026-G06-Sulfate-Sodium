Simulation DWSIM
================

Cette page décrit les deux simulations DWSIM du groupe 06 : un modèle NRTL
sauvegardé dans ``DWSIM/flowsheet_na2so4.dwxmz`` et un modèle Electrolyte NRTL
(e-NRTL) avec gestion des solides, dont seule une capture d'écran est conservée.

Schéma du procédé
-----------------

.. code-block:: text

   F_alimentation --> Evaporateur_chauffage --> S1 --> Séparateur --> Vapeur
                             ^                              |
                          Q_chauffage                       +--> Liquide_cristaux

L'alimentation (1 kg/s, 25 °C, 10 % massique de Na\ :sub:`2`\ SO\ :sub:`4`) est
chauffée dans un échangeur (``Heater``) dont la pression de sortie est abaissée.
Le courant ``S1`` entre dans un séparateur qui fournit la vapeur et le mélange
liqueur mère et cristaux.

Deux modèles thermodynamiques
-----------------------------

.. list-table::
   :header-rows: 1
   :widths: 24 38 38

   * - Élément
     - NRTL
     - e-NRTL avec solides
   * - Espèces
     - Water, Sodium Sulfate (molécule neutre)
     - Water, Na\ :sup:`+`, SO\ :sub:`4`\ :sup:`2-`, Na\ :sub:`2`\ SO\ :sub:`4` solide
   * - Phase solide
     - aucune
     - oui
   * - Fichier
     - ``DWSIM/flowsheet_na2so4.dwxmz``
     - non sauvegardé
   * - Sortie du chauffeur
     - 80 °C, 38 000 Pa
     - 82,24 °C, 47 000 Pa, 2060 kW

Pourquoi le cas e-NRTL n'est pas sauvegardé
-------------------------------------------

Le modèle Electrolyte NRTL avec gestion des solides nécessite une licence qui
n'est pas disponible dans notre installation de DWSIM. Le calcul s'exécute et
converge à l'écran, mais l'enregistrement du fichier est refusé. Les résultats
e-NRTL de ce rapport sont donc recopiés de la *Master Property Table*
(``DWSIM/captures/enrtl_flowsheet_et_master_table.png``) dans
``Resultats/dwsim_enrtl_scenario1.csv``. Ils ne sont pas reproductibles à partir
d'un fichier, et les paramètres internes du package ne sont pas conservés.

Le fichier NRTL sert de support reproductible. Il montre la limite d'un modèle
sans ions ni solide, alors que le cas e-NRTL fournit le résultat physiquement
cohérent utilisé pour la comparaison avec le modèle Python.

Résultats NRTL (fichier sauvegardé)
-----------------------------------

.. list-table::
   :header-rows: 1

   * - Courant
     - T (°C)
     - P (kPa)
     - Débit (kg/s)
     - :math:`w_{\mathrm{Na_2SO_4}}`
   * - F_alimentation
     - 25,0
     - 101,33
     - 1,0000
     - 0,100
   * - Vapeur
     - 80,0
     - 38,00
     - 0,8557
     - 0,0051
   * - Liquide_cristaux
     - 80,0
     - 38,00
     - 0,1443
     - 0,663

Puissance du chauffeur : :math:`\dot Q = 2185{,}27\ \mathrm{kW}`. Les bilans de
matière et d'énergie ferment, mais le résultat n'est pas physique : le sel
(0,51 % massique) passe dans la vapeur, aucun solide ne se forme et la liqueur,
à 66 % de sel, est très au-dessus de la solubilité (environ 30 % à 80 °C, 29 % dans le cas e-NRTL).

Résultats e-NRTL (capture d'écran)
----------------------------------

.. list-table::
   :header-rows: 1

   * - Courant
     - T (°C)
     - P (kPa)
     - Débit (kg/s)
     - Contenu
   * - F_alimentation
     - 25,0
     - 101,33
     - 1,0000
     - liquide, 10 % de sel
   * - S1
     - 82,24
     - 47,00
     - 1,0000
     - vapeur 0,7974 ; liquide 0,1445 ; solide 0,0581
   * - Vapeur
     - 82,24
     - 47,00
     - 0,7974
     - eau pure
   * - Liquide_cristaux
     - 82,24
     - 47,00
     - 0,2026
     - liquide 0,1445 ; solide 0,0581

Puissance du chauffeur : 2060 kW.

Contrôles de fermeture (e-NRTL)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. math::

   0{,}797446 + 0{,}144485 + 0{,}058069 = 1{,}0000\ \mathrm{kg/s}

La liqueur mère contient 29,0 % massique de sel
(:math:`0{,}0939 + 0{,}1963`), soit 40,9 g pour 100 g d'eau :

.. math::

   \dot m_{\mathrm{sel}} = 0{,}058069 + 0{,}144485 \times 0{,}2902 = 0{,}1000\ \mathrm{kg/s}

Le bilan de l'eau donne 0,9000 kg/s. La vapeur ne contient ni ion ni sel
(fraction molaire d'eau égale à 1). La température de 82,24 °C est cohérente
avec l'ébullition de l'eau pure à 47 kPa (79,8 °C), augmentée d'2,3 K
par l'élévation ébullioscopique de la solution saturée. Le modèle Python
retrouve cette température par un calcul de Pitzer qui dépend très peu du
calage de la solubilité (écart de 0,02 K avec la solubilité du CRC, voir ci-dessous).

Comparaison avec le modèle Python
---------------------------------

Le modèle Python reçoit les mêmes données que le cas e-NRTL (P = 47 kPa,
Q = 2060 kW) et calcule T, la vapeur et les cristaux (voir :doc:`modele_python`).
La solubilité est calée sur la liqueur e-NRTL : la teneur de la liqueur et les
cristaux en dépendent ; la température et la vapeur résistent au calage.

.. list-table::
   :header-rows: 1

   * - Grandeur
     - NRTL
     - e-NRTL
     - Python (calage e-NRTL)
     - Écart Python / e-NRTL
   * - Température (°C)
     - 80,0
     - 82,239
     - 82,085
     - -0,15 K
   * - Vapeur (kg/s)
     - 0,8557
     - 0,7974
     - 0,7963
     - -0,14 %
   * - Solide (kg/s)
     - 0
     - 0,0581
     - 0,0576
     - -0,8 %
   * - w sel dans la liqueur
     - 0,663
     - 0,290
     - 0,290
     - +0,02 %
   * - Puissance (kW)
     - 2185
     - 2060
     - 2060 (donnée)
     - sans objet

.. image:: images/fig_comparaison_nrtl_enrtl_python.png
   :width: 100%
   :alt: Comparaison NRTL, e-NRTL et Python

Le cas NRTL s'écarte fortement des deux autres, ce qui confirme son inadéquation
pour un électrolyte.

Limites
-------

* Résultats e-NRTL non régénérables, car le fichier n'a pas pu être sauvegardé.
* La nature du solide formé (thénardite attendue au-dessus de 32,4 °C) doit être
  confirmée dans DWSIM.
* Le cristalliseur de refroidissement (mirabilite) n'est pas simulé.
* Les conditions de sortie diffèrent entre NRTL et e-NRTL.
* La fraction « Mixture » de ``Liquide_cristaux`` (0,2867) reprend la fraction
  solide et ne doit pas servir aux bilans.

Reproduction
------------

.. code-block:: console

   python Python/src/extraire_dwsim.py DWSIM/flowsheet_na2so4.dwxmz
   python Python/main.py

Références
----------

* DWSIM, simulateur de procédés open source : https://dwsim.org
