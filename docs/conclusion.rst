Conclusion
==========

Le travail met en place un modèle de bilans pour l'évaporation-cristallisation
du sulfate de sodium, un flowsheet DWSIM (NRTL et Electrolyte NRTL), une
interface web Flask et une étude d'optimisation.

**Acquis.** Le flash Python reçoit les mêmes entrées que DWSIM e-NRTL (47 kPa,
2060 kW). Il retrouve la température (82,1 °C contre 82,2 °C) et la vapeur
(0,796 contre 0,797 kg/s) sans dépendre du calage. La liqueur (29,0 %) et les
cristaux (0,0576 contre 0,0581 kg/s) sont reproduits grâce au calage de la
solubilité : avec la solubilité du CRC, les cristaux passent à 0,0556 kg/s
(-4,3 %). Les bilans ferment à la précision machine.

**Limites.** Le NRTL simple de DWSIM ne représente pas la cristallisation et
laisse le sel dans la vapeur : il n'est conservé que comme contre-exemple. Le
cas e-NRTL n'est pas régénérable (fichier non sauvegardable). La solubilité est
calée sur un point e-NRTL, qui sous-estime d'environ 4,5 % la solubilité
expérimentale. Les paramètres de Pitzer sont ceux de 25 °C. La chaleur de
cristallisation de la mirabilite est une valeur de substitution (la source
primaire n'a pas pu être consultée), celle de la thénardite est négligée, et le
scénario avec impureté n'est pas traité.

**Suite.** Vérifier les solubilités à 10 °C et au point de transition dans le CRC,
remplacer la chaleur de cristallisation de substitution par celle de Marliacy
et al. (2000), ajouter les paramètres de Pitzer dépendant de la température, et
traiter le système ternaire avec NaCl.

Limites et vérifications à faire
--------------------------------

.. admonition:: À lire avant d'utiliser les résultats

   * **Solubilité** : les valeurs de 20 à 100 °C viennent de la ligne du tableau
     CRC. Les points à 0 °C (Wikipédia), 10 °C et 32,4 °C ne sont pas de cette
     ligne ; 0, 20 et 25 °C et le maximum ont été recoupés avec des sources en
     ligne, 10 °C non confirmé (:doc:`references`).
   * **Calage** : la teneur de la liqueur est reproduite par calage sur un seul
     point e-NRTL, et les cristaux en dépendent par le bilan de matière (0,0576
     contre 0,0556 kg/s avec la solubilité du CRC). Seules la température (écart
     de 0,02 K avec le CRC) et la vapeur (0,15 %) résistent au calage.
   * **Pitzer** : paramètres à 25 °C, dépendance en température négligée ;
     contrôle : 47,3 kPa calculés contre 47,0 kPa dans DWSIM à 82,2 °C.
   * **DWSIM e-NRTL** : cas non sauvegardable (licence), valeurs lues sur la
     capture ; la nature du solide (thénardite) est à confirmer.
   * **Chaleur de cristallisation** : -250 kJ/kg pour la mirabilite est la chaleur
     de fusion du sel de Glauber, pas la chaleur de cristallisation en solution ;
     à remplacer par la valeur de Marliacy et al. (2000). Elle pèse environ 23 %
     de la puissance du scénario 2.
   * **Multi-effets** : Cp de boue constant, pas de pertes, condensats saturés,
     pressions étagées de 47 à 20 kPa : hypothèses non sourcées. Aucune surface
     d'échange n'est calculée.
   * **Scénario 4** (NaCl) non traité.
   * **Optimisation** : l'optimum de pression tombe à la borne basse ; le coût du
     vide n'est pas modélisé.
