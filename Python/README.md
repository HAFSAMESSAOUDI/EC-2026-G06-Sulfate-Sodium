# Modèles scientifiques

Modèle Python du groupe 06 : bilans, thermodynamique (Pitzer), flash à pression imposée calé sur DWSIM Electrolyte NRTL, scénarios, optimisation.

- Version Python testée : 3.12.3. Dépendances et versions : `Python/requirements.txt`.
- Installation : `pip install -r Python/requirements.txt`
- Scénarios, comparaison DWSIM e-NRTL, optimisation, figures : `python Python/main.py`
- Tests : `python -m pytest Python/tests`

| Fichier | Rôle |
|---|---|
| `src/thermo.py` | eau (p_sat, chaleur latente), activité de l'eau (Pitzer), point d'ébullition |
| `src/equilibre.py` | solubilité, phase stable, transition 32,4 °C |
| `src/bilans.py` | bilans de matière et d'énergie |
| `src/flash.py` | flash à P imposée : T, vapeur, cristaux calculés (cas e-NRTL) |
| `src/solveur.py` | résolution d'un cas à T fixée |
| `src/multi_effets.py` | évaporation multi-effets effet par effet (scénario 3) |
| `src/scenarios.py` | scénarios 1 à 3 |
| `src/optimisation.py` | minimisation de l'énergie spécifique (variable : pression) |
| `tests/test_bilans.py` | fermeture, saturation, valeurs limites, cohérence DWSIM |

Limites : solubilité calée sur un point e-NRTL (source `crc` disponible), paramètres de Pitzer à 25 °C, chaleur de cristallisation de la mirabilite = valeur de substitution (-250 kJ/kg, source primaire non consultée), thénardite négligée, multi-effets à hypothèses non sourcées (Cp, pertes, pressions), scénario 4 (NaCl) non implémenté.