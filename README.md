# Groupe 06 — Évaporation et Cristallisation 2026

**Maîtrise des équilibres de phases du sulfate de sodium : évaporation-cristallisation et formation des phases hydratées et anhydres.**

**Étudiants :** ELBOUJ Bakr ; ELKOUAHY Hamza  
**Encadrement et propriétaire :** [HAFSAMESSAOUDI](https://github.com/HAFSAMESSAOUDI)

> Le modèle Python reproduit le cas DWSIM Electrolyte NRTL : température et vapeur à moins de 0,2 % sans dépendre du calage, liqueur et cristaux après calage de la solubilité sur un point e-NRTL (cristaux à -4,3 % avec la solubilité du CRC). Limites et vérifications : fin de la page *Conclusion* de la documentation.

[Documentation Sphinx](https://HAFSAMESSAOUDI.github.io/EC-2026-G06-Sulfate-Sodium/) · [Catalogue du module](https://github.com/HAFSAMESSAOUDI/Evaporation-Cristallisation-2026)

Le lien de documentation devient accessible après activation de GitHub Pages et réussite du premier déploiement.

## Objectif

Étudier le procédé attribué, établir les bilans de matière et d'énergie, justifier les modèles thermodynamiques et comparer les simulations DWSIM et Python. Développer une interface graphique et analyser les possibilités d'optimisation.

## Organisation

| Dossier | Contenu attendu |
| --- | --- |
| `DWSIM/` | Flowsheet natif, données d'entrée et version DWSIM |
| `Python/` | Modèles, calculs, dépendances et instructions d'exécution |
| `GUI/` | Sources de l'interface et guide de lancement |
| `Resultats/` | Données CSV, graphiques, scénarios et comparaison |
| `docs/` | Documentation scientifique Sphinx en français |
| `Presentation/` | Présentation finale : 15 diapositives maximum |

## Installation et utilisation

**DWSIM :** version 10.2.12.0 ; voir `DWSIM/README.md` (cas NRTL sauvegardé, cas Electrolyte NRTL lu sur capture car le fichier ne peut pas être enregistré sans licence).

**Python :**

```powershell
pip install -r Python/requirements.txt
python -m pytest Python/tests
python Python/main.py
```

**GUI (Flask) :** `python GUI/app_flask.py`, puis ouvrir http://127.0.0.1:5000 (voir `GUI/README.md`).

**Application en ligne :** non déployée. GitHub Pages héberge la documentation statique ; l'interface Flask se lance en local.

## Documentation Sphinx

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r docs/requirements.txt
.\.venv\Scripts\python -m sphinx -n -W --keep-going -b html docs docs/_build/html
```

Ouvrir `docs/_build/html/index.html`. Les textes Sphinx remplacent le rapport PDF traditionnel. Ils doivent intégrer équations, figures, sources, paramètres et résultats permettant de reproduire le travail.

## Dépôt et validation

Suivre [CONTRIBUTING.md](CONTRIBUTING.md) : branche de travail, commits explicites, Pull Request, contrôle Sphinx puis revue de l'enseignante. La fusion dans `main` déclenche la publication automatique.
