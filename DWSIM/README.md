# Simulation DWSIM

### Fichiers et version

| Élément | Valeur |
|---|---|
| Fichier sauvegardé | `DWSIM/flowsheet_na2so4.dwxmz` (modèle **NRTL**) |
| Capture du cas e-NRTL | `DWSIM/captures/enrtl_flowsheet_et_master_table.png` |
| Version DWSIM | **10.2.12.0** (interface classique, Windows 11) |
| Système d'unités | SI |

### Deux simulations, un seul fichier sauvegardé

Le groupe a construit le même flowsheet avec deux modèles thermodynamiques :

| | NRTL (fichier fourni) | Electrolyte NRTL, gestion des solides (capture) |
|---|---|---|
| Fichier `.dwxmz` | oui | **non** : sauvegarde impossible |
| Espèces | Water, Sodium Sulfate (molécule neutre) | Water, Na⁺, SO₄²⁻, Na₂SO₄ solide |
| Phase solide | aucune | oui (équilibre solide-liquide) |
| Rôle | simulation reproductible, limites documentées | résultat de référence physiquement cohérent |

**Pourquoi le cas e-NRTL n'est pas dans le dépôt.** Le modèle Electrolyte NRTL avec gestion des solides est soumis à licence dans notre installation de DWSIM : il fonctionne et converge à l'écran, mais l'enregistrement du fichier est refusé. Les résultats e-NRTL du dépôt proviennent donc de la *Master Property Table* capturée à l'écran, recopiée dans `Resultats/dwsim_enrtl_scenario1.csv`. Ils ne peuvent pas être régénérés à partir d'un fichier. Les paramètres internes du package (données e-NRTL, équilibres de dissolution) ne sont pas conservés dans un fichier ; ceux relevés pendant la mise au point sont listés ci-dessous.

### Paramètres e-NRTL relevés (reproduction manuelle)

À confirmer par le groupe avant le rendu : ils viennent de la mise au point en séance, pas d'un fichier.

| Élément | Valeur |
|---|---|
| Package | Electrolyte NRTL (Aqueous Electrolytes) |
| Espèces | Water, Sodium (ion), Sulfate (ion), Sodium Sulfate, Sodium Sulfate Decahydrate |
| Réaction `Dissolution_Na2SO4` | Na2SO4 ⇌ 2 Na⁺ + SO4²⁻, base Sodium Sulfate (coefficient -1), Basis = Activity, phase Liquid, Tmin 273,15 K, Tmax 400 K |
| Constante d'équilibre | fonction de T : ln Keq = -1,5 (saisi sous la forme `0-1.5`), soit Keq ≈ 0,22 ; l'option « Gibbs » (Keq ≈ 0,54) surestime la solubilité |
| Réglage | « Handle Solids » coché (n'a pas modifié le résultat) ; « Forced Solids » : rien de coché |
| Flowsheet | `F_alimentation` → `Evaporateur_chauffage` (mode Heat Added 2060 kW, perte de charge 54 325 Pa) → `S1` → `V-1` (Gas-Liquid Separator) |
| Sans effet | un Equilibrium Reactor ajouté entre `S1` et le séparateur a fait échouer le flash (bilan sur S) : ne pas le mettre |

Balayage de Keq sur la solution test (1 kg d'eau, 0,8 kg de Na2SO4, 353,15 K, 101 325 Pa) : ln Keq = +0,01 donne aucun cristal ; -1,0 donne 0,27 kg/s de solide (53 g/100 g d'eau dissous) ; -1,5 donne 0,40 kg/s (40 g/100 g, contre 42,9 dans le CRC).

### Flowsheet

`F_alimentation` → `Evaporateur_chauffage` (Heater, `Q_chauffage`) → `S1` → séparateur (`Separateur` dans le fichier NRTL, `V-1` dans la capture e-NRTL) → `Vapeur` et `Liquide_cristaux`.

### Données d'entrée

| Grandeur | NRTL (fichier) | e-NRTL (capture) |
|---|---|---|
| Alimentation | 1 kg/s, 25 °C, 101 325 Pa, 10 % massique de Na₂SO₄ | identique |
| Chauffeur | sortie à 80 °C, 38 000 Pa | sortie à 47 000 Pa, Q = 2060 kW |

Les deux cas n'ont pas les mêmes conditions de sortie : la comparaison directe NRTL / e-NRTL est qualitative.

### Résultats

| Grandeur | NRTL | e-NRTL | Python (flash : P et Q imposés, calage e-NRTL) |
|---|---|---|---|
| Température de sortie | 80,0 °C | 82,24 °C | 82,09 °C (calculée) |
| Vapeur (kg/s) | 0,8557 | 0,7974 | 0,7963 (calculée) |
| Solide (kg/s) | 0 | 0,0581 | 0,0576 |
| w sel dans la liqueur | 0,663 | 0,290 | 0,290 |
| Sel dans la vapeur (kg/s) | 0,0044 (erreur) | 0 | 0 |
| Puissance (kW) | 2185 | 2060 | 2060 (donnée) |

Détail : `Resultats/comparaison_nrtl_enrtl_python.csv`, figure `Resultats/fig_comparaison_nrtl_enrtl_python.png`.

### Vérifications du cas e-NRTL (faites sur la capture)

- Bilan global : 0,797446 + 0,144485 + 0,058069 = 1,0000 kg/s.
- Bilan du sel : 0,058069 + 0,144485 × 0,2902 = 0,1000 kg/s. Bilan de l'eau : 0,9000 kg/s.
- La vapeur est de l'eau pure (fraction molaire 1, aucun ion).
- Liqueur mère à 29,0 % massique, soit 40,9 g pour 100 g d'eau, contre 42,8 g à cette température dans le tableau CRC converti `Python/data/solubilite_na2so4.csv` (e-NRTL sous-estime donc la solubilité d'environ 4,5 %).

### Limites

- NRTL (fichier fourni) : sel neutre, pas de solide, sel présent dans la vapeur, liquide sursaturé à 66 % : résultats **non physiques**, conservés pour montrer la limite du modèle.
- e-NRTL : résultats non reproductibles depuis un fichier ; la nature du solide (thénardite attendue au-dessus de 32,4 °C) doit être confirmée dans DWSIM ; le cristalliseur de refroidissement (mirabilite) n'a pas été simulé.
- La fraction « Mixture » de `Liquide_cristaux` (0,2867) est égale à la fraction solide : ne pas l'utiliser dans les bilans.

### Régénérer les CSV

```bash
python Python/src/extraire_dwsim.py DWSIM/flowsheet_na2so4.dwxmz   # NRTL
python Python/main.py                                               # e-NRTL (capture) + comparaison avec Python
```