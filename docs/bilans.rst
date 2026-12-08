Bilans de matière et d'énergie
==============================

Hypothèses
----------

* Régime permanent, débits en kg/s.
* Le sel n'est pas volatil : la vapeur est de l'eau pure.
* La liqueur mère est à l'équilibre avec les cristaux à la température de
  sortie (solution saturée).
* La chaleur de cristallisation vaut -250 kJ/kg de cristaux pour la mirabilite
  (valeur de substitution, voir plus bas) et zéro pour la thénardite
  (hypothèse non sourcée).

Bilan de matière
----------------

Pour une alimentation :math:`F` de fraction massique :math:`w` en sel et une
évaporation :math:`V` :

.. math::

   F = V + C + L

où :math:`C` est le débit de cristaux, :math:`L` celui de la liqueur mère et
:math:`X` le débit de sel cristallisé. Avec :math:`s = s(T)/100` et :math:`r` la
masse d'eau cristallisée par kg de sel (:math:`r = 0` pour la thénardite,
:math:`r = 180{,}15 / 142{,}04 = 1{,}268` pour la mirabilite), la saturation de
la liqueur donne :

.. math::

   F w - X = s\,\bigl(F(1-w) - V - r X\bigr)
   \quad\Longrightarrow\quad
   X = \frac{F w - s\,\bigl(F(1-w) - V\bigr)}{1 - s\,r}

La masse de cristaux vaut :math:`C = X / w_{\mathrm{cr}}`, avec
:math:`w_{\mathrm{cr}} = 1` (thénardite) ou :math:`142{,}04/322{,}2 = 0{,}441`
(mirabilite). Si :math:`X \le 0`, la solution est sous-saturée et il n'y a pas
de cristaux.

Pour obtenir un rendement cristallin :math:`\eta = X/(Fw)` donné, l'évaporation
nécessaire est :

.. math::

   V = F(1-w) - r\,\eta\,F w - \frac{(1-\eta)\,F w}{s}

Bilan d'énergie
---------------

.. math::

   \dot Q = F\,c_p\,(T - T_{\mathrm{in}}) \;+\; V\,\lambda(T)
   \;+\; C\,\Delta h_{\mathrm{cr}}

avec :math:`\lambda(T)` la chaleur latente de l'eau (cubique ajustée sur les
tables de vapeur, 2303 kJ/kg à 82,2 °C). Le terme :math:`\Delta h_{\mathrm{cr}}` (kJ/kg de cristaux, négatif quand la
chaleur est libérée) vaut -250 kJ/kg pour la mirabilite et 0 pour la thénardite.

.. warning::

   **Valeur de substitution.** Le chiffre de -250 kJ/kg est la chaleur de fusion
   du sel de Glauber à 32,4 °C : environ 254 J/g (Arab. J. Nucl. Sci. Appl.,
   article 440359) et 108 BTU/lb, soit 251 kJ/kg (brevet canadien CA 1104334).
   Ce n'est pas la chaleur de cristallisation à partir d'une solution à 5 °C, qui
   dépend de la température et de la concentration. L'article de Marliacy et
   al., *Thermochimica Acta* 344 (2000) 85-94, traite de ce cas mais n'a pas pu
   être consulté : sa valeur remplacera celle-ci. L'effet est modeste (environ
   23 % de la puissance du scénario 2), mais il n'est pas négligeable.

La capacité calorifique :math:`c_p = 3{,}956` kJ/(kg·K) est la valeur calculée
par DWSIM pour l'alimentation à 10 % massique.

Application au scénario 1
-------------------------

Alimentation de 1 kg/s à 10 %, évaporateur à 47 kPa, :math:`\dot Q = 2060` kW.
Le flash trouve :math:`T = 82{,}1` °C (liqueur saturée en ébullition),
:math:`V = 0{,}796` kg/s, :math:`C = 0{,}058` kg/s, :math:`L = 0{,}146` kg/s à
29,0 % de sel. La puissance se décompose en 226 kW de chaleur sensible et
1834 kW de vaporisation.

Application au scénario 2
-------------------------

Refroidissement de 1 kg/s à 10 % de 25 °C à 5 °C, sans évaporation. La
solubilité à 5 °C est interpolée entre 4,76 g/100 g (0 °C) et 9,0 g/100 g
(10 °C), soit 6,9 g/100 g (interpolation linéaire, donc probablement un peu
élevée : la courbe est convexe). Le bilan donne 0,0946 kg/s de mirabilite
(rendement 41,7 %) et une liqueur à 6,4 % de sel. La puissance est de
-102,8 kW : -79,1 kW de chaleur sensible et -23,7 kW de chaleur de cristallisation
libérée par la mirabilite. Négliger ce dernier terme sous-estimerait de 23 % la
puissance de refroidissement à fournir.
