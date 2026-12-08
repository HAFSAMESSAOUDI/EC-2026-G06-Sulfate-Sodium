Contexte et procédé
===================

Objectif
--------

Étudier l'évaporation-cristallisation du sulfate de sodium en solution aqueuse,
établir les bilans de matière et d'énergie, comparer une simulation DWSIM avec
électrolytes (Electrolyte NRTL) à un modèle Python, puis fournir une interface
graphique et une étude d'optimisation.

Procédé étudié
--------------

Une solution de 1 kg/s à 10 % massique de Na\ :sub:`2`\ SO\ :sub:`4`, à 25 °C, est
chauffée sous vide (47 kPa) avec une puissance de 2060 kW, puis séparée en une
vapeur d'eau pure et une boue (liqueur mère et cristaux de thénardite). Le
schéma correspond au flowsheet DWSIM.

.. figure:: images/fig_pfd.png
   :alt: Schéma du procédé : chauffeur, séparateur, vapeur et boue
   :width: 90%

   Schéma du procédé étudié (valeurs du modèle Python calé sur DWSIM e-NRTL).

Plan de la documentation
------------------------

* :doc:`procede_thermodynamique` : phases solides, solubilité, diagramme ;
* :doc:`bilans` : équations de matière et d'énergie ;
* :doc:`simulation_dwsim` : flowsheet, NRTL et Electrolyte NRTL ;
* :doc:`modele_python` : modèle, scénarios et comparaison avec DWSIM ;
* :doc:`gui` : application web Flask ;
* :doc:`optimisation` : pression et rendement ;
* :doc:`conclusion`, :doc:`references` et :doc:`reproduction`.
