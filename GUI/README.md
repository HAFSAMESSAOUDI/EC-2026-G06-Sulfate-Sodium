# Interface graphique

Application web **Flask** (HTML, CSS, JavaScript). Elle remplace les interfaces antérieures, qui reposaient sur des solubilités erronées.

- Technologie : **Flask 3.1.3** (serveur Python) + HTML, CSS, JavaScript (Chart.js 4.4.1, fourni dans `GUI/static/`). Justification : `docs/gui.rst`.
- Installation : `pip install -r Python/requirements.txt`
- Lancement, depuis la racine du dépôt : `python Python/main.py` (une fois, pour les CSV de comparaison), puis `python GUI/app_flask.py` et ouvrir http://127.0.0.1:5000
- Fonctions : scénarios, entrées (P, Q, composition), bilans, diagramme de solubilité, optimisation, comparaison DWSIM e-NRTL, export CSV.
- Hébergement : non déployée. GitHub Pages ne peut pas héberger une application Flask.
Entrées (unités) : débit (kg/s), teneur en Na₂SO₄ (% massique, 0,5-30), température d'alimentation (°C, 0-100), Cp (kJ/kg/K, 2-4,5), pression (kPa, 6-90), puissance (kW) ou température finale (°C, 0-30). La puissance suit le débit (2060 kW par kg/s) tant qu'elle n'est pas modifiée à la main.

Scénario de démonstration : valeurs par défaut (1 kg/s, 10 %, 25 °C, 47 kPa, 2060 kW) → 82,1 °C, 0,796 kg/s de vapeur, 0,058 kg/s de cristaux, liqueur à 29,0 %.
