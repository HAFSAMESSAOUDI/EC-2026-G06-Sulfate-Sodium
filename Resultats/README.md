# Résultats et comparaison

Tous les CSV et figures sont produits par `python Python/main.py`. Base commune DWSIM / Python : alimentation de 1 kg/s à 10 % massique, 25 °C, pression de sortie de 47 kPa, puissance de 2060 kW.

| Fichier | Contenu |
|---|---|
| `scenarios_python.csv` | scénarios 1 à 3 (bilans, énergie dont cristallisation, puissance externe, fermeture) |
| `multi_effets_comparaison.csv` | 1 à 4 effets, même produit : vapeur vive, économie de vapeur, écart de température minimal |
| `multi_effets_detail_N3.csv` | détail effet par effet du cas à 3 effets |
| `comparaison_dwsim_python.csv` | DWSIM e-NRTL / Python, écart relatif (écart absolu en K pour la température) |
| `comparaison_nrtl_enrtl_python.csv` | NRTL, e-NRTL, Python (calage e-NRTL et solubilité CRC) |
| `dwsim_scenario1*.csv` | extraction du fichier NRTL `.dwxmz` |
| `dwsim_enrtl_scenario1*.csv` | valeurs recopiées de la capture e-NRTL |
| `optimisation_*.csv` | énergie par kg de cristaux selon la pression et le rendement |

Lorsque la référence vaut zéro (sel dans la vapeur), aucun écart relatif n'est calculé.
