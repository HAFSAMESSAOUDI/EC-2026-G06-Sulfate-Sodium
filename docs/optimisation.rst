Optimisation
============

Problème posé
-------------

On minimise l'énergie dépensée par kilogramme de cristaux produits, pour une
alimentation de 1 kg/s à 10 %. La variable est la pression de l'évaporateur
:math:`P` : en présence de cristaux, elle fixe la température
(:math:`T = T_{sat}(P)`), donc la solubilité, l'eau à évaporer et la puissance.
Le calcul utilise ``scipy.optimize`` et le flash du scénario 1.

.. math::

   e(P,\eta) = \frac{\dot Q(P,\eta)}{C(\eta)}

Résultats
---------

.. figure:: images/fig_optimisation.png
   :alt: Énergie spécifique en fonction de la pression et du rendement
   :width: 95%

   Énergie par kg de cristaux en fonction de la pression (rendement 55 %) et du
   rendement (47 kPa).

**Pression.** L'énergie diminue légèrement avec la pression : 36,3 MJ/kg à
6 kPa (38,4 °C) contre 37,2 MJ/kg à 47 kPa (82,1 °C) et 37,7 MJ/kg à 90 kPa
(99,1 °C), soit environ 3 % de moins. L'optimum est sur la borne basse du
domaine : la baisse de la chaleur sensible l'emporte sur la hausse de la chaleur
latente. La variation est faible (environ 3 % sur tout le domaine), donc la
pression n'est pas un levier énergétique important dans ce modèle. Ce résultat
n'est pas exploitable tel quel : il ne tient compte ni du coût du vide, ni de la
température du fluide de refroidissement du condenseur. La borne de 6 kPa
correspond à une vapeur qui condense vers 36 °C ; c'est un choix de domaine,
pas une limite sourcée.

**Rendement.** L'énergie par kg de cristaux baisse fortement quand le rendement
augmente : 63,5 MJ/kg à 30 %, 37,2 MJ/kg à 55 %, 27,3 MJ/kg à 80 %,
24,9 MJ/kg à 90 %. Presque toute l'eau est évaporée dans tous les cas, donc la
même énergie est répartie sur plus de cristaux. Le rendement est en pratique
limité par la fluidité de la boue, à vérifier.

**Nombre d'effets.** Le calcul effet par effet du scénario 3 (:doc:`modele_python`)
donne une vapeur vive de 2060 kW pour un effet, 1126 kW pour deux, 814 kW pour
trois et 658 kW pour quatre, à produit identique. Chaque effet supplémentaire
économise moins que le précédent (934, 312 puis 156 kW) et l'écart de
température disponible diminue (17,5 puis 7,3 puis 4,0 K), ce qui augmente la
surface d'échange nécessaire. Le coût d'investissement n'étant pas modélisé,
aucun optimum sur le nombre d'effets n'est proposé : le calcul montre seulement
des rendements décroissants.

Limites
-------

La solubilité est calée sur un seul point e-NRTL, la chaleur de cristallisation
de la mirabilite est une valeur de substitution (elle n'intervient pas dans
l'optimisation, qui travaille en thénardite), et la dépendance en température
des paramètres de Pitzer est négligée.
Les conclusions sont qualitatives tant que ces points ne sont pas traités.
