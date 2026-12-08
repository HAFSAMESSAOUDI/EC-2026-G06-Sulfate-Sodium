Reproduction du travail
=======================

Versions
--------

* Python 3.12 ; dépendances figées dans ``Python/requirements.txt``.
* DWSIM 10.2.12.0 (Windows 11), système d'unités SI.
* Sphinx 9.1.0 (``docs/requirements.txt``).

Ordre des étapes
----------------

.. code-block:: console

   pip install -r Python/requirements.txt
   python -m pytest Python/tests          # 31 tests
   python Python/main.py                  # scénarios, comparaison, optimisation, figures
   python GUI/app_flask.py                # interface : http://127.0.0.1:5000
   python -m pip install -r docs/requirements.txt
   python -m sphinx -n -W --keep-going -b html docs docs/_build/html

Le cas NRTL se régénère avec
``python Python/src/extraire_dwsim.py DWSIM/flowsheet_na2so4.dwxmz``. Le cas
Electrolyte NRTL n'est pas régénérable : DWSIM refuse la sauvegarde du fichier
(licence). Ses valeurs sont lues sur la capture
``DWSIM/captures/enrtl_flowsheet_et_master_table.png``.

Répartition du travail
----------------------

* ELBOUJ Bakr : modèle Python (thermodynamique, bilans, flash, scénarios,
  optimisation), tests, interface web Flask, comparaison, documentation.
* ELKOUAHY Hamza : simulation DWSIM (NRTL et Electrolyte NRTL), captures,
  paramètres et convergence.

Fichiers de résultats
---------------------

Chaque CSV de ``Resultats/`` est produit par ``Python/main.py`` à partir des
entrées du scénario 1 (1 kg/s, 10 %, 25 °C, 47 kPa, 2060 kW). Indiquer ici le tag
ou le commit correspondant aux résultats présentés au moment du rendu.
