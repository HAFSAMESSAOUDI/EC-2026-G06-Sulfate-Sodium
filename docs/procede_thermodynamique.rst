Procédé et thermodynamique
==========================

Le système sulfate de sodium - eau
----------------------------------

Le sulfate de sodium cristallise sous deux formes selon la température :

* la **mirabilite**, :math:`\mathrm{Na_2SO_4\cdot 10H_2O}`, stable en dessous de
  32,4 °C ;
* la **thénardite**, :math:`\mathrm{Na_2SO_4}` anhydre, stable au-dessus de
  32,4 °C.

À 32,4 °C, la solution saturée, la mirabilite et la thénardite sont en
équilibre. La solubilité augmente fortement jusqu'à ce point, puis diminue
légèrement ensuite (solubilité rétrograde de la thénardite). Une phase
métastable, l'heptahydrate, existe aussi et n'est pas modélisée ici.

Conséquence pour le procédé : en dessous de 32,4 °C, on cristallise par
refroidissement et les cristaux emportent de l'eau ; au-dessus, on cristallise
par évaporation et on obtient le sel anhydre.

Données de solubilité
---------------------

La solubilité :math:`s(T)` est exprimée en grammes de Na\ :sub:`2`\ SO\ :sub:`4`
anhydre pour 100 g d'eau. Elle est interpolée linéairement sur deux branches
(mirabilite avant 32,4 °C, thénardite après) à partir du fichier
``Python/data/solubilite_na2so4.csv`` (source ``crc``, tirée du CRC Handbook). Pour converger avec le
cas DWSIM Electrolyte NRTL, la thénardite peut être corrigée par un facteur de
calage (source ``enrtl``, défaut), voir :doc:`modele_python`.

.. warning::

   De 20 à 100 °C (sauf 32,4 °C), les valeurs viennent de la ligne Na\ :sub:`2`\ SO\ :sub:`4`
   du tableau « Aqueous Solubility of Inorganic Compounds at Various
   Temperatures » du *CRC Handbook of Chemistry and Physics* (97\ :sup:`e` éd., référence 8 : Potter et Clynne, 1978 ; Clynne et Potter, 1979),
   exprimée en pourcentage massique :math:`w` puis convertie en g/100 g d'eau par
   :math:`s = 100\,w/(100-w)` (exemple : 30,39 % donne 43,7 g/100 g à 70 °C).
   Les points à 0 et 10 °C (absents de cette ligne) et le maximum à 32,4 °C
   (49,7 g/100 g) ne viennent pas de cette ligne. Le point à 0 °C (4,76 g/100 g)
   est celui de l'article « Sodium sulfate » de Wikipédia, cohérent avec une
   valeur historique d'environ 5,0 g/100 g (publication citée dans les
   *Einstein Papers*, vol. 8). Le point à 10 °C (9,0 g/100 g) reste à vérifier : la
   même source historique donne 10,1 g/100 g à 11,7 °C. À 20 °C, la valeur de
   1,353 mol/kg de Steiger et Asmussen (2008), relevée sur SaltWiki, soit
   19,2 g/100 g, recoupe les 19,23 g/100 g du tableau. La fraction massique à
   saturation en découle :

   .. math::

      w_{\mathrm{sat}}(T) = \frac{s(T)}{100 + s(T)}

.. figure:: images/fig_diagramme_phases.png
   :alt: Courbe de solubilité de Na2SO4 avec les points opératoires
   :width: 85%

   Solubilité de Na\ :sub:`2`\ SO\ :sub:`4` et points opératoires des scénarios
   1 et 2 (solubilité expérimentale et calée sur e-NRTL).

Références
----------

Voir :doc:`references` (CRC Handbook, Linke et Seidell, Pitzer).
